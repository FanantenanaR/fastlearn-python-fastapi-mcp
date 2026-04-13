"""
Pièges classiques de l'async Python et leurs solutions.

Ce fichier présente les erreurs les plus fréquentes rencontrées
avec asyncio, explique pourquoi elles sont problématiques,
et propose des solutions correctes.
"""

import asyncio
import concurrent.futures
import time
from typing import Callable


# ---------------------------------------------------------------------------
# Piège 1 : Code synchrone bloquant dans async
# ---------------------------------------------------------------------------

async def piege_1_bloquant() -> None:
    """❌ Appeler du code bloquant dans une coroutine async."""
    print("=" * 60)
    print("PIÈGE 1 : Code bloquant dans async")
    print("=" * 60)

    async def coroutine_victime(nom: str, duree: float) -> str:
        """Tâche qui devrait s'exécuter en concurrence."""
        await asyncio.sleep(duree)
        return f"✓ {nom} terminée"

    # ─── ❌ MAUVAIS ───
    print("\n  ❌ MAUVAIS : time.sleep() dans une coroutine async")
    print("  (Bloque l'ENTIER event loop — aucune autre coroutine ne tourne)")

    async def mauvais_bloquant() -> None:
        print("  Démarrage avec time.sleep(1)...")
        debut = time.perf_counter()

        # time.sleep bloque le thread → event loop gelé → aucune concurrence
        tache = asyncio.create_task(coroutine_victime("victime", 0.1))
        time.sleep(0.5)  # 😱 Bloque tout ! La "victime" ne peut pas avancer
        await tache

        duree = time.perf_counter() - debut
        print(f"  Durée : {duree:.2f}s (la victime a attendu time.sleep)")

    await mauvais_bloquant()

    # ─── ✅ BON ───
    print("\n  ✅ BON : asyncio.sleep() libère l'event loop")

    async def bon_non_bloquant() -> None:
        debut = time.perf_counter()
        tache = asyncio.create_task(coroutine_victime("victime", 0.1))
        await asyncio.sleep(0.5)  # ✅ L'event loop peut continuer à tourner
        await tache
        duree = time.perf_counter() - debut
        print(f"  Durée : {duree:.2f}s (les deux coroutines ont tourné en parallèle)")

    await bon_non_bloquant()


# ---------------------------------------------------------------------------
# Piège 2 : Oublier await
# ---------------------------------------------------------------------------

async def piege_2_oubli_await() -> None:
    """❌ Oublier le mot-clé await."""
    print("\n" + "=" * 60)
    print("PIÈGE 2 : Oublier await")
    print("=" * 60)

    async def recuperer_utilisateur(user_id: int) -> dict[str, str]:
        await asyncio.sleep(0.01)
        return {"id": str(user_id), "nom": "Alice"}

    # ─── ❌ MAUVAIS ───
    print("\n  ❌ MAUVAIS : sans await")

    async def mauvais_sans_await() -> None:
        # Sans await, on obtient un objet coroutine, PAS le résultat !
        utilisateur = recuperer_utilisateur(1)  # type: ignore[assignment]
        print(f"  Type obtenu : {type(utilisateur).__name__}")  # coroutine, pas dict !
        print(f"  Valeur : {utilisateur}")  # <coroutine object ...>
        # La coroutine n'est jamais exécutée → RuntimeWarning
        utilisateur.close()  # type: ignore[union-attr]  # Fermeture manuelle pour éviter le warning

    await mauvais_sans_await()

    # ─── ✅ BON ───
    print("\n  ✅ BON : avec await")

    async def bon_avec_await() -> None:
        utilisateur = await recuperer_utilisateur(1)  # ✅ Résultat correct
        print(f"  Type obtenu : {type(utilisateur).__name__}")  # dict
        print(f"  Valeur : {utilisateur}")

    await bon_avec_await()


# ---------------------------------------------------------------------------
# Piège 3 : Séquentiel déguisé en async
# ---------------------------------------------------------------------------

