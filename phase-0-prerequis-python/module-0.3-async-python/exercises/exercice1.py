"""
Exercice 1 — Parallel Fetcher
==============================

Objectif : Implémenter une fonction qui récupère plusieurs "URLs"
de manière concurrente en utilisant asyncio.gather().

Instructions :
1. Compléter la fonction `fetch_url()` qui simule une requête HTTP
2. Implémenter `fetch_all_concurrent()` qui appelle toutes les URLs en parallèle
3. Implémenter `fetch_with_limit()` qui limite le nombre de requêtes simultanées
4. Vérifier que les résultats sont dans le bon ordre

Rappels :
- asyncio.gather(*coroutines) → exécute tout en parallèle
- asyncio.Semaphore(n)        → limite à n opérations simultanées
- Les résultats de gather() sont dans l'ordre des arguments
"""

import asyncio
import time
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Structures de données
# ---------------------------------------------------------------------------

@dataclass
class ReponseHTTP:
    """Représente la réponse d'une requête HTTP simulée."""
    url: str
    status_code: int
    body: str
    duree_ms: float


# ---------------------------------------------------------------------------
# Fonction de simulation — NE PAS MODIFIER
# ---------------------------------------------------------------------------

async def simuler_requete_http(url: str) -> tuple[int, str]:
    """
    Simule une requête HTTP avec une latence variable.
    Retourne (status_code, body).

    Note : les URLs se terminant par /error renvoient une erreur 500.
    """
    # Latence simulée basée sur l'URL (déterministe pour les tests)
    import hashlib
    hash_val = int(hashlib.md5(url.encode()).hexdigest()[:4], 16)
    latence = 0.1 + (hash_val % 10) * 0.05  # Entre 100ms et 550ms

    await asyncio.sleep(latence)

    if url.endswith("/error"):
        return 500, f"Internal Server Error"

    return 200, f"Contenu de {url.split('/')[-1]}"


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 1 : fetch_url simple
# ---------------------------------------------------------------------------

async def fetch_url(url: str) -> ReponseHTTP:
    """
    Récupère une URL et retourne une ReponseHTTP.

    TODO :
    1. Enregistrer le temps de démarrage
    2. Appeler simuler_requete_http(url)
    3. Calculer la durée en millisecondes
    4. Retourner un objet ReponseHTTP avec tous les champs remplis
    """
    raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 2 : fetch_all_concurrent
# ---------------------------------------------------------------------------

async def fetch_all_concurrent(urls: list[str]) -> list[ReponseHTTP]:
    """
    Récupère toutes les URLs en parallèle.

    TODO :
    1. Utiliser asyncio.gather() pour lancer tous les fetch_url() en parallèle
    2. Retourner la liste des résultats (dans l'ordre des URLs d'entrée)

    Note : L'ordre des résultats doit correspondre à l'ordre des URLs d'entrée.
    """
    raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 3 : fetch_with_limit
# ---------------------------------------------------------------------------

async def fetch_with_limit(urls: list[str], max_concurrent: int) -> list[ReponseHTTP]:
    """
    Récupère les URLs en parallèle avec une limite de concurrence.

    TODO :
    1. Créer un asyncio.Semaphore avec max_concurrent
    2. Créer une coroutine interne qui acquiert le semaphore avant de fetch
    3. Utiliser asyncio.gather() avec les coroutines limitées
    4. Retourner les résultats dans l'ordre des URLs d'entrée

    Note : Si max_concurrent=3 et 10 URLs, max 3 requêtes simultanées.
    """
    raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 4 : fetch_first_success
# ---------------------------------------------------------------------------

async def fetch_first_success(urls: list[str]) -> ReponseHTTP | None:
    """
    Retourne la première réponse avec status_code == 200.
    Annule les autres requêtes une fois la première réponse reçue.

    TODO :
    1. Créer des tâches (create_task) pour toutes les URLs
    2. Utiliser asyncio.wait() avec return_when=asyncio.FIRST_COMPLETED
    3. Vérifier si la tâche terminée a status_code 200
    4. Annuler les tâches restantes
    5. Si status_code != 200, répéter jusqu'à trouver un succès ou tout épuiser

    Hint : Utiliser une boucle tant que des tâches sont en attente.
    """
    raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

