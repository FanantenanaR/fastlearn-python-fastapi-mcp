"""
Patterns de concurrence avec asyncio.

Ce fichier démontre les principaux patterns pour gérer
la concurrence en Python async :
- asyncio.gather() avec valeurs de retour
- asyncio.gather() avec return_exceptions=True
- asyncio.create_task() pour le travail en arrière-plan
- asyncio.wait() avec FIRST_COMPLETED
- asyncio.TaskGroup (Python 3.11+)
"""

import asyncio
import random
import time
from typing import Any


# ---------------------------------------------------------------------------
# Helpers — fonctions simulant des opérations I/O
# ---------------------------------------------------------------------------

async def fetch_donnees(source: str, delai: float) -> dict[str, Any]:
    """Simule une requête asynchrone vers une source de données."""
    await asyncio.sleep(delai)
    return {
        "source": source,
        "donnees": f"résultat de {source}",
        "timestamp": time.time(),
    }


async def operation_risquee(nom: str, doit_echouer: bool = False) -> str:
    """Simule une opération qui peut échouer."""
    await asyncio.sleep(0.1)
    if doit_echouer:
        raise ValueError(f"❌ Échec de l'opération '{nom}'")
    return f"✅ Succès de '{nom}'"


async def calcul_lent(valeur: int, duree: float) -> int:
    """Simule un calcul qui prend du temps."""
    await asyncio.sleep(duree)
    return valeur * valeur


# ---------------------------------------------------------------------------
# 1. asyncio.gather() avec valeurs de retour
# ---------------------------------------------------------------------------

async def demo_gather_valeurs() -> None:
    """Démontre gather() avec différents types de retour."""
    print("=" * 60)
    print("1. asyncio.gather() — Valeurs de retour")
    print("=" * 60)

    debut = time.perf_counter()

    # gather() retourne une liste ordonnée des résultats
    # L'ordre correspond à l'ordre des coroutines passées, pas d'exécution
    resultats: list[Any] = await asyncio.gather(
        fetch_donnees("API-A", 0.3),   # Délai 300ms
        fetch_donnees("API-B", 0.1),   # Délai 100ms — finit en premier
        fetch_donnees("API-C", 0.2),   # Délai 200ms
    )

    duree = time.perf_counter() - debut
    print(f"\n  ⏱️  Durée : {duree:.2f}s (max des délais, pas la somme)")
    print(f"  📦 Ordre des résultats : {[r['source'] for r in resultats]}")
    print(f"  💡 Les résultats sont dans l'ordre des ARGUMENTS, pas d'arrivée")
    print(f"     (API-A, API-B, API-C) même si API-B finit avant API-A")

    # Déstructuration directe
    donnees_a, donnees_b, donnees_c = await asyncio.gather(
        fetch_donnees("DB-users", 0.2),
        fetch_donnees("DB-orders", 0.15),
        fetch_donnees("DB-products", 0.25),
    )
    print(f"\n  🔀 Déstructuration directe :")
    print(f"     users   : {donnees_a['source']}")
    print(f"     orders  : {donnees_b['source']}")
    print(f"     products: {donnees_c['source']}")


# ---------------------------------------------------------------------------
# 2. asyncio.gather() avec return_exceptions=True
# ---------------------------------------------------------------------------

async def demo_gather_exceptions() -> None:
    """Démontre la gestion d'erreurs avec gather()."""
    print("\n" + "=" * 60)
    print("2. asyncio.gather() — Gestion des exceptions")
    print("=" * 60)

    # ─── Comportement par défaut (return_exceptions=False) ───
    print("\n  2a. Comportement PAR DÉFAUT (première erreur propage) :")
    try:
        await asyncio.gather(
            operation_risquee("tache-1"),
            operation_risquee("tache-2-ECHEC", doit_echouer=True),
            operation_risquee("tache-3"),
        )
    except ValueError as e:
        print(f"  ❌ Exception levée : {e}")
        print(f"  ⚠️  Les autres tâches continuent mais leurs résultats sont perdus !")

    # ─── Avec return_exceptions=True ───
    print("\n  2b. Avec return_exceptions=True :")
    resultats: list[str | Exception] = await asyncio.gather(
        operation_risquee("service-A"),
        operation_risquee("service-B-ECHEC", doit_echouer=True),
        operation_risquee("service-C"),
        operation_risquee("service-D-ECHEC", doit_echouer=True),
        return_exceptions=True,
    )

    succes: list[str] = []
    erreurs: list[Exception] = []

    for resultat in resultats:
        if isinstance(resultat, Exception):
            erreurs.append(resultat)
        else:
            succes.append(resultat)

    print(f"  📊 Résultats mixtes :")
    for r in resultats:
        if isinstance(r, Exception):
            print(f"    ❌ Erreur : {r}")
        else:
            print(f"    ✅ Succès : {r}")

    print(f"\n  📈 Bilan : {len(succes)} succès, {len(erreurs)} erreurs")

    # Pattern : filtrer et traiter les erreurs séparément
    print("\n  2c. Pattern robuste — filtrage des erreurs :")
    taches_definitives = [
        operation_risquee(f"endpoint-{i}", doit_echouer=(i % 3 == 0))
        for i in range(1, 7)
    ]
    tous_resultats: list[str | BaseException] = await asyncio.gather(
        *taches_definitives,
        return_exceptions=True,
    )
    resultats_valides = [r for r in tous_resultats if not isinstance(r, Exception)]
    exceptions = [r for r in tous_resultats if isinstance(r, Exception)]
    print(f"  ✅ {len(resultats_valides)} résultats valides : {resultats_valides}")
    print(f"  ❌ {len(exceptions)} erreurs ignorées")