async def piege_3_sequentiel() -> None:
    """❌ Boucle await séquentielle au lieu de gather()."""
    print("\n" + "=" * 60)
    print("PIÈGE 3 : Sequential déguisé en async")
    print("=" * 60)

    async def fetch(url: str) -> str:
        await asyncio.sleep(0.3)  # Simule 300ms de latence réseau
        return f"données de {url}"

    urls = [f"https://api.example.com/endpoint/{i}" for i in range(5)]

    # ─── ❌ MAUVAIS : séquentiel ───
    print("\n  ❌ MAUVAIS : await dans une boucle for (séquentiel)")
    debut = time.perf_counter()
    resultats_seq: list[str] = []
    for url in urls:
        r = await fetch(url)  # Attend chaque requête avant de passer à la suivante
        resultats_seq.append(r)
    duree_seq = time.perf_counter() - debut
    print(f"  Durée : {duree_seq:.2f}s (5 × 300ms = ~1.5s — aucun gain async !)")

    # ─── ✅ BON 1 : gather() ───
    print("\n  ✅ BON (option 1) : asyncio.gather()")
    debut = time.perf_counter()
    resultats_gather: list[str] = await asyncio.gather(*[fetch(url) for url in urls])
    duree_gather = time.perf_counter() - debut
    print(f"  Durée : {duree_gather:.2f}s (~300ms — toutes en parallèle !)")

    # ─── ✅ BON 2 : create_task() ───
    print("\n  ✅ BON (option 2) : create_task()")
    debut = time.perf_counter()
    taches = [asyncio.create_task(fetch(url)) for url in urls]
    resultats_tasks: list[str] = [await t for t in taches]
    duree_tasks = time.perf_counter() - debut
    print(f"  Durée : {duree_tasks:.2f}s (~300ms — toutes en parallèle !)")

    print(f"\n  📊 Gain : {duree_seq / duree_gather:.1f}x plus rapide avec gather()")


# ---------------------------------------------------------------------------
# Piège 4 : CPU-bound dans async
# ---------------------------------------------------------------------------

async def piege_4_cpu_bound() -> None:
    """❌ Calcul CPU-intensif dans une coroutine async."""
    print("\n" + "=" * 60)
    print("PIÈGE 4 : CPU-bound dans async")
    print("=" * 60)

    def calcul_intensif(n: int) -> int:
        """Fonction CPU-bound pure (pas I/O)."""
        return sum(i * i for i in range(n))

    N = 5_000_000  # 5 millions d'itérations

    # ─── ❌ MAUVAIS ───
    print("\n  ❌ MAUVAIS : calcul CPU-bound directement dans async")
    print(f"  (Bloque l'event loop pendant le calcul de sum(range({N:,})))")

    async def mauvais_cpu_bound() -> int:
        # Ce calcul bloque l'event loop entier !
        return calcul_intensif(N)

    debut = time.perf_counter()
    resultat1 = await mauvais_cpu_bound()
    duree1 = time.perf_counter() - debut
    print(f"  Résultat : {resultat1:,} — Durée : {duree1:.3f}s (event loop bloqué)")

    # ─── ✅ BON 1 : asyncio.to_thread() (Python 3.9+) ───
    print("\n  ✅ BON (option 1) : asyncio.to_thread() — Thread séparé")

    async def bon_to_thread() -> int:
        # Délègue à un thread du ThreadPoolExecutor → ne bloque pas l'event loop
        return await asyncio.to_thread(calcul_intensif, N)

    debut = time.perf_counter()
    resultat2 = await bon_to_thread()
    duree2 = time.perf_counter() - debut
    print(f"  Résultat : {resultat2:,} — Durée : {duree2:.3f}s (event loop libre)")

    # ─── ✅ BON 2 : ProcessPoolExecutor (vrai parallélisme) ───
    print("\n  ✅ BON (option 2) : ProcessPoolExecutor — Vrai parallélisme")
    print("  (Contourne le GIL — idéal pour du vrai calcul parallèle)")

    async def bon_process_pool() -> int:
        loop = asyncio.get_event_loop()
        with concurrent.futures.ProcessPoolExecutor(max_workers=2) as pool:
            return await loop.run_in_executor(pool, calcul_intensif, N)

    debut = time.perf_counter()
    resultat3 = await bon_process_pool()
    duree3 = time.perf_counter() - debut
    print(f"  Résultat : {resultat3:,} — Durée : {duree3:.3f}s (GIL contourné)")

    print(f"\n  📊 Résumé :")
    print(f"     Async direct (bloquant)  : {duree1:.3f}s")
    print(f"     asyncio.to_thread()      : {duree2:.3f}s")
    print(f"     ProcessPoolExecutor      : {duree3:.3f}s")


