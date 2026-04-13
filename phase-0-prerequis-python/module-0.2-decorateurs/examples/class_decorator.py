"""
Décorateurs de classe — Utiliser des classes comme décorateurs.

Une classe peut servir de décorateur en définissant __call__.
L'avantage sur les closures : l'état interne est plus explicite,
et on bénéficie de l'introspection des attributs d'instance.

Le protocole descripteur (__get__) permet d'utiliser ces décorateurs
sur des méthodes de classe en plus des fonctions libres.
"""

import time
import functools
import threading
from typing import Callable, Any, TypeVar, Generic

F = TypeVar("F", bound=Callable[..., Any])


# =============================================================================
# 1. Counter — compte le nombre d'appels
# =============================================================================

class Counter:
    """
    Décorateur-classe qui compte combien de fois une fonction est appelée.

    L'état (nb_appels) est stocké comme attribut d'instance,
    ce qui est plus lisible qu'une fermeture avec une liste mutable.
    """

    def __init__(self, func: Callable[..., Any]) -> None:
        functools.update_wrapper(self, func)  # Préserve __name__, __doc__, etc.
        self._func = func
        self.nb_appels: int = 0

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        """Incrémente le compteur et appelle la fonction originale."""
        self.nb_appels += 1
        return self._func(*args, **kwargs)

    def __get__(self, obj: object, objtype: type | None = None) -> Any:
        """
        Protocole descripteur : permet d'utiliser Counter sur des méthodes.

        Sans __get__, 'self' ne serait pas passé correctement lors de l'appel
        d'une méthode décorée dans une classe.
        """
        if obj is None:
            return self
        return functools.partial(self.__call__, obj)

    def reset(self) -> None:
        """Remet le compteur à zéro."""
        self.nb_appels = 0


@Counter
def traiter_commande(commande_id: int, montant: float) -> dict[str, Any]:
    """Traite une commande et retourne un accusé de réception."""
    return {"commande_id": commande_id, "montant": montant, "statut": "traitée"}


class ServiceCommandes:
    @Counter
    def valider(self, commande_id: int) -> bool:
        """Valide une commande."""
        return True


# =============================================================================
# 2. Memoize — met en cache les résultats (mémoïsation)
# =============================================================================

class Memoize(Generic[F]):
    """
    Décorateur-classe qui mémoïse les résultats d'une fonction pure.

    Contrairement à functools.lru_cache, cette implémentation expose
    le cache directement via l'attribut .cache pour faciliter l'inspection
    et les tests.

    Note: La fonction doit être pure (même arguments → même résultat).
    """

    def __init__(self, func: F) -> None:
        functools.update_wrapper(self, func)
        self._func = func
        self.cache: dict[tuple[Any, ...], Any] = {}
        self.nb_hits: int = 0
        self.nb_misses: int = 0

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        # On utilise un tuple trié pour les kwargs pour que l'ordre n'importe pas
        cle: tuple[Any, ...] = args + tuple(sorted(kwargs.items()))

        if cle in self.cache:
            self.nb_hits += 1
            return self.cache[cle]

        self.nb_misses += 1
        resultat = self._func(*args, **kwargs)
        self.cache[cle] = resultat
        return resultat

    def __get__(self, obj: object, objtype: type | None = None) -> Any:
        if obj is None:
            return self
        return functools.partial(self.__call__, obj)

    def clear(self) -> None:
        """Vide le cache et remet les compteurs à zéro."""
        self.cache.clear()
        self.nb_hits = 0
        self.nb_misses = 0

    @property
    def taux_hit(self) -> float:
        """Retourne le taux de succès du cache (entre 0.0 et 1.0)."""
        total = self.nb_hits + self.nb_misses
        return self.nb_hits / total if total > 0 else 0.0


@Memoize
def fibonacci(n: int) -> int:
    """Calcule le n-ème nombre de Fibonacci (récursif sans mémoïsation = lent)."""
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


@Memoize
def calculer_factorielle(n: int) -> int:
    """Calcule n! de façon récursive."""
    if n <= 1:
        return 1
    return n * calculer_factorielle(n - 1)


# =============================================================================
# 3. RateLimit — limite le nombre d'appels par seconde
# =============================================================================