# ---------------------------------------------------------------------------
# 3. asyncio.create_task() — travail en arrière-plan
# ---------------------------------------------------------------------------

async def demo_create_task() -> None:
    """Démontre create_task() pour les tâches en arrière-plan."""
    print("\n" + "=" * 60)
    print("3. asyncio.create_task() — Tâches en arrière-plan")
    print("=" * 60)

    # ─── Lancement immédiat en arrière-plan ───
    print("\n  3a. Démarrage immédiat :")
    debut = time.perf_counter()

    tache_longue: asyncio.Task[dict[str, Any]] = asyncio.create_task(
        fetch_donnees("service-lent", 0.5),
        name="tache-service-lent",
    )

    # Pendant que la tâche tourne, on fait autre chose
    print(f"  ⚙️  Tâche démarrée en arrière-plan : '{tache_longue.get_name()}'")
    print(f"  💬 Je continue mon travail pendant {0.2:.1f}s...")
    await asyncio.sleep(0.2)
    print(f"  💬 Toujours en train de travailler...")
    await asyncio.sleep(0.1)

    # Maintenant on attend le résultat
    resultat = await tache_longue
    duree = time.perf_counter() - debut
    print(f"  ✅ Résultat reçu après {duree:.2f}s : {resultat['source']}")

    # ─── Annulation d'une tâche ───
    print("\n  3b. Annulation d'une tâche :")
    tache_a_annuler: asyncio.Task[dict[str, Any]] = asyncio.create_task(
        fetch_donnees("service-jamais-fini", 10.0),
        name="tache-a-annuler",
    )

    await asyncio.sleep(0.1)  # Laisse démarrer la tâche
    print(f"  🚫 Annulation de '{tache_a_annuler.get_name()}'...")
    tache_a_annuler.cancel()

    try:
        await tache_a_annuler
    except asyncio.CancelledError:
        print(f"  ✓ Tâche annulée proprement (CancelledError capturée)")

    # ─── Vérification de l'état d'une tâche ───
    print("\n  3c. États possibles d'une tâche :")
    tache_terminee: asyncio.Task[int] = asyncio.create_task(calcul_lent(5, 0.1))
    print(f"  Avant await — done(): {tache_terminee.done()}")
    await tache_terminee
    print(f"  Après await — done(): {tache_terminee.done()}")
    print(f"  Résultat   — result(): {tache_terminee.result()}")
    print(f"  Exception  — exception(): {tache_terminee.exception()}")

    # ─── Callbacks sur les tâches ───
    print("\n  3d. Callback à la fin d'une tâche :")

    def callback_fin(tache: asyncio.Task[dict[str, Any]]) -> None:
        if tache.exception():
            print(f"  📞 Callback : tâche '{tache.get_name()}' a échoué !")
        else:
            print(f"  📞 Callback : tâche '{tache.get_name()}' terminée → {tache.result()['source']}")

    tache_cb: asyncio.Task[dict[str, Any]] = asyncio.create_task(
        fetch_donnees("service-avec-callback", 0.1),
        name="tache-callback",
    )
    tache_cb.add_done_callback(callback_fin)
    await tache_cb


# ---------------------------------------------------------------------------
# 4. asyncio.wait() avec FIRST_COMPLETED
# ---------------------------------------------------------------------------

