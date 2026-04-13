"""
Exemples de base — Type Hints Python
"""
from typing import Optional, Union


def greet(name: str) -> str:
    return f"Bonjour, {name}!"


def get_user(user_id: int) -> Optional[str]:
    """Retourne un nom ou None si non trouvé."""
    users: dict[int, str] = {1: "Alice", 2: "Bob"}
    return users.get(user_id)


def parse_value(value: Union[int, str]) -> str:
    """Convertit int ou str en str."""
    return str(value)


def process_items(items: list[str]) -> list[str]:
    """Retourne les items en majuscules."""
    return [item.upper() for item in items]


def get_config() -> dict[str, int]:
    """Retourne une configuration."""
    return {"timeout": 30, "retries": 3}


if __name__ == "__main__":
    print(greet("Alice"))
    print(get_user(1))
    print(get_user(99))
    print(parse_value(42))
    print(parse_value("hello"))
    print(process_items(["a", "b", "c"]))
    print(get_config())
