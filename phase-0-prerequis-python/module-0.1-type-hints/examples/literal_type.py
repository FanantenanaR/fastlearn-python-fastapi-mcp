"""
Literal — Valeurs exactes autorisées
"""
from typing import Literal


# Définir des types avec valeurs exactes
HttpMethod = Literal["GET", "POST", "PUT", "DELETE", "PATCH"]
UserRole = Literal["admin", "moderator", "user", "guest"]
SortOrder = Literal["asc", "desc"]
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


def make_request(method: HttpMethod, url: str) -> dict[str, str]:
    """Effectue une requête HTTP."""
    return {"method": method, "url": url, "status": "ok"}


def get_users(
    role: UserRole,
    sort: SortOrder = "asc",
) -> list[dict[str, str]]:
    """Récupère les utilisateurs filtrés."""
    return [
        {"name": "Alice", "role": role},
        {"name": "Bob", "role": role},
    ]


def log(level: LogLevel, message: str) -> None:
    """Log un message avec un niveau."""
    print(f"[{level}] {message}")


# Literal dans des unions
Status = Literal["active", "inactive", "pending", "banned"]


def update_user_status(
    user_id: int,
    status: Status,
) -> dict[str, str | int]:
    """Met à jour le statut d'un utilisateur."""
    return {"user_id": user_id, "new_status": status}


if __name__ == "__main__":
    result = make_request("GET", "/api/users")
    print(result)

    users = get_users("admin", "desc")
    print(users)

    log("INFO", "Application démarrée")
    log("ERROR", "Connexion échouée")

    update = update_user_status(42, "active")
    print(update)
