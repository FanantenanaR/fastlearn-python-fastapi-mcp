"""
Contrôle de concurrence avec asyncio.

Ce fichier démontre les primitives de synchronisation :
- asyncio.Semaphore : limite le nombre d'opérations simultanées
- asyncio.Lock      : exclusion mutuelle (une tâche à la fois)
- asyncio.Event     : signalisation entre coroutines
- asyncio.Queue     : producteur/consommateur
"""

import asyncio
import random
import time
from dataclasses import dataclass, field
from typing import Any


# ---------------------------------------------------------------------------
# 1. asyncio.Semaphore — Limiter la concurrence
# ---------------------------------------------------------------------------

async def demo_semaphore() -> None:
    """
    Démontre asyncio.Semaphore pour limiter les opérations simultanées.

    Cas d'usage typiques :
    - Limiter le nombre de requêtes HTTP simultanées
    - Pool de connexions BDD (max N connexions)
    - Rate limiting basique
    """
    print("=" * 60)
    print("1. asyncio.Semaphore — Contrôle du parallélisme")
    print("=" * 60)

    # ─── Semaphore basique ───
    print("\n  1a. Semaphore(3) — Max 3 opérations simultanées :")

    semaphore = asyncio.Semaphore(3)
    actives_max = 0
    actives_courantes = 0

    async def operation_limitee(i: int) -> str:
        nonlocal actives_max, actives_courantes
        async with semaphore:
            actives_courantes += 1
            actives_max = max(actives_max, actives_courantes)
            print(f"  🟢 Op {i:2d} démarre  — actives: {actives_courantes}")
            await asyncio.sleep(0.2)
            print(f"  🔴 Op {i:2d} termine  — actives: {actives_courantes}")
            actives_courantes -= 1
            return f"résultat_{i}"

    debut = time.perf_counter()
    resultats = await asyncio.gather(*[operation_limitee(i) for i in range(9)])
    duree = time.perf_counter() - debut

    print(f"\n  📊 Max simultané atteint : {actives_max} (limité à 3)")
    print(f"  📊 Durée : {duree:.2f}s ({9} ops × 0.2s / 3 = ~{9 * 0.2 / 3:.1f}s théorique)")
    print(f"  📦 {len(resultats)} résultats collectés")

    # ─── Semaphore pour rate limiting HTTP ───
    print("\n  1b. Semaphore comme rate limiter HTTP :")

    http_semaphore = asyncio.Semaphore(5)  # Max 5 requêtes HTTP simultanées

    async def appel_api_rate_limited(url: str) -> dict[str, str]:
        async with http_semaphore:
            await asyncio.sleep(0.1)  # Simule la requête HTTP
            return {"url": url, "status": "200 OK"}

    urls = [f"https://api.example.com/endpoint/{i}" for i in range(20)]
    debut = time.perf_counter()
    reponses = await asyncio.gather(*[appel_api_rate_limited(url) for url in urls])
    duree = time.perf_counter() - debut
    print(f"  ✅ {len(reponses)} requêtes HTTP en {duree:.2f}s (max 5 simultanées)")

    # ─── Semaphore acquis manuellement ───
    print("\n  1c. Acquire/release manuel (avec timeout) :")
    sem_timeout = asyncio.Semaphore(1)

    async def avec_timeout() -> bool:
        try:
            # asyncio.wait_for + acquire pour un timeout
            await asyncio.wait_for(sem_timeout.acquire(), timeout=0.5)
            print("  ✅ Sémaphore acquis")
            await asyncio.sleep(0.1)
            sem_timeout.release()
            return True
        except asyncio.TimeoutError:
            print("  ⏰ Timeout : impossible d'acquérir le sémaphore")
            return False

    # Le premier acquiert immédiatement
    sem_timeout_manuel = asyncio.Semaphore(1)
    await sem_timeout_manuel.acquire()
    tache = asyncio.create_task(avec_timeout())
    await asyncio.sleep(0.6)  # Laisse le timeout se produire
    sem_timeout_manuel.release()
    await tache


# ---------------------------------------------------------------------------
# 2. asyncio.Lock — Exclusion mutuelle
# ---------------------------------------------------------------------------

