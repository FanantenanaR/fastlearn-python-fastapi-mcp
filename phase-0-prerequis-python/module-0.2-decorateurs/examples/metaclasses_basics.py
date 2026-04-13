"""
Bases des métaclasses Python.

Une métaclasse est la "classe d'une classe". Tout comme une classe
définit comment ses instances se comportent, une métaclasse définit
comment les classes se comportent.

  type(objet)   → retourne la classe de l'objet
  type(classe)  → retourne la métaclasse de la classe (souvent 'type')
"""

from typing import Any, ClassVar


# =============================================================================
# 1. type est la métaclasse par défaut
# =============================================================================

class Animal:
    """Classe normale — métaclasse implicite : type."""

    def __init__(self, nom: str, espece: str) -> None:
        self.nom = nom
        self.espece = espece

    def decrire(self) -> str:
        """Décrit l'animal."""
        return f"{self.nom} est un(e) {self.espece}"


print("=== 1. type est la métaclasse par défaut ===")
chat = Animal("Minou", "chat")
print(f"type(chat)   = {type(chat)}")    # <class '__main__.Animal'>
print(f"type(Animal) = {type(Animal)}")  # <class 'type'>
print(f"type(int)    = {type(int)}")     # <class 'type'>
print(f"type(type)   = {type(type)}")    # <class 'type'> — type est sa propre métaclasse !
print(f"isinstance(Animal, type) = {isinstance(Animal, type)}")  # True


# On peut créer une classe dynamiquement avec type() :
Chien = type(
    "Chien",                                    # nom de la classe
    (object,),                                  # classes parentes
    {                                           # namespace (attributs/méthodes)
        "espece": "canis lupus",
        "aboyer": lambda self: "Woof !",
    }
)

rex = Chien()  # type: ignore[call-arg]
print(f"\nChien créé dynamiquement : {rex.aboyer()}")  # type: ignore[attr-defined]
print(f"Espèce : {Chien.espece}")  # type: ignore[attr-defined]


# =============================================================================
# 2. Métaclasse personnalisée avec __new__ et __init__
# =============================================================================

print("\n=== 2. Métaclasse personnalisée ===")


class MetaValidation(type):
    """
    Métaclasse qui valide automatiquement que les classes ont une docstring
    et que toutes leurs méthodes publiques ont des annotations de type.
    """

    def __new__(
        mcs,
        name: str,
        bases: tuple[type, ...],
        namespace: dict[str, Any],
        **kwargs: Any
    ) -> "MetaValidation":
        """
        Appelé avant la création de la classe.

        C'est ici qu'on peut modifier le namespace avant que la classe
        soit réellement créée.
        """
        # Ignore les classes de base sans vraie logique
        if bases:
            # Vérifie que la classe a une docstring
            if not namespace.get("__doc__"):
                raise TypeError(
                    f"La classe {name!r} doit avoir une docstring."
                )

            # Vérifie que les méthodes publiques ont des annotations
            for attr_nom, attr_val in namespace.items():
                if (
                    callable(attr_val)
                    and not attr_nom.startswith("_")
                    and not getattr(attr_val, "__annotations__", None)
                ):
                    raise TypeError(
                        f"La méthode {name}.{attr_nom}() doit avoir "
                        f"des annotations de type."
                    )

        cls = super().__new__(mcs, name, bases, namespace)
        return cls

    def __init__(
        cls,
        name: str,
        bases: tuple[type, ...],
        namespace: dict[str, Any],
        **kwargs: Any
    ) -> None:
        """
        Appelé après la création de la classe.

        __new__ crée l'objet classe, __init__ l'initialise.
        """
        super().__init__(name, bases, namespace)
        print(f"  [META] Classe {name!r} créée avec {len(namespace)} attributs")


class ModeleBase(metaclass=MetaValidation):
    """Classe de base pour tous les modèles validés."""
    pass


class Utilisateur(ModeleBase):
    """Représente un utilisateur de l'application."""

    def __init__(self, nom: str, age: int) -> None:
        self.nom = nom
        self.age = age

    def est_majeur(self) -> bool:
        """Retourne True si l'utilisateur a 18 ans ou plus."""
        return self.age >= 18

    def saluer(self) -> str:
        """Retourne un message de salutation."""
        return f"Bonjour, je m'appelle {self.nom} !"


u = Utilisateur("Alice", 25)
print(f"\n  {u.saluer()}")
print(f"  Majeur : {u.est_majeur()}")

# Test : classe sans docstring doit lever TypeError
try:
    class SansDocstring(ModeleBase):
        pass  # ← Pas de docstring → TypeError attendue
except TypeError as e:
    print(f"\n  ✓ Erreur détectée : {e}")


# =============================================================================
# 3. Singleton avec métaclasse
# =============================================================================

print("\n=== 3. Singleton avec métaclasse ===")


