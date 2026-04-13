"""
Annotated — Attacher des métadonnées aux types
"""
from typing import Annotated, get_type_hints


# Annotated[type, *métadonnées]
# Les métadonnées peuvent être n'importe quoi


# Métadonnées simples (documentation)
PositiveInt = Annotated[int, "doit être positif"]
Email = Annotated[str, "doit être un email valide"]
Username = Annotated[str, "3-50 caractères, alphanumérique"]


# Métadonnées sous forme d'objet (plus puissant)
class Constraint:
    """Contrainte de validation."""

    def __init__(self, **kwargs: object) -> None:
        self.rules = kwargs

    def __repr__(self) -> str:
        return f"Constraint({self.rules})"


Age = Annotated[int, Constraint(ge=0, le=150)]
Score = Annotated[float, Constraint(ge=0.0, le=100.0)]
Name = Annotated[str, Constraint(min_length=1, max_length=100)]


def create_user(
    name: Annotated[str, "Nom complet de l'utilisateur"],
    age: Annotated[int, "Âge en années"],
    email: Annotated[str, "Adresse email"],
) -> dict[str, str | int]:
    """Crée un utilisateur."""
    return {"name": name, "age": age, "email": email}


# FastAPI utilise Annotated pour les paramètres
# Voici un aperçu de ce que ça donne :
class Query:
    """Simuler une annotation FastAPI Query."""

    def __init__(
        self,
        default: object = None,
        description: str = "",
        gt: float | None = None,
        ge: float | None = None,
    ) -> None:
        self.default = default
        self.description = description
        self.gt = gt
        self.ge = ge


# Dans FastAPI, ça ressemblerait à :
# def search_users(
#     q: Annotated[str | None, Query(description="Search query")] = None,
#     limit: Annotated[int, Query(ge=1, le=100)] = 10,
# ) -> list[dict]: ...

PageSize = Annotated[int, Query(default=10, ge=1, description="Taille de la page")]


if __name__ == "__main__":
    user = create_user("Alice Martin", 30, "alice@example.com")
    print(f"Utilisateur créé: {user}")

    # Accéder aux métadonnées
    hints = get_type_hints(create_user, include_extras=True)
    print(f"\nType hints de create_user:")
    for param, hint in hints.items():
        print(f"  {param}: {hint}")
