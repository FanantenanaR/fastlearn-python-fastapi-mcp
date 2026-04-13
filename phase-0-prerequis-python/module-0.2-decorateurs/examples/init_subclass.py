"""
__init_subclass__ — Alternative moderne aux métaclasses.

Disponible depuis Python 3.6, __init_subclass__ permet d'agir sur la
création des sous-classes sans la complexité des métaclasses.
Elle couvre environ 80% des cas d'usage des métaclasses de manière
plus simple et plus lisible.

Cas d'usage principaux :
  - Enregistrement automatique de sous-classes (plugins, strategies)
  - Validation de l'interface des sous-classes
  - Injection automatique d'attributs ou de méthodes
"""

from typing import Any, ClassVar, Callable
import inspect


# =============================================================================
# 1. Exemple de base — __init_subclass__ simple
# =============================================================================

print("=== 1. __init_subclass__ de base ===")


class Forme:
    """Classe de base pour les formes géométriques."""

    # Appelé automatiquement quand une sous-classe est définie
    def __init_subclass__(cls, couleur: str = "noir", **kwargs: Any) -> None:
        """
        Appelé lors de la définition de chaque sous-classe.

        Args:
            couleur: Couleur par défaut de la forme (passée comme kwarg de classe).
            **kwargs: Transmis à super().__init_subclass__() pour la chaîne d'héritage.
        """
        super().__init_subclass__(**kwargs)  # Important pour l'héritage multiple
        cls.couleur_defaut = couleur         # Injecte un attribut de classe
        print(f"  [FORME] Sous-classe {cls.__name__!r} créée (couleur: {couleur!r})")

    def aire(self) -> float:
        """Calcule l'aire de la forme."""
        raise NotImplementedError(f"{type(self).__name__} doit implémenter aire()")


class Cercle(Forme, couleur="rouge"):
    """Cercle défini par son rayon."""

    def __init__(self, rayon: float) -> None:
        self.rayon = rayon

    def aire(self) -> float:
        """Aire du cercle : π × r²."""
        import math
        return math.pi * self.rayon ** 2


class Rectangle(Forme, couleur="bleu"):
    """Rectangle défini par sa largeur et hauteur."""

    def __init__(self, largeur: float, hauteur: float) -> None:
        self.largeur = largeur
        self.hauteur = hauteur

    def aire(self) -> float:
        """Aire du rectangle : l × h."""
        return self.largeur * self.hauteur


c = Cercle(5.0)
r = Rectangle(4.0, 6.0)
print(f"\n  Cercle couleur défaut : {Cercle.couleur_defaut}")     # type: ignore[attr-defined]
print(f"  Rectangle couleur défaut : {Rectangle.couleur_defaut}")  # type: ignore[attr-defined]
print(f"  Aire du cercle : {c.aire():.2f}")
print(f"  Aire du rectangle : {r.aire():.2f}")


# =============================================================================
# 2. Système de plugins avec __init_subclass__
# =============================================================================

print("\n=== 2. Système de plugins ===")


class Plugin:
    """
    Classe de base pour un système de plugins extensible.

    Les sous-classes sont automatiquement enregistrées dans le registre
    dès leur définition. C'est exactement le pattern utilisé par
    des frameworks comme Django (modèles) ou FastAPI (dépendances).
    """

    _registre: ClassVar[dict[str, type["Plugin"]]] = {}

    def __init_subclass__(cls, nom: str = "", **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)

        # Utilise le nom fourni ou le nom de classe en minuscules
        cle = nom if nom else cls.__name__.lower()

        if cle in Plugin._registre:
            raise ValueError(
                f"Un plugin avec le nom {cle!r} est déjà enregistré : "
                f"{Plugin._registre[cle].__name__}"
            )

        Plugin._registre[cle] = cls
        print(f"  [PLUGIN] Enregistré : {cle!r} → {cls.__name__}")

    def traiter(self, donnees: str) -> Any:
        """Traite les données dans le format du plugin."""
        raise NotImplementedError

    @classmethod
    def charger(cls, nom: str) -> "Plugin":
        """Instancie le plugin par son nom."""
        if nom not in cls._registre:
            disponibles = list(cls._registre.keys())
            raise ValueError(
                f"Plugin {nom!r} inconnu. Disponibles : {disponibles}"
            )
        return cls._registre[nom]()

    @classmethod
    def lister(cls) -> list[str]:
        """Retourne la liste des plugins disponibles."""
        return list(cls._registre.keys())


class PluginJSON(Plugin, nom="json"):
    """Plugin de sérialisation JSON."""

    def traiter(self, donnees: str) -> dict[str, Any]:
        """Parse une chaîne JSON."""
        import json
        return json.loads(donnees)


class PluginCSV(Plugin, nom="csv"):
    """Plugin de parsing CSV."""

    def traiter(self, donnees: str) -> list[list[str]]:
        """Parse des données CSV."""
        return [ligne.split(",") for ligne in donnees.strip().splitlines()]


class PluginXML(Plugin, nom="xml"):
    """Plugin de parsing XML (simplifié)."""

    def traiter(self, donnees: str) -> dict[str, str]:
        """Extrait les balises XML (implémentation simplifiée)."""
        import re
        pattern = r"<(\w+)>(.*?)</\1>"
        return dict(re.findall(pattern, donnees))


print(f"\n  Plugins disponibles : {Plugin.lister()}")

json_plugin = Plugin.charger("json")
csv_plugin = Plugin.charger("csv")

print(f"  JSON : {json_plugin.traiter('{\"nom\": \"Alice\"}')}")
print(f"  CSV  : {csv_plugin.traiter('a,b,c\n1,2,3')}")


