"""
Mécanismes internes de l'async Python.

Ce fichier explore en profondeur le fonctionnement interne de l'asyncio :
- Qu'est-ce qu'un objet coroutine
- L'event loop et son cycle de vie
- asyncio.run() vs loop.run_until_complete()
- Inspection des coroutines avec le module inspect
- Visualisation de la planification des tâches
"""

import asyncio
import inspect
import sys
import time
from typing import Any, Coroutine, Generator


# ---------------------------------------------------------------------------
# 1. Qu'est-ce qu'un objet coroutine ?
# ---------------------------------------------------------------------------

def demo_objet_coroutine() -> None:
    """Montre la différence entre une fonction normale et une coroutine."""
    print("=" * 60)
    print("1. OBJET COROUTINE")
    print("=" * 60)

    # Fonction normale
    def fonction_normale() -> str:
        return "résultat immédiat"

    # Coroutine
    async def coroutine_simple() -> str:
        return "résultat async"

    # Appel d'une fonction normale → exécution immédiate
    resultat_normal = fonction_normale()
    print(f"\n🔵 Fonction normale :")
    print(f"   Appel → résultat direct : {resultat_normal!r}")
    print(f"   Type : {type(resultat_normal)}")

    # Appel d'une coroutine → objet coroutine (PAS exécutée)
    objet_coro = coroutine_simple()
    print(f"\n🟣 Coroutine :")
    print(f"   Appel → objet coroutine : {objet_coro!r}")
    print(f"   Type : {type(objet_coro)}")
    print(f"   Est une coroutine ? {inspect.iscoroutine(objet_coro)}")
    print(f"   La fonction est-elle une coroutine ? {inspect.iscoroutinefunction(coroutine_simple)}")

    # ⚠️ La coroutine doit être fermée si elle n'est pas exécutée
    objet_coro.close()
    print(f"   Coroutine fermée proprement ✓")

    # Exécution correcte via asyncio.run()
    resultat_async = asyncio.run(coroutine_simple())
    print(f"\n✅ Exécution avec asyncio.run() : {resultat_async!r}")


# ---------------------------------------------------------------------------
# 2. Inspection approfondie
# ---------------------------------------------------------------------------

async def coroutine_avec_await() -> list[int]:
    """Coroutine qui effectue plusieurs opérations async."""
    await asyncio.sleep(0)
    await asyncio.sleep(0)
    return [1, 2, 3]


async def generateur_async() -> None:
    """Générateur asynchrone."""
    yield 1
    yield 2


def demo_inspection() -> None:
    """Démontre l'utilisation du module inspect avec async."""
    print("\n" + "=" * 60)
    print("2. INSPECTION DES COROUTINES (module inspect)")
    print("=" * 60)

    # Différents types de fonctions async
    async def coro() -> None:
        pass

    async def gen_async():  # type: ignore[return]
        yield 1

    def gen_sync():  # type: ignore[return]
        yield 1

    def normale() -> None:
        pass

    print("\n📋 Tableau des types :")
    print(f"  {'Objet':<40} {'iscoroutinefunction':>20} {'isasyncgenfunction':>20}")
    print("  " + "─" * 82)

    items: list[tuple[str, Any]] = [
        ("def normale()", normale),
        ("def gen_sync() → yield", gen_sync),
        ("async def coro()", coro),
        ("async def gen_async() → yield", gen_async),
    ]

    for nom, fn in items:
        print(
            f"  {nom:<40} "
            f"{str(inspect.iscoroutinefunction(fn)):>20} "
            f"{str(inspect.isasyncgenfunction(fn)):>20}"
        )

    # Inspecter un objet coroutine
    coro_obj: Coroutine[Any, Any, None] = coro()
    print(f"\n🔍 Inspection d'un objet coroutine :")
    print(f"   iscoroutine(coro_obj) : {inspect.iscoroutine(coro_obj)}")
    print(f"   cr_frame : {coro_obj.cr_frame}")
    print(f"   cr_running : {coro_obj.cr_running}")
    print(f"   cr_code.co_name : {coro_obj.cr_code.co_name}")
    coro_obj.close()


