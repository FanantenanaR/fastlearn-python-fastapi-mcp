"""
Comparaison Sync vs Async — Mesure des performances.

Ce fichier démontre concrètement la différence de performance entre
le code synchrone (bloquant) et le code asynchrone (non-bloquant)
pour des opérations I/O simulées.
"""

import asyncio
import time
from typing import NamedTuple


# ---------------------------------------------------------------------------
# Simulation de ressources externes
# ---------------------------------------------------------------------------

URLS_SIMULEES: list[str] = [
    "https://api.example.com/users/1",
    "https://api.example.com/users/2",
    "https://api.example.com/products",
    "https://api.example.com/orders",
    "https://api.example.com/inventory",
    "https://api.example.com/analytics",
    "https://api.example.com/reports",
    "https://api.example.com/notifications",
]

DELAI_PAR_URL: float = 0.5  # Simule 500ms de latence réseau par URL


# ---------------------------------------------------------------------------
# Résultat d'une requête
# ---------------------------------------------------------------------------

class ResultatRequete(NamedTuple):
    url: str
    contenu: str
    duree_ms: float


# ---------------------------------------------------------------------------
# Version SYNCHRONE (bloquante)
# ---------------------------------------------------------------------------

def fetch_sync(url: str) -> ResultatRequete:
    """Simule une requête HTTP synchrone bloquante."""
    debut = time.perf_counter()
    time.sleep(DELAI_PAR_URL)  # Bloque le thread entier
    duree = (time.perf_counter() - debut) * 1000
    return ResultatRequete(
        url=url,
        contenu=f"<html>Contenu de {url.split('/')[-1]}</html>",
        duree_ms=round(duree, 2),
    )


def fetch_toutes_sync(urls: list[str]) -> list[ResultatRequete]:
    """Récupère toutes les URLs séquentiellement (sync)."""
    resultats: list[ResultatRequete] = []
    for url in urls:
        print(f"  📡 [SYNC] Requête vers {url.split('/')[-1]}...")
        resultat = fetch_sync(url)
        resultats.append(resultat)
        print(f"  ✓  [SYNC] {url.split('/')[-1]} → {resultat.duree_ms:.0f}ms")
    return resultats


def run_sync_benchmark(urls: list[str]) -> tuple[list[ResultatRequete], float]:
    """Exécute le benchmark synchrone et retourne (résultats, durée_totale)."""
    print("\n📌 Version SYNCHRONE (bloquante)")
    print("─" * 50)
    debut = time.perf_counter()
    resultats = fetch_toutes_sync(urls)
    duree_totale = time.perf_counter() - debut
    return resultats, duree_totale


# ---------------------------------------------------------------------------
# Version ASYNCHRONE (non-bloquante)
# ---------------------------------------------------------------------------

async def fetch_async(url: str) -> ResultatRequete:
    """Simule une requête HTTP asynchrone non-bloquante."""
    debut = time.perf_counter()
    await asyncio.sleep(DELAI_PAR_URL)  # Libère l'event loop
    duree = (time.perf_counter() - debut) * 1000
    return ResultatRequete(
        url=url,
        contenu=f"<html>Contenu de {url.split('/')[-1]}</html>",
        duree_ms=round(duree, 2),
    )


async def fetch_avec_log(url: str) -> ResultatRequete:
    """Récupère une URL avec logs de démarrage et fin."""
    print(f"  📡 [ASYNC] Requête vers {url.split('/')[-1]}...")
    resultat = await fetch_async(url)
    print(f"  ✓  [ASYNC] {url.split('/')[-1]} → {resultat.duree_ms:.0f}ms")
    return resultat


async def fetch_toutes_async(urls: list[str]) -> list[ResultatRequete]:
    """Récupère toutes les URLs en parallèle (async)."""
    # Toutes les requêtes partent simultanément !
    resultats: list[ResultatRequete] = await asyncio.gather(
        *[fetch_avec_log(url) for url in urls]
    )
    return resultats


async def run_async_benchmark(urls: list[str]) -> tuple[list[ResultatRequete], float]:
    """Exécute le benchmark asynchrone et retourne (résultats, durée_totale)."""
    print("\n⚡ Version ASYNCHRONE (non-bloquante)")
    print("─" * 50)
    debut = time.perf_counter()
    resultats = await fetch_toutes_async(urls)
    duree_totale = time.perf_counter() - debut
    return resultats, duree_totale


# ---------------------------------------------------------------------------
# Version ASYNC avec limitation (Semaphore)
# ---------------------------------------------------------------------------

async def fetch_avec_semaphore(
    url: str,
    semaphore: asyncio.Semaphore,
) -> ResultatRequete:
    """Récupère une URL avec limitation de concurrence."""
    async with semaphore:
        return await fetch_avec_log(url)


async def fetch_toutes_semaphore(
    urls: list[str],
    max_concurrent: int = 3,
) -> list[ResultatRequete]:
    """Récupère les URLs avec un maximum de N requêtes simultanées."""
    semaphore = asyncio.Semaphore(max_concurrent)
    resultats: list[ResultatRequete] = await asyncio.gather(
        *[fetch_avec_semaphore(url, semaphore) for url in urls]
    )
    return resultats