# ---------------------------------------------------------------------------
# Piège 5 : Créer une coroutine sans l'exécuter
# ---------------------------------------------------------------------------

async def piege_5_coroutine_non_executee() -> None:
    """❌ Créer une coroutine mais ne jamais l'exécuter."""
    print("\n" + "=" * 60)
    print("PIÈGE 5 : Coroutine créée mais jamais exécutée")
    print("=" * 60)

    compteur: dict[str, int] = {"appels": 0}

    async def incrementer() -> None:
        await asyncio.sleep(0)
        compteur["appels"] += 1

    # ─── ❌ MAUVAIS ───
    print("\n  ❌ MAUVAIS : coroutine créée mais jamais awaitée")
    _ = incrementer()  # ← Crée l'objet mais ne l'exécute PAS
    # Python génère : RuntimeWarning: coroutine 'incrementer' was never awaited
    print(f"  Compteur (attendu 1) : {compteur['appels']} (toujours 0 !)")

    # Nettoyage silencieux pour éviter le warning dans ce fichier démo
    coro = incrementer()
    coro.close()

    # ─── ✅ BON ───
    print("\n  ✅ BON : toujours await ou create_task")
    await incrementer()  # Option 1 : await direct
    asyncio.create_task(incrementer())  # Option 2 : task (exécutée par l'event loop)
    await asyncio.sleep(0)  # Laisse l'event loop traiter la task
    print(f"  Compteur (attendu 2) : {compteur['appels']}")


# ---------------------------------------------------------------------------
# Piège 6 : run_in_executor — utilisation correcte
# ---------------------------------------------------------------------------

async def piege_6_run_in_executor() -> None:
    """✅ Utiliser run_in_executor pour le vrai I/O bloquant."""
    print("\n" + "=" * 60)
    print("PIÈGE 6 : Bibliothèques sync bloquantes — solutions")
    print("=" * 60)

    def requete_http_sync(url: str) -> str:
        """Simule une requête HTTP avec une bibliothèque synchrone (ex: requests)."""
        time.sleep(0.2)  # Simule la latence réseau
        return f"réponse de {url}"

    def lire_fichier_sync(chemin: str) -> str:
        """Simule une lecture de fichier synchrone."""
        time.sleep(0.1)
        return f"contenu de {chemin}"

    print("\n  Utilisation de run_in_executor pour du code sync :")

    loop = asyncio.get_event_loop()

    # ThreadPoolExecutor : pour I/O bloquant (HTTP, fichiers, BDD sync)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        debut = time.perf_counter()

        # Lance plusieurs opérations sync en parallèle via des threads
        resultats = await asyncio.gather(
            loop.run_in_executor(executor, requete_http_sync, "https://api1.example.com"),
            loop.run_in_executor(executor, requete_http_sync, "https://api2.example.com"),
            loop.run_in_executor(executor, lire_fichier_sync, "/data/fichier1.txt"),
            loop.run_in_executor(executor, lire_fichier_sync, "/data/fichier2.txt"),
        )

        duree = time.perf_counter() - debut
        print(f"  ✅ {len(resultats)} opérations sync en parallèle : {duree:.2f}s")
        for r in resultats:
            print(f"     → {r}")

    # asyncio.to_thread() — version simplifiée (Python 3.9+)
    print("\n  asyncio.to_thread() — syntaxe moderne :")
    debut = time.perf_counter()

    resultats_thread = await asyncio.gather(
        asyncio.to_thread(requete_http_sync, "https://api3.example.com"),
        asyncio.to_thread(requete_http_sync, "https://api4.example.com"),
    )

    duree = time.perf_counter() - debut
    print(f"  ✅ {len(resultats_thread)} opérations via to_thread() : {duree:.2f}s")


