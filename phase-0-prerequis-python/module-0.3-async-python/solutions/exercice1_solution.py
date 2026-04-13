"""
Solution — Exercice 1 : Parallel Fetcher
==========================================

Cette solution complète et détaillée démontre :
1. fetch_url()          — récupération d'une URL avec mesure du temps
2. fetch_all_concurrent() — récupération parallèle avec gather()
3. fetch_with_limit()   — récupération avec Semaphore
4. fetch_first_success() — première réponse réussie avec wait()

Concepts clés :
- asyncio.gather() : lance toutes les coroutines en parallèle
- asyncio.Semaphore() : limite le nombre d'opérations simultanées
- asyncio.wait(FIRST_COMPLETED) : réagir à la première tâche terminée
- Gestion propre de l'annulation des tâches restantes
"""

import asyncio
import hashlib
import time
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Structures de données (identiques à l'exercice)
# ---------------------------------------------------------------------------

@dataclass
class ReponseHTTP:
    """Représente la réponse d'une requête HTTP simulée."""
    url: str
    status_code: int
    body: str
    duree_ms: float


# ---------------------------------------------------------------------------
# Simulation HTTP (identique à l'exercice — NE PAS MODIFIER)
# ---------------------------------------------------------------------------

async def simuler_requete_http(url: str) -> tuple[int, str]:
    """Simule une requête HTTP avec latence variable et déterministe."""
    hash_val = int(hashlib.md5(url.encode()).hexdigest()[:4], 16)
    latence = 0.1 + (hash_val % 10) * 0.05
    await asyncio.sleep(latence)
    if url.endswith("/error"):
        return 500, "Internal Server Error"
    return 200, f"Contenu de {url.split('/')[-1]}"


# ---------------------------------------------------------------------------
# Solution 1 : fetch_url simple
# ---------------------------------------------------------------------------

async def fetch_url(url: str) -> ReponseHTTP:
    """
    Récupère une URL et retourne une ReponseHTTP.

    Étapes :
    1. Enregistrer le début avec time.perf_counter() (haute résolution)
    2. Appeler simuler_requete_http() avec await
    3. Calculer la durée en millisecondes
    4. Construire et retourner l'objet ReponseHTTP
    """
    # Enregistrer le temps de départ
    debut = time.perf_counter()

    # Appel async — l'event loop peut traiter d'autres tâches pendant l'attente
    status_code, body = await simuler_requete_http(url)

    # Calculer la durée totale en millisecondes
    duree_ms = (time.perf_counter() - debut) * 1000

    return ReponseHTTP(
        url=url,
        status_code=status_code,
        body=body,
        duree_ms=round(duree_ms, 2),
    )


# ---------------------------------------------------------------------------
# Solution 2 : fetch_all_concurrent avec gather()
# ---------------------------------------------------------------------------

async def fetch_all_concurrent(urls: list[str]) -> list[ReponseHTTP]:
    """
    Récupère toutes les URLs en parallèle avec asyncio.gather().

    Pourquoi gather() ?
    - Lance TOUTES les coroutines simultanément (pas séquentiellement)
    - Retourne les résultats dans l'ORDRE DES ARGUMENTS (pas d'arrivée)
    - Une seule ligne pour une concurrence maximale

    Note : [fetch_url(url) for url in urls] crée une liste de coroutines.
    L'opérateur * les "déplie" en arguments positionnels de gather().
    """
    # Crée une coroutine par URL et les lance toutes en parallèle
    resultats: list[ReponseHTTP] = await asyncio.gather(
        *[fetch_url(url) for url in urls]
    )
    return resultats


# ---------------------------------------------------------------------------
# Solution 3 : fetch_with_limit avec Semaphore
# ---------------------------------------------------------------------------

async def fetch_with_limit(urls: list[str], max_concurrent: int) -> list[ReponseHTTP]:
    """
    Récupère les URLs en parallèle avec une limite de concurrence.

    Pourquoi Semaphore ?
    - Semaphore(n) permet à au plus n coroutines d'être dans la section critique
    - `async with semaphore` acquiert automatiquement et libère à la sortie
    - Idéal pour : rate limiting, pool de connexions, protection d'APIs

    Architecture :
    - On crée max_concurrent "slots" via le Semaphore
    - Toutes les fetch_url sont lancées EN MÊME TEMPS via gather()
    - Mais chaque fetch_url doit ACQUÉRIR le semaphore avant de vraiment travailler
    - Quand une URL est traitée, son slot est libéré pour la suivante
    """
    # Semaphore partagé entre toutes les coroutines
    semaphore = asyncio.Semaphore(max_concurrent)

    async def fetch_avec_limite(url: str) -> ReponseHTTP:
        """Wrapper qui acquiert le semaphore avant de fetch."""
        async with semaphore:
            # Seulement max_concurrent coroutines peuvent être ici simultanément
            return await fetch_url(url)

    # gather() avec les wrappers : toutes lancées, mais limitées par le semaphore
    resultats: list[ReponseHTTP] = await asyncio.gather(
        *[fetch_avec_limite(url) for url in urls]
    )
    return resultats


# ---------------------------------------------------------------------------
# Solution 4 : fetch_first_success avec wait(FIRST_COMPLETED)
# ---------------------------------------------------------------------------

async def fetch_first_success(urls: list[str]) -> ReponseHTTP | None:
    """
    Retourne la première réponse avec status 200, annule les autres.

    Algorithme :
    1. Créer une Task pour chaque URL (démarrent immédiatement)
    2. Utiliser asyncio.wait(FIRST_COMPLETED) pour réagir à la première
    3. Vérifier si la première terminée est un succès
    4. Si oui : annuler les autres et retourner le résultat
    5. Si non (erreur) : continuer la boucle avec les tâches restantes
    6. Si plus de tâches : retourner None

    Pourquoi create_task() et non gather() ?
    - create_task() donne un contrôle fin sur chaque tâche individuelle
    - On peut annuler des tâches spécifiques
    - wait() travaille avec des tâches, pas des coroutines

    Pourquoi annuler les tâches restantes ?
    - Performance : évite de finir des requêtes inutiles
    - Ressources : libère les connexions réseau
    - Bonne pratique : ne jamais laisser des tâches "orphelines"
    """
    if not urls:
        return None

    # Créer toutes les tâches (démarrent immédiatement en arrière-plan)
    taches_en_attente: set[asyncio.Task[ReponseHTTP]] = {
        asyncio.create_task(fetch_url(url))
        for url in urls
    }

    premiere_succes: ReponseHTTP | None = None

    # Boucle tant qu'il y a des tâches actives
    while taches_en_attente:
        # Attendre la prochaine tâche qui se termine
        terminees, taches_en_attente = await asyncio.wait(
            taches_en_attente,
            return_when=asyncio.FIRST_COMPLETED,
        )

        for tache in terminees:
            try:
                reponse = tache.result()
                if reponse.status_code == 200:
                    premiere_succes = reponse
                    break  # Trouvé ! Sortir de la boucle for
            except Exception:
                pass  # Cette tâche a levé une exception — ignorer

        if premiere_succes is not None:
            break  # Sortir de la boucle while

    # Annuler toutes les tâches restantes pour libérer les ressources
    for tache in taches_en_attente:
        tache.cancel()

    # Attendre que les annulations soient traitées (proprement)
    if taches_en_attente:
        await asyncio.gather(*taches_en_attente, return_exceptions=True)

    return premiere_succes


# ---------------------------------------------------------------------------
# Tests (identiques à l'exercice)
# ---------------------------------------------------------------------------

async def tester_fetch_url() -> None:
    """Test de la fonction fetch_url()."""
    print("Test 1 : fetch_url()")
    url = "https://api.example.com/users"
    reponse = await fetch_url(url)

    assert isinstance(reponse, ReponseHTTP)
    assert reponse.url == url
    assert reponse.status_code == 200
    assert len(reponse.body) > 0
    assert reponse.duree_ms > 0
    print(f"  ✅ fetch_url() OK — durée: {reponse.duree_ms:.0f}ms")


async def tester_fetch_all_concurrent() -> None:
    """Test de fetch_all_concurrent()."""
    print("\nTest 2 : fetch_all_concurrent()")
    urls = [
        "https://api.example.com/users",
        "https://api.example.com/products",
        "https://api.example.com/orders",
        "https://api.example.com/categories",
        "https://api.example.com/reviews",
    ]

    debut = time.perf_counter()
    reponses = await fetch_all_concurrent(urls)
    duree = time.perf_counter() - debut

    assert len(reponses) == len(urls)
    assert all(isinstance(r, ReponseHTTP) for r in reponses)
    assert [r.url for r in reponses] == urls

    duree_max_individuelle = max(r.duree_ms for r in reponses) / 1000
    assert duree < duree_max_individuelle + 0.5

    print(f"  ✅ fetch_all_concurrent() OK — {len(reponses)} URLs en {duree:.2f}s")
    print(f"     (Séquentiel aurait pris ~{sum(r.duree_ms for r in reponses)/1000:.2f}s)")


async def tester_fetch_with_limit() -> None:
    """Test de fetch_with_limit()."""
    print("\nTest 3 : fetch_with_limit()")
    urls = [f"https://api.example.com/item/{i}" for i in range(10)]

    debut = time.perf_counter()
    reponses = await fetch_with_limit(urls, max_concurrent=3)
    duree = time.perf_counter() - debut

    assert len(reponses) == len(urls)
    assert [r.url for r in reponses] == urls
    print(f"  ✅ fetch_with_limit() OK — {len(reponses)} URLs en {duree:.2f}s")


async def tester_fetch_first_success() -> None:
    """Test de fetch_first_success()."""
    print("\nTest 4 : fetch_first_success()")

    urls_mixtes = [
        "https://api.example.com/endpoint/error",
        "https://api.example.com/endpoint/a",
        "https://api.example.com/endpoint/b",
    ]

    reponse = await fetch_first_success(urls_mixtes)
    assert reponse is not None
    assert reponse.status_code == 200
    print(f"  ✅ fetch_first_success() OK — Première réponse : {reponse.url}")

    urls_echecs = [
        "https://api.example.com/a/error",
        "https://api.example.com/b/error",
    ]
    reponse_none = await fetch_first_success(urls_echecs)
    assert reponse_none is None
    print(f"  ✅ fetch_first_success() retourne None si tout échoue")


async def demo_performance() -> None:
    """Démontre la différence de performance."""
    print("\n" + "=" * 50)
    print("📊 Démonstration des performances")
    print("=" * 50)

    urls = [f"https://api.example.com/resource/{i}" for i in range(8)]

    # Séquentiel (simulation)
    debut = time.perf_counter()
    for url in urls:
        await fetch_url(url)
    duree_seq = time.perf_counter() - debut

    # Concurrent
    debut = time.perf_counter()
    await fetch_all_concurrent(urls)
    duree_conc = time.perf_counter() - debut

    # Limité à 3
    debut = time.perf_counter()
    await fetch_with_limit(urls, max_concurrent=3)
    duree_lim = time.perf_counter() - debut

    print(f"\n  Mode séquentiel       : {duree_seq:.2f}s")
    print(f"  Mode concurrent       : {duree_conc:.2f}s  ({duree_seq/duree_conc:.1f}x plus rapide)")
    print(f"  Mode limité (max=3)   : {duree_lim:.2f}s  ({duree_seq/duree_lim:.1f}x plus rapide)")


async def main() -> None:
    """Exécute tous les tests + démo."""
    print("✅ SOLUTION — Exercice 1 : Parallel Fetcher")
    print("=" * 50)

    await tester_fetch_url()
    await tester_fetch_all_concurrent()
    await tester_fetch_with_limit()
    await tester_fetch_first_success()
    await demo_performance()

    print("\n✅ Tous les tests passent !")


if __name__ == "__main__":
    asyncio.run(main())
