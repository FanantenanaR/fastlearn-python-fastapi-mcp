"""
Solution — Exercice 2 : Async Cache / Memoize
===============================================

Cette solution implémente trois variantes de cache async :

1. async_cache       — cache simple sans TTL (mémoïsation permanente)
2. async_cache_ttl   — cache avec expiration (TTL)
3. AsyncLRUCache     — cache LRU avec taille maximale et TTL optionnel

Concepts clés :
- Décorateur async : le wrapper doit être async def
- functools.wraps() : préserve __name__, __doc__, __annotations__
- time.monotonic() : horloge monotone pour le TTL (ne recule jamais)
- OrderedDict : maintient l'ordre d'insertion pour LRU
- move_to_end() : déplace une clé en fin d'OrderedDict
- popitem(last=False) : retire l'élément le plus ancien (LRU)
"""

import asyncio
import functools
import time
from collections import OrderedDict
from typing import Any, Callable, Coroutine, TypeVar

F = TypeVar("F", bound=Callable[..., Coroutine[Any, Any, Any]])
T = TypeVar("T")


# ---------------------------------------------------------------------------
# Structure pour une entrée de cache (identique à l'exercice)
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
        self.hits += 1


# ---------------------------------------------------------------------------
# Solution 1 : Décorateur simple sans TTL
# ---------------------------------------------------------------------------

def async_cache(func: F) -> F:
    """
    Décorateur qui met en cache les résultats d'une fonction async.

    Implémentation :
    - Dictionnaire simple {clé → valeur} comme cache
    - Clé = tuple (args, kwargs_triés) pour être hashable et unique
    - @functools.wraps(func) préserve les métadonnées de la fonction
    - cache_clear() et _cache attachés au wrapper pour inspection/nettoyage

    Note sur les clés de cache :
    Les arguments positionnels (args) et nommés (kwargs) doivent être
    convertis en une clé hashable. On utilise tuple(sorted(kwargs.items()))
    pour gérer les kwargs dans un ordre déterministe.
    """
    # Cache partagé entre toutes les invocations du wrapper
    _cache: dict[tuple[Any, ...], Any] = {}

    @functools.wraps(func)
    async def wrapper(*args: Any, **kwargs: Any) -> Any:
        # Construire une clé unique et hashable
        # Note : les valeurs des args/kwargs doivent être hashables
        cle = (args, tuple(sorted(kwargs.items())))

        # Cache hit : retourner la valeur stockée immédiatement
        if cle in _cache:
            return _cache[cle]

        # Cache miss : calculer et stocker le résultat
        resultat = await func(*args, **kwargs)
        _cache[cle] = resultat
        return resultat

    # Attacher le cache et les méthodes utilitaires au wrapper
    wrapper._cache = _cache  # type: ignore[attr-defined]
    wrapper.cache_clear = lambda: _cache.clear()  # type: ignore[attr-defined]
    wrapper.cache_size = lambda: len(_cache)  # type: ignore[attr-defined]

    return wrapper  # type: ignore[return-value]


# ---------------------------------------------------------------------------
# Solution 2 : Décorateur avec TTL
# ---------------------------------------------------------------------------

def async_cache_ttl(ttl: float) -> Callable[[F], F]:
    """
    Décorateur factory avec TTL (Time To Live).

    Implémentation :
    - Deux niveaux de fonction : decorator_factory → decorator → wrapper
    - Chaque valeur est stockée dans un EntreeCache avec son timestamp
    - Avant de retourner depuis le cache, on vérifie l'expiration
    - Les compteurs hits/misses permettent de monitorer l'efficacité

    Pourquoi un decorator_factory (fonction qui retourne un décorateur) ?
    → Pour permettre la configuration : @async_cache_ttl(ttl=60)
    → Sans factory, on ne pourrait pas passer le paramètre ttl
    """

    def decorator(func: F) -> F:
        # Cache des valeurs avec timestamps
        _cache: dict[tuple[Any, ...], EntreeCache] = {}
        _hits = 0
        _misses = 0

        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            nonlocal _hits, _misses

            cle = (args, tuple(sorted(kwargs.items())))

            # Vérifier si la clé est en cache ET non expirée
            if cle in _cache:
                entree = _cache[cle]
                if not entree.est_expiree():
                    # Cache hit valide : retourner la valeur
                    entree.enregistrer_hit()
                    _hits += 1
                    return entree.valeur
                else:
                    # Cache expiré : supprimer l'entrée obsolète
                    del _cache[cle]

            # Cache miss (ou expiration) : calculer le résultat
            _misses += 1
            resultat = await func(*args, **kwargs)

            # Stocker avec le TTL configuré
            _cache[cle] = EntreeCache(valeur=resultat, ttl=ttl)
            return resultat

        def cache_info() -> dict[str, Any]:
            return {
                "hits": _hits,
                "misses": _misses,
                "size": len(_cache),
                "ttl": ttl,
            }

        wrapper._cache = _cache  # type: ignore[attr-defined]
        wrapper.cache_clear = lambda: _cache.clear()  # type: ignore[attr-defined]
        wrapper.cache_info = cache_info  # type: ignore[attr-defined]

        return wrapper  # type: ignore[return-value]

    return decorator  # type: ignore[return-value]


