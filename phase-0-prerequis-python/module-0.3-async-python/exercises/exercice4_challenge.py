"""
Exercice 4 (Challenge) — Rate Limiter Async
=============================================

Objectif : Implémenter un rate limiter asynchrone qui limite
le nombre d'appels à N appels par seconde (ou par fenêtre de temps).

Algorithmes à implémenter :
1. Token Bucket (recommandé) : jetons ajoutés à taux fixe, consommés à chaque appel
2. Sliding Window : compte les appels dans une fenêtre glissante
3. Fixed Window : compte les appels dans une fenêtre fixe

Le rate limiter doit :
- Permettre N appels par seconde maximum
- Être thread-safe (asyncio.Lock / Semaphore)
- Supporter les bursts (rafales) avec le Token Bucket
- Être utilisable comme décorateur ET comme context manager

Rappels :
- time.monotonic() : temps monotone (ne va jamais en arrière)
- asyncio.sleep(delai) : pause async sans bloquer l'event loop
- asyncio.Lock() : exclusion mutuelle
- asyncio.Semaphore(n) : limite la concurrence

Exemples d'utilisation attendus :

    # Comme décorateur
    limiter = RateLimiter(taux=5, par=1.0)  # 5 appels par seconde

    @limiter
    async def appel_api(url: str) -> str:
        ...

    # Comme context manager
    async with limiter:
        await appel_api()

    # Décorateur direct
    @rate_limit(taux=10, par=1.0)
    async def ma_fonction() -> None:
        ...
"""

import asyncio
import collections
import time
from typing import Any, Callable, Coroutine, TypeVar

F = TypeVar("F", bound=Callable[..., Coroutine[Any, Any, Any]])


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 1 : RateLimiter (Token Bucket)
# ---------------------------------------------------------------------------

class RateLimiter:
    """
    Rate limiter basé sur l'algorithme Token Bucket.

    Principe du Token Bucket :
    - Un "seau" contient des jetons (tokens)
    - Les jetons sont ajoutés à un taux constant (taux / par secondes)
    - Chaque appel consomme 1 jeton
    - Si le seau est vide, on attend qu'un jeton soit disponible
    - Le seau a une capacité maximale (burst) = taux * burst_factor

    Exemple :
        limiter = RateLimiter(taux=5, par=1.0)
        # → 5 appels/seconde, burst jusqu'à 5 d'un coup possible

    TODO :
    1. __init__(taux, par=1.0, burst_factor=1.0) :
       - taux : nombre d'appels autorisés par fenêtre
       - par : durée de la fenêtre en secondes
       - burst_factor : multiplicateur pour la capacité de burst
       - Calculer : taux_par_seconde = taux / par
       - jetons initiaux = taux * burst_factor (seau plein au démarrage)
       - capacite_max = taux * burst_factor
       - Créer un asyncio.Lock pour la synchronisation

    2. Méthode privée `_remplir_jetons()` :
       - Calculer le temps écoulé depuis le dernier remplissage
       - Ajouter les jetons gagnés (temps × taux_par_seconde)
       - Ne pas dépasser capacite_max
       - Mettre à jour le timestamp du dernier remplissage

    3. Méthode `acquérir()` (async) :
       - Acquérir le lock
       - Appeler _remplir_jetons()
       - Si jetons >= 1 : décrémenter et retourner immédiatement
       - Sinon : calculer le temps d'attente pour avoir 1 jeton
               et await asyncio.sleep(temps_attente)
               puis reessayer

    4. Méthode `__call__` (décorateur) :
       - Retourner un wrapper async qui appelle acquérir() avant la fonction

    5. Méthodes `__aenter__` et `__aexit__` (context manager) :
       - __aenter__ : appeler acquérir() et retourner self
       - __aexit__ : ne rien faire (retourner False)

    6. Propriété `statistiques` retournant un dict avec :
       - "appels_total" : nombre total d'acquisitions
       - "appels_limites" : nombre de fois où on a dû attendre
       - "jetons_actuels" : nombre de jetons disponibles actuellement
       - "taux" : le taux configuré
    """

    def __init__(
        self,
        taux: int,
        par: float = 1.0,
        burst_factor: float = 1.0,
    ) -> None:
        raise NotImplementedError("À implémenter !")

    def _remplir_jetons(self) -> None:
        raise NotImplementedError("À implémenter !")

    async def acquérir(self) -> None:
        raise NotImplementedError("À implémenter !")

    def __call__(self, func: F) -> F:
        raise NotImplementedError("À implémenter !")

    async def __aenter__(self) -> "RateLimiter":
        raise NotImplementedError("À implémenter !")

    async def __aexit__(self, *args: Any) -> bool:
        raise NotImplementedError("À implémenter !")

    @property
    def statistiques(self) -> dict[str, Any]:
        raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 2 : SlidingWindowRateLimiter
