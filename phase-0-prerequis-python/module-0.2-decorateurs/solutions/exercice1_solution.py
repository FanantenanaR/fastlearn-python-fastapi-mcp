"""
Solution — Exercice 1 : Décorateurs fondamentaux.

Implémentation de @log_call, @validate_types et @singleton avec
commentaires détaillés sur chaque décision de conception.
"""

import functools
import inspect
import logging
from typing import Callable, TypeVar, ParamSpec, Any

P = ParamSpec("P")
R = TypeVar("R")

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


# =============================================================================
# Décorateur 1 : @log_call(level="INFO")
# =============================================================================

def log_call(
    func: Callable[P, R] | None = None,
    *,
    level: str = "INFO"
) -> Any:
    """
    Décorateur (ou fabrique de décorateur) qui logue chaque appel.

    Design decision : gérer les deux formes @log_call et @log_call(level="DEBUG")
    en utilisant le paramètre 'func' pour détecter le mode d'utilisation.

    @log_call          → func est la fonction décorée, level="INFO" par défaut
    @log_call()        → func=None, level="INFO" par défaut
    @log_call(level=X) → func=None, level=X
    """

    def _fabriquer_wrapper(f: Callable[P, R]) -> Callable[P, R]:
        """Construit le wrapper réel autour de la fonction f."""
        # Résolution du niveau de logging une seule fois à la décoration
        # (pas à chaque appel) pour la performance.
        niveau_numerique: int = getattr(logging, level.upper(), logging.INFO)

        @functools.wraps(f)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            # Formatage des arguments pour le message de log
            args_str = ", ".join(repr(a) for a in args)   # type: ignore[union-attr]
            kwargs_str = ", ".join(
                f"{k}={v!r}" for k, v in kwargs.items()  # type: ignore[union-attr]
            )
            tous_args = ", ".join(filter(None, [args_str, kwargs_str]))

            logger.log(
                niveau_numerique,
                "[%s] Appel avec args=(%s)",
                f.__name__,
                tous_args,
            )

            # Appel de la fonction originale
            resultat: R = f(*args, **kwargs)

            logger.log(
                niveau_numerique,
                "[%s] Retourné : %r",
                f.__name__,
                resultat,
            )
            return resultat

        return wrapper

    # Si func est fourni, on est en mode @log_call (sans parenthèses)
    if func is not None:
        return _fabriquer_wrapper(func)

    # Sinon on est en mode @log_call() ou @log_call(level=...) → retourner un décorateur
    return _fabriquer_wrapper


# =============================================================================
# Décorateur 2 : @validate_types
# =============================================================================

def validate_types(func: Callable[P, R]) -> Callable[P, R]:
    """
    Décorateur qui valide les types des arguments à l'exécution.

    Design decisions :
    1. On utilise inspect.signature() pour lier les arguments positionnels
       à leurs noms de paramètres — plus robuste que d'itérer sur args.
    2. On appelle apply_defaults() pour inclure les valeurs par défaut
       dans la validation si elles sont passées explicitement.
    3. On ignore le paramètre 'return' des annotations (ce n'est pas un arg).
    4. On vérifie avec isinstance() qui gère correctement l'héritage.
    """
    # Récupération de la signature UNE FOIS à la décoration (pas à chaque appel)
    sig = inspect.signature(func)
    annotations = func.__annotations__

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        # Lie les arguments positionnels et nommés aux noms de paramètres
        bound = sig.bind(*args, **kwargs)
        bound.apply_defaults()  # Inclut les valeurs par défaut dans bound.arguments

        for nom_param, valeur in bound.arguments.items():
            if nom_param not in annotations:
                continue  # Pas d'annotation → pas de validation

            type_attendu = annotations[nom_param]

            # Ignore le type de retour
            if nom_param == "return":
                continue

            # isinstance() gère l'héritage : isinstance(True, int) est True
            if not isinstance(valeur, type_attendu):
                raise TypeError(
                    f"{func.__name__}() : l'argument '{nom_param}' "
                    f"doit être de type {type_attendu.__name__}, "
                    f"reçu {type(valeur).__name__} ({valeur!r})"
                )

        return func(*args, **kwargs)

    return wrapper


# =============================================================================
# Décorateur 3 : @singleton
# =============================================================================