# ---------------------------------------------------------------------------
# Solution 3 : Cache LRU avec taille maximale
# ---------------------------------------------------------------------------

class AsyncLRUCache:
    """
    Cache LRU (Least Recently Used) pour fonctions async.

    Algorithme LRU avec OrderedDict :
    - OrderedDict maintient l'ordre d'insertion
    - À chaque accès (hit), on déplace la clé à la fin (move_to_end)
    - À chaque ajout quand le cache est plein, on retire le premier élément
      (le moins récemment utilisé) avec popitem(last=False)

    Visualisation :
    Cache de taille 3 :
    [A] [B] [C]   ← A est le LRU (oldest)
    
    Accès à B :
    [A] [C] [B]   ← B déplacé à la fin (move_to_end)
    
    Ajout D (cache plein) :
    [C] [B] [D]   ← A évincé (popitem(last=False))

    Implémentation thread-safe async :
    - asyncio.Lock() pour protéger les accès concurrents
    - Nécessaire car plusieurs coroutines pourraient lire/écrire simultanément
    """

    def __init__(self, max_size: int = 128, ttl: float | None = None) -> None:
        self._cache: OrderedDict[tuple[Any, ...], EntreeCache] = OrderedDict()
        self._max_size = max_size
        self._ttl = ttl
        self._hits = 0
        self._misses = 0
        self._evictions = 0
        # Lock pour protéger les opérations non-atomiques sur le cache
        self._lock = asyncio.Lock()

    def __call__(self, func: F) -> F:
        """Permet d'utiliser AsyncLRUCache comme décorateur."""

        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            cle = (args, tuple(sorted(kwargs.items())))

            # Section critique : lecture du cache
            async with self._lock:
                if cle in self._cache:
                    entree = self._cache[cle]
                    if self._ttl is None or not entree.est_expiree():
                        # Cache hit : déplacer en fin de liste (plus récent)
                        self._cache.move_to_end(cle)
                        entree.enregistrer_hit()
                        self._hits += 1
                        return entree.valeur
                    else:
                        # Entrée expirée : la supprimer
                        del self._cache[cle]

                self._misses += 1

            # Calcul hors du lock pour ne pas bloquer les autres
            # (plusieurs coroutines peuvent calculer en même temps si même clé)
            resultat = await func(*args, **kwargs)

            # Re-acquérir le lock pour écrire dans le cache
            async with self._lock:
                # Double-check : une autre coroutine a peut-être déjà calculé
                # et mis en cache pendant qu'on calculait
                if cle not in self._cache:
                    # Éviction LRU si le cache est plein
                    if len(self._cache) >= self._max_size:
                        # popitem(last=False) retire le premier (LRU)
                        self._cache.popitem(last=False)
                        self._evictions += 1

                    self._cache[cle] = EntreeCache(valeur=resultat, ttl=self._ttl)
                else:
                    # Une autre coroutine a déjà mis en cache → utiliser cette valeur
                    # (évite d'écraser une valeur fraîchement mise en cache)
                    resultat = self._cache[cle].valeur

            return resultat

        return wrapper  # type: ignore[return-value]

    def cache_info(self) -> dict[str, Any]:
        """Retourne les statistiques du cache."""
        return {
            "hits": self._hits,
            "misses": self._misses,
            "evictions": self._evictions,
            "size": len(self._cache),
            "max_size": self._max_size,
            "ttl": self._ttl,
            "taux_hit": (
                self._hits / (self._hits + self._misses)
                if (self._hits + self._misses) > 0
                else 0.0
            ),
        }

    def cache_clear(self) -> None:
        """Vide intégralement le cache."""
        self._cache.clear()
        self._hits = 0
        self._misses = 0
        self._evictions = 0


# ---------------------------------------------------------------------------
# Fonctions de test (identiques à l'exercice)
# ---------------------------------------------------------------------------

appels_effectues: dict[str, int] = {"calcul": 0, "fetch": 0, "lru": 0}


async def calcul_lent(n: int) -> int:
    appels_effectues["calcul"] += 1
    await asyncio.sleep(0.2)
    return n * n


async def fetch_donnees(cle: str) -> dict[str, Any]:
    appels_effectues["fetch"] += 1
    await asyncio.sleep(0.15)
    return {"cle": cle, "valeur": hash(cle) % 1000, "timestamp": time.time()}


