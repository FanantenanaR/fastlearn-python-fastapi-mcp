"""
Exemple : Les fonctions sont des objets de première classe en Python.

En Python, les fonctions sont des objets comme les autres. Elles peuvent être
assignées à des variables, passées en argument, retournées depuis d'autres
fonctions, et stockées dans des structures de données.

Ce concept est le fondement des décorateurs.
"""

from typing import Callable, Any


# =============================================================================
# 1. Assigner une fonction à une variable
# =============================================================================

def saluer(nom: str) -> str:
    """Retourne un message de salutation formel."""
    return f"Bonjour, {nom} !"


# La variable 'dire_bonjour' pointe vers le même objet fonction que 'saluer'
dire_bonjour: Callable[[str], str] = saluer

print("=== 1. Assigner à une variable ===")
print(saluer("Alice"))        # Bonjour, Alice !
print(dire_bonjour("Alice"))  # Bonjour, Alice ! (même résultat)
print(saluer is dire_bonjour) # True — c'est le même objet


# =============================================================================
# 2. Passer une fonction comme argument
# =============================================================================

def appliquer_deux_fois(
    func: Callable[[int], int],
    valeur: int
) -> int:
    """Applique une fonction deux fois à une valeur."""
    return func(func(valeur))


def doubler(x: int) -> int:
    """Multiplie par 2."""
    return x * 2


def incrementer(x: int) -> int:
    """Ajoute 1."""
    return x + 1


print("\n=== 2. Passer en argument ===")
print(appliquer_deux_fois(doubler, 3))      # doubler(doubler(3)) = 12
print(appliquer_deux_fois(incrementer, 5))  # incrementer(incrementer(5)) = 7


# =============================================================================
# 3. Retourner une fonction depuis une autre fonction (closure)
# =============================================================================

def creer_multiplicateur(facteur: int) -> Callable[[int], int]:
    """
    Retourne une fonction qui multiplie son argument par 'facteur'.

    C'est une closure : la fonction interne 'multiplier' capture
    la variable 'facteur' de son environnement lexical.
    """
    def multiplier(x: int) -> int:
        return x * facteur   # 'facteur' est capturé depuis l'environnement parent
    return multiplier


triple: Callable[[int], int] = creer_multiplicateur(3)
quintuple: Callable[[int], int] = creer_multiplicateur(5)

print("\n=== 3. Retourner une fonction ===")
print(triple(7))     # 21
print(quintuple(7))  # 35
print(triple.__name__)  # "multiplier" — le nom de la fonction interne


# =============================================================================
# 4. Stocker des fonctions dans des structures de données
# =============================================================================

def additionner(a: int, b: int) -> int:
    """Addition."""
    return a + b


def soustraire(a: int, b: int) -> int:
    """Soustraction."""
    return a - b


def multiplier_deux(a: int, b: int) -> int:
    """Multiplication."""
    return a * b


def diviser(a: int, b: float) -> float:
    """Division (retourne float)."""
    return a / b


# Dictionnaire de fonctions : dispatch pattern
operations: dict[str, Callable[..., int | float]] = {
    "add": additionner,
    "sub": soustraire,
    "mul": multiplier_deux,
    "div": diviser,
}

print("\n=== 4. Fonctions dans une structure de données ===")
for nom, op in operations.items():
    print(f"  {nom}(10, 3) = {op(10, 3)}")

# Liste de transformations à appliquer en pipeline
pipeline: list[Callable[[int], int]] = [
    lambda x: x + 1,
    lambda x: x * 2,
    lambda x: x - 3,
]

valeur = 5
for etape in pipeline:
    valeur = etape(valeur)
print(f"\nRésultat du pipeline sur 5 : {valeur}")  # ((5+1)*2)-3 = 9


# =============================================================================
# 5. Métadonnées des fonctions
# =============================================================================