async def demo_lock() -> None:
    """
    Démontre asyncio.Lock pour l'accès exclusif à une ressource.

    Cas d'usage typiques :
    - Mise à jour atomique d'une variable partagée
    - Accès exclusif à un fichier
    - Section critique dans du code concurrent
    """
    print("\n" + "=" * 60)
    print("2. asyncio.Lock — Exclusion mutuelle")
    print("=" * 60)

    # ─── Sans verrou : race condition ───
    print("\n  2a. Sans Lock — Race condition :")

    compteur_non_protege: dict[str, int] = {"valeur": 0}
    iterations_attendues = 50

    async def incrementer_non_protege() -> None:
        val = compteur_non_protege["valeur"]
        await asyncio.sleep(0)  # Point de suspension → race condition possible
        compteur_non_protege["valeur"] = val + 1

    await asyncio.gather(*[incrementer_non_protege() for _ in range(iterations_attendues)])
    print(f"  ❌ Résultat sans Lock : {compteur_non_protege['valeur']} (attendu: {iterations_attendues})")
    print(f"     (La race condition peut causer des valeurs incorrectes)")

    # ─── Avec verrou : résultat correct ───
    print("\n  2b. Avec Lock — Accès sérialisé :")

    lock = asyncio.Lock()
    compteur_protege: dict[str, int] = {"valeur": 0}

    async def incrementer_protege() -> None:
        async with lock:  # Accès exclusif garanti
            val = compteur_protege["valeur"]
            await asyncio.sleep(0)  # La race condition est impossible ici
            compteur_protege["valeur"] = val + 1

    await asyncio.gather(*[incrementer_protege() for _ in range(iterations_attendues)])
    print(f"  ✅ Résultat avec Lock : {compteur_protege['valeur']} (attendu: {iterations_attendues})")

    # ─── Lock pour ressource fichier partagé ───
    print("\n  2c. Lock pour ressource partagée (journal) :")

    fichier_lock = asyncio.Lock()
    journal: list[str] = []

    async def ecrire_journal(auteur: str, message: str) -> None:
        async with fichier_lock:
            # Section critique : lecture + écriture atomique
            entrees = len(journal)
            await asyncio.sleep(0.01)  # Simule I/O fichier
            journal.append(f"[{entrees+1}] {auteur}: {message}")

    await asyncio.gather(*[
        ecrire_journal(f"worker-{i}", f"opération {i} terminée")
        for i in range(5)
    ])

    print(f"  📝 Journal ({len(journal)} entrées) :")
    for entree in journal:
        print(f"     {entree}")

    # ─── Lock avec acquire/release manuel ───
    print("\n  2d. Vérification non-bloquante (locked()) :")
    verrou = asyncio.Lock()
    print(f"  Verrou libre ? {not verrou.locked()}")
    await verrou.acquire()
    print(f"  Après acquire — verrou libre ? {not verrou.locked()}")
    verrou.release()
    print(f"  Après release — verrou libre ? {not verrou.locked()}")


# ---------------------------------------------------------------------------
# 3. asyncio.Event — Signalisation
# ---------------------------------------------------------------------------

async def demo_event() -> None:
    """
    Démontre asyncio.Event pour la signalisation entre coroutines.

    Cas d'usage typiques :
    - Attendre qu'une ressource soit prête (BDD, service externe)
    - Synchroniser le démarrage de plusieurs tâches
    - Signaler la fin d'une phase
    """
    print("\n" + "=" * 60)
    print("3. asyncio.Event — Signalisation entre coroutines")
    print("=" * 60)

    # ─── Pattern "attendre que X soit prêt" ───
    print("\n  3a. Pattern 'ressource prête' :")

    ressource_prete = asyncio.Event()
    donnees_partagees: list[str] = []

    async def initialiser_ressource() -> None:
        """Simule une initialisation longue (connexion BDD, chargement modèle ML)."""
        print("  ⚙️  Initialisation de la ressource...")
        await asyncio.sleep(0.3)  # Simule le temps d'initialisation
        donnees_partagees.extend(["données", "prêtes", "à utiliser"])
        ressource_prete.set()  # Signale que la ressource est disponible
        print("  ✅ Ressource initialisée !")

    async def utiliser_ressource(nom: str) -> None:
        """Attend que la ressource soit prête avant de l'utiliser."""
        print(f"  👤 {nom} attend la ressource...")
        await ressource_prete.wait()  # Bloque jusqu'au set()
        print(f"  👤 {nom} utilise la ressource : {donnees_partagees}")

    await asyncio.gather(
        initialiser_ressource(),
        utiliser_ressource("Worker-A"),
        utiliser_ressource("Worker-B"),
        utiliser_ressource("Worker-C"),
    )

    # ─── Event réutilisable (clear + set) ───
    print("\n  3b. Event réutilisable :")

    signal = asyncio.Event()
    phases_completees: list[str] = []

    async def phase(nom: str, duree: float, signal_in: asyncio.Event) -> None:
        await signal_in.wait()
        await asyncio.sleep(duree)
        phases_completees.append(nom)
        print(f"  ✓ Phase '{nom}' terminée")

    async def orchestrateur() -> None:
        print("  🎬 Démarrage de la phase 1...")
        signal.set()
        await asyncio.sleep(0.4)  # Attend que les workers terminent
        signal.clear()
        print("  🎬 Démarrage de la phase 2...")
        signal.set()

    await asyncio.gather(
        orchestrateur(),
        phase("import-données", 0.2, signal),
        phase("validation", 0.3, signal),
    )
    print(f"  📊 Phases complétées : {phases_completees}")

    # ─── Timeout sur un Event ───
    print("\n  3c. Event avec timeout :")

    event_avec_timeout = asyncio.Event()

    async def attente_avec_timeout() -> None:
        try:
            await asyncio.wait_for(event_avec_timeout.wait(), timeout=0.2)
            print("  ✅ Event reçu à temps")
        except asyncio.TimeoutError:
            print("  ⏰ Timeout : event jamais reçu")

    # Ne jamais déclencher l'event → timeout
    await attente_avec_timeout()


