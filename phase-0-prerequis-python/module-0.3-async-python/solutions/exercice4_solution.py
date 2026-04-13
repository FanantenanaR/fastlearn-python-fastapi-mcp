"""
Solution — Exercice 4 : Rate Limiter Async
"""
import asyncio
import collections
import functools
import time
from typing import Any, Callable, Coroutine, TypeVar

F = TypeVar("F", bound=Callable[..., Coroutine[Any, Any, Any]])


class RateLimiter:
    """Token Bucket rate limiter."""

    def __init__(self, taux: int, par: float = 1.0, burst_factor: float = 1.0) -> None:
        self._taux_par_seconde = taux / par
        self._capacite_max = taux * burst_factor
        self._jetons = float(taux * burst_factor)  # Seau plein au démarrage
        self._dernier_remplissage = time.monotonic()
        self._lock = asyncio.Lock()
        self._appels_total = 0
        self._appels_limites = 0

    def _remplir_jetons(self) -> None:
        maintenant = time.monotonic()
        elapsed = maintenant - self._dernier_remplissage
        self._jetons = min(
            self._capacite_max,
            self._jetons + elapsed * self._taux_par_seconde,
        )
        self._dernier_remplissage = maintenant

    async def acquérir(self) -> None:
        self._appels_total += 1
        while True:
            async with self._lock:
                self._remplir_jetons()
                if self._jetons >= 1.0:
                    self._jetons -= 1.0
                    return
                # Calculer le temps d'attente pour 1 jeton
                attente = (1.0 - self._jetons) / self._taux_par_seconde
                self._appels_limites += 1

            await asyncio.sleep(attente)

    def __call__(self, func: F) -> F:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            await self.acquérir()
            return await func(*args, **kwargs)
        return wrapper  # type: ignore[return-value]

    async def __aenter__(self) -> "RateLimiter":
        await self.acquérir()
        return self

    async def __aexit__(self, *args: Any) -> bool:
        return False

    @property
    def statistiques(self) -> dict[str, Any]:
        return {
            "appels_total": self._appels_total,
            "appels_limites": self._appels_limites,
            "jetons_actuels": round(self._jetons, 2),
            "taux": self._taux_par_seconde,
        }


class SlidingWindowRateLimiter:
    """Sliding Window rate limiter."""

    def __init__(self, limite: int, fenetre: float = 1.0) -> None:
        self._limite = limite
        self._fenetre = fenetre
        self._timestamps: collections.deque[float] = collections.deque()
        self._lock = asyncio.Lock()
        self._appels_total = 0

    async def acquérir(self) -> None:
        self._appels_total += 1
        while True:
            async with self._lock:
                maintenant = time.monotonic()
                limite_temps = maintenant - self._fenetre
                # Supprimer les timestamps hors de la fenêtre
                while self._timestamps and self._timestamps[0] < limite_temps:
                    self._timestamps.popleft()

                if len(self._timestamps) < self._limite:
                    self._timestamps.append(maintenant)
                    return

                # Calculer l'attente jusqu'à ce qu'un slot se libère
                attente = self._timestamps[0] + self._fenetre - maintenant + 0.001

            await asyncio.sleep(attente)

    def __call__(self, func: F) -> F:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            await self.acquérir()
            return await func(*args, **kwargs)
        return wrapper  # type: ignore[return-value]

    async def __aenter__(self) -> "SlidingWindowRateLimiter":
        await self.acquérir()
        return self

    async def __aexit__(self, *args: Any) -> bool:
        return False

    @property
    def statistiques(self) -> dict[str, Any]:
        maintenant = time.monotonic()
        appels_fenetre = sum(1 for t in self._timestamps if t >= maintenant - self._fenetre)
        return {
            "appels_dans_fenetre": appels_fenetre,
            "appels_total": self._appels_total,
            "limite": self._limite,
            "fenetre": self._fenetre,
        }


def rate_limit(taux: int, par: float = 1.0, algorithme: str = "token_bucket") -> Callable[[F], F]:
    if algorithme == "sliding_window":
        limiter: RateLimiter | SlidingWindowRateLimiter = SlidingWindowRateLimiter(taux, par)
    else:
        limiter = RateLimiter(taux, par)
    return limiter  # type: ignore[return-value]


async def main() -> None:
    print("✅ SOLUTION — Exercice 4 : Rate Limiter Async")

    limiter = RateLimiter(taux=5, par=1.0)
    timestamps: list[float] = []

    async def appel() -> None:
        async with limiter:
            timestamps.append(time.monotonic())

    debut = time.perf_counter()
    await asyncio.gather(*[appel() for _ in range(5)])
    duree_burst = time.perf_counter() - debut
    print(f"  ✅ Burst 5 appels : {duree_burst:.3f}s")

    timestamps.clear()
    debut = time.perf_counter()
    await asyncio.gather(*[appel() for _ in range(5)])
    duree_limited = time.perf_counter() - debut
    print(f"  ✅ 5 appels suivants (limités) : {duree_limited:.3f}s")
    assert duree_limited > 0.8, "Doit être ralenti"
    print(f"  📊 Stats : {limiter.statistiques}")

    sw = SlidingWindowRateLimiter(limite=4, fenetre=1.0)
    debut = time.perf_counter()
    await asyncio.gather(*[sw.__aenter__() for _ in range(4)])
    duree_sw = time.perf_counter() - debut
    print(f"  ✅ SlidingWindow 4 appels : {duree_sw:.3f}s")

    print("\n🏆 CHALLENGE COMPLÉTÉ !")

if __name__ == "__main__":
    asyncio.run(main())
