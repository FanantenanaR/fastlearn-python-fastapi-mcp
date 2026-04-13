"""
Exercice 1 — Typage de fonctions

Objectif : Ajouter des type hints complets à des fonctions existantes.

Instructions :
1. Remplace tous les `# TODO: type hint` par des types corrects
2. Utilise Optional, Union, Literal quand approprié
3. Lance mypy pour vérifier : mypy exercice1.py

Durée estimée : 20 minutes
"""

# TODO: Importe les types nécessaires de typing


def calculate_discount(price, discount_percent, max_discount=None):
    # TODO: Ajouter les type hints
    # price: float
    # discount_percent: float (entre 0 et 100)
    # max_discount: Optional[float]
    # retour: float
    discount = price * discount_percent / 100
    if max_discount is not None:
        discount = min(discount, max_discount)
    return price - discount


def get_user_permission(role, resource):
    # TODO: Ajouter les type hints
    # role: Literal["admin", "moderator", "user", "guest"]
    # resource: str
    # retour: Literal["read", "write", "admin", "none"]
    permissions = {
        "admin": "admin",
        "moderator": "write",
        "user": "read",
        "guest": "none",
    }
    return permissions.get(role, "none")


def merge_configs(base_config, override_config):
    # TODO: Ajouter les type hints
    # base_config: dict[str, str | int | bool]
    # override_config: dict[str, str | int | bool]
    # retour: dict[str, str | int | bool]
    return {**base_config, **override_config}


def find_in_list(items, target):
    # TODO: Ajouter les type hints
    # items: list[str]
    # target: str
    # retour: Optional[int] (index ou None)
    try:
        return items.index(target)
    except ValueError:
        return None


def batch_process(items, processor, batch_size=10):
    # TODO: Ajouter les type hints (utilise TypeVar T)
    # items: list[T]
    # processor: Callable[[T], T]
    # batch_size: int
    # retour: list[T]
    results = []
    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        results.extend(processor(item) for item in batch)
    return results


# Tests — ne pas modifier
if __name__ == "__main__":
    # Test calculate_discount
    assert calculate_discount(100.0, 20.0) == 80.0
    assert calculate_discount(100.0, 20.0, max_discount=10.0) == 90.0
    print("✅ calculate_discount OK")

    # Test get_user_permission
    assert get_user_permission("admin", "users") == "admin"
    assert get_user_permission("guest", "users") == "none"
    print("✅ get_user_permission OK")

    # Test merge_configs
    base = {"debug": False, "timeout": 30}
    override = {"timeout": 60, "retries": 3}
    merged = merge_configs(base, override)
    assert merged["timeout"] == 60
    assert merged["debug"] is False
    print("✅ merge_configs OK")

    # Test find_in_list
    assert find_in_list(["a", "b", "c"], "b") == 1
    assert find_in_list(["a", "b", "c"], "z") is None
    print("✅ find_in_list OK")

    # Test batch_process
    result = batch_process([1, 2, 3, 4, 5], lambda x: x * 2, batch_size=2)
    assert result == [2, 4, 6, 8, 10]
    print("✅ batch_process OK")

    print("\n🎉 Tous les tests passent !")