# ---------------------------------------------------------------------------
# 3. L'event loop — cycle de vie
# ---------------------------------------------------------------------------

async def tache_avec_trace(nom: str, etapes: int) -> str:
    """Tâche qui trace chaque étape de son exécution."""
    for i in range(etapes):
        loop = asyncio.get_event_loop()
        print(f"   [{nom}] Étape {i+1}/{etapes} — loop time: {loop.time():.3f}s")
        await asyncio.sleep(0.1)  # Point de suspension
    return f"✓ {nom} terminée"


async def demo_event_loop_cycle() -> None:
    """Démontre le cycle de vie de l'event loop."""
    print("\n" + "=" * 60)
    print("3. CYCLE DE VIE DE L'EVENT LOOP")
    print("=" * 60)

    # Accéder à l'event loop courante
    loop: asyncio.AbstractEventLoop = asyncio.get_event_loop()
    print(f"\n🔄 Event loop courante : {loop}")
    print(f"   running : {loop.is_running()}")
    print(f"   closed  : {loop.is_closed()}")
    print(f"   time    : {loop.time():.3f}s (horloge interne)")

    print("\n📅 Planification de 3 tâches concurrentes :")
    resultats = await asyncio.gather(
        tache_avec_trace("Tâche-A", 2),
        tache_avec_trace("Tâche-B", 3),
        tache_avec_trace("Tâche-C", 1),
    )
    print(f"\n   Résultats : {resultats}")


# ---------------------------------------------------------------------------
# 4. asyncio.run() vs loop.run_until_complete()
# ---------------------------------------------------------------------------

async def coroutine_principale() -> str:
    """Coroutine simple pour démontrer les modes d'exécution."""
    await asyncio.sleep(0.1)
    return "résultat de la coroutine"


def demo_modes_execution() -> None:
    """Compare asyncio.run() et run_until_complete()."""
    print("\n" + "=" * 60)
    print("4. asyncio.run() vs loop.run_until_complete()")
    print("=" * 60)

    # ─── Méthode 1 : asyncio.run() — RECOMMANDÉE (Python 3.7+) ───
    print("\n✅ Méthode 1 : asyncio.run() (moderne, recommandée)")
    resultat1 = asyncio.run(coroutine_principale())
    print(f"   Résultat : {resultat1!r}")
    print("   ✓ Crée un nouvel event loop, l'exécute, le ferme proprement")
    print("   ✓ Gère le nettoyage des tâches non terminées")
    print("   ✓ Doit être appelé au niveau module (pas dans async def)")

    # ─── Méthode 2 : loop.run_until_complete() — LEGACY ───
    print("\n⚠️  Méthode 2 : loop.run_until_complete() (ancienne)")
    loop = asyncio.new_event_loop()
    try:
        resultat2 = loop.run_until_complete(coroutine_principale())
        print(f"   Résultat : {resultat2!r}")
        print("   ⚠️  Gestion manuelle du loop (risque d'oubli de fermeture)")
    finally:
        loop.close()
        print("   Loop fermé manuellement")

    print("\n📊 Comparaison :")
    print("  ┌─────────────────────────┬──────────────┬────────────────┐")
    print("  │ Critère                 │ asyncio.run  │ run_until_comp │")
    print("  ├─────────────────────────┼──────────────┼────────────────┤")
    print("  │ Python minimum          │ 3.7+         │ 3.4+           │")
    print("  │ Crée le loop auto       │ ✅           │ ❌ (manuel)    │")
    print("  │ Ferme le loop auto      │ ✅           │ ❌ (manuel)    │")
    print("  │ Nettoyage tâches        │ ✅           │ ❌ (manuel)    │")
    print("  │ Recommandé              │ ✅           │ Legacy         │")
    print("  └─────────────────────────┴──────────────┴────────────────┘")


