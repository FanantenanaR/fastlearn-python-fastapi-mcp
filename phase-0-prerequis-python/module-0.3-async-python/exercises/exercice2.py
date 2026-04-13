"""
Exercice 2 — Async Cache / Memoize
====================================

Objectif : Implémenter un décorateur async qui met en cache les résultats
de fonctions asynchrones, avec support du TTL (Time To Live).

Instructions :
1. Implémenter `async_cache` : un décorateur simple sans TTL
2. Implémenter `async_cache_ttl` : un décorateur avec TTL (expiration)
3. Implémenter `AsyncLRUCache` : une classe de cache LRU async
4. Les fonctions décorées doivent rester des coroutines awaitable

Rappels :
- Un décorateur est une fonction qui prend une fonction et retourne une fonction
- Pour décorer une coroutine, le wrapper doit aussi être une coroutine (async def)
- time.monotonic() retourne un temps monotone en secondes
- functools.wraps() préserve les métadonnées de la fonction originale

Exemples d'utilisation attendus :

    @async_cache
    async def calculer(n: int) -> int:
        await asyncio.sleep(1)
        return n * n

    # Premier appel : calcule et met en cache
    r1 = await calculer(5)  # Prend ~1s
    # Deuxième appel : retourne depuis le cache
    r2 = await calculer(5)  # Instantané

    @async_cache_ttl(ttl=5.0)
    async def fetch_prix(ticker: str) -> float:
        await asyncio.sleep(0.5)
        return 42.0

    # Valide pendant 5 secondes
    prix1 = await fetch_prix("BTC")  # Appel réel
    prix2 = await fetch_prix("BTC")  # Cache
    # Après 5s, le cache expire
    prix3 = await fetch_prix("BTC")  # Appel réel à nouveau
"""

import asyncio
import functools
import time
from collections import OrderedDict
from typing import Any, Callable, Coroutine, TypeVar

# Type variables pour les annotations génériques
F = TypeVar("F", bound=Callable[..., Coroutine[Any, Any, Any]])
T = TypeVar("T")


# ---------------------------------------------------------------------------
# Structure pour une entrée de cache
# ---------------------------------------------------------------------------

class EntreeCache:
    """Représente une valeur stockée dans le cache avec son timestamp."""

    def __init__(self, valeur: Any, ttl: float | None = None) -> None:
        self.valeur = valeur
        self.timestamp = time.monotonic()
        self.ttl = ttl
        self.hits = 0

    def est_expiree(self) -> bool:
        """Retourne True si l'entrée a dépassé son TTL."""
        if self.ttl is None:
            return False
        return time.monotonic() - self.timestamp > self.ttl

    def enregistrer_hit(self) -> None:
        """Incrémente le compteur d'accès."""
        self.hits += 1


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 1 : Décorateur simple sans TTL
# ---------------------------------------------------------------------------

def async_cache(func: F) -> F:
    """
    Décorateur qui met en cache les résultats d'une fonction async.
    Le cache ne expire jamais.

    TODO :
    1. Créer un dictionnaire `_cache` pour stocker les résultats
    2. Définir une fonction wrapper async qui :
       a. Génère une clé à partir des arguments (args, kwargs)
       b. Si la clé est dans le cache, retourner la valeur stockée
       c. Sinon, appeler la fonction originale, stocker le résultat, le retourner
    3. Attacher `_cache` et une méthode `cache_clear()` au wrapper
    4. Utiliser @functools.wraps(func) pour préserver les métadonnées
    5. Retourner le wrapper

    Hint pour la clé de cache :
        cle = (args, tuple(sorted(kwargs.items())))
    """
    raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 2 : Décorateur avec TTL
# ---------------------------------------------------------------------------

