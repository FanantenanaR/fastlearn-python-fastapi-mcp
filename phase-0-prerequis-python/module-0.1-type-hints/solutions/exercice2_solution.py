"""
Solution Exercice 2 — Repository Générique

Points clés :
- Protocol pour définir une interface sans héritage
- TypeVar contraint à un Protocol
- Generic[T] pour les classes paramétrées
- Dataclass avec id=0 comme valeur par défaut
"""
from dataclasses import dataclass, field
from typing import Generic, Optional, Protocol, TypeVar


class HasId(Protocol):
    """Toute entité doit avoir un champ id mutable."""
    id: int


T = TypeVar("T", bound=HasId)


class GenericRepository(Generic[T]):
    """Repository générique entièrement typé."""

    def __init__(self) -> None:
        self._storage: dict[int, T] = {}
        self._next_id: int = 1

    def create(self, entity: T) -> T:
        """Sauvegarde l'entité et assigne un ID auto-incrémenté."""
        entity.id = self._next_id
        self._storage[self._next_id] = entity
        self._next_id += 1
        return entity

    def get_by_id(self, entity_id: int) -> Optional[T]:
        """Retourne l'entité ou None si non trouvée."""
        return self._storage.get(entity_id)

    def get_all(self) -> list[T]:
        """Retourne toutes les entités sous forme de liste."""
        return list(self._storage.values())

    def update(self, entity: T) -> Optional[T]:
        """Met à jour l'entité si elle existe."""
        if entity.id not in self._storage:
            return None
        self._storage[entity.id] = entity
        return entity

    def delete(self, entity_id: int) -> bool:
        """Supprime l'entité. Retourne True si elle existait."""
        if entity_id in self._storage:
            del self._storage[entity_id]
            return True
        return False

    def count(self) -> int:
        """Retourne le nombre total d'entités."""
        return len(self._storage)

    def exists(self, entity_id: int) -> bool:
        """Vérifie l'existence d'une entité par son ID."""
        return entity_id in self._storage


@dataclass
class User:
    name: str
    email: str
    id: int = field(default=0)


@dataclass
class Product:
    name: str
    price: float
    id: int = field(default=0)


UserRepository = GenericRepository[User]
ProductRepository = GenericRepository[Product]


if __name__ == "__main__":
    user_repo: GenericRepository[User] = GenericRepository()

    alice = user_repo.create(User(name="Alice", email="alice@example.com"))
    bob = user_repo.create(User(name="Bob", email="bob@example.com"))

    assert user_repo.count() == 2
    print(f"✅ count OK: {user_repo.count()}")

    found = user_repo.get_by_id(alice.id)
    assert found is not None
    assert found.name == "Alice"
    print(f"✅ get_by_id OK: {found.name}")

    all_users = user_repo.get_all()
    assert len(all_users) == 2
    print(f"✅ get_all OK: {[u.name for u in all_users]}")

    assert user_repo.exists(alice.id)
    assert not user_repo.exists(999)
    print("✅ exists OK")

    deleted = user_repo.delete(bob.id)
    assert deleted
    assert user_repo.count() == 1
    print("✅ delete OK")

    product_repo: GenericRepository[Product] = GenericRepository()
    widget = product_repo.create(Product(name="Widget", price=9.99))

    assert product_repo.count() == 2 or product_repo.count() == 1
    found_product = product_repo.get_by_id(widget.id)
    assert found_product is not None
    assert found_product.price == 9.99
    print(f"✅ Product repo OK: {found_product.name}")

    print("\n🎉 Solution exercice 2 validée !")