# ---------------------------------------------------------------------------
# 4. asyncio.Queue — Producteur/Consommateur
# ---------------------------------------------------------------------------

@dataclass
class TacheTraitement:
    """Représente une tâche à traiter dans la queue."""
    id: int
    payload: str
    priorite: int = 0


async def demo_queue() -> None:
    """
    Démontre asyncio.Queue pour le pattern producteur/consommateur.

    Cas d'usage typiques :
    - File d'attente de travaux (job queue)
    - Pipeline de traitement de données
    - Buffer entre producteurs rapides et consommateurs lents
    """
    print("\n" + "=" * 60)
    print("4. asyncio.Queue — Producteur/Consommateur")
    print("=" * 60)

    # ─── Queue basique ───
    print("\n  4a. Queue basique (1 producteur, 2 consommateurs) :")

    queue: asyncio.Queue[TacheTraitement | None] = asyncio.Queue(maxsize=5)
    resultats_traitement: list[str] = []
    nb_taches = 8

    async def producteur(nb: int) -> None:
        """Génère des tâches et les place dans la queue."""
        for i in range(nb):
            tache = TacheTraitement(id=i, payload=f"données_{i}")
            await queue.put(tache)
            print(f"  📤 Produit  : tâche #{i} (queue: {queue.qsize()}/{queue.maxsize})")
            await asyncio.sleep(0.05)

        # Signaux de fin pour chaque consommateur
        await queue.put(None)
        await queue.put(None)

    async def consommateur(nom: str) -> None:
        """Consomme les tâches de la queue jusqu'au signal d'arrêt."""
        while True:
            tache = await queue.get()
            if tache is None:
                print(f"  🛑 {nom} reçoit le signal d'arrêt")
                queue.task_done()
                break

            # Traitement de la tâche
            await asyncio.sleep(0.1)  # Simule le traitement
            resultat = f"{nom} a traité tâche #{tache.id}"
            resultats_traitement.append(resultat)
            print(f"  📥 {nom} : traitement de #{tache.id} terminé")
            queue.task_done()

    debut = time.perf_counter()
    await asyncio.gather(
        producteur(nb_taches),
        consommateur("Consommateur-A"),
        consommateur("Consommateur-B"),
    )
    duree = time.perf_counter() - debut
    print(f"\n  📊 {len(resultats_traitement)} tâches traitées en {duree:.2f}s")

    # ─── Queue avec join() ───
    print("\n  4b. Queue avec join() (attendre la fin de tout le traitement) :")

    queue2: asyncio.Queue[int] = asyncio.Queue()

    async def producteur2() -> None:
        for i in range(5):
            await queue2.put(i)
            print(f"  📤 Produit : item {i}")

    async def consommateur2() -> None:
        while True:
            item = await queue2.get()
            await asyncio.sleep(0.1)  # Simule le traitement
            print(f"  📥 Traité : item {item}")
            queue2.task_done()  # Obligatoire pour join()
            if queue2.empty():
                break

    await asyncio.gather(producteur2(), consommateur2())
    await queue2.join()  # Attend que tous les task_done() soient appelés
    print("  ✅ Toute la queue a été traitée (join() terminé)")

    # ─── LifoQueue (pile) et PriorityQueue ───
    print("\n  4c. LifoQueue (pile LIFO) :")

    lifo: asyncio.LifoQueue[str] = asyncio.LifoQueue()
    for item in ["premier", "deuxième", "troisième"]:
        await lifo.put(item)

    ordre_lifo: list[str] = []
    while not lifo.empty():
        ordre_lifo.append(await lifo.get())
    print(f"  📊 Ordre LIFO : {ordre_lifo}")

    print("\n  4d. PriorityQueue :")

    pq: asyncio.PriorityQueue[tuple[int, str]] = asyncio.PriorityQueue()
    items_priorite = [(3, "basse"), (1, "haute"), (2, "moyenne"), (1, "haute-bis")]
    for item in items_priorite:
        await pq.put(item)

    ordre_priorite: list[tuple[int, str]] = []
    while not pq.empty():
        ordre_priorite.append(await pq.get())
    print(f"  📊 Ordre priorité : {ordre_priorite}")

    # ─── Pipeline de traitement ───
    print("\n  4e. Pipeline multi-étapes :")

    etape1: asyncio.Queue[int] = asyncio.Queue()
    etape2: asyncio.Queue[str] = asyncio.Queue()
    etape3: asyncio.Queue[dict[str, Any]] = asyncio.Queue()
    collecte: list[dict[str, Any]] = []

    async def source() -> None:
        for i in range(5):
            await etape1.put(i)
            await asyncio.sleep(0.02)
        await etape1.put(-1)  # Sentinel

    async def transformer_etape2() -> None:
        while True:
            val = await etape1.get()
            if val == -1:
                await etape2.put("")  # Sentinel
                break
            await asyncio.sleep(0.03)
            await etape2.put(f"item_{val * 2}")

    async def transformer_etape3() -> None:
        while True:
            val = await etape2.get()
            if val == "":  # Sentinel
                await etape3.put({})  # Sentinel
                break
            await asyncio.sleep(0.02)
            await etape3.put({"donnees": val, "longueur": len(val)})

    async def collecteur() -> None:
        while True:
            val = await etape3.get()
            if not val:  # Sentinel
                break
            collecte.append(val)

    await asyncio.gather(source(), transformer_etape2(), transformer_etape3(), collecteur())
    print(f"  📊 Pipeline résultat ({len(collecte)} items) :")
    for item in collecte:
        print(f"     {item}")