# ---------------------------------------------------------------------------
# 5. Comment l'event loop planifie les tâches
# ---------------------------------------------------------------------------

async def demo_planification() -> None:
    """Visualise comment l'event loop planifie les tâches."""
    print("\n" + "=" * 60)
    print("5. PLANIFICATION DES TÂCHES PAR L'EVENT LOOP")
    print("=" * 60)

    journal: list[tuple[float, str]] = []
    debut_global = time.perf_counter()

    def log(message: str) -> None:
        elapsed = time.perf_counter() - debut_global
        journal.append((elapsed, message))
        print(f"   [{elapsed:.3f}s] {message}")

    async def tache(nom: str, delai: float) -> None:
        log(f"▶ {nom} démarre (délai={delai:.1f}s)")
        await asyncio.sleep(delai)
        log(f"◀ {nom} reprend après {delai:.1f}s d'attente")

    print("\n  L'event loop planifie ces tâches :")
    print("  (Chaque await est un point de suspension potentiel)\n")

    # call_soon() : planifier une fonction synchrone pour le prochain cycle
    loop = asyncio.get_event_loop()
    loop.call_soon(lambda: log("📍 call_soon() exécuté (prochain cycle)"))

    # call_later() : planifier une fonction après un délai
    loop.call_later(0.15, lambda: log("⏰ call_later(0.15s) exécuté"))

    await asyncio.gather(
        tache("Alpha", 0.3),
        tache("Beta", 0.1),
        tache("Gamma", 0.2),
    )

    print("\n  📋 Journal d'exécution complet :")
    for timestamp, msg in journal:
        print(f"    [{timestamp:.3f}s] {msg}")


# ---------------------------------------------------------------------------
# 6. Awaitable protocol
# ---------------------------------------------------------------------------

class ObjetAwaitable:
    """Implémente le protocole Awaitable manuellement."""

    def __await__(self) -> Generator[Any, None, str]:
        """Retourne un générateur qui yielde des futures."""
        # Exemple minimal d'un awaitable personnalisé
        yield  # Suspension : cède le contrôle à l'event loop
        return "résultat de l'objet awaitable"


async def demo_awaitable() -> None:
    """Démontre le protocole awaitable."""
    print("\n" + "=" * 60)
    print("6. PROTOCOLE AWAITABLE")
    print("=" * 60)

    print("\n  Tout objet avec __await__() peut être utilisé avec 'await'")
    print("  Types awaitables natifs :")
    print("  - Coroutines (async def)")
    print("  - asyncio.Task")
    print("  - asyncio.Future")
    print("  - Tout objet implémentant __await__()")

    # Utilisation d'un objet awaitable personnalisé
    objet = ObjetAwaitable()
    print(f"\n  hasattr(__await__) : {hasattr(objet, '__await__')}")
    resultat = await objet
    print(f"  Résultat : {resultat!r}")

    # asyncio.Future comme awaitable de base
    future: asyncio.Future[str] = asyncio.get_event_loop().create_future()
    future.set_result("valeur du future")
    resultat_future = await future
    print(f"  Future résolu : {resultat_future!r}")


# ---------------------------------------------------------------------------
# Point d'entrée principal
# ---------------------------------------------------------------------------

async def main_async() -> None:
    """Partie async du main."""
    await demo_event_loop_cycle()
    await demo_planification()
    await demo_awaitable()


def main() -> None:
    """Point d'entrée principal."""
    print("🔬 MÉCANISMES INTERNES DE L'ASYNC PYTHON")
    print(f"Python {sys.version}")
    print()

    # Parties synchrones
    demo_objet_coroutine()
    demo_inspection()
    demo_modes_execution()

    # Parties asynchrones
    asyncio.run(main_async())

    print("\n✅ Démonstration terminée.")


if __name__ == "__main__":
    main()