def async_cache_ttl(ttl: float) -> Callable[[F], F]:
    """
    Décorateur factory qui met en cache avec une durée d'expiration.

    Args:
        ttl: Durée de vie du cache en secondes

    TODO :
    1. Créer le decorator factory (fonction qui retourne un décorateur)
    2. Le cache doit stocker des objets EntreeCache
    3. Avant de retourner depuis le cache, vérifier si l'entrée est expirée
    4. Si expirée, supprimer l'entrée et recalculer
    5. Attacher `_cache`, `cache_clear()` et `cache_info()` au wrapper

    cache_info() doit retourner un dict avec :
    - "hits": nombre de fois où le cache a été utilisé
    - "misses": nombre de fois où le cache a été manqué (ou expiré)
    - "size": nombre d'entrées actuelles dans le cache
    - "ttl": la valeur du TTL configurée
    """
    raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 3 : Cache LRU avec taille maximale
# ---------------------------------------------------------------------------

class AsyncLRUCache:
    """
    Cache LRU (Least Recently Used) pour fonctions async.

    Quand le cache est plein, l'entrée la moins récemment utilisée
    est supprimée pour faire de la place.

    TODO :
    1. Dans __init__, créer :
       - self._cache : OrderedDict pour maintenir l'ordre LRU
       - self._max_size : taille maximale
       - self._ttl : TTL optionnel
       - self._hits et self._misses : compteurs

    2. Implémenter __call__ comme décorateur :
       - Retourne une fonction wrapper async
       - Gère la clé de cache, les hits/misses
       - Éviction LRU quand le cache est plein (move_to_end + popitem)

    3. Implémenter cache_info() qui retourne des stats

    4. Implémenter cache_clear() pour vider le cache

    Utilisation :
        cache = AsyncLRUCache(max_size=100, ttl=60.0)

        @cache
        async def ma_fonction(x: int) -> int:
            ...
    """

    def __init__(self, max_size: int = 128, ttl: float | None = None) -> None:
        raise NotImplementedError("À implémenter !")

    def __call__(self, func: F) -> F:
        raise NotImplementedError("À implémenter !")

    def cache_info(self) -> dict[str, Any]:
        raise NotImplementedError("À implémenter !")

    def cache_clear(self) -> None:
        raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# Fonctions de test — NE PAS MODIFIER
# ---------------------------------------------------------------------------

appels_effectues: dict[str, int] = {"calcul": 0, "fetch": 0, "lru": 0}


async def calcul_lent(n: int) -> int:
    """Simule un calcul coûteux."""
    appels_effectues["calcul"] += 1
    await asyncio.sleep(0.2)
    return n * n


async def fetch_donnees(cle: str) -> dict[str, Any]:
    """Simule une requête API lente."""
    appels_effectues["fetch"] += 1
    await asyncio.sleep(0.15)
    return {"cle": cle, "valeur": hash(cle) % 1000, "timestamp": time.time()}


async def traitement_lru(x: int, y: int = 0) -> int:
    """Simule un traitement pour tester le LRU."""
    appels_effectues["lru"] += 1
    await asyncio.sleep(0.1)
    return x + y


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

async def tester_async_cache() -> None:
    """Test du décorateur async_cache basique."""
    print("Test 1 : async_cache — Cache simple sans TTL")

    # Décorer la fonction
    calcul_cache = async_cache(calcul_lent)

    appels_effectues["calcul"] = 0

    # Premier appel : doit calculer
    debut = time.perf_counter()
    r1 = await calcul_cache(5)
    duree1 = time.perf_counter() - debut

    assert r1 == 25, f"Attendu 25, obtenu {r1}"
    assert appels_effectues["calcul"] == 1, "Doit appeler la fonction 1 fois"

    # Deuxième appel : doit venir du cache
    debut = time.perf_counter()
    r2 = await calcul_cache(5)
    duree2 = time.perf_counter() - debut

    assert r2 == 25, f"Attendu 25, obtenu {r2}"
    assert appels_effectues["calcul"] == 1, "Ne doit pas rappeler la fonction"
    assert duree2 < duree1 / 2, f"Le cache devrait être plus rapide ({duree2:.3f}s vs {duree1:.3f}s)"

    # Appel avec paramètre différent
    r3 = await calcul_cache(10)
    assert r3 == 100, f"Attendu 100, obtenu {r3}"
    assert appels_effectues["calcul"] == 2, "Doit calculer pour un nouveau paramètre"

    # cache_clear()
    calcul_cache.cache_clear()
    await calcul_cache(5)
    assert appels_effectues["calcul"] == 3, "Doit recalculer après cache_clear()"

    print(f"  ✅ async_cache OK — 1er appel: {duree1:.3f}s, 2ème (cache): {duree2:.3f}s")


