"""
Exemples de décorateurs simples suivant le patron wrapper.

Tous les décorateurs ici utilisent functools.wraps pour préserver
les métadonnées des fonctions décorées.
"""

import time
import functools
from typing import Callable, TypeVar, Any, ParamSpec

# ParamSpec capture les paramètres d'une fonction (Python 3.10+)
P = ParamSpec("P")
# TypeVar pour le type de retour
R = TypeVar("R")


# =============================================================================
# 1. log_call — logue le nom de la fonction et ses arguments
# =============================================================================

def log_call(func: Callable[P, R]) -> Callable[P, R]:
    """
    Décorateur qui logue chaque appel à la fonction décorée.

    Affiche le nom de la fonction, ses arguments positionnels et
    nommés, ainsi que la valeur retournée.
    """
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        args_str = ", ".join(repr(a) for a in args)
        kwargs_str = ", ".join(f"{k}={v!r}" for k, v in kwargs.items())
        tous_args = ", ".join(filter(None, [args_str, kwargs_str]))
        print(f"[LOG] Appel de {func.__name__}({tous_args})")
        resultat: R = func(*args, **kwargs)
        print(f"[LOG] {func.__name__} → {resultat!r}")
        return resultat
    return wrapper


@log_call
def additionner(a: int, b: int) -> int:
    """Additionne deux entiers."""
    return a + b


@log_call
def saluer(nom: str, formel: bool = False) -> str:
    """Salue une personne, formellement ou non."""
    if formel:
        return f"Bonjour Monsieur/Madame {nom}."
    return f"Salut {nom} !"


# =============================================================================
# 2. timer — mesure le temps d'exécution
# =============================================================================

def timer(func: Callable[P, R]) -> Callable[P, R]:
    """
    Décorateur qui mesure et affiche le temps d'exécution de la fonction.

    Utilise time.perf_counter() pour une mesure haute résolution.
    """
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        debut = time.perf_counter()
        resultat: R = func(*args, **kwargs)
        fin = time.perf_counter()
        duree_ms = (fin - debut) * 1000
        print(f"[TIMER] {func.__name__} exécutée en {duree_ms:.3f} ms")
        return resultat
    return wrapper


@timer
def calcul_intensif(n: int) -> int:
    """Simule un calcul qui prend du temps."""
    return sum(i * i for i in range(n))


@timer
@log_call
def operation_combinee(x: float, y: float) -> float:
    """Démontre l'empilement de décorateurs."""
    time.sleep(0.01)  # Simule un traitement
    return x ** 2 + y ** 2


# =============================================================================
# 3. validate_not_none — vérifie qu'aucun argument n'est None
# =============================================================================

def validate_not_none(func: Callable[P, R]) -> Callable[P, R]:
    """
    Décorateur qui lève ValueError si un argument positionnel est None.

    Utile pour les fonctions qui ne peuvent pas traiter des valeurs None
    sans lever une exception cryptique.
    """
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        for i, arg in enumerate(args):  # type: ignore[union-attr]
            if arg is None:
                raise ValueError(
                    f"{func.__name__} : l'argument à la position {i} est None"
                )
        for nom, val in kwargs.items():  # type: ignore[union-attr]
            if val is None:
                raise ValueError(
                    f"{func.__name__} : l'argument '{nom}' est None"
                )
        return func(*args, **kwargs)
    return wrapper


@validate_not_none
def creer_utilisateur(nom: str, email: str) -> dict[str, str]:
    """Crée un dictionnaire représentant un utilisateur."""
    return {"nom": nom, "email": email}


# =============================================================================
# 4. repeat(n) — répète l'exécution n fois (fabrique de décorateur simple)
# =============================================================================

def repeat(n: int) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    Fabrique de décorateur : exécute la fonction décorée n fois.

    Retourne le résultat de la dernière exécution.

    Example:
        @repeat(3)
        def afficher(msg: str) -> None:
            print(msg)

        afficher("Bonjour")  # Affiche "Bonjour" 3 fois
    """
    def decorateur(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            resultat: R = None  # type: ignore[assignment]
            for _ in range(n):
                resultat = func(*args, **kwargs)
            return resultat
        return wrapper
    return decorateur


@repeat(3)
def afficher_message(message: str) -> None:
    """Affiche un message."""
    print(f"  → {message}")


@repeat(2)
def doubler_et_ajouter(x: int, increment: int = 0) -> int:
    """Retourne x*2 + increment."""
    return x * 2 + increment


# =============================================================================
# Démonstration
# =============================================================================

if __name__ == "__main__":
    print("=" * 50)
    print("1. log_call")
    print("=" * 50)
    additionner(3, 5)
    saluer("Alice", formel=True)

    print("\n" + "=" * 50)
    print("2. timer")
    print("=" * 50)
    calcul_intensif(100_000)

    print("\n" + "=" * 50)
    print("3. timer + log_call empilés")
    print("=" * 50)
    operation_combinee(3.0, 4.0)

    print("\n" + "=" * 50)
    print("4. validate_not_none")
    print("=" * 50)
    try:
        creer_utilisateur("Alice", None)  # type: ignore[arg-type]
    except ValueError as e:
        print(f"  Erreur attrapée : {e}")
    print(f"  Succès : {creer_utilisateur('Bob', 'bob@example.com')}")

    print("\n" + "=" * 50)
    print("5. repeat(3)")
    print("=" * 50)
    afficher_message("Coucou !")
    val = doubler_et_ajouter(5, increment=1)
    print(f"  doubler_et_ajouter(5, increment=1) × 2 = {val}")

    print("\n" + "=" * 50)
    print("Vérification que @wraps préserve les métadonnées")
    print("=" * 50)
    print(f"  additionner.__name__ = {additionner.__name__!r}")
    print(f"  additionner.__doc__  = {additionner.__doc__!r}")
    print(f"  timer.__name__       = {timer.__name__!r}")