# ---------------------------------------------------------------------------

class SlidingWindowRateLimiter:
    """
    Rate limiter basé sur l'algorithme Sliding Window.

    Principe :
    - Maintient un historique des timestamps des appels récents
    - Pour chaque nouvel appel, supprime les appels hors de la fenêtre
    - Si le nombre d'appels dans la fenêtre >= limite : attendre
    - Sinon : enregistrer l'appel et continuer

    TODO :
    1. __init__(limite, fenetre=1.0) :
       - limite : nombre max d'appels dans la fenêtre
       - fenetre : durée de la fenêtre en secondes
       - timestamps : collections.deque() pour stocker les timestamps des appels
       - lock : asyncio.Lock()

    2. Méthode `acquérir()` (async) :
       - Acquérir le lock
       - Supprimer les timestamps hors de la fenêtre (< maintenant - fenetre)
       - Si len(timestamps) >= limite :
           - Calculer combien de temps attendre (oldest_timestamp + fenetre - now)
           - Libérer le lock, attendre, réacquérir
       - Ajouter time.monotonic() à timestamps

    3. Méthode `__call__` (décorateur) + `__aenter__`/`__aexit__`

    4. Propriété `statistiques` avec :
       - "appels_dans_fenetre" : nombre d'appels dans la fenêtre actuelle
       - "appels_total" : compteur total
       - "limite" et "fenetre"
    """

    def __init__(self, limite: int, fenetre: float = 1.0) -> None:
        raise NotImplementedError("À implémenter !")

    async def acquérir(self) -> None:
        raise NotImplementedError("À implémenter !")

    def __call__(self, func: F) -> F:
        raise NotImplementedError("À implémenter !")

    async def __aenter__(self) -> "SlidingWindowRateLimiter":
        raise NotImplementedError("À implémenter !")

    async def __aexit__(self, *args: Any) -> bool:
        raise NotImplementedError("À implémenter !")

    @property
    def statistiques(self) -> dict[str, Any]:
        raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 3 : rate_limit décorateur utilitaire
# ---------------------------------------------------------------------------

def rate_limit(taux: int, par: float = 1.0, algorithme: str = "token_bucket") -> Callable[[F], F]:
    """
    Décorateur factory pour appliquer un rate limiting sur une fonction async.

    Args:
        taux      : nombre d'appels autorisés par fenêtre
        par       : durée de la fenêtre en secondes
        algorithme: "token_bucket" ou "sliding_window"

    TODO :
    1. Selon l'algorithme, créer le bon type de rate limiter
    2. Retourner func_limiter(func) où func_limiter est le __call__ du limiter

    Exemple :
        @rate_limit(taux=10, par=1.0)
        async def mon_api() -> str: ...
    """
    raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

async def tester_token_bucket_basique() -> None:
    """Test du Token Bucket dans des conditions normales."""
    print("Test 1 : RateLimiter (Token Bucket) — basique")

    limiter = RateLimiter(taux=5, par=1.0)
    timestamps: list[float] = []

    async def appel_rate_limite() -> None:
        async with limiter:
            timestamps.append(time.monotonic())

    # 5 appels simultanés → tous passent immédiatement (burst = taux)
    debut = time.perf_counter()
    await asyncio.gather(*[appel_rate_limite() for _ in range(5)])
    duree = time.perf_counter() - debut

    assert len(timestamps) == 5
    assert duree < 0.5, f"5 appels burst devraient être rapides : {duree:.2f}s"
    print(f"  ✅ Burst de 5 appels en {duree:.3f}s")

    # 5 appels supplémentaires → doivent être ralentis
    timestamps.clear()
    debut = time.perf_counter()
    await asyncio.gather(*[appel_rate_limite() for _ in range(5)])
    duree = time.perf_counter() - debut

    assert duree > 0.8, f"5 appels après burst devraient être lents : {duree:.2f}s"
    print(f"  ✅ 5 appels suivants en {duree:.3f}s (ralentis par rate limit)")