async def tester_fetch_url() -> None:
    """Test de la fonction fetch_url()."""
    print("Test 1 : fetch_url()")
    url = "https://api.example.com/users"
    reponse = await fetch_url(url)

    assert isinstance(reponse, ReponseHTTP), "Doit retourner un ReponseHTTP"
    assert reponse.url == url, "L'URL doit correspondre"
    assert reponse.status_code == 200, "Status code doit être 200"
    assert len(reponse.body) > 0, "Le body ne doit pas être vide"
    assert reponse.duree_ms > 0, "La durée doit être positive"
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

    assert len(reponses) == len(urls), f"Doit retourner {len(urls)} réponses"
    assert all(isinstance(r, ReponseHTTP) for r in reponses), "Tous les éléments doivent être ReponseHTTP"
    assert [r.url for r in reponses] == urls, "L'ordre doit correspondre aux URLs d'entrée"

    # Vérification de la concurrence : doit être plus rapide que séquentiel
    duree_max_individuelle = max(r.duree_ms for r in reponses) / 1000
    assert duree < duree_max_individuelle + 0.5, (
        f"Devrait être concurrent : {duree:.2f}s > {duree_max_individuelle:.2f}s"
    )

    print(f"  ✅ fetch_all_concurrent() OK — {len(reponses)} URLs en {duree:.2f}s")
    print(f"     (Séquentiel aurait pris ~{sum(r.duree_ms for r in reponses)/1000:.2f}s)")


async def tester_fetch_with_limit() -> None:
    """Test de fetch_with_limit()."""
    print("\nTest 3 : fetch_with_limit()")
    urls = [f"https://api.example.com/item/{i}" for i in range(10)]
    max_concurrent = 3

    actives_max = 0
    actives_courantes = 0
    original_simuler = simuler_requete_http

    async def simuler_avec_compteur(url: str) -> tuple[int, str]:
        nonlocal actives_max, actives_courantes
        actives_courantes += 1
        actives_max = max(actives_max, actives_courantes)
        resultat = await original_simuler(url)
        actives_courantes -= 1
        return resultat

    # Monkey-patch pour le test
    import sys
    module = sys.modules[__name__]

    debut = time.perf_counter()
    reponses = await fetch_with_limit(urls, max_concurrent)
    duree = time.perf_counter() - debut

    assert len(reponses) == len(urls), f"Doit retourner {len(urls)} réponses"
    assert [r.url for r in reponses] == urls, "L'ordre doit correspondre"
    print(f"  ✅ fetch_with_limit() OK — {len(reponses)} URLs en {duree:.2f}s")


async def tester_fetch_first_success() -> None:
    """Test de fetch_first_success()."""
    print("\nTest 4 : fetch_first_success()")

    # Test avec des URLs dont la première peut échouer
    urls_mixtes = [
        "https://api.example.com/endpoint/error",  # Échoue
        "https://api.example.com/endpoint/a",      # Réussit
        "https://api.example.com/endpoint/b",      # Réussit
    ]

    reponse = await fetch_first_success(urls_mixtes)
    assert reponse is not None, "Doit trouver au moins une réponse réussie"
    assert reponse.status_code == 200, "Doit retourner un status 200"
    print(f"  ✅ fetch_first_success() OK — Première réponse : {reponse.url}")

    # Test où toutes les URLs échouent
    urls_echecs = [
        "https://api.example.com/a/error",
        "https://api.example.com/b/error",
    ]
    reponse_none = await fetch_first_success(urls_echecs)
    assert reponse_none is None, "Doit retourner None si tout échoue"
    print(f"  ✅ fetch_first_success() retourne None si tout échoue")


async def main() -> None:
    """Exécute tous les tests."""
    print("🧪 EXERCICE 1 — Parallel Fetcher")
    print("=" * 50)

    try:
        await tester_fetch_url()
        await tester_fetch_all_concurrent()
        await tester_fetch_with_limit()
        await tester_fetch_first_success()
        print("\n✅ Tous les tests passent ! Exercice terminé.")
    except NotImplementedError as e:
        print(f"\n⏳ À implémenter : {e}")
    except AssertionError as e:
        print(f"\n❌ Test échoué : {e}")


if __name__ == "__main__":
    asyncio.run(main())
