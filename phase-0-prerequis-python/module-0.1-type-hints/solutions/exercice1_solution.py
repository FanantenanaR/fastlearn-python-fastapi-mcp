"""
Solution Exercice 1 — Typage de fonctions

Points clés :
- Optional[X] pour les valeurs qui peuvent être None
- Literal pour les valeurs exactes
- TypeVar pour les fonctions génériques
- Callable pour les fonctions passées en paramètre
"""
from typing import Callable, Literal, Optional, TypeVar


T = TypeVar("T")


def calculate_discount(
    price: float,
    discount_percent: float,
    max_discount: Optional[float] = None,
) -> float:
    """Calcule le prix après réduction.

    Args:
        price: Prix original
        discount_percent: Pourcentage de réduction (0-100)
        max_discount: Réduction maximale autorisée (optionnel)

    Returns:
        Prix après réduction
    """
    discount = price * discount_percent / 100
    if max_discount is not None:
        discount = min(discount, max_discount)
    return price - discount


def get_user_permission(
    role: Literal["admin", "moderator", "user", "guest"],
    resource: str,
) -> Literal["read", "write", "admin", "none"]:
    """Retourne la permission selon le rôle."""
    permissions: dict[str, Literal["read", "write", "admin", "none"]] = {
        "admin": "admin",
        "moderator": "write",
        "user": "read",
        "guest": "none",
    }
    return permissions.get(role, "none")


def merge_configs(
    base_config: dict[str, str | int | bool],
    override_config: dict[str, str | int | bool],
) -> dict[str, str | int | bool]:
    """Fusionne deux configurations."""
    return {**base_config, **override_config}


def find_in_list(items: list[str], target: str) -> Optional[int]:
    """Cherche un élément et retourne son index ou None."""
    try:
        return items.index(target)
    except ValueError:
        return None


def batch_process(
    items: list[T],
    processor: Callable[[T], T],
    batch_size: int = 10,
) -> list[T]:
    """Traite une liste par batches."""
    results: list[T] = []
    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        results.extend(processor(item) for item in batch)
    return results


if __name__ == "__main__":
    assert calculate_discount(100.0, 20.0) == 80.0
    assert calculate_discount(100.0, 20.0, max_discount=10.0) == 90.0
    print("✅ calculate_discount OK")

    assert get_user_permission("admin", "users") == "admin"
    assert get_user_permission("guest", "users") == "none"
    print("✅ get_user_permission OK")

    base = {"debug": False, "timeout": 30}
    override = {"timeout": 60, "retries": 3}
    merged = merge_configs(base, override)
    assert merged["timeout"] == 60
    assert merged["debug"] is False
    print("✅ merge_configs OK")

    assert find_in_list(["a", "b", "c"], "b") == 1
    assert find_in_list(["a", "b", "c"], "z") is None
    print("✅ find_in_list OK")

    result = batch_process([1, 2, 3, 4, 5], lambda x: x * 2, batch_size=2)
    assert result == [2, 4, 6, 8, 10]
    print("✅ batch_process OK")

    print("\n🎉 Solution exercice 1 validée !")