# ---------------------------------------------------------------------------
# Piège 7 : Bonne gestion des exceptions async
# ---------------------------------------------------------------------------

async def piege_7_exceptions() -> None:
    """Démonstration de la bonne gestion des exceptions dans async."""
    print("\n" + "=" * 60)
    print("PIÈGE 7 : Gestion des exceptions async")
    print("=" * 60)

    async def operation_fragile(nom: str, doit_echouer: bool) -> str:
        await asyncio.sleep(0.05)
        if doit_echouer:
            raise RuntimeError(f"Échec de {nom}")
        return f"succès de {nom}"

    # ─── ❌ MAUVAIS : exception non interceptée dans une Task ───
    print("\n  ⚠️  Exception dans une Task non awaitée :")
    print("  (L'exception est silencieuse jusqu'au garbage collector !)")

    tache_silencieuse: asyncio.Task[str] = asyncio.create_task(
        operation_fragile("op-silencieuse", True)
    )
    await asyncio.sleep(0.1)
    # La tâche a échoué, mais l'exception est "avalée" !
    print(f"  done() : {tache_silencieuse.done()}")
    print(f"  cancelled() : {tache_silencieuse.cancelled()}")
    # On doit explicitement vérifier / await pour voir l'exception
    try:
        await tache_silencieuse
    except RuntimeError as e:
        print(f"  Exception récupérée : {e}")

    # ─── ✅ BON : gather avec return_exceptions ───
    print("\n  ✅ BON : gather() avec return_exceptions=True :")
    resultats: list[str | BaseException] = await asyncio.gather(
        operation_fragile("A", False),
        operation_fragile("B", True),
        operation_fragile("C", False),
        return_exceptions=True,
    )
    for r in resultats:
        if isinstance(r, Exception):
            print(f"  ❌ {r}")
        else:
            print(f"  ✅ {r}")

    # ─── ✅ BON : TaskGroup avec ExceptionGroup ───
    print("\n  ✅ BON : TaskGroup avec ExceptionGroup (Python 3.11+) :")
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(operation_fragile("X", False))
            tg.create_task(operation_fragile("Y", True))
    except* RuntimeError as eg:
        print(f"  ExceptionGroup capturée : {len(eg.exceptions)} exception(s)")
        for exc in eg.exceptions:
            print(f"    ❌ {exc}")


# ---------------------------------------------------------------------------
# Point d'entrée principal
# ---------------------------------------------------------------------------

async def main() -> None:
    """Exécute tous les exemples de pièges."""
    print("⚠️  PIÈGES CLASSIQUES DE L'ASYNC PYTHON")
    print()

    await piege_1_bloquant()
    await piege_2_oubli_await()
    await piege_3_sequentiel()
    await piege_4_cpu_bound()
    await piege_5_coroutine_non_executee()
    await piege_6_run_in_executor()
    await piege_7_exceptions()

    print("\n✅ Tous les pièges illustrés !")
    print("\n📋 Résumé des règles d'or :")
    print("  1. Jamais time.sleep() dans async → utiliser asyncio.sleep()")
    print("  2. Toujours await devant un appel de coroutine")
    print("  3. Utiliser gather() ou create_task() pour la concurrence")
    print("  4. CPU-bound → asyncio.to_thread() ou ProcessPoolExecutor")
    print("  5. Toujours await ou annuler les tâches créées avec create_task()")
    print("  6. Bibliothèques sync → run_in_executor() ou asyncio.to_thread()")
    print("  7. Gérer les exceptions des tâches (return_exceptions ou ExceptionGroup)")


if __name__ == "__main__":
    asyncio.run(main())