async def run_async_limited_benchmark(
    urls: list[str],
    max_concurrent: int = 3,
) -> tuple[list[ResultatRequete], float]:
    """Benchmark async avec limitation de concurrence."""
    print(f"\n🚦 Version ASYNC LIMITÉE (max {max_concurrent} simultanés)")
    print("─" * 50)
    debut = time.perf_counter()
    resultats = await fetch_toutes_semaphore(urls, max_concurrent)
    duree_totale = time.perf_counter() - debut
    return resultats, duree_totale


# ---------------------------------------------------------------------------
# Affichage des résultats
# ---------------------------------------------------------------------------

def afficher_comparaison(
    duree_sync: float,
    duree_async: float,
    duree_limited: float,
    nb_urls: int,
) -> None:
    """Affiche un tableau comparatif des performances."""
    print("\n" + "═" * 60)
    print("📊 COMPARAISON DES PERFORMANCES")
    print("═" * 60)

    delai_total_theorique = nb_urls * DELAI_PAR_URL

    print(f"\n  Nombre de URLs  : {nb_urls}")
    print(f"  Délai par URL   : {DELAI_PAR_URL * 1000:.0f}ms")
    print(f"  Délai théorique : {delai_total_theorique:.2f}s (si 100% séquentiel)")
    print()

    lignes = [
        ("Synchrone (séquentiel)", duree_sync, 1.0),
        ("Async (100% concurrent)", duree_async, duree_sync / duree_async),
        ("Async limité (3 max)", duree_limited, duree_sync / duree_limited),
    ]

    print(f"  {'Mode':<30} {'Durée':>8}   {'Accélération':>14}")
    print("  " + "─" * 56)
    for nom, duree, acceleration in lignes:
        barre = "█" * min(int(acceleration * 4), 20)
        print(f"  {nom:<30} {duree:>6.2f}s   {acceleration:>8.1f}x  {barre}")

    print()
    print(f"  🏆 Gain async vs sync    : {duree_sync / duree_async:.1f}x plus rapide")
    print(f"  📈 Gain limité vs sync   : {duree_sync / duree_limited:.1f}x plus rapide")
    print("═" * 60)


# ---------------------------------------------------------------------------
# Démonstration des patterns de concurrence
# ---------------------------------------------------------------------------

async def demo_patterns_avances() -> None:
    """Démontre différentes façons de lancer des coroutines en parallèle."""
    print("\n🔬 DÉMONSTRATION DES PATTERNS AVANCÉS")
    print("─" * 50)

    urls_test = URLS_SIMULEES[:4]

    # Pattern 1 : gather() — le plus simple
    print("\n1️⃣  asyncio.gather() :")
    debut = time.perf_counter()
    resultats_gather = await asyncio.gather(*[fetch_async(url) for url in urls_test])
    print(f"   → {len(resultats_gather)} résultats en {time.perf_counter() - debut:.2f}s")

    # Pattern 2 : create_task() — contrôle fin
    print("\n2️⃣  asyncio.create_task() :")
    debut = time.perf_counter()
    taches: list[asyncio.Task[ResultatRequete]] = [
        asyncio.create_task(fetch_async(url)) for url in urls_test
    ]
    resultats_tasks = [await t for t in taches]
    print(f"   → {len(resultats_tasks)} résultats en {time.perf_counter() - debut:.2f}s")

    # Pattern 3 : TaskGroup (Python 3.11+)
    print("\n3️⃣  asyncio.TaskGroup() :")
    debut = time.perf_counter()
    taches_groupe: list[asyncio.Task[ResultatRequete]] = []
    async with asyncio.TaskGroup() as tg:
        taches_groupe = [tg.create_task(fetch_async(url)) for url in urls_test]
    resultats_groupe = [t.result() for t in taches_groupe]
    print(f"   → {len(resultats_groupe)} résultats en {time.perf_counter() - debut:.2f}s")

    # Pattern 4 : as_completed — traiter au fur et à mesure
    print("\n4️⃣  asyncio.as_completed() (ordre d'arrivée) :")
    debut = time.perf_counter()
    compteur = 0
    for futur in asyncio.as_completed([fetch_async(url) for url in urls_test]):
        resultat = await futur
        compteur += 1
        print(f"   ✓ Résultat {compteur} reçu : {resultat.url.split('/')[-1]}")
    print(f"   → {compteur} résultats en {time.perf_counter() - debut:.2f}s")


# ---------------------------------------------------------------------------
# Point d'entrée principal
# ---------------------------------------------------------------------------

async def main() -> None:
    """Point d'entrée principal du benchmark."""
    print("🚀 BENCHMARK SYNC vs ASYNC")
    print("=" * 60)
    print(f"Simulation de {len(URLS_SIMULEES)} requêtes HTTP")
    print(f"Délai simulé par requête : {DELAI_PAR_URL * 1000:.0f}ms")

    # Benchmark synchrone
    _, duree_sync = run_sync_benchmark(URLS_SIMULEES)

    # Benchmark asynchrone (100% concurrent)
    _, duree_async = await run_async_benchmark(URLS_SIMULEES)

    # Benchmark asynchrone limité
    _, duree_limited = await run_async_limited_benchmark(URLS_SIMULEES, max_concurrent=3)

    # Affichage de la comparaison
    afficher_comparaison(duree_sync, duree_async, duree_limited, len(URLS_SIMULEES))

    # Démonstration des patterns avancés
    await demo_patterns_avances()


if __name__ == "__main__":
    asyncio.run(main())
