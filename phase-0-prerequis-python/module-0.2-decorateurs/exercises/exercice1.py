"""
Exercice 1 — Décorateurs fondamentaux.

Implémentez les trois décorateurs suivants :

  1. @log_call(level="INFO")  — logue chaque appel avec horodatage
  2. @validate_types          — valide les types des arguments à l'exécution
  3. @singleton               — garantit une seule instance d'une classe

Règles :
  - Utilisez functools.wraps pour préserver les métadonnées.
  - Tous les types hints sont obligatoires.
  - Ne modifiez pas les sections "Tests" en bas de fichier.
"""

import functools
import logging
import datetime
from typing import Callable, TypeVar, ParamSpec, Any

P = ParamSpec("P")
R = TypeVar("R")

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s"
)


# =============================================================================
# Décorateur 1 : @log_call(level="INFO")
# =============================================================================
# Comportement attendu :
#   - Accepte un paramètre 'level' ("DEBUG", "INFO", "WARNING", "ERROR")
#   - Logue AVANT l'appel : "[NOM] Appel avec args=... kwargs=... à HH:MM:SS"
#   - Logue APRÈS l'appel : "[NOM] Retourné: ..."
#   - Utilise le module logging avec le bon niveau
#   - Doit fonctionner avec @log_call (sans parenthèses) et @log_call()
# =============================================================================

def log_call(
    func: Callable[P, R] | None = None,
    *,
    level: str = "INFO"
) -> Any:
    """
    Décorateur (ou fabrique de décorateur) qui logue chaque appel.

    Peut être utilisé avec ou sans arguments :
        @log_call
        @log_call()
        @log_call(level="DEBUG")
    """
    # TODO: Implémentez ce décorateur
    # Astuce : pour gérer @log_call et @log_call(level="INFO"),
    #          vérifiez si 'func' est None pour savoir si on est en mode fabrique.
    raise NotImplementedError("Implémentez log_call")


# =============================================================================
# Décorateur 2 : @validate_types
# =============================================================================
# Comportement attendu :
#   - Lit les annotations de la fonction avec inspect.get_annotations()
#     ou func.__annotations__
#   - Vérifie que chaque argument passé correspond au type annoté
#   - Ignore les paramètres sans annotation et le paramètre 'return'
#   - Lève TypeError avec un message clair si un type est incorrect
#   - Fonctionne avec les arguments positionnels ET nommés
# =============================================================================

def validate_types(func: Callable[P, R]) -> Callable[P, R]:
    """
    Décorateur qui valide les types des arguments à l'exécution.

    Compare les arguments passés aux annotations de type de la fonction.
    """
    # TODO: Implémentez ce décorateur
    # Astuce : utilisez inspect.signature(func) pour obtenir les paramètres
    #          et associer les arguments positionnels à leurs noms.
    raise NotImplementedError("Implémentez validate_types")


# =============================================================================
# Décorateur 3 : @singleton
# =============================================================================
# Comportement attendu :
#   - S'applique sur une CLASSE (pas une fonction)
#   - La première instanciation crée et stocke l'instance
#   - Les instanciations suivantes retournent la même instance
#   - L'instance stockée est accessible via Classe._instance
# =============================================================================

def singleton(cls: type) -> type:
    """
    Décorateur de classe qui garantit une seule instance (pattern Singleton).

    Après décoration, tous les appels à Classe() retournent la même instance.
    """
    # TODO: Implémentez ce décorateur
    # Astuce : stockez l'instance dans un attribut de la classe ou
    #          dans une variable capturée par une closure.
    raise NotImplementedError("Implémentez singleton")


# =============================================================================
# ✅ TESTS — Ne pas modifier cette section
# =============================================================================

def lancer_tests() -> None:
    """Lance tous les tests de l'exercice 1."""
    erreurs: list[str] = []

    # ------------------------------------------------------------------
    # Tests de log_call
    # ------------------------------------------------------------------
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
    except NotImplementedError:
        erreurs.append("log_call non implémenté")
        print("  ✗ log_call non implémenté")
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
    except NotImplementedError:
        print("  ✗ log_call non implémenté (ignoré)")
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
    except NotImplementedError:
        print("  ✗ log_call non implémenté (ignoré)")
    except Exception as e:
        erreurs.append(f"log_call(level='DEBUG') : {e}")
        print(f"  ✗ @log_call(level='DEBUG') : {e}")

    try:
        # Vérifie que @wraps préserve les métadonnées
        assert additionner.__name__ == "additionner", (
            f"__name__ attendu 'additionner', obtenu '{additionner.__name__}'"
        )
        print("  ✓ @wraps préserve __name__ : OK")
    except NotImplementedError:
        print("  ✗ log_call non implémenté (ignoré)")
    except Exception as e:
        erreurs.append(f"wraps : {e}")
        print(f"  ✗ @wraps : {e}")

    # ------------------------------------------------------------------
    # Tests de validate_types
    # ------------------------------------------------------------------
    print("\n" + "=" * 55)
    print("Tests de @validate_types")
    print("=" * 55)

    try:
        @validate_types
        def diviser(a: float, b: float) -> float:
            """Divise a par b."""
            return a / b

        res = diviser(10.0, 2.0)
        assert res == 5.0, f"Attendu 5.0, obtenu {res}"
        print("  ✓ Arguments valides acceptés : OK")
    except NotImplementedError:
        erreurs.append("validate_types non implémenté")
        print("  ✗ validate_types non implémenté")
    except Exception as e:
        erreurs.append(f"validate_types valide : {e}")
        print(f"  ✗ Arguments valides : {e}")

    try:
        @validate_types
        def concatener(a: str, b: str) -> str:
            """Concatène deux chaînes."""
            return a + b

        concatener(123, "monde")  # type: ignore[arg-type]  # Doit lever TypeError
        erreurs.append("validate_types : TypeError non levée")
        print("  ✗ TypeError non levée pour type incorrect")
    except NotImplementedError:
        print("  ✗ validate_types non implémenté (ignoré)")
    except TypeError:
        print("  ✓ TypeError levée pour type incorrect : OK")
    except Exception as e:
        erreurs.append(f"validate_types TypeError : {e}")
        print(f"  ✗ Mauvaise exception : {e}")

    # ------------------------------------------------------------------
    # Tests de singleton
    # ------------------------------------------------------------------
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
        print("  ✓ Deux appels retournent la même instance : OK")

        assert c1.env == "dev", f"env attendu 'dev', obtenu '{c1.env}'"
        print("  ✓ La première instanciation est conservée : OK")
    except NotImplementedError:
        erreurs.append("singleton non implémenté")
        print("  ✗ singleton non implémenté")
    except Exception as e:
        erreurs.append(f"singleton : {e}")
        print(f"  ✗ singleton : {e}")

    # ------------------------------------------------------------------
    # Résumé
    # ------------------------------------------------------------------
    print("\n" + "=" * 55)
    if erreurs:
        print(f"❌ {len(erreurs)} erreur(s) :")
        for err in erreurs:
            print(f"   - {err}")
    else:
        print("✅ Tous les tests passent ! Bravo !")
    print("=" * 55)


if __name__ == "__main__":
    lancer_tests()