async def tester_async_cache_ttl() -> None:
    """Test du décorateur async_cache_ttl avec expiration."""
    print("\nTest 2 : async_cache_ttl — Cache avec TTL")

    # TTL très court pour le test
    fetch_cache = async_cache_ttl(ttl=0.3)(fetch_donnees)
    appels_effectues["fetch"] = 0

    # Premier appel : calcule
    r1 = await fetch_cache("bitcoin")
    assert appels_effectues["fetch"] == 1

    # Dans le TTL : depuis le cache
    r2 = await fetch_cache("bitcoin")
    assert r2 == r1, "Doit retourner la même valeur depuis le cache"
    assert appels_effectues["fetch"] == 1, "Ne doit pas rappeler la fonction"

    # Attendre l'expiration
    await asyncio.sleep(0.35)

    # Après expiration : recalcule
    r3 = await fetch_cache("bitcoin")
    assert appels_effectues["fetch"] == 2, "Doit recalculer après expiration du TTL"

    info = fetch_cache.cache_info()
    assert "hits" in info
    assert "misses" in info
    assert "ttl" in info
    assert info["ttl"] == 0.3

    print(f"  ✅ async_cache_ttl OK — Info cache : {info}")


async def tester_async_lru_cache() -> None:
    """Test du AsyncLRUCache."""
    print("\nTest 3 : AsyncLRUCache — Cache LRU avec taille limitée")

    lru = AsyncLRUCache(max_size=3, ttl=None)
    traitement_cache = lru(traitement_lru)
    appels_effectues["lru"] = 0

    # Remplir le cache (3 entrées max)
    for i in range(3):
        await traitement_cache(i)
    assert appels_effectues["lru"] == 3

    # Toutes les entrées sont en cache
    for i in range(3):
        await traitement_cache(i)
    assert appels_effectues["lru"] == 3, "Tout doit venir du cache"

    # Ajouter une 4ème entrée → éviction LRU (la moins récente : 0)
    await traitement_cache(99)
    assert appels_effectues["lru"] == 4

    # La clé 0 doit avoir été évincée
    await traitement_cache(0)  # Doit recalculer
    assert appels_effectues["lru"] == 5, "La clé 0 devrait avoir été évincée"

    info = lru.cache_info()
    assert "hits" in info
    assert "misses" in info
    assert info["max_size"] == 3

    lru.cache_clear()
    assert lru.cache_info()["size"] == 0

    print(f"  ✅ AsyncLRUCache OK — Info : {info}")


async def tester_concurrence_cache() -> None:
    """Test que le cache fonctionne correctement avec des appels concurrents."""
    print("\nTest 4 : Cache sous concurrence")

    appels_effectues["calcul"] = 0
    calcul_cache = async_cache(calcul_lent)

    # Lancer 10 appels simultanés avec le même paramètre
    resultats = await asyncio.gather(*[calcul_cache(7) for _ in range(10)])

    assert all(r == 49 for r in resultats), "Tous les résultats doivent être 49"
    # Note : selon l'implémentation, il peut y avoir 1 ou quelques appels
    # (selon si les appels concurrent accèdent au cache avant que le premier finisse)
    print(f"  ✅ Cache concurrent OK — {appels_effectues['calcul']} appel(s) effectué(s)")
    print(f"     (Idéal : 1 seul appel réel, les autres depuis le cache)")


async def main() -> None:
    """Exécute tous les tests."""
    print("🧪 EXERCICE 2 — Async Cache / Memoize")
    print("=" * 50)

    try:
        await tester_async_cache()
        await tester_async_cache_ttl()
        await tester_async_lru_cache()
        await tester_concurrence_cache()
        print("\n✅ Tous les tests passent ! Exercice terminé.")
    except NotImplementedError as e:
        print(f"\n⏳ À implémenter : {e}")
    except AssertionError as e:
        print(f"\n❌ Test échoué : {e}")


if __name__ == "__main__":
    asyncio.run(main())
