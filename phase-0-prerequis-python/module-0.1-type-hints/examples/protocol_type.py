"""
Protocol — Duck typing structurel en Python
"""
from typing import Protocol, runtime_checkable


# Protocol basique
@runtime_checkable
class Drawable(Protocol):
    """Tout objet qui peut être dessiné."""

    def draw(self) -> None: ...
    def get_color(self) -> str: ...


@runtime_checkable
class Serializable(Protocol):
    """Tout objet qui peut être sérialisé."""

    def to_dict(self) -> dict[str, object]: ...

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "Serializable": ...


# Implémentations — pas besoin d'hériter !
class Circle:
    def __init__(self, radius: float, color: str) -> None:
        self.radius = radius
        self.color = color

    def draw(self) -> None:
        print(f"⭕ Cercle de rayon {self.radius}")

    def get_color(self) -> str:
        return self.color


class Square:
    def __init__(self, side: float, color: str) -> None:
        self.side = side
        self.color = color

    def draw(self) -> None:
        print(f"⬛ Carré de côté {self.side}")

    def get_color(self) -> str:
        return self.color


class Triangle:
    def __init__(self, base: float, height: float) -> None:
        self.base = base
        self.height = height

    def draw(self) -> None:
        print(f"🔺 Triangle base={self.base}, hauteur={self.height}")

    def get_color(self) -> str:
        return "black"


# Fonctions qui acceptent des Protocol
def render_all(shapes: list[Drawable]) -> None:
    """Dessine toutes les formes."""
    for shape in shapes:
        print(f"  Couleur: {shape.get_color()}")
        shape.draw()


def render_canvas(shapes: list[Drawable]) -> None:
    """Dessine un canvas."""
    print("=== Canvas ===")
    render_all(shapes)
    print("==============")


# Protocol avec méthodes de classe
class User:
    def __init__(self, name: str, age: int) -> None:
        self.name = name
        self.age = age

    def to_dict(self) -> dict[str, object]:
        return {"name": self.name, "age": self.age}

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "User":
        return cls(name=str(data["name"]), age=int(str(data["age"])))


if __name__ == "__main__":
    shapes: list[Drawable] = [
        Circle(5.0, "rouge"),
        Square(3.0, "bleu"),
        Triangle(4.0, 6.0),
    ]

    render_canvas(shapes)

    # Vérification runtime
    print(f"\nCircle est Drawable: {isinstance(Circle(1.0, 'red'), Drawable)}")
    print(f"int est Drawable: {isinstance(42, Drawable)}")

    # Sérialisation
    user = User("Alice", 30)
    user_dict = user.to_dict()
    print(f"\nUser sérialisé: {user_dict}")
    restored = User.from_dict(user_dict)
    print(f"User restauré: {restored.name}, {restored.age}")
