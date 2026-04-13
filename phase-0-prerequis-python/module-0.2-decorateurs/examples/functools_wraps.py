"""
Démonstration de l'importance de functools.wraps.

Sans @wraps, un décorateur écrase les métadonnées (__name__, __doc__,
__annotations__) de la fonction originale. Cela casse l'introspection,
les tests, la documentation automatique (comme celle de FastAPI) et
les outils de débogage.
"""

import inspect
import functools
from typing import Callable, Any, TypeVar, ParamSpec

P = ParamSpec("P")
R = TypeVar("R")


# =============================================================================
# 1. SANS wraps — métadonnées écrasées
# =============================================================================

def decorateur_sans_wraps(func: Callable[P, R]) -> Callable[P, R]:
    """Décorateur SANS functools.wraps — mauvaise pratique."""
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f"[LOG] Appel en cours...")
        return func(*args, **kwargs)
    # ❌ On retourne 'wrapper' sans copier les métadonnées de 'func'
    return wrapper  # type: ignore[return-value]


@decorateur_sans_wraps
def calculer_superficie(longueur: float, largeur: float) -> float:
    """
    Calcule la superficie d'un rectangle.

    Args:
        longueur: La longueur en mètres.
        largeur: La largeur en mètres.

    Returns:
        La superficie en m².
    """
    return longueur * largeur


print("=== SANS functools.wraps ===")
print(f"__name__       : {calculer_superficie.__name__!r}")
# → 'wrapper'  ← MAUVAIS : on a perdu le vrai nom

print(f"__doc__        : {calculer_superficie.__doc__!r}")
# → None       ← MAUVAIS : la docstring est perdue

print(f"__annotations__: {calculer_superficie.__annotations__}")
# → {}         ← MAUVAIS : les annotations de type sont perdues

# L'inspection de signature est aussi cassée
sig = inspect.signature(calculer_superficie)
print(f"signature      : {sig}")
# → (*args, **kwargs)  ← MAUVAIS : signature incorrecte


# =============================================================================
# 2. AVEC wraps — métadonnées préservées
# =============================================================================

def decorateur_avec_wraps(func: Callable[P, R]) -> Callable[P, R]:
    """Décorateur AVEC functools.wraps — bonne pratique."""
    @functools.wraps(func)   # ✅ Copie __name__, __doc__, __annotations__, etc.
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f"[LOG] Appel en cours...")
        return func(*args, **kwargs)
    return wrapper


@decorateur_avec_wraps
def calculer_perimetre(longueur: float, largeur: float) -> float:
    """
    Calcule le périmètre d'un rectangle.

    Args:
        longueur: La longueur en mètres.
        largeur: La largeur en mètres.

    Returns:
        Le périmètre en mètres.
    """
    return 2 * (longueur + largeur)


print("\n=== AVEC functools.wraps ===")
print(f"__name__       : {calculer_perimetre.__name__!r}")
# → 'calculer_perimetre'  ← CORRECT

print(f"__doc__        : {calculer_perimetre.__doc__!r}")
# → 'Calcule le périmètre...'  ← CORRECT

print(f"__annotations__: {calculer_perimetre.__annotations__}")
# → {'longueur': float, 'largeur': float, 'return': float}  ← CORRECT

sig = inspect.signature(calculer_perimetre)
print(f"signature      : {sig}")
# → (longueur: float, largeur: float) -> float  ← CORRECT

# __wrapped__ permet d'accéder à la fonction originale
print(f"__wrapped__    : {calculer_perimetre.__wrapped__}")  # type: ignore[attr-defined]
# → <function calculer_perimetre at 0x...>


# =============================================================================
# 3. Pourquoi c'est critique : l'exemple FastAPI
# =============================================================================

print("\n=== Pourquoi c'est critique (simulation FastAPI) ===")

def enregistrer_route(chemin: str) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Simule un décorateur de route FastAPI."""
    def decorateur(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            return func(*args, **kwargs)

        # FastAPI lit __name__ pour générer l'ID de l'opération OpenAPI
        print(f"  Route {chemin!r} enregistrée pour '{wrapper.__name__}'")
        # FastAPI lit __annotations__ pour générer le schéma JSON
        print(f"  Annotations : {wrapper.__annotations__}")
        # FastAPI lit __doc__ pour la description dans Swagger UI
        print(f"  Description : {wrapper.__doc__!r}")
        return wrapper
    return decorateur


@enregistrer_route("/utilisateurs/{user_id}")
def obtenir_utilisateur(user_id: int) -> dict[str, Any]:
    """Retourne les données d'un utilisateur par son ID."""
    return {"id": user_id, "nom": "Alice"}


# =============================================================================
# 4. wraps avec un décorateur de classe
# =============================================================================

print("\n=== wraps avec un décorateur de classe ===")


class LoggeurClasse:
    """Décorateur de classe qui utilise wraps pour préserver les métadonnées."""

    def __init__(self, func: Callable[..., Any]) -> None:
        # functools.wraps peut aussi être utilisé sur 'self' dans __init__
        functools.update_wrapper(self, func)
        self._func = func
        self.nb_appels: int = 0

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        self.nb_appels += 1
        return self._func(*args, **kwargs)


@LoggeurClasse
def convertir_celsius_fahrenheit(celsius: float) -> float:
    """Convertit une température de Celsius en Fahrenheit."""
    return celsius * 9 / 5 + 32


print(f"__name__ : {convertir_celsius_fahrenheit.__name__!r}")
# → 'convertir_celsius_fahrenheit'  ← CORRECT grâce à update_wrapper

convertir_celsius_fahrenheit(100.0)
convertir_celsius_fahrenheit(0.0)
print(f"Nombre d'appels : {convertir_celsius_fahrenheit.nb_appels}")  # type: ignore[attr-defined]


# =============================================================================
# 5. Ce que @wraps copie exactement
# =============================================================================

print("\n=== Attributs copiés par functools.wraps ===")
print("Attributs copiés (WRAPPER_ASSIGNMENTS) :")
for attr in functools.WRAPPER_ASSIGNMENTS:
    print(f"  - {attr}")

print("Attributs mis à jour (WRAPPER_UPDATES) :")
for attr in functools.WRAPPER_UPDATES:
    print(f"  - {attr}")


if __name__ == "__main__":
    print("\n✅ Règle d'or : TOUJOURS utiliser @functools.wraps dans un décorateur.")
    print("   Sans @wraps : debugging difficile, OpenAPI cassé, tests fragiles.")