def calculer_tva(montant_ht: float, taux: float = 0.20) -> float:
    """
    Calcule le montant TTC à partir du montant HT et du taux de TVA.

    Args:
        montant_ht: Montant hors taxe en euros.
        taux: Taux de TVA (par défaut 20%).

    Returns:
        Montant toutes taxes comprises.
    """
    return montant_ht * (1 + taux)


print("\n=== 5. Métadonnées des fonctions ===")
print(f"__name__       : {calculer_tva.__name__}")
print(f"__qualname__   : {calculer_tva.__qualname__}")
print(f"__module__     : {calculer_tva.__module__}")
print(f"__doc__        : {calculer_tva.__doc__!r}")
print(f"__annotations__: {calculer_tva.__annotations__}")
print(f"__defaults__   : {calculer_tva.__defaults__}")
print(f"id()           : {id(calculer_tva)}")  # Adresse mémoire de l'objet


# =============================================================================
# 6. Les fonctions ont des attributs personnalisés
# =============================================================================

def ma_fonction_avec_attributs() -> str:
    """Fonction avec attributs personnalisés."""
    return "résultat"

# On peut ajouter des attributs à une fonction (utilisé par functools.wraps)
ma_fonction_avec_attributs.version = "1.0.0"   # type: ignore[attr-defined]
ma_fonction_avec_attributs.auteur = "Alice"     # type: ignore[attr-defined]

print("\n=== 6. Attributs personnalisés ===")
print(f"version : {ma_fonction_avec_attributs.version}")  # type: ignore[attr-defined]
print(f"auteur  : {ma_fonction_avec_attributs.auteur}")   # type: ignore[attr-defined]


# =============================================================================
# 7. Higher-order functions : map, filter, sorted
# =============================================================================

nombres: list[int] = [1, -3, 5, -2, 8, -7, 4]

print("\n=== 7. Higher-order functions ===")

# map : applique une fonction à chaque élément
carres: list[int] = list(map(lambda x: x ** 2, nombres))
print(f"Carrés : {carres}")

# filter : conserve les éléments qui satisfont le prédicat
positifs: list[int] = list(filter(lambda x: x > 0, nombres))
print(f"Positifs : {positifs}")

# sorted : trie avec une clé personnalisée
par_valeur_absolue: list[int] = sorted(nombres, key=abs)
print(f"Triés par valeur absolue : {par_valeur_absolue}")

# Exemple avec une vraie fonction plutôt qu'une lambda
def est_pair(n: int) -> bool:
    """Retourne True si n est pair."""
    return n % 2 == 0

pairs: list[int] = list(filter(est_pair, nombres))
print(f"Pairs : {pairs}")


# =============================================================================
# 8. Démonstration finale : décorateur manuel (sans syntaxe @)
# =============================================================================

def logger_simple(func: Callable[..., Any]) -> Callable[..., Any]:
    """Décorateur simple : logue avant et après l'appel."""
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print(f"  [LOG] Avant {func.__name__}")
        resultat = func(*args, **kwargs)
        print(f"  [LOG] Après {func.__name__} → {resultat}")
        return resultat
    return wrapper


def dire_au_revoir(nom: str) -> str:
    """Retourne un message d'au revoir."""
    return f"Au revoir, {nom} !"


print("\n=== 8. Décorateur manuel ===")

# Application manuelle du décorateur (équivalent à @logger_simple)
dire_au_revoir_logue = logger_simple(dire_au_revoir)
dire_au_revoir_logue("Bob")

# Avec la syntaxe @, c'est exactement pareil :
@logger_simple
def dire_bonsoir(nom: str) -> str:
    """Retourne un message du soir."""
    return f"Bonne nuit, {nom} !"

dire_bonsoir("Charlie")


if __name__ == "__main__":
    print("\n✅ Tous les exemples ont été exécutés avec succès.")
    print("📌 Concept clé : En Python, les fonctions sont des objets.")
    print("   → On peut les passer, les retourner, les stocker.")
    print("   → C'est la base des décorateurs.")
