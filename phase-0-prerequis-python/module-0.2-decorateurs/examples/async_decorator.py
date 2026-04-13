"""
Décorateurs async — Décorer des coroutines Python.

Les fonctions asynchrones (async def) retournent des objets coroutine.
Un décorateur standard qui ne fait pas await ne fonctionnera pas correctement.
Le wrapper doit lui-même être async pour pouvoir utiliser await.
"""

import asyncio
import time
import functools
import logging
import inspect
from typing import Callable, TypeVar, Any, Coroutine, ParamSpec

P = ParamSpec("P")
R = TypeVar("R")

# Type alias pour les fonctions asynchrones
AsyncCallable = Callable[..., Coroutine[Any, Any, Any]]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


# =============================================================================
# 1. async_timer — mesure le temps d'exécution d'une coroutine
# =============================================================================

def async_timer(func: Callable[P, Coroutine[Any, Any, R]]) -> Callable[P, Coroutine[Any, Any, R]]:
    """
    Décorateur async qui mesure le temps d'exécution d'une coroutine.

    Le wrapper doit être async pour pouvoir utiliser 'await func(...)'.
    """
    @functools.wraps(func)
    async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        debut = time.perf_counter()
        resultat: R = await func(*args, **kwargs)
        duree_ms = (time.perf_counter() - debut) * 1000
        logger.info("[ASYNC TIMER] %s : %.3f ms", func.__name__, duree_ms)
        return resultat
    return wrapper


@async_timer
async def charger_donnees_utilisateur(user_id: int) -> dict[str, Any]:
    """Simule le chargement asynchrone d'un utilisateur depuis une BDD."""
    await asyncio.sleep(0.05)  # Simule la latence BDD
    return {"id": user_id, "nom": "Alice", "email": "alice@example.com"}


# =============================================================================
# 2. async_retry — réessaie une coroutine en cas d'exception
# =============================================================================

def async_retry(
    max_attempts: int = 3,
    delay: float = 0.1,
    exceptions: tuple[type[Exception], ...] = (Exception,)
) -> Callable[[Callable[P, Coroutine[Any, Any, R]]], Callable[P, Coroutine[Any, Any, R]]]:
    """
    Fabrique de décorateur async : réessaie la coroutine en cas d'exception.

    Args:
        max_attempts: Nombre maximum de tentatives.
        delay: Délai asynchrone entre les tentatives (asyncio.sleep).
        exceptions: Types d'exceptions à attraper et à réessayer.
    """
    def decorateur(
        func: Callable[P, Coroutine[Any, Any, R]]
    ) -> Callable[P, Coroutine[Any, Any, R]]:

        @functools.wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            derniere_exc: Exception | None = None

            for tentative in range(1, max_attempts + 1):
                try:
                    return await func(*args, **kwargs)
                except exceptions as exc:
                    derniere_exc = exc
                    logger.warning(
                        "[RETRY] %s — Tentative %d/%d échouée : %s",
                        func.__name__, tentative, max_attempts, exc
                    )
                    if tentative < max_attempts:
                        await asyncio.sleep(delay)  # ← sleep async (non bloquant)

            raise RuntimeError(
                f"{func.__name__} a échoué après {max_attempts} tentatives"
            ) from derniere_exc

        return wrapper
    return decorateur


_tentatives: dict[str, int] = {}


@async_retry(max_attempts=3, delay=0.01, exceptions=(ConnectionError,))
async def appel_http(url: str) -> dict[str, str]:
    """Simule un appel HTTP instable."""
    _tentatives.setdefault(url, 0)
    _tentatives[url] += 1
    if _tentatives[url] < 3:
        raise ConnectionError(f"Connexion refusée à {url!r}")
    return {"url": url, "body": '{"statut": "ok"}'}


# =============================================================================
# 3. async_log — logue les appels et les résultats de façon asynchrone
# =============================================================================

def async_log(
    niveau: int = logging.INFO
) -> Callable[
    [Callable[P, Coroutine[Any, Any, R]]],
    Callable[P, Coroutine[Any, Any, R]]
]:
    """
    Fabrique de décorateur async : logue les appels avec le niveau spécifié.

    Args:
        niveau: Niveau de log (ex: logging.DEBUG, logging.INFO).
    """
    def decorateur(
        func: Callable[P, Coroutine[Any, Any, R]]
    ) -> Callable[P, Coroutine[Any, Any, R]]:

        @functools.wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            args_str = ", ".join(repr(a) for a in args)  # type: ignore[union-attr]
            logger.log(niveau, "[ASYNC LOG] → %s(%s)", func.__name__, args_str)
            try:
                resultat: R = await func(*args, **kwargs)
                logger.log(niveau, "[ASYNC LOG] ← %s → %r", func.__name__, resultat)
                return resultat
            except Exception as exc:
                logger.error("[ASYNC LOG] ✗ %s → Exception: %s", func.__name__, exc)
                raise

        return wrapper
    return decorateur


