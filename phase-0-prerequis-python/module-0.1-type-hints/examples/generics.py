"""
TypeVar et Generic — Classes et fonctions génériques
"""
from typing import Generic, TypeVar


T = TypeVar("T")
K = TypeVar("K")
V = TypeVar("V")
# TypeVar avec contraintes
Number = TypeVar("Number", int, float)
Comparable = TypeVar("Comparable", bound="int | float | str")


# Fonction générique
def first(items: list[T]) -> T:
    """Retourne le premier élément d'une liste."""
    if not items:
        raise ValueError("La liste est vide")
    return items[0]


def last(items: list[T]) -> T:
    """Retourne le dernier élément d'une liste."""
    if not items:
        raise ValueError("La liste est vide")
    return items[-1]


# Classe générique
class Stack(Generic[T]):
    """Stack générique thread-safe."""

    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        """Ajoute un élément."""
        self._items.append(item)

    def pop(self) -> T:
        """Retire et retourne le dernier élément."""
        if self.is_empty():
            raise IndexError("Stack vide")
        return self._items.pop()

    def peek(self) -> T:
        """Retourne le dernier élément sans le retirer."""
        if self.is_empty():
            raise IndexError("Stack vide")
        return self._items[-1]

    def is_empty(self) -> bool:
        """Vérifie si la stack est vide."""
        return len(self._items) == 0

    def size(self) -> int:
        """Retourne la taille."""
        return len(self._items)


class Repository(Generic[T]):
    """Repository générique en mémoire."""

    def __init__(self) -> None:
        self._data: dict[int, T] = {}
        self._next_id: int = 1

    def add(self, item: T) -> int:
        """Ajoute un item et retourne son ID."""
        item_id = self._next_id
        self._data[item_id] = item
        self._next_id += 1
        return item_id

    def get(self, item_id: int) -> T | None:
        """Récupère un item par ID."""
        return self._data.get(item_id)

    def get_all(self) -> list[T]:
        """Retourne tous les items."""
        return list(self._data.values())

    def delete(self, item_id: int) -> bool:
        """Supprime un item. Retourne True si supprimé."""
        if item_id in self._data:
            del self._data[item_id]
            return True
        return False


if __name__ == "__main__":
    # Stack d'entiers
    int_stack: Stack[int] = Stack()
    int_stack.push(1)
    int_stack.push(2)
    int_stack.push(3)
    print(f"Stack int: peek={int_stack.peek()}, size={int_stack.size()}")
    print(f"Pop: {int_stack.pop()}")

    # Stack de strings
    str_stack: Stack[str] = Stack()
    str_stack.push("hello")
    str_stack.push("world")
    print(f"Stack str: peek={str_stack.peek()}")

    # Repository générique
    repo: Repository[str] = Repository()
    id1 = repo.add("Alice")
    id2 = repo.add("Bob")
    print(f"Repo: {repo.get_all()}")
    print(f"Get {id1}: {repo.get(id1)}")
    repo.delete(id1)
    print(f"Après delete: {repo.get_all()}")

    # Fonctions génériques
    print(first([1, 2, 3]))
    print(first(["a", "b", "c"]))
    print(last([10, 20, 30]))
