"""
Collections typées — list, dict, tuple, set
"""
from typing import FrozenSet


def get_names() -> list[str]:
    """Liste de noms."""
    return ["Alice", "Bob", "Charlie"]


def get_scores() -> dict[str, int]:
    """Dictionnaire nom → score."""
    return {"Alice": 95, "Bob": 87, "Charlie": 92}


def get_point_2d() -> tuple[int, int]:
    """Tuple de longueur fixe."""
    return (10, 20)


def get_rgb() -> tuple[int, int, int]:
    """Couleur RGB."""
    return (255, 128, 0)


def get_variable_tuple() -> tuple[str, ...]:
    """Tuple de longueur variable."""
    return ("a", "b", "c", "d")


def get_unique_tags() -> set[str]:
    """Ensemble de tags uniques."""
    return {"python", "fastapi", "mcp"}


def get_immutable_constants() -> FrozenSet[str]:
    """Constantes immuables."""
    return frozenset({"READ", "WRITE", "EXECUTE"})


# Nested types
def get_user_roles() -> dict[str, list[str]]:
    """Utilisateur → liste de rôles."""
    return {
        "alice": ["admin", "user"],
        "bob": ["user"],
    }


def get_matrix() -> list[list[int]]:
    """Matrice 2D."""
    return [[1, 2, 3], [4, 5, 6], [7, 8, 9]]


if __name__ == "__main__":
    print("Noms:", get_names())
    print("Scores:", get_scores())
    print("Point 2D:", get_point_2d())
    print("RGB:", get_rgb())
    print("Tuple variable:", get_variable_tuple())
    print("Tags:", get_unique_tags())
    print("Constantes:", get_immutable_constants())
    print("Rôles:", get_user_roles())
    print("Matrice:", get_matrix())