@async_log(niveau=logging.INFO)
async def envoyer_email(destinataire: str, sujet: str) -> bool:
    """Simule l'envoi asynchrone d'un email."""
    await asyncio.sleep(0.02)
    logger.info("  Email envoyé à %s : %r", destinataire, sujet)
    return True


# =============================================================================
# 4. Décorateur universel — fonctionne sur sync ET async
# =============================================================================

def universel_log(func: Callable[..., Any]) -> Callable[..., Any]:
    """
    Décorateur universel qui s'adapte aux fonctions sync et async.

    Utilise inspect.iscoroutinefunction() pour détecter si la fonction
    est une coroutine et adapter le wrapper en conséquence.
    """
    if inspect.iscoroutinefunction(func):
        @functools.wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            logger.info("[UNIVERSEL/ASYNC] → %s", func.__name__)
            resultat = await func(*args, **kwargs)
            logger.info("[UNIVERSEL/ASYNC] ← %s", func.__name__)
            return resultat
        return async_wrapper
    else:
        @functools.wraps(func)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            logger.info("[UNIVERSEL/SYNC] → %s", func.__name__)
            resultat = func(*args, **kwargs)
            logger.info("[UNIVERSEL/SYNC] ← %s", func.__name__)
            return resultat
        return sync_wrapper


@universel_log
def fonction_synchrone(x: int) -> int:
    """Fonction synchrone normale."""
    return x * 2


@universel_log
async def fonction_asynchrone(x: int) -> int:
    """Coroutine asynchrone."""
    await asyncio.sleep(0.01)
    return x * 3


# =============================================================================
# 5. Décorateurs empilés async — l'ordre s'applique aussi aux coroutines
# =============================================================================

@async_log(niveau=logging.DEBUG)
@async_timer
@async_retry(max_attempts=2, delay=0.01)
async def pipeline_complet(user_id: int) -> dict[str, Any]:
    """
    Coroutine avec plusieurs décorateurs async empilés.

    Ordre d'exécution :
    1. async_log vérifie → 2. async_timer démarre → 3. async_retry tente
    → 4. pipeline_complet s'exécute
    """
    await asyncio.sleep(0.03)
    return {"user_id": user_id, "donnees": "chargées"}


# =============================================================================
# Démonstration
# =============================================================================

async def main() -> None:
    """Point d'entrée principal pour les démonstrations."""
    print("=" * 60)
    print("1. async_timer")
    print("=" * 60)
    resultat = await charger_donnees_utilisateur(42)
    print(f"  Résultat : {resultat}")

    print("\n" + "=" * 60)
    print("2. async_retry")
    print("=" * 60)
    try:
        reponse = await appel_http("https://api.exemple.fr/data")
        print(f"  Réponse : {reponse}")
    except RuntimeError as e:
        print(f"  Échec définitif : {e}")

    print("\n" + "=" * 60)
    print("3. async_log")
    print("=" * 60)
    await envoyer_email("bob@exemple.fr", "Bienvenue !")

    print("\n" + "=" * 60)
    print("4. Décorateur universel (sync + async)")
    print("=" * 60)
    print(f"  sync  : {fonction_synchrone(5)}")
    print(f"  async : {await fonction_asynchrone(5)}")

    print("\n" + "=" * 60)
    print("5. Pipeline avec décorateurs empilés")
    print("=" * 60)
    data = await pipeline_complet(99)
    print(f"  Pipeline : {data}")

    print("\n" + "=" * 60)
    print("6. Exécution concurrente de coroutines décorées")
    print("=" * 60)
    debut = time.perf_counter()
    resultats = await asyncio.gather(
        charger_donnees_utilisateur(1),
        charger_donnees_utilisateur(2),
        charger_donnees_utilisateur(3),
    )
    duree = (time.perf_counter() - debut) * 1000
    print(f"  3 appels en parallèle en {duree:.1f} ms (vs ~150 ms en série)")
    for r in resultats:
        print(f"  {r}")


if __name__ == "__main__":
    asyncio.run(main())
