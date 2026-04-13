# 📚 Module 0.1 — Type Hints Avancés

## 🎯 Objectifs

- Maîtriser tous les constructeurs de `typing`
- Comprendre pourquoi FastAPI **dépend entièrement** des type hints
- Écrire du code Python 100% typé, lisible et maintenable

---

## 1. Rappel — Pourquoi typer ?

```python
# ❌ Sans types — mystère total
def process(data, config):
    return data

# ✅ Avec types — tout est clair
from typing import Optional
def process(data: list[str], config: dict[str, int]) -> Optional[str]:
    return data[0] if data else None
```

> 💡 FastAPI utilise les type hints pour :
> - Valider automatiquement les données entrantes
> - Générer la documentation OpenAPI
> - Sérialiser/désérialiser les réponses

---

## 2. Optional et Union

```python
from typing import Optional, Union

# Optional[X] == Union[X, None]
def get_user(user_id: int) -> Optional[str]:
    return "Alice" if user_id == 1 else None

# Union — plusieurs types possibles
def parse_id(value: Union[int, str]) -> int:
    return int(value)

# Python 3.10+ : syntaxe moderne
def parse_id_modern(value: int | str) -> int:
    return int(value)
```

---

## 3. Collections typées

```python
from typing import List, Dict, Tuple, Set, FrozenSet

# Python 3.9+ : on peut utiliser directement list[], dict[], etc.
def get_names() -> list[str]:
    return ["Alice", "Bob"]

def get_scores() -> dict[str, int]:
    return {"Alice": 95, "Bob": 87}

def get_point() -> tuple[int, int]:
    return (10, 20)

# Tuple de longueur variable
def get_items() -> tuple[str, ...]:
    return ("a", "b", "c")
```

---

## 4. Literal — Valeurs exactes

```python
from typing import Literal

# Restreindre à des valeurs précises
HttpMethod = Literal["GET", "POST", "PUT", "DELETE", "PATCH"]
Status = Literal["active", "inactive", "pending"]

def make_request(method: HttpMethod, url: str) -> dict[str, str]:
    return {"method": method, "url": url}

# ✅ OK
make_request("GET", "/users")
# ❌ Erreur mypy
# make_request("INVALID", "/users")
```

---

## 5. TypeVar et Generic — Classes génériques

```python
from typing import TypeVar, Generic

T = TypeVar("T")
K = TypeVar("K")
V = TypeVar("V")

class Stack(Generic[T]):
    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        self._items.append(item)

    def pop(self) -> T:
        return self._items.pop()

    def peek(self) -> T:
        return self._items[-1]

    def is_empty(self) -> bool:
        return len(self._items) == 0

# Utilisation
stack_int: Stack[int] = Stack()
stack_int.push(42)
value: int = stack_int.pop()  # type checker sait que c'est un int

stack_str: Stack[str] = Stack()
stack_str.push("hello")
```

---

## 6. Protocol — Duck typing structurel

```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class Drawable(Protocol):
    def draw(self) -> None: ...
    def get_color(self) -> str: ...

class Circle:
    def draw(self) -> None:
        print("Drawing circle")
    def get_color(self) -> str:
        return "red"

class Square:
    def draw(self) -> None:
        print("Drawing square")
    def get_color(self) -> str:
        return "blue"

def render(shape: Drawable) -> None:
    print(f"Color: {shape.get_color()}")
    shape.draw()

# ✅ Pas besoin d'hériter de Drawable !
render(Circle())
render(Square())

# Vérification runtime
print(isinstance(Circle(), Drawable))  # True
```

---

## 7. Annotated — Métadonnées sur les types

```python
from typing import Annotated
from dataclasses import dataclass

# Annotated[type, *métadonnées]
# FastAPI l'utilise massivement pour les validations

PositiveInt = Annotated[int, "must be positive"]
Email = Annotated[str, "must be valid email format"]

# Avec Pydantic (aperçu de ce qui vient)
# from pydantic import Field
# Age = Annotated[int, Field(ge=0, le=150)]
# Name = Annotated[str, Field(min_length=1, max_length=100)]

def create_user(
    name: Annotated[str, "user's full name"],
    age: Annotated[int, "user's age in years"]
) -> dict[str, str | int]:
    return {"name": name, "age": age}
```

---

## 8. TypeAlias — Nommer ses types

```python
from typing import TypeAlias

# Python 3.10+
UserId: TypeAlias = int
UserName: TypeAlias = str
UserData: TypeAlias = dict[str, str | int | list[str]]

# Rend le code plus lisible
def get_user(user_id: UserId) -> UserData:
    return {"id": user_id, "name": "Alice", "tags": ["admin"]}

# NewType — encore plus strict
from typing import NewType

UserId2 = NewType("UserId2", int)
user_id = UserId2(42)

# ✅ OK — UserId2 est un int sous le capot
print(user_id + 1)
```

---

## 9. TypedDict — Dictionnaires typés

```python
from typing import TypedDict

class UserDict(TypedDict):
    id: int
    name: str
    email: str

class UserDictOptional(TypedDict, total=False):
    id: int
    name: str
    email: str  # tous les champs sont optionnels

user: UserDict = {"id": 1, "name": "Alice", "email": "alice@example.com"}
```

---

## 10. Récapitulatif

| Constructeur | Usage | Exemple |
|-------------|-------|---------|
| `Optional[X]` | Valeur ou None | `Optional[str]` |
| `Union[X, Y]` | X ou Y | `Union[int, str]` |
| `Literal[...]` | Valeurs exactes | `Literal["GET", "POST"]` |
| `TypeVar` | Type générique | `T = TypeVar("T")` |
| `Generic[T]` | Classe générique | `class Stack(Generic[T])` |
| `Protocol` | Duck typing | `class Drawable(Protocol)` |
| `Annotated[X, ...]` | Type + métadonnées | `Annotated[int, Field(ge=0)]` |
| `TypeAlias` | Alias de type | `UserId: TypeAlias = int` |
| `TypedDict` | Dict typé | `class User(TypedDict)` |

---

## 📁 Fichiers du module

```
examples/
  basics.py              ← Optional, Union, collections
  optional_union.py      ← Optional et Union en détail
  collections_typed.py   ← List, Dict, Tuple, Set
  literal_type.py        ← Literal values
  generics.py            ← TypeVar et Generic
  protocol_type.py       ← Protocol et duck typing
  annotated_type.py      ← Annotated et métadonnées
  type_alias.py          ← TypeAlias et NewType

exercises/
  exercice1.py           ← Typage de fonctions
  exercice2.py           ← Repository Générique
  exercice3_challenge.py ← Système de notification typé

solutions/
  exercice1_solution.py
  exercice2_solution.py
  exercice3_solution.py
```

## ➡️ Module suivant

[Module 0.2 — Décorateurs & Métaclasses](../module-0.2-decorateurs/)
