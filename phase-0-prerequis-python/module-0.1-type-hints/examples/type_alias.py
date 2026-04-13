"""
TypeAlias et NewType — Nommer et distinguer les types
"""
from typing import NewType, TypeAlias


# TypeAlias — juste un alias (même type sous le capot)
UserId: TypeAlias = int
UserName: TypeAlias = str
UserData: TypeAlias = dict[str, str | int | list[str]]
Matrix: TypeAlias = list[list[float]]
HttpHeaders: TypeAlias = dict[str, str]

# Usage
def get_user(user_id: UserId) -> UserData:
    """Récupère les données d'un utilisateur."""
    return {
        "id": user_id,
        "name": "Alice",
        "tags": ["admin", "moderator"],
    }


def transpose(matrix: Matrix) -> Matrix:
    """Transpose une matrice."""
    if not matrix:
        return []
    rows = len(matrix)
    cols = len(matrix[0])
    return [[matrix[r][c] for r in range(rows)] for c in range(cols)]


# NewType — Type distinct (vérifié statiquement mais pas à runtime)
UserId2 = NewType("UserId2", int)
OrderId = NewType("OrderId", int)
ProductId = NewType("ProductId", int)

# Avantage : évite de confondre des IDs de types différents
def get_order(order_id: OrderId) -> dict[str, object]:
    return {"order_id": order_id, "status": "pending"}


def get_product(product_id: ProductId) -> dict[str, object]:
    return {"product_id": product_id, "name": "Widget"}


# ✅ Correct
user = get_user(UserId(42))
order = get_order(OrderId(100))
product = get_product(ProductId(200))


# Alias de types complexes
JsonValue: TypeAlias = str | int | float | bool | None


if __name__ == "__main__":
    user_data = get_user(UserId(1))
    print(f"User: {user_data}")

    m: Matrix = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]
    print(f"Original: {m}")
    print(f"Transposée: {transpose(m)}")

    print(f"\nOrder: {get_order(OrderId(100))}")
    print(f"Product: {get_product(ProductId(200))}")