class RateLimit:
    """
    Décorateur-classe qui limite le débit d'appels à une fonction.

    Implémentation par fenêtre glissante : on conserve les timestamps
    des appels récents et on vérifie qu'on ne dépasse pas la limite.
    Thread-safe grâce à un verrou.
    """

    def __init__(self, max_appels: int, periode: float = 1.0) -> None:
        """
        Args:
            max_appels: Nombre maximum d'appels autorisés sur la période.
            periode: Durée de la fenêtre de temps en secondes (défaut: 1.0).
        """
        self.max_appels = max_appels
        self.periode = periode
        self._verrou = threading.Lock()
        self._appels: list[float] = []
        self._func: Callable[..., Any] | None = None

    def __call__(
        self,
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        """Vérifie la limite de débit avant d'appeler la fonction."""
        if callable(args[0]) and self._func is None:
            # Premier appel : on reçoit la fonction à décorer
            func = args[0]
            functools.update_wrapper(self, func)
            self._func = func
            return self

        assert self._func is not None, "RateLimit non initialisé correctement"

        with self._verrou:
            maintenant = time.monotonic()
            # Nettoie les anciens timestamps hors de la fenêtre
            self._appels = [t for t in self._appels if maintenant - t < self.periode]

            if len(self._appels) >= self.max_appels:
                attente = self.periode - (maintenant - self._appels[0])
                raise RuntimeError(
                    f"Limite de débit atteinte ({self.max_appels} appels/"
                    f"{self.periode}s). Réessayez dans {attente:.2f}s."
                )

            self._appels.append(maintenant)

        return self._func(*args, **kwargs)

    def __get__(self, obj: object, objtype: type | None = None) -> Any:
        if obj is None:
            return self
        return functools.partial(self.__call__, obj)


def rate_limit(max_appels: int, periode: float = 1.0) -> Callable[[F], F]:
    """
    Fabrique pour RateLimit — syntaxe plus propre avec @rate_limit(5, 1.0).

    Utilise une classe interne _RateLimitWrapper pour gérer le débit.
    """
    def decorateur(func: F) -> F:
        verrou = threading.Lock()
        appels: list[float] = []

        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            with verrou:
                maintenant = time.monotonic()
                nonlocal appels
                appels = [t for t in appels if maintenant - t < periode]

                if len(appels) >= max_appels:
                    attente = periode - (maintenant - appels[0])
                    raise RuntimeError(
                        f"Débit max atteint ({max_appels}/{periode}s). "
                        f"Attendez {attente:.2f}s."
                    )
                appels.append(maintenant)

            return func(*args, **kwargs)

        return wrapper  # type: ignore[return-value]
    return decorateur


@rate_limit(max_appels=3, periode=1.0)
def appel_api_protege(endpoint: str) -> str:
    """Appel API protégé contre le flood."""
    return f"Réponse de {endpoint}"


# =============================================================================
# Démonstration
# =============================================================================

if __name__ == "__main__":
    print("=" * 55)
    print("1. Counter")
    print("=" * 55)
    traiter_commande(101, 29.99)
    traiter_commande(102, 49.99)
    traiter_commande(103, 9.99)
    print(f"Nombre d'appels : {traiter_commande.nb_appels}")  # type: ignore[attr-defined]

    # Sur une méthode de classe
    service = ServiceCommandes()
    service.valider(101)
    service.valider(102)
    print(f"Validations : {ServiceCommandes.valider.nb_appels}")  # type: ignore[attr-defined]

    print("\n" + "=" * 55)
    print("2. Memoize — Fibonacci")
    print("=" * 55)
    debut = time.perf_counter()
    print(f"fibonacci(35) = {fibonacci(35)}")
    duree = time.perf_counter() - debut
    print(f"Durée : {duree:.4f}s")
    print(f"Cache hits   : {fibonacci.nb_hits}")    # type: ignore[attr-defined]
    print(f"Cache misses : {fibonacci.nb_misses}")  # type: ignore[attr-defined]
    print(f"Taux de hit  : {fibonacci.taux_hit:.1%}")  # type: ignore[attr-defined]

    print("\n" + "=" * 55)
    print("3. RateLimit")
    print("=" * 55)
    for i in range(3):
        print(f"  Appel {i+1} : {appel_api_protege('/api/data')}")

    try:
        appel_api_protege('/api/data')  # 4ème appel → dépasse la limite
    except RuntimeError as e:
        print(f"  Refus : {e}")