class SingletonMeta(type):
    """
    Métaclasse qui garantit qu'une classe n'a qu'une seule instance.

    Le pattern Singleton est souvent nécessaire pour les ressources
    partagées : connexions BDD, configurations, caches globaux.
    """

    # Dictionnaire de classe stockant l'instance unique par classe
    _instances: ClassVar[dict[type, Any]] = {}

    def __call__(cls, *args: Any, **kwargs: Any) -> Any:
        """
        __call__ est invoqué quand on appelle la classe (ex: Config()).

        La métaclasse intercepte cet appel pour retourner toujours
        la même instance.
        """
        if cls not in SingletonMeta._instances:
            # Première instanciation : créer et stocker l'instance
            SingletonMeta._instances[cls] = super().__call__(*args, **kwargs)
        return SingletonMeta._instances[cls]


class ConfigurationApp(metaclass=SingletonMeta):
    """Configuration globale de l'application (singleton)."""

    def __init__(self, env: str = "production") -> None:
        self.env = env
        self.debug: bool = env != "production"
        self.base_url: str = "https://api.monapp.fr"

    def __repr__(self) -> str:
        return f"ConfigurationApp(env={self.env!r}, id={id(self)})"


class BaseDeDonnees(metaclass=SingletonMeta):
    """Connexion à la base de données (singleton)."""

    def __init__(self, url: str = "postgresql://localhost/mabd") -> None:
        self.url = url
        self.connectee: bool = True
        print(f"  [BDD] Connexion établie : {url!r}")

    def __repr__(self) -> str:
        return f"BaseDeDonnees(url={self.url!r}, id={id(self)})"


c1 = ConfigurationApp("development")
c2 = ConfigurationApp("staging")   # ignoré — c1 est déjà créé

print(f"c1 is c2 : {c1 is c2}")    # True
print(f"c1 : {c1}")
print(f"c2 : {c2}")                # Même id que c1

db1 = BaseDeDonnees("postgresql://prod-server/mabd")
db2 = BaseDeDonnees("postgresql://autre-server/mabd")  # ignoré
print(f"db1 is db2 : {db1 is db2}")   # True


# =============================================================================
# 4. Registry metaclass — enregistre automatiquement les sous-classes
# =============================================================================

print("\n=== 4. Métaclasse de registre ===")


class RegistryMeta(type):
    """
    Métaclasse qui enregistre automatiquement chaque sous-classe dans un registre.

    Permet d'implémenter le pattern "plugin" ou "strategy" sans que le code
    principal n'ait à connaître les implémentations.
    """

    def __new__(
        mcs,
        name: str,
        bases: tuple[type, ...],
        namespace: dict[str, Any],
        **kwargs: Any
    ) -> "RegistryMeta":
        cls = super().__new__(mcs, name, bases, namespace)

        # Initialise le registre sur la classe racine
        if not hasattr(cls, "_registre"):
            cls._registre: dict[str, type] = {}

        # Enregistre les sous-classes (pas la classe racine elle-même)
        if bases:
            alias = namespace.get("nom_alias", name.lower())
            cls._registre[alias] = cls
            print(f"  [REGISTRY] {alias!r} → {name}")

        return cls


class Serialiseur(metaclass=RegistryMeta):
    """Classe de base pour tous les sérialiseurs."""

    nom_alias: str = ""

    def serialiser(self, donnees: dict[str, Any]) -> str:
        """Sérialise un dictionnaire vers une chaîne."""
        raise NotImplementedError

    @classmethod
    def obtenir(cls, format_: str) -> "Serialiseur":
        """Instancie le sérialiseur correspondant au format."""
        if format_ not in cls._registre:
            formats = list(cls._registre.keys())
            raise ValueError(f"Format inconnu: {format_!r}. Disponibles: {formats}")
        return cls._registre[format_]()


class SerialiseurJSON(Serialiseur):
    """Sérialiseur JSON."""

    nom_alias = "json"

    def serialiser(self, donnees: dict[str, Any]) -> str:
        """Sérialise en JSON."""
        import json
        return json.dumps(donnees, ensure_ascii=False)


class SerialiseurCSV(Serialiseur):
    """Sérialiseur CSV (une seule ligne)."""

    nom_alias = "csv"

    def serialiser(self, donnees: dict[str, Any]) -> str:
        """Sérialise en CSV (clés,valeurs)."""
        cles = ",".join(str(k) for k in donnees.keys())
        valeurs = ",".join(str(v) for v in donnees.values())
        return f"{cles}\n{valeurs}"


donnees = {"nom": "Alice", "age": 30, "ville": "Paris"}

json_ser = Serialiseur.obtenir("json")
csv_ser = Serialiseur.obtenir("csv")

print(f"\n  JSON : {json_ser.serialiser(donnees)}")
print(f"  CSV  :\n    {csv_ser.serialiser(donnees)}")
print(f"\n  Registre complet : {list(Serialiseur._registre.keys())}")


if __name__ == "__main__":
    print("\n✅ Points clés sur les métaclasses :")
    print("  - type est la métaclasse de toutes les classes Python")
    print("  - __new__ crée la classe, __init__ l'initialise")
    print("  - Utilisez __init_subclass__ quand c'est possible (plus simple)")
    print("  - Métaclasses : Singleton, Registry, Validation de schéma")
