"""
Décorateurs empilés (stacked decorators).

On peut appliquer plusieurs décorateurs sur une même fonction.
L'ordre d'application et d'exécution suit des règles précises qu'il
faut bien comprendre pour éviter les bugs subtils.

Règle :
  - Application (à la définition) : bas → haut
  - Exécution (à l'appel)         : haut → bas
"""

import time
import functools
import logging
from typing import Callable, TypeVar, ParamSpec, Any

P = ParamSpec("P")
R = TypeVar("R")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


# =============================================================================
# Décorateurs de base réutilisables
# =============================================================================

def log_appel(func: Callable[P, R]) -> Callable[P, R]:
    """Logue l'appel et le retour de la fonction."""
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        logger.info("→ [LOG] Appel de %s", func.__name__)
        resultat: R = func(*args, **kwargs)
        logger.info("← [LOG] %s terminée", func.__name__)
        return resultat
    return wrapper


def mesurer_temps(func: Callable[P, R]) -> Callable[P, R]:
    """Mesure et logue le temps d'exécution."""
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        debut = time.perf_counter()
        resultat: R = func(*args, **kwargs)
        duree_ms = (time.perf_counter() - debut) * 1000
        logger.info("[TIMER] %s : %.3f ms", func.__name__, duree_ms)
        return resultat
    return wrapper


def valider_entiers_positifs(func: Callable[P, R]) -> Callable[P, R]:
    """Vérifie que tous les arguments positionnels entiers sont > 0."""
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        for i, arg in enumerate(args):  # type: ignore[union-attr]
            if isinstance(arg, int) and arg <= 0:
                raise ValueError(
                    f"{func.__name__} : l'argument [{i}]={arg} "
                    f"doit être un entier strictement positif"
                )
        return func(*args, **kwargs)
    return wrapper