# ---------------------------------------------------------------------------
# 5. Combinaison — Semaphore + Lock + Queue
# ---------------------------------------------------------------------------

async def demo_combinaison() -> None:
    """Démontre une combinaison de primitives pour un worker pool robuste."""
    print("\n" + "=" * 60)
    print("5. Worker Pool — Combinaison de primitives")
    print("=" * 60)

    nb_workers = 3
    nb_jobs = 10
    jobs_queue: asyncio.Queue[int | None] = asyncio.Queue()
    resultats_lock = asyncio.Lock()
    resultats: list[tuple[str, int]] = []
    sem_externe = asyncio.Semaphore(2)  # Max 2 appels API simultanés

    async def worker(worker_id: int) -> None:
        while True:
            job_id = await jobs_queue.get()
            if job_id is None:
                jobs_queue.task_done()
                break

            # Limite les appels API extérieurs (même partagé entre workers)
            async with sem_externe:
                await asyncio.sleep(0.1)  # Simule appel API
                resultat_val = job_id * 2

            # Accès exclusif à la liste de résultats
            async with resultats_lock:
                resultats.append((f"worker-{worker_id}", resultat_val))

            jobs_queue.task_done()

    # Remplir la queue
    for job_id in range(nb_jobs):
        await jobs_queue.put(job_id)

    # Signaux de fin
    for _ in range(nb_workers):
        await jobs_queue.put(None)

    debut = time.perf_counter()
    await asyncio.gather(*[worker(i) for i in range(nb_workers)])
    duree = time.perf_counter() - debut

    print(f"  ✅ {len(resultats)} jobs traités par {nb_workers} workers en {duree:.2f}s")
    print(f"  📊 Résultats (triés) : {sorted(r[1] for r in resultats)}")


# ---------------------------------------------------------------------------
# Point d'entrée principal
# ---------------------------------------------------------------------------

async def main() -> None:
    """Exécute toutes les démonstrations."""
    print("🚦 CONTRÔLE DE CONCURRENCE AVEC ASYNCIO")
    print()

    await demo_semaphore()
    await demo_lock()
    await demo_event()
    await demo_queue()
    await demo_combinaison()

    print("\n" + "=" * 60)
    print("📋 RÉCAPITULATIF DES PRIMITIVES")
    print("=" * 60)
    print("""
  asyncio.Semaphore(n) :
    → Limite N opérations simultanées
    → Cas : rate limiting, pool de connexions, throttling

  asyncio.Lock() :
    → Une seule tâche à la fois dans la section critique
    → Cas : mise à jour de variable partagée, accès fichier exclusif

  asyncio.Event() :
    → Signal one-shot (ou réutilisable avec clear())
    → Cas : "attendre que X soit prêt", synchronisation de démarrage

  asyncio.Queue(maxsize) :
    → Buffer FIFO entre producteurs et consommateurs
    → Cas : job queue, pipeline de traitement, back-pressure

  asyncio.LifoQueue() :
    → Pile LIFO (Last In, First Out)
    → Cas : historique, undo/redo

  asyncio.PriorityQueue() :
    → File de priorité (plus petit = plus prioritaire)
    → Cas : scheduling, traitement par urgence
    """)


if __name__ == "__main__":
    asyncio.run(main())