def singleton(cls: type) -> type:
    """
    Décorateur de classe qui garantit une seule instance (pattern Singleton).

    Design decisions :
    1. On utilise une closure (dict 'instances') plutôt qu'un attribut de classe
       pour éviter de polluer le namespace de la classe décorée.
    2. On conserve le nom et la docstring de la classe originale via
       functools.wraps (mais appliqué à une classe, c'est moins courant).
    3. La vérification d'existence utilise 'cls' comme clé, ce qui permet
       de décorer plusieurs classes différentes avec @singleton sans collision.

    Alternative : utiliser une métaclasse (voir metaclasses_basics.py)
    mais le décorateur est plus simple et moins intrusif.
    """
    # Le dictionnaire est capturé par la closure (partagé entre tous les appels)
    instances: dict[type, Any] = {}

    @functools.wraps(cls)
    def obtenir_instance(*args: Any, **kwargs: Any) -> Any:
        if cls not in instances:
            # Première instanciation : créer et stocker
            instances[cls] = cls(*args, **kwargs)
        # Retourner toujours la même instance
        return instances[cls]

    # Expose l'instance pour les tests et l'introspection
    obtenir_instance._instance_dict = instances  # type: ignore[attr-defined]

    return obtenir_instance  # type: ignore[return-value]


# =============================================================================
# ✅ Démonstration et tests
# =============================================================================

def lancer_tests() -> None:
    """Lance tous les tests de l'exercice 1."""
    erreurs: list[str] = []

    print("\n" + "=" * 55)
    print("Tests de @log_call")
    print("=" * 55)

    try:
        @log_call
        def additionner(a: int, b: int) -> int:
            """Additionne deux entiers."""
            return a + b

        res = additionner(3, 4)
        assert res == 7, f"Attendu 7, obtenu {res}"
        print("  ✓ @log_call sans parenthèses : OK")
    except Exception as e:
        erreurs.append(f"log_call sans parenthèses : {e}")
        print(f"  ✗ @log_call sans parenthèses : {e}")

    try:
        @log_call()
        def multiplier(a: int, b: int) -> int:
            """Multiplie deux entiers."""
            return a * b

        res = multiplier(3, 4)
        assert res == 12, f"Attendu 12, obtenu {res}"
        print("  ✓ @log_call() avec parenthèses vides : OK")
    except Exception as e:
        erreurs.append(f"log_call() : {e}")
        print(f"  ✗ @log_call() : {e}")

    try:
        @log_call(level="DEBUG")
        def soustraire(a: int, b: int) -> int:
            """Soustrait deux entiers."""
            return a - b

        res = soustraire(10, 3)
        assert res == 7, f"Attendu 7, obtenu {res}"
        print("  ✓ @log_call(level='DEBUG') : OK")
    except Exception as e:
        erreurs.append(f"log_call(level='DEBUG') : {e}")
        print(f"  ✗ @log_call(level='DEBUG') : {e}")

    try:
        assert additionner.__name__ == "additionner"
        print("  ✓ @wraps préserve __name__ : OK")
    except Exception as e:
        erreurs.append(f"wraps : {e}")
        print(f"  ✗ @wraps : {e}")

    print("\n" + "=" * 55)
    print("Tests de @validate_types")
    print("=" * 55)

    try:
        @validate_types
        def diviser(a: float, b: float) -> float:
            """Divise a par b."""
            return a / b

        res = diviser(10.0, 2.0)
        assert res == 5.0
        print("  ✓ Arguments valides acceptés : OK")
    except Exception as e:
        erreurs.append(f"validate_types valides : {e}")
        print(f"  ✗ Arguments valides : {e}")

    try:
        @validate_types
        def concatener(a: str, b: str) -> str:
            """Concatène deux chaînes."""
            return a + b

        concatener(123, "monde")  # type: ignore[arg-type]
        erreurs.append("TypeError non levée")
        print("  ✗ TypeError non levée")
    except TypeError:
        print("  ✓ TypeError levée pour type incorrect : OK")
    except Exception as e:
        erreurs.append(f"validate_types TypeError : {e}")
        print(f"  ✗ Mauvaise exception : {e}")

    print("\n" + "=" * 55)
    print("Tests de @singleton")
    print("=" * 55)

    try:
        @singleton
        class ConfigurationService:
            """Service de configuration (singleton)."""

            def __init__(self, env: str = "prod") -> None:
                self.env = env

        c1 = ConfigurationService("dev")
        c2 = ConfigurationService("staging")

        assert c1 is c2, "Les deux instances devraient être identiques"
        assert c1.env == "dev"
        print("  ✓ Singleton : même instance et premier état conservé : OK")
    except Exception as e:
        erreurs.append(f"singleton : {e}")
        print(f"  ✗ singleton : {e}")

    print("\n" + "=" * 55)
    if erreurs:
        print(f"❌ {len(erreurs)} erreur(s) : {erreurs}")
    else:
        print("✅ Tous les tests passent !")
    print("=" * 55)


if __name__ == "__main__":
    lancer_tests()
