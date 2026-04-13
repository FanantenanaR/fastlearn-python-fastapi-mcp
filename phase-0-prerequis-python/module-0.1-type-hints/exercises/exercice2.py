"""
Exercice 2 — Repository Générique

Objectif : Implémenter un repository générique typé.

Instructions :
1. Complète la classe GenericRepository[T] avec les bons types
2. Implémente les méthodes avec les type hints corrects
3. Crée des repositories spécialisés pour User et Product
4. Assure-toi que mypy ne signale aucune erreur

Durée estimée : 30 minutes
"""
from dataclasses import dataclass, field
from typing import Generic, Optional, Protocol, TypeVar


# TODO: Définir un Protocol pour les entités
# Une entité doit avoir un champ `id` de type int
class Entity(Protocol):
    id: int  # TODO: compléter


T = TypeVar("T")  # TODO: contraindre T à Entity


class GenericRepository(Generic[T]):
    """Repository générique en mémoire."""

    def __init__(self) -> None:
        self._storage: dict[int, T] = {}
        self._next_id: int = 1

    def create(self, entity: T) -> T:
        """TODO: Sauvegarde l'entité et assigne un ID."""
        # Hint: entity.id = self._next_id puis stocker
        raise NotImplementedError

    def get_by_id(self, entity_id: int) -> Optional[T]:
        """TODO: Retourne l'entité ou None."""
        raise NotImplementedError

    def get_all(self) -> list[T]:
        """TODO: Retourne toutes les entités."""
        raise NotImplementedError

    def update(self, entity: T) -> Optional[T]:
        """TODO: Met à jour l'entité si elle existe."""
        raise NotImplementedError

    def delete(self, entity_id: int) -> bool:
        """TODO: Supprime et retourne True si trouvé."""
        raise NotImplementedError

    def count(self) -> int:
        """TODO: Retourne le nombre d'entités."""
        raise NotImplementedError

    def exists(self, entity_id: int) -> bool:
        """TODO: Vérifie si l'entité existe."""
        raise NotImplementedError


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


# TODO: Créer des repositories typés
UserRepository = GenericRepository  # TODO: Typer correctement
ProductRepository = GenericRepository  # TODO: Typer correctement


# Tests — ne pas modifier
if __name__ == "__main__":
    # Test avec User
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

    # Test avec Product
    product_repo: GenericRepository[Product] = GenericRepository()
    widget = product_repo.create(Product(name="Widget", price=9.99))
    gadget = product_repo.create(Product(name="Gadget", price=29.99))

    assert product_repo.count() == 2
    found_product = product_repo.get_by_id(widget.id)
    assert found_product is not None
    assert found_product.price == 9.99
    print(f"✅ Product repo OK: {found_product.name}")

    print("\n🎉 Tous les tests passent !")