async def traitement_lru(x: int, y: int = 0) -> int:
    appels_effectues["lru"] += 1
    await asyncio.sleep(0.1)
    return x + y


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

async def tester_async_cache() -> None:
    print("Test 1 : async_cache — Cache simple sans TTL")

    calcul_cache = async_cache(calcul_lent)
    appels_effectues["calcul"] = 0

    debut = time.perf_counter()
    r1 = await calcul_cache(5)
    duree1 = time.perf_counter() - debut

    assert r1 == 25
    assert appels_effectues["calcul"] == 1

    debut = time.perf_counter()
    r2 = await calcul_cache(5)
    duree2 = time.perf_counter() - debut

    assert r2 == 25
    assert appels_effectues["calcul"] == 1
    assert duree2 < duree1 / 2

    r3 = await calcul_cache(10)
    assert r3 == 100
    assert appels_effectues["calcul"] == 2

    calcul_cache.cache_clear()
    await calcul_cache(5)
    assert appels_effectues["calcul"] == 3

    print(f"  ✅ async_cache OK — 1er appel: {duree1:.3f}s, 2ème (cache): {duree2:.4f}s")


async def tester_async_cache_ttl() -> None:
    print("\nTest 2 : async_cache_ttl — Cache avec TTL")

    fetch_cache = async_cache_ttl(ttl=0.3)(fetch_donnees)
    appels_effectues["fetch"] = 0

    r1 = await fetch_cache("bitcoin")
    assert appels_effectues["fetch"] == 1

    r2 = await fetch_cache("bitcoin")
    assert r2 == r1
    assert appels_effectues["fetch"] == 1

    await asyncio.sleep(0.35)

    r3 = await fetch_cache("bitcoin")
    assert appels_effectues["fetch"] == 2

    info = fetch_cache.cache_info()
    assert "hits" in info and "misses" in info and "ttl" in info
    assert info["ttl"] == 0.3

    print(f"  ✅ async_cache_ttl OK — Info cache : {info}")


async def tester_async_lru_cache() -> None:
    print("\nTest 3 : AsyncLRUCache — Cache LRU avec taille limitée")

    lru = AsyncLRUCache(max_size=3, ttl=None)
    traitement_cache = lru(traitement_lru)
    appels_effectues["lru"] = 0

    for i in range(3):
        await traitement_cache(i)
    assert appels_effectues["lru"] == 3

    for i in range(3):
        await traitement_cache(i)
    assert appels_effectues["lru"] == 3

    await traitement_cache(99)
    assert appels_effectues["lru"] == 4

    await traitement_cache(0)
    assert appels_effectues["lru"] == 5

    info = lru.cache_info()
    assert "hits" in info and "misses" in info and info["max_size"] == 3

    lru.cache_clear()
    assert lru.cache_info()["size"] == 0

    print(f"  ✅ AsyncLRUCache OK — Info : {info}")


async def tester_concurrence_cache() -> None:
    print("\nTest 4 : Cache sous concurrence")

    appels_effectues["calcul"] = 0
    calcul_cache = async_cache(calcul_lent)

    resultats = await asyncio.gather(*[calcul_cache(7) for _ in range(10)])

    assert all(r == 49 for r in resultats)
    print(f"  ✅ Cache concurrent OK — {appels_effectues['calcul']} appel(s) réel(s)")


async def demo_lru_eviction() -> None:
    """Démontre visuellement l'éviction LRU."""
    print("\n" + "=" * 50)
    print("📊 Démonstration de l'éviction LRU")
    print("=" * 50)

    lru = AsyncLRUCache(max_size=3)
    fn_cache = lru(traitement_lru)
    appels_effectues["lru"] = 0

    print("\n  Remplissage du cache (max_size=3) :")
    for i in range(3):
        await fn_cache(i)
        print(f"  Ajout {i} → cache: {list(lru._cache.keys())}")

    print(f"\n  Accès à 1 (déplace en fin) :")
    await fn_cache(1)
    print(f"  Cache après accès à 1 : {list(lru._cache.keys())} (1 est le plus récent)")

    print(f"\n  Ajout 99 → éviction du LRU (0) :")
    await fn_cache(99)
    print(f"  Cache après ajout 99  : {list(lru._cache.keys())} (0 évincé)")

    print(f"\n  📊 Stats finales : {lru.cache_info()}")


async def main() -> None:
    print("✅ SOLUTION — Exercice 2 : Async Cache / Memoize")
    print("=" * 50)

    await tester_async_cache()
    await tester_async_cache_ttl()
    await tester_async_lru_cache()
    await tester_concurrence_cache()
    await demo_lru_eviction()

    print("\n✅ Tous les tests passent !")


if __name__ == "__main__":
    asyncio.run(main())