async def tester_token_bucket_decorateur() -> None:
    """Test du Token Bucket comme décorateur."""
    print("\nTest 2 : RateLimiter comme décorateur")

    limiter = RateLimiter(taux=3, par=1.0)
    nb_appels = 0

    @limiter
    async def fonction_rate_limitee() -> str:
        nonlocal nb_appels
        nb_appels += 1
        return f"appel #{nb_appels}"

    debut = time.perf_counter()
    resultats = await asyncio.gather(*[fonction_rate_limitee() for _ in range(6)])
    duree = time.perf_counter() - debut

    assert len(resultats) == 6
    assert nb_appels == 6
    # 6 appels à 3/s → au minimum ~1s pour les 3 derniers
    assert duree > 0.8, f"6 appels à 3/s devraient prendre >1s : {duree:.2f}s"
    print(f"  ✅ Décorateur OK — 6 appels en {duree:.2f}s")

    stats = limiter.statistiques
    assert "appels_total" in stats
    assert "jetons_actuels" in stats
    print(f"  📊 Stats : {stats}")


async def tester_sliding_window() -> None:
    """Test du Sliding Window rate limiter."""
    print("\nTest 3 : SlidingWindowRateLimiter")

    limiter = SlidingWindowRateLimiter(limite=4, fenetre=1.0)
    timestamps: list[float] = []

    async def appel() -> None:
        async with limiter:
            timestamps.append(time.monotonic())

    # 4 appels → passent immédiatement
    debut = time.perf_counter()
    await asyncio.gather(*[appel() for _ in range(4)])
    duree_premiere_vague = time.perf_counter() - debut

    assert len(timestamps) == 4
    assert duree_premiere_vague < 0.3, f"4 appels devraient être rapides : {duree_premiere_vague:.2f}s"

    # 5ème appel → doit attendre la fin de la fenêtre
    debut5 = time.perf_counter()
    await appel()
    duree5 = time.perf_counter() - debut5

    assert duree5 > 0.5, f"5ème appel devrait attendre : {duree5:.2f}s"
    print(f"  ✅ SlidingWindow OK — 4 rapides + 1 attendu ({duree5:.2f}s)")

    stats = limiter.statistiques
    assert "appels_dans_fenetre" in stats
    print(f"  📊 Stats : {stats}")


async def tester_rate_limit_decorateur() -> None:
    """Test du décorateur rate_limit."""
    print("\nTest 4 : @rate_limit décorateur")

    compteur: dict[str, int] = {"appels": 0}

    @rate_limit(taux=5, par=1.0, algorithme="token_bucket")
    async def fonction_limitee(x: int) -> int:
        compteur["appels"] += 1
        return x * 2

    resultats = await asyncio.gather(*[fonction_limitee(i) for i in range(5)])
    assert resultats == [0, 2, 4, 6, 8], f"Résultats incorrects : {resultats}"
    assert compteur["appels"] == 5
    print(f"  ✅ @rate_limit OK — résultats : {resultats}")


async def tester_charge_elevee() -> None:
    """Test de résistance sous charge."""
    print("\nTest 5 : Charge élevée — 20 appels à 5/s")

    limiter = RateLimiter(taux=5, par=1.0)
    resultats: list[float] = []

    async def appel_mesure() -> None:
        async with limiter:
            resultats.append(time.monotonic())

    debut = time.perf_counter()
    await asyncio.gather(*[appel_mesure() for _ in range(20)])
    duree_totale = time.perf_counter() - debut

    assert len(resultats) == 20
    # 20 appels à 5/s → au moins 3s (5 burst + 15 ralentis)
    assert duree_totale > 2.5, f"20 appels à 5/s devraient prendre >3s : {duree_totale:.2f}s"

    print(f"  ✅ 20 appels en {duree_totale:.2f}s (attendu ~3-4s)")
    print(f"  📊 Stats : {limiter.statistiques}")


async def main() -> None:
    """Exécute tous les tests."""
    print("🧪 EXERCICE 4 (CHALLENGE) — Rate Limiter Async")
    print("=" * 55)

    try:
        await tester_token_bucket_basique()
        await tester_token_bucket_decorateur()
        await tester_sliding_window()
        await tester_rate_limit_decorateur()
        await tester_charge_elevee()
        print("\n🏆 CHALLENGE COMPLÉTÉ ! Tous les tests passent.")
    except NotImplementedError as e:
        print(f"\n⏳ À implémenter : {e}")
    except AssertionError as e:
        print(f"\n❌ Test échoué : {e}")


if __name__ == "__main__":
    asyncio.run(main())