# =============================================================================
# 3. Validation avec __init_subclass__
# =============================================================================

print("\n=== 3. Validation des sous-classes ===")


class Endpoint:
    """
    Classe de base pour les endpoints d'une API REST.

    Valide automatiquement que chaque sous-classe :
    - Définit un chemin (path)
    - Définit une méthode HTTP (method)
    - Implémente la méthode handle()
    """

    _endpoints: ClassVar[list[dict[str, Any]]] = []

    chemin: str = ""
    methode: str = ""

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)

        # Validation : chemin obligatoire
        if not cls.chemin:
            raise TypeError(
                f"{cls.__name__} doit définir un attribut de classe 'chemin'"
            )

        # Validation : méthode HTTP obligatoire
        methodes_valides = {"GET", "POST", "PUT", "DELETE", "PATCH"}
        if cls.methode.upper() not in methodes_valides:
            raise TypeError(
                f"{cls.__name__}.methode doit être l'une de : {methodes_valides}"
            )

        # Validation : méthode handle() obligatoire
        if "handle" not in cls.__dict__:
            raise TypeError(
                f"{cls.__name__} doit implémenter la méthode handle()"
            )

        # Enregistrement automatique
        Endpoint._endpoints.append({
            "chemin": cls.chemin,
            "methode": cls.methode.upper(),
            "handler": cls.__name__,
        })
        print(f"  [ENDPOINT] {cls.methode.upper()} {cls.chemin} → {cls.__name__}")

    def handle(self, request: dict[str, Any]) -> dict[str, Any]:
        """Traite la requête et retourne une réponse."""
        raise NotImplementedError

    @classmethod
    def routes(cls) -> list[dict[str, Any]]:
        """Retourne toutes les routes enregistrées."""
        return cls._endpoints


class ObtenirUtilisateur(Endpoint):
    """Endpoint GET /utilisateurs/{id}."""

    chemin = "/utilisateurs/{id}"
    methode = "GET"

    def handle(self, request: dict[str, Any]) -> dict[str, Any]:
        """Retourne les données d'un utilisateur."""
        user_id = request.get("path_params", {}).get("id", 0)
        return {"id": user_id, "nom": "Alice"}


class CreerUtilisateur(Endpoint):
    """Endpoint POST /utilisateurs."""

    chemin = "/utilisateurs"
    methode = "POST"

    def handle(self, request: dict[str, Any]) -> dict[str, Any]:
        """Crée un nouvel utilisateur."""
        body = request.get("body", {})
        return {"id": 42, **body, "cree": True}


print(f"\n  Routes enregistrées :")
for route in Endpoint.routes():
    print(f"    {route['methode']} {route['chemin']} → {route['handler']}")

# Test d'un endpoint invalide
try:
    class EndpointSansChemin(Endpoint):
        """Endpoint sans chemin défini."""
        methode = "GET"
        def handle(self, request: dict[str, Any]) -> dict[str, Any]:
            return {}
except TypeError as e:
    print(f"\n  ✓ Erreur détectée : {e}")


# =============================================================================
# 4. Patterns similaires dans FastAPI
# =============================================================================

print("\n=== 4. Patterns similaires dans FastAPI ===")

# FastAPI utilise __init_subclass__ (via Pydantic) pour enregistrer les modèles
# et valider leur structure. Voici une simulation simplifiée :


class ChampsRequis:
    """
    Classe de base qui vérifie que les sous-classes définissent
    tous les champs annotés sans valeur par défaut.

    Simule le comportement de validation de Pydantic/BaseModel.
    """

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)

        # Collecte les annotations de toute la hiérarchie
        annotations: dict[str, Any] = {}
        for klass in reversed(cls.__mro__):
            annotations.update(getattr(klass, "__annotations__", {}))

        # Vérifie que les champs sans défaut sont bien annotés
        champs_sans_defaut: list[str] = []
        for champ, type_annote in annotations.items():
            if champ.startswith("_"):
                continue
            if not hasattr(cls, champ):
                champs_sans_defaut.append(champ)

        print(
            f"  [MODEL] {cls.__name__} — "
            f"champs requis : {champs_sans_defaut}"
        )
        # Stocke les champs requis sur la classe
        cls._champs_requis = champs_sans_defaut  # type: ignore[attr-defined]

    def __init__(self, **kwargs: Any) -> None:
        champs_requis: list[str] = getattr(self, "_champs_requis", [])
        for champ in champs_requis:
            if champ not in kwargs:
                raise ValueError(
                    f"{type(self).__name__} : le champ {champ!r} est requis"
                )
            setattr(self, champ, kwargs[champ])


class UtilisateurModel(ChampsRequis):
    """Modèle utilisateur avec champs requis."""
    nom: str
    email: str
    age: int


class ProduitModel(ChampsRequis):
    """Modèle produit avec champs requis."""
    titre: str
    prix: float


# Test avec champs valides
u = UtilisateurModel(nom="Alice", email="alice@example.com", age=30)
print(f"\n  Utilisateur créé : nom={u.nom}, email={u.email}")

# Test avec champ manquant
try:
    UtilisateurModel(nom="Bob")
except ValueError as e:
    print(f"  ✓ Erreur : {e}")


if __name__ == "__main__":
    print("\n✅ __init_subclass__ vs Métaclasses :")
    print("  - Plus simple à lire et à écrire")
    print("  - Pas de conflit avec les métaclasses existantes")
    print("  - Parfait pour l'enregistrement de plugins")
    print("  - Parfait pour la validation d'interface")
    print("  - Utilisé par Pydantic, Django, SQLAlchemy")
