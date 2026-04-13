# Module 0.2 — Décorateurs et Métaclasses 🎨

> **Prérequis :** Module 0.1 (Fonctions avancées, closures, `*args`/`**kwargs`)
> **Durée estimée :** 3–4 heures
> **Niveau :** Intermédiaire

Les décorateurs sont au cœur de FastAPI. Chaque `@app.get("/")`, `@router.post("/users")` ou `@app.middleware("http")` est un décorateur. Comprendre leur mécanique interne vous permettra de lire et d'écrire du code FastAPI avec confiance.

---

## 📑 Table des matières

1. [Pourquoi les décorateurs ?](#1-pourquoi-les-décorateurs-)
2. [Les fonctions sont des objets](#2-les-fonctions-sont-des-objets)
3. [Décorateur simple](#3-décorateur-simple)
4. [functools.wraps](#4-functoolswraps)
5. [Décorateur avec arguments](#5-décorateur-avec-arguments)
6. [Décorateur de classe](#6-décorateur-de-classe)
7. [Décorateurs empilés](#7-décorateurs-empilés)
8. [Décorateurs async](#8-décorateurs-async)
9. [Métaclasses](#9-métaclasses)
10. [__init_subclass__](#10-__init_subclass__)
11. [Récapitulatif](#11-récapitulatif)
12. [Fichiers du module](#12-fichiers-du-module)

---

## 1. Pourquoi les décorateurs ? 🤔

Imaginez que vous devez **logger** toutes vos fonctions métier, **mesurer** leur temps d'exécution, et **valider** leurs arguments. Sans décorateurs, vous dupliquez le même code partout :

```python
# ❌ Sans décorateurs : code dupliqué partout
def creer_utilisateur(nom: str, email: str) -> dict:
    print(f"Appel de creer_utilisateur({nom}, {email})")  # logging copié-collé
    debut = time.time()                                    # timer copié-collé
    # ... logique métier ...
    resultat = {"nom": nom, "email": email}
    print(f"Durée: {time.time() - debut:.4f}s")           # timer copié-collé
    return resultat

def supprimer_utilisateur(user_id: int) -> bool:
    print(f"Appel de supprimer_utilisateur({user_id})")   # encore dupliqué !
    debut = time.time()
    # ... logique métier ...
    print(f"Durée: {time.time() - debut:.4f}s")
    return True
```

```python
# ✅ Avec décorateurs : séparation des préoccupations (Separation of Concerns)
@log_call
@timer
def creer_utilisateur(nom: str, email: str) -> dict:
    """Logique métier pure, sans bruit."""
    return {"nom": nom, "email": email}

@log_call
@timer
def supprimer_utilisateur(user_id: int) -> bool:
    return True
```

**Un décorateur est une fonction qui prend une fonction en entrée et retourne une nouvelle fonction enrichie.**

---

## 2. Les fonctions sont des objets 🧩

Pour comprendre les décorateurs, il faut d'abord comprendre que **les fonctions sont des objets de première classe** (*first-class objects*) en Python.

```python
from typing import Callable

# Les fonctions peuvent être assignées à des variables
def saluer(nom: str) -> str:
    """Salue une personne."""
    return f"Bonjour, {nom} !"

# Assigner à une variable
dire_bonjour: Callable[[str], str] = saluer
print(dire_bonjour("Alice"))  # "Bonjour, Alice !"

# Passer comme argument
def appliquer(func: Callable[[str], str], valeur: str) -> str:
    return func(valeur)

print(appliquer(saluer, "Bob"))  # "Bonjour, Bob !"

# Retourner depuis une fonction
def obtenir_salutation(formel: bool) -> Callable[[str], str]:
    def formel_saluer(nom: str) -> str:
        return f"Bonjour Monsieur/Madame {nom}."
    def informel_saluer(nom: str) -> str:
        return f"Salut {nom} !"
    return formel_saluer if formel else informel_saluer

# Stocker dans des structures de données
operations: dict[str, Callable[[int, int], int]] = {
    "add": lambda a, b: a + b,
    "sub": lambda a, b: a - b,
}

# Métadonnées des fonctions
print(saluer.__name__)   # "saluer"
print(saluer.__doc__)    # "Salue une personne."
```

> 📁 Voir `examples/functions_are_objects.py` pour des exemples complets.

---

## 3. Décorateur simple 🔧

Un décorateur suit toujours le **patron wrapper** :

```
décorateur(fonction_originale) → fonction_wrapper
```

```python
from typing import Callable, TypeVar, Any
from functools import wraps

F = TypeVar("F", bound=Callable[..., Any])

def log_call(func: F) -> F:
    """Décorateur qui logue chaque appel à la fonction décorée."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print(f"→ Appel de {func.__name__} avec args={args}, kwargs={kwargs}")
        resultat = func(*args, **kwargs)
        print(f"← {func.__name__} a retourné {resultat}")
        return resultat

    return wrapper  # type: ignore[return-value]


@log_call
def additionner(a: int, b: int) -> int:
    """Additionne deux entiers."""
    return a + b

# Équivalent à : additionner = log_call(additionner)
additionner(3, 4)
# → Appel de additionner avec args=(3, 4), kwargs={}
# ← additionner a retourné 7
```

### 🔍 Ce qui se passe en coulisses

```
@log_call          est exactement équivalent à :
def additionner:   additionner = log_call(additionner)
    ...
```

L'interpréteur Python :
1. Définit `additionner` normalement
2. Passe cette fonction à `log_call`
3. Remplace le nom `additionner` par ce que `log_call` retourne (le `wrapper`)

> 📁 Voir `examples/simple_decorator.py` pour des décorateurs `timer`, `validate_not_none`, `repeat`.

---

## 4. functools.wraps 🏷️

Sans `@wraps`, le décorateur **écrase** les métadonnées de la fonction originale.

```python
from functools import wraps
from typing import Callable, TypeVar, Any

F = TypeVar("F", bound=Callable[..., Any])

# ❌ SANS wraps
def mauvais_decorateur(func: F) -> F:
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        return func(*args, **kwargs)
    return wrapper  # type: ignore[return-value]

@mauvais_decorateur
def ma_fonction() -> None:
    """Ma belle docstring."""
    pass

print(ma_fonction.__name__)  # "wrapper"   ← MAUVAIS !
print(ma_fonction.__doc__)   # None        ← MAUVAIS !


# ✅ AVEC wraps
def bon_decorateur(func: F) -> F:
    @wraps(func)  # Copie __name__, __doc__, __annotations__, __module__, __qualname__
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        return func(*args, **kwargs)
    return wrapper  # type: ignore[return-value]

@bon_decorateur
def ma_fonction2() -> None:
    """Ma belle docstring."""
    pass

print(ma_fonction2.__name__)  # "ma_fonction2"       ← CORRECT
print(ma_fonction2.__doc__)   # "Ma belle docstring." ← CORRECT
```

> `@wraps` copie les attributs : `__name__`, `__qualname__`, `__doc__`, `__annotations__`, `__module__`, et stocke la fonction originale dans `__wrapped__`.

> 📁 Voir `examples/functools_wraps.py`.

---

## 5. Décorateur avec arguments 🎛️

Quand un décorateur a besoin de **paramètres de configuration**, on utilise **3 niveaux d'imbrication** :

```
fabrique_de_decorateur(config) → decorateur(func) → wrapper(*args, **kwargs)
```

```python
import time
from functools import wraps
from typing import Callable, TypeVar, Any

F = TypeVar("F", bound=Callable[..., Any])

# Niveau 1 : la fabrique reçoit les arguments de configuration
def retry(max_attempts: int = 3, delay: float = 1.0) -> Callable[[F], F]:
    """Fabrique de décorateur : retry(max_attempts=3, delay=1.0)."""

    # Niveau 2 : le décorateur reçoit la fonction à décorer
    def decorateur(func: F) -> F:

        # Niveau 3 : le wrapper est appelé à la place de func
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            derniere_exception: Exception | None = None
            for tentative in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    derniere_exception = e
                    print(f"Tentative {tentative}/{max_attempts} échouée : {e}")
                    if tentative < max_attempts:
                        time.sleep(delay)
            raise derniere_exception  # type: ignore[misc]

        return wrapper  # type: ignore[return-value]

    return decorateur


# Utilisation
@retry(max_attempts=3, delay=0.5)
def appel_api_instable() -> str:
    """Simule un appel API qui peut échouer."""
    import random
    if random.random() < 0.7:
        raise ConnectionError("Serveur indisponible")
    return "Succès !"
```

> 📁 Voir `examples/decorator_with_args.py` pour `cache_with_ttl` et `require_permission`.

---

## 6. Décorateur de classe 🏛️

On peut implémenter un décorateur avec une **classe** en définissant `__call__`. C'est utile quand le décorateur doit maintenir un **état interne**.

```python
from functools import wraps
from typing import Callable, Any, TypeVar

F = TypeVar("F", bound=Callable[..., Any])

class Compteur:
    """Décorateur-classe qui compte le nombre d'appels."""

    def __init__(self, func: Callable[..., Any]) -> None:
        wraps(func)(self)          # Copie les métadonnées
        self._func = func
        self.nb_appels: int = 0

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        self.nb_appels += 1
        print(f"Appel #{self.nb_appels} de {self._func.__name__}")
        return self._func(*args, **kwargs)

    def __get__(self, obj: object, objtype: type | None = None) -> Any:
        """Support du protocole descripteur (méthodes de classe)."""
        if obj is None:
            return self
        from functools import partial
        return partial(self.__call__, obj)


@Compteur
def traiter(donnee: str) -> str:
    return donnee.upper()

traiter("hello")  # Appel #1 de traiter
traiter("world")  # Appel #2 de traiter
print(traiter.nb_appels)  # 2
```

> 📁 Voir `examples/class_decorator.py` pour `Memoize` et `RateLimit`.

---

## 7. Décorateurs empilés 📚

On peut **empiler** plusieurs décorateurs. Ils s'appliquent de **bas en haut** lors de la définition, mais s'exécutent de **haut en bas** lors de l'appel.

```python
from typing import Any

@decorateur_A
@decorateur_B
@decorateur_C
def ma_fonction() -> Any:
    ...

# Équivalent à :
# ma_fonction = decorateur_A(decorateur_B(decorateur_C(ma_fonction)))
```

```
Définition (application) : C → B → A   (bas vers haut)
Appel (exécution)        : A → B → C   (haut vers bas)
```

**Exemple pratique :**

```python
@log_call        # 3ème appliqué, 1er exécuté lors de l'appel
@timer           # 2ème appliqué, 2ème exécuté lors de l'appel
@validate_input  # 1er appliqué, 3ème exécuté lors de l'appel
def calculer_prix(quantite: int, prix_unitaire: float) -> float:
    return quantite * prix_unitaire
```

> 📁 Voir `examples/stacked_decorators.py` pour des exemples détaillés.

---

## 8. Décorateurs async ⚡

Pour décorer des coroutines (`async def`), le wrapper doit aussi être `async` :

```python
import asyncio
import time
from functools import wraps
from typing import Callable, TypeVar, Any, Coroutine

# TypeVar pour les fonctions asynchrones
AsyncF = TypeVar("AsyncF", bound=Callable[..., Coroutine[Any, Any, Any]])

def async_timer(func: AsyncF) -> AsyncF:
    """Mesure le temps d'exécution d'une coroutine."""

    @wraps(func)
    async def wrapper(*args: Any, **kwargs: Any) -> Any:
        debut = time.perf_counter()
        resultat = await func(*args, **kwargs)
        duree = time.perf_counter() - debut
        print(f"{func.__name__} a pris {duree:.4f}s")
        return resultat

    return wrapper  # type: ignore[return-value]


@async_timer
async def fetch_data(url: str) -> dict[str, Any]:
    """Simule une requête HTTP asynchrone."""
    await asyncio.sleep(0.1)
    return {"url": url, "data": "..."}
```

### Décorateur universel (sync + async)

```python
import asyncio
import inspect
from functools import wraps
from typing import Callable, Any

def universel_log(func: Callable[..., Any]) -> Callable[..., Any]:
    """Fonctionne sur les fonctions sync ET async."""
    if inspect.iscoroutinefunction(func):
        @wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            print(f"[ASYNC] → {func.__name__}")
            return await func(*args, **kwargs)
        return async_wrapper
    else:
        @wraps(func)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            print(f"[SYNC] → {func.__name__}")
            return func(*args, **kwargs)
        return sync_wrapper
```

> 📁 Voir `examples/async_decorator.py` pour `async_retry`, `async_log` et plus.

---

## 9. Métaclasses 🔬

Une **métaclasse** est une classe dont les instances sont elles-mêmes des classes.

```
Objet normal  : Class(...)     → instance de la classe
Métaclasse    : MetaClass(...) → une nouvelle Classe
```

Par défaut, `type` est la métaclasse de toutes les classes Python.

### 9.1 type est une métaclasse

```python
# Ces deux définitions sont équivalentes :

class Animal:
    def __init__(self, nom: str) -> None:
        self.nom = nom

# Équivalent avec type() directement :
Animal2 = type("Animal2", (object,), {
    "__init__": lambda self, nom: setattr(self, "nom", nom)
})

print(type(Animal))   # <class 'type'>
print(type(int))      # <class 'type'>
print(type(type))     # <class 'type'> ← type est sa propre métaclasse !
```

### 9.2 Métaclasse personnalisée

```python
from typing import Any

class MaMetaclasse(type):
    """Métaclasse qui ajoute automatiquement une méthode 'describe'."""

    def __new__(
        mcs,
        name: str,
        bases: tuple[type, ...],
        namespace: dict[str, Any]
    ) -> "MaMetaclasse":
        # __new__ : appelé AVANT la création de la classe
        # C'est ici qu'on peut modifier le namespace
        namespace["describe"] = lambda self: f"Je suis {name}"
        cls = super().__new__(mcs, name, bases, namespace)
        return cls

    def __init__(
        cls,
        name: str,
        bases: tuple[type, ...],
        namespace: dict[str, Any]
    ) -> None:
        # __init__ : appelé APRÈS la création de la classe
        super().__init__(name, bases, namespace)
        print(f"Classe {name!r} créée avec {len(namespace)} attributs")


class MonModele(metaclass=MaMetaclasse):
    attribut: str = "valeur"

m = MonModele()
print(m.describe())  # "Je suis MonModele"
```

### 9.3 Singleton avec métaclasse

```python
from typing import Any

class SingletonMeta(type):
    """Métaclasse garantissant une seule instance par classe."""

    _instances: dict[type, Any] = {}

    def __call__(cls, *args: Any, **kwargs: Any) -> Any:
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]


class ConfigApp(metaclass=SingletonMeta):
    def __init__(self, chemin: str = "config.json") -> None:
        self.chemin = chemin

c1 = ConfigApp("a.json")
c2 = ConfigApp("b.json")
print(c1 is c2)  # True — même instance !
```

> 📁 Voir `examples/metaclasses_basics.py` pour des exemples complets, dont la `RegistryMeta`.

---

## 10. `__init_subclass__` ✨

`__init_subclass__` est une **alternative moderne aux métaclasses**, disponible depuis Python 3.6. Elle est plus simple et couvre 80% des cas d'usage.

```python
from typing import ClassVar

class Plugin:
    """Classe de base qui enregistre automatiquement ses sous-classes."""

    _registre: ClassVar[dict[str, type["Plugin"]]] = {}

    def __init_subclass__(cls, nom: str = "", **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        cle = nom or cls.__name__.lower()
        Plugin._registre[cle] = cls
        print(f"Plugin enregistré : {cle!r} → {cls.__name__}")

    @classmethod
    def obtenir(cls, nom: str) -> type["Plugin"] | None:
        return cls._registre.get(nom)


class PluginJSON(Plugin, nom="json"):
    def traiter(self, data: str) -> dict:
        import json
        return json.loads(data)

class PluginCSV(Plugin, nom="csv"):
    def traiter(self, data: str) -> list:
        return [ligne.split(",") for ligne in data.splitlines()]

# Plugin enregistré : 'json' → PluginJSON
# Plugin enregistré : 'csv' → PluginCSV

plugin_cls = Plugin.obtenir("json")
if plugin_cls:
    p = plugin_cls()
```

### Comparaison métaclasse vs `__init_subclass__`

```python
# Métaclasse (ancienne approche)
class MaMeta(type):
    def __new__(mcs, name, bases, namespace):
        # traitement...
        return super().__new__(mcs, name, bases, namespace)

class MaBase(metaclass=MaMeta): ...


# __init_subclass__ (approche moderne)
class MaBase:
    def __init_subclass__(cls, **kwargs):
        # traitement...
        super().__init_subclass__(**kwargs)
```

> 📁 Voir `examples/init_subclass.py` pour le système de plugins complet.

---

## 11. Récapitulatif 📊

| Concept | Usage principal | Complexité | Depuis |
|---|---|---|---|
| Décorateur simple | Wrapping, logging, timing | ⭐ | Python 2.4 |
| `@wraps` | Préserver les métadonnées | ⭐ | Python 2.5 |
| Décorateur avec args | Configuration du comportement | ⭐⭐ | Python 2.4 |
| Décorateur de classe | État interne, compteurs | ⭐⭐ | Python 2.4 |
| Décorateurs empilés | Combiner des comportements | ⭐⭐ | Python 2.4 |
| Décorateur async | Coroutines asyncio | ⭐⭐ | Python 3.5 |
| Métaclasses | Contrôle création de classe | ⭐⭐⭐ | Python 2 |
| `__init_subclass__` | Enregistrement sous-classes | ⭐⭐ | Python 3.6 |

### Quand utiliser quoi ?

```
Besoin de modifier le comportement d'une fonction ?
    → Décorateur simple (ou avec args si configurable)

Besoin d'un état interne dans le décorateur ?
    → Décorateur de classe

Besoin d'agir sur la création d'une sous-classe ?
    → __init_subclass__ (préféré)
    → Métaclasse (si __init_subclass__ ne suffit pas)

Besoin de contrôler la création de la classe elle-même ?
    → Métaclasse avec __new__
```

---

## 12. Fichiers du module 📁

```
module-0.2-decorateurs/
├── README.md                          ← Ce fichier
├── examples/
│   ├── functions_are_objects.py       ← Les fonctions comme objets
│   ├── simple_decorator.py            ← Décorateurs simples
│   ├── functools_wraps.py             ← Importance de @wraps
│   ├── decorator_with_args.py         ← Fabriques de décorateurs
│   ├── class_decorator.py             ← Décorateurs-classes
│   ├── stacked_decorators.py          ← Empilage de décorateurs
│   ├── async_decorator.py             ← Décorateurs async
│   ├── metaclasses_basics.py          ← Bases des métaclasses
│   └── init_subclass.py               ← __init_subclass__
├── exercises/
│   ├── exercice1.py                   ← @log_call, @validate_types, @singleton
│   ├── exercice2.py                   ← @validate_types, @cached_property
│   ├── exercice3.py                   ← Mini-routeur FastAPI
│   └── exercice4_challenge.py         ← Middleware Stack (challenge)
└── solutions/
    ├── exercice1_solution.py
    ├── exercice2_solution.py
    ├── exercice3_solution.py
    └── exercice4_solution.py
```

### Ordre de lecture recommandé

1. `functions_are_objects.py` — Les bases
2. `simple_decorator.py` — Premier décorateur
3. `functools_wraps.py` — Bonne pratique essentielle
4. `decorator_with_args.py` — Décorateurs configurables
5. `class_decorator.py` — Décorateurs avec état
6. `stacked_decorators.py` — Combiner les décorateurs
7. `async_decorator.py` — Pour le code async
8. `metaclasses_basics.py` — Avancé
9. `init_subclass.py` — Alternative moderne

---

## ➡️ Module suivant

**Module 0.3 — Protocoles, ABC et Génériques**

Dans le prochain module, vous apprendrez :
- Les classes abstraites (`ABC`, `@abstractmethod`)
- Les protocoles Python (`Protocol`) pour le duck typing structurel
- Les génériques (`Generic[T]`) pour du code réutilisable et type-safe
- Comment FastAPI utilise `Protocol` et `Generic` dans ses dépendances

---

*Ce module est une partie du cours [FastLearn — Python, FastAPI & MCP](../../README.md)*
