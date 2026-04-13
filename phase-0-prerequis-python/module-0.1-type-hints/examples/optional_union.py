"""
Optional et Union — Type Hints avancés
"""
from typing import Optional, Union


# Optional[X] est équivalent à Union[X, None]
def find_user_by_email(email: str) -> Optional[dict[str, str]]:
    """Recherche un utilisateur par email."""
    database: dict[str, dict[str, str]] = {
        "alice@example.com": {"name": "Alice", "role": "admin"},
        "bob@example.com": {"name": "Bob", "role": "user"},
    }
    return database.get(email)


# Union — plusieurs types possibles
def format_id(user_id: Union[int, str]) -> str:
    """Formate un ID (int ou str) en str."""
    if isinstance(user_id, int):
        return f"ID-{user_id:05d}"
    return f"ID-{user_id}"


# Python 3.10+ : syntaxe avec |
def process(data: int | str | None) -> str:
    """Traite différents types de données."""
    if data is None:
        return "aucune donnée"
    return str(data)


# Pattern guard avec Optional
def get_username(user: Optional[dict[str, str]]) -> str:
    """Extrait le nom ou retourne 'Inconnu'."""
    if user is None:
        return "Inconnu"
    return user.get("name", "Inconnu")


if __name__ == "__main__":
    user = find_user_by_email("alice@example.com")
    print(f"Utilisateur trouvé : {get_username(user)}")

    missing = find_user_by_email("unknown@example.com")
    print(f"Utilisateur manquant : {get_username(missing)}")

    print(format_id(42))
    print(format_id("ABC123"))
    print(process(None))
    print(process(100))