async def demo_wait() -> None:
    """Démontre asyncio.wait() pour des scénarios avancés."""
    print("\n" + "=" * 60)
    print("4. asyncio.wait() — Contrôle fin sur les résultats")
    print("=" * 60)

    # ─── FIRST_COMPLETED : prendre le premier qui répond ───
    print("\n  4a. FIRST_COMPLETED — Prendre le plus rapide :")
    taches: set[asyncio.Task[dict[str, Any]]] = {
        asyncio.create_task(fetch_donnees(f"replica-{i}", random.uniform(0.1, 0.5)))
        for i in range(5)
    }

    terminées, en_attente = await asyncio.wait(
        taches,
        return_when=asyncio.FIRST_COMPLETED,
    )

    premiere = next(iter(terminées))
    print(f"  🏆 Premier résultat : {premiere.result()['source']}")
    print(f"  📊 {len(terminées)} terminée(s), {len(en_attente)} en attente")

    # Annuler les tâches restantes
    for t in en_attente:
        t.cancel()
    await asyncio.gather(*en_attente, return_exceptions=True)
    print(f"  🚫 {len(en_attente)} tâches annulées")

    # ─── ALL_COMPLETED (comportement par défaut) ───
    print("\n  4b. ALL_COMPLETED — Attendre toutes :")
    taches_all: set[asyncio.Task[int]] = {
        asyncio.create_task(calcul_lent(i, 0.1))
        for i in range(4)
    }
    terminées_all, _ = await asyncio.wait(taches_all)
    resultats_all = [t.result() for t in terminées_all]
    print(f"  ✅ Résultats : {sorted(resultats_all)}")

    # ─── FIRST_EXCEPTION ───
    print("\n  4c. FIRST_EXCEPTION — Stopper à la première erreur :")
    taches_mixtes: set[asyncio.Task[str]] = {
        asyncio.create_task(operation_risquee(f"op-{i}", doit_echouer=(i == 2)))
        for i in range(5)
    }
    terminées_exc, en_attente_exc = await asyncio.wait(
        taches_mixtes,
        return_when=asyncio.FIRST_EXCEPTION,
    )
    print(f"  📊 {len(terminées_exc)} terminée(s) avant arrêt")
    for t in en_attente_exc:
        t.cancel()
    await asyncio.gather(*en_attente_exc, return_exceptions=True)


# ---------------------------------------------------------------------------
# 5. asyncio.TaskGroup (Python 3.11+)
# ---------------------------------------------------------------------------

async def demo_taskgroup() -> None:
    """Démontre asyncio.TaskGroup pour une gestion propre des erreurs."""
    print("\n" + "=" * 60)
    print("5. asyncio.TaskGroup (Python 3.11+)")
    print("=" * 60)

    # ─── Cas normal : toutes les tâches réussissent ───
    print("\n  5a. Toutes les tâches réussissent :")
    debut = time.perf_counter()
    taches_groupe: list[asyncio.Task[dict[str, Any]]] = []

    async with asyncio.TaskGroup() as tg:
        for i in range(4):
            taches_groupe.append(
                tg.create_task(
                    fetch_donnees(f"source-{i}", 0.1 * (i + 1)),
                    name=f"tache-source-{i}",
                )
            )

    duree = time.perf_counter() - debut
    print(f"  ✅ Toutes terminées en {duree:.2f}s")
    for t in taches_groupe:
        print(f"     {t.get_name()} → {t.result()['source']}")

    # ─── Cas avec erreur : toutes les tâches sont annulées ───
    print("\n  5b. Erreur dans une tâche → annulation des autres :")
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(operation_risquee("service-ok-1"))
            tg.create_task(operation_risquee("service-ECHEC", doit_echouer=True))
            tg.create_task(operation_risquee("service-ok-2"))
            # Quand service-ECHEC lève ValueError :
            # → Les deux autres tâches sont annulées
            # → ExceptionGroup est levée à la sortie du bloc
    except* ValueError as eg:  # Syntaxe Python 3.11+ pour ExceptionGroup
        print(f"  ❌ ExceptionGroup reçue :")
        for exc in eg.exceptions:
            print(f"     - {exc}")
        print(f"  ✓ Toutes les tâches en cours ont été annulées proprement")


# ---------------------------------------------------------------------------
# 6. asyncio.as_completed() — traiter dans l'ordre d'arrivée
# ---------------------------------------------------------------------------

async def demo_as_completed() -> None:
    """Démontre as_completed() pour traiter les résultats dès leur arrivée."""
    print("\n" + "=" * 60)
    print("6. asyncio.as_completed() — Ordre d'arrivée")
    print("=" * 60)

    delais = [0.4, 0.1, 0.3, 0.2, 0.5]
    coroutines = [
        fetch_donnees(f"service-{delai:.1f}s", delai)
        for delai in delais
    ]

    print("\n  Traitement dans l'ordre d'arrivée (pas d'ordre de lancement) :")
    debut = time.perf_counter()
    compteur = 0

    for futur in asyncio.as_completed(coroutines):
        resultat: dict[str, Any] = await futur
        compteur += 1
        elapsed = time.perf_counter() - debut
        print(f"  [{elapsed:.2f}s] #{compteur} reçu : {resultat['source']}")

    print(f"\n  ✅ Tous traités en {time.perf_counter() - debut:.2f}s")


# ---------------------------------------------------------------------------
# Point d'entrée principal
# ---------------------------------------------------------------------------

async def main() -> None:
    """Exécute toutes les démonstrations."""
    print("🔀 PATTERNS DE CONCURRENCE AVEC ASYNCIO")
    print()

    await demo_gather_valeurs()
    await demo_gather_exceptions()
    await demo_create_task()
    await demo_wait()
    await demo_taskgroup()
    await demo_as_completed()

    print("\n✅ Toutes les démonstrations terminées !")


if __name__ == "__main__":
    asyncio.run(main())