def marqueur(nom: str) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Décorateur de débogage qui affiche quand il est appliqué et appelé."""
    def decorateur(func: Callable[P, R]) -> Callable[P, R]:
        print(f"  [MARQUEUR] '{nom}' appliqué à {func.__name__!r}")

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            print(f"  [MARQUEUR] '{nom}' exécuté AVANT {func.__name__}")
            res: R = func(*args, **kwargs)
            print(f"  [MARQUEUR] '{nom}' exécuté APRÈS {func.__name__}")
            return res
        return wrapper
    return decorateur


# =============================================================================
# 1. Démonstration de l'ordre : application bas → haut
# =============================================================================

print("=== Ordre d'application des décorateurs (bas → haut) ===")


@marqueur("A")          # Appliqué 3ème (le plus haut)
@marqueur("B")          # Appliqué 2ème
@marqueur("C")          # Appliqué 1er (le plus bas)
def fonction_triple() -> str:
    """Fonction avec trois marqueurs."""
    print("  [FONCTION] Corps exécuté")
    return "résultat"


# Ce qui se passe :
# 1. fonction_triple est définie
# 2. marqueur("C")(fonction_triple) → fonction_triple_C
# 3. marqueur("B")(fonction_triple_C) → fonction_triple_CB
# 4. marqueur("A")(fonction_triple_CB) → fonction_triple_CBA
#
# Lors de l'appel, A est le wrapper le plus externe, donc exécuté en 1er.


# =============================================================================
# 2. Ordre d'exécution : haut → bas (A enveloppe B qui enveloppe C)
# =============================================================================

print("\n=== Ordre d'exécution lors de l'appel (haut → bas) ===")
fonction_triple()


# =============================================================================
# 3. Exemple pratique : @log_appel + @mesurer_temps + @valider_entiers_positifs
# =============================================================================

print("\n=== Exemple pratique : 3 décorateurs métier ===")


@log_appel
@mesurer_temps
@valider_entiers_positifs
def calculer_puissance(base: int, exposant: int) -> int:
    """Calcule base^exposant."""
    return base ** exposant


# Pile d'exécution lors de l'appel :
# 1. log_appel.wrapper         → logue "Appel de calculer_puissance"
# 2.   mesurer_temps.wrapper   → démarre le timer
# 3.     valider.wrapper       → vérifie que base > 0 et exposant > 0
# 4.       calculer_puissance  → calcule le résultat
# 5.     valider.wrapper       → retourne
# 6.   mesurer_temps.wrapper   → logue la durée
# 7. log_appel.wrapper         → logue "calculer_puissance terminée"

try:
    print(f"  2^10 = {calculer_puissance(2, 10)}")
except ValueError as e:
    print(f"  Erreur : {e}")

try:
    calculer_puissance(-2, 10)   # Doit lever ValueError
except ValueError as e:
    print(f"  Erreur attrapée : {e}")


# =============================================================================
# 4. L'importance de l'ordre : changer l'ordre change le comportement
# =============================================================================

print("\n=== Impact de l'ordre sur le comportement ===")


@valider_entiers_positifs   # ← Validation AVANT le timer
@mesurer_temps              # ← Timer exécuté seulement si validation ok
def version_A(n: int) -> int:
    """Validation externe, timer interne."""
    time.sleep(0.001)
    return n * 2


@mesurer_temps              # ← Timer AUTOUR de la validation
@valider_entiers_positifs   # ← Validation à l'intérieur du timer
def version_B(n: int) -> int:
    """Timer externe, validation interne."""
    time.sleep(0.001)
    return n * 2


print("version_A(5) :")
print(f"  = {version_A(5)}")

print("version_B(5) :")
print(f"  = {version_B(5)}")

# Pour un argument invalide, version_A ne mesure pas le temps (exception levée avant)
# Version_B mesure le temps (exception levée à l'intérieur du timer)
print("version_A(-1) → exception AVANT le timer")
try:
    version_A(-1)
except ValueError as e:
    print(f"  Erreur : {e}")

print("version_B(-1) → exception à l'INTÉRIEUR du timer")
try:
    version_B(-1)
except ValueError as e:
    print(f"  Erreur : {e}")


# =============================================================================
# 5. Exemple FastAPI-style : route avec middleware inline
# =============================================================================

print("\n=== Simulation FastAPI : décorateurs de route ===")


def route_get(chemin: str) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Simule @app.get(path) de FastAPI."""
    def decorateur(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            print(f"  [ROUTE] GET {chemin}")
            return func(*args, **kwargs)
        wrapper.path = chemin         # type: ignore[attr-defined]
        wrapper.method = "GET"        # type: ignore[attr-defined]
        return wrapper
    return decorateur


def requires_auth(func: Callable[P, R]) -> Callable[P, R]:
    """Simule @requires_auth."""
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print("  [AUTH] Vérification du token...")
        return func(*args, **kwargs)
    return wrapper


def cache_response(func: Callable[P, R]) -> Callable[P, R]:
    """Simule @cache_response."""
    memo: dict[str, Any] = {}
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        cle = str(args) + str(kwargs)
        if cle not in memo:
            memo[cle] = func(*args, **kwargs)
        return memo[cle]
    return wrapper


@route_get("/api/utilisateurs/{user_id}")
@requires_auth
@cache_response
def obtenir_utilisateur(user_id: int) -> dict[str, Any]:
    """Retourne un utilisateur par son ID."""
    print(f"  [HANDLER] Chargement de l'utilisateur {user_id}")
    return {"id": user_id, "nom": "Alice", "email": "alice@example.com"}


# 1er appel → passe par la route, l'auth, et charge depuis la "BDD"
print("Premier appel :")
print(f"  {obtenir_utilisateur(42)}")
# 2ème appel → même chemin, mais cache_response sert le cache
print("Deuxième appel (cache) :")
print(f"  {obtenir_utilisateur(42)}")

print(f"\n  Chemin enregistré : {obtenir_utilisateur.path!r}")   # type: ignore[attr-defined]
print(f"  Méthode HTTP      : {obtenir_utilisateur.method!r}")  # type: ignore[attr-defined]
print(f"  Nom de la fonction: {obtenir_utilisateur.__name__!r}")


if __name__ == "__main__":
    print("\n✅ Points clés :")
    print("  1. Application : bas → haut  (@C, @B, @A = A(B(C(func))))")
    print("  2. Exécution   : haut → bas  (A appelle B qui appelle C)")
    print("  3. L'ordre des décorateurs CHANGE le comportement.")
