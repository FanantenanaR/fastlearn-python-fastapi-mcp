"""
Solution — Exercice 2 : @validate_types avancé et @cached_property.

Commentaires détaillés sur chaque décision de conception.
"""

import functools
import inspect
from typing import Callable, TypeVar, ParamSpec, Any, get_type_hints, get_origin, get_args, Union
import types

P = ParamSpec("P")
R = TypeVar("R")


# =============================================================================
# Décorateur 1 : @validate_types (version avancée)
# =============================================================================

def validate_types(func: Callable[P, R]) -> Callable[P, R]:
    """
    Décorateur avancé de validation des types.

    Améliorations par rapport à la version basique (exercice 1) :
    1. get_type_hints() résout les forward references (annotations entre guillemets)
    2. inspect.signature().bind() gère correctement les args positionnels et nommés
    3. apply_defaults() inclut les valeurs par défaut pour une validation complète
    4. Gestion des types Union (int | str → isinstance(val, (int, str)))
    5. Message d'erreur précis avec nom de fonction, nom de paramètre, types

    Design decisions :
    - On calcule la signature et les hints UNE FOIS lors de la décoration,
      pas à chaque appel, pour de meilleures performances.
    - On utilise get_type_hints() plutôt que __annotations__ directement
      car get_type_hints() résout les chaînes entre guillemets.
    - La gestion des Union utilise get_origin/get_args pour être compatible
      avec les syntaxes int | str (Python 3.10+) et Union[int, str].
    """
    # Calculé une seule fois lors de la décoration
    sig = inspect.signature(func)

    # get_type_hints résout les forward references et les __future__.annotations
    try:
        hints = get_type_hints(func)
    except Exception:
        # Si get_type_hints échoue (ex: forward ref non résolue), on utilise __annotations__
        hints = func.__annotations__.copy()

    def _verifier_isinstance(valeur: Any, type_hint: Any) -> bool:
        """
        Vérifie isinstance en gérant les types Union et les types génériques.

        Gère :
        - int, str, float, etc. → isinstance classique
        - Union[int, str] et int | str → isinstance avec tuple
        - list[int], dict[str, int] → vérifie seulement le type de base
        """
        origine = get_origin(type_hint)

        # int | str → Union en Python 3.10+ → types.UnionType
        if origine is Union or isinstance(type_hint, types.UnionType):
            args = get_args(type_hint)
            # Filtre None des args pour les Optional
            types_concrets = tuple(t for t in args if t is not type(None))
            if type(None) in args and valeur is None:
                return True
            return isinstance(valeur, types_concrets)

        # Pour les génériques (list[int], dict[str, Any]), vérifie seulement le type de base
        if origine is not None:
            return isinstance(valeur, origine)

        # Type simple : int, str, float, etc.
        if isinstance(type_hint, type):
            return isinstance(valeur, type_hint)

        # Type qu'on ne sait pas gérer → on ne valide pas
        return True

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        # Lie les arguments à leurs noms de paramètres
        try:
            bound = sig.bind(*args, **kwargs)
        except TypeError as exc:
            # Laisse passer les erreurs de liaison (arguments manquants, etc.)
            raise TypeError(f"{func.__name__}(): {exc}") from exc

        bound.apply_defaults()

        for nom_param, valeur in bound.arguments.items():
            if nom_param not in hints or nom_param == "return":
                continue

            type_attendu = hints[nom_param]

            if not _verifier_isinstance(valeur, type_attendu):
                raise TypeError(
                    f"{func.__name__}(): argument '{nom_param}' "
                    f"attendu {type_attendu!r}, "
                    f"reçu {type(valeur).__name__} ({valeur!r})"
                )

        return func(*args, **kwargs)

    return wrapper


# =============================================================================
# Descripteur 2 : @cached_property
# =============================================================================

class cached_property:
    """
    Descripteur qui calcule la valeur d'une propriété une seule fois
    et la met en cache dans l'instance.

    Mécanisme Python des descripteurs :
    ┌──────────────────────────────────────────────────────────┐
    │  obj.attr → Python cherche dans cet ordre :             │
    │  1. Data descriptors  (priorité maximale)               │
    │     → type(obj).__dict__['attr'] avec __get__ ET __set__ │
    │  2. Instance __dict__ (priorité intermédiaire)          │
    │     → obj.__dict__['attr']                              │
    │  3. Non-data descriptors (priorité basse)               │
    │     → type(obj).__dict__['attr'] avec seulement __get__ │
    └──────────────────────────────────────────────────────────┘

    cached_property est un NON-DATA descriptor (seulement __get__, pas __set__).
    Cela signifie que obj.__dict__['attr'] a la priorité sur le descripteur.
    Astuce : on stocke la valeur calculée dans obj.__dict__ avec la même clé.
    Ainsi, au deuxième accès, Python trouve la valeur dans __dict__ avant
    même d'appeler __get__ → accès O(1) sans coût de la méthode __get__.

    C'est exactement le mécanisme de functools.cached_property (Python 3.8+).
    """

    def __init__(self, func: Callable[..., Any]) -> None:
        # Copie les métadonnées (__name__, __doc__, etc.)
        functools.update_wrapper(self, func)
        self._func = func
        self._nom_attribut: str = ""  # Sera rempli par __set_name__

    def __set_name__(self, owner: type, name: str) -> None:
        """
        Python appelle automatiquement cette méthode lors de la création
        de la classe, avec le nom de l'attribut.

        C'est le mécanisme le plus propre pour connaître le nom de l'attribut
        (alternative : stocker func.__name__, mais fragile si renommé).
        """
        self._nom_attribut = name

    def __get__(self, obj: Any, objtype: type | None = None) -> Any:
        """
        Protocole descripteur : appelé lors de l'accès à l'attribut.

        Deux cas :
        1. obj is None → accès sur la classe (ex: Cercle.aire)
           → on retourne le descripteur lui-même (convention Python)
        2. obj is not None → accès sur une instance (ex: c.aire)
           → on calcule, on met en cache, on retourne la valeur

        Le cache est dans obj.__dict__[self._nom_attribut].
        Au prochain accès, Python trouvera la valeur dans __dict__
        AVANT d'appeler __get__ (car cached_property est un non-data descriptor).
        """
        if obj is None:
            # Accès sur la classe → retourner le descripteur
            return self

        if not self._nom_attribut:
            # Fallback si __set_name__ n'a pas été appelé (cas rare)
            self._nom_attribut = self._func.__name__

        # Calculer et mettre en cache
        valeur = self._func(obj)
        obj.__dict__[self._nom_attribut] = valeur   # ← C'est le coup de génie
        return valeur


# =============================================================================
# ✅ Démonstration et tests
# =============================================================================

def lancer_tests() -> None:
    """Lance tous les tests de l'exercice 2."""
    erreurs: list[str] = []

    print("\n" + "=" * 60)
    print("Tests de @validate_types (version avancée)")
    print("=" * 60)

    try:
        @validate_types
        def calculer_imc(poids_kg: float, taille_m: float) -> float:
            return poids_kg / (taille_m ** 2)

        imc = calculer_imc(70.0, 1.75)
        assert round(imc, 2) == 22.86
        print("  ✓ Arguments valides (float) : OK")
    except Exception as e:
        erreurs.append(f"validate_types valides : {e}")
        print(f"  ✗ {e}")

    try:
        @validate_types
        def formater_nom(prenom: str, nom: str, age: int) -> str:
            return f"{prenom} {nom} ({age} ans)"

        formater_nom("Alice", "Dupont", "trente")  # type: ignore[arg-type]
        erreurs.append("TypeError non levée")
        print("  ✗ TypeError non levée pour int reçu str")
    except TypeError as e:
        assert "age" in str(e).lower()
        print(f"  ✓ TypeError avec message précis : {e}")
    except Exception as e:
        erreurs.append(f"TypeError : {e}")
        print(f"  ✗ {e}")

    try:
        @validate_types
        def avec_defaut(x: int, y: int = 10) -> int:
            return x + y

        res = avec_defaut(5)
        assert res == 15
        print("  ✓ Paramètre avec défaut non passé : OK")
    except Exception as e:
        erreurs.append(f"défaut : {e}")
        print(f"  ✗ {e}")

    print("\n" + "=" * 60)
    print("Tests de @cached_property")
    print("=" * 60)

    try:
        class Cercle:
            def __init__(self, rayon: float) -> None:
                self.rayon = rayon
                self._calculs: int = 0

            @cached_property
            def aire(self) -> float:
                """Aire du cercle (calculé une fois)."""
                import math
                self._calculs += 1
                return math.pi * self.rayon ** 2

            @cached_property
            def perimetre(self) -> float:
                """Périmètre du cercle."""
                import math
                self._calculs += 1
                return 2 * math.pi * self.rayon

        c = Cercle(5.0)
        aire1 = c.aire
        assert c._calculs == 1
        print(f"  ✓ Premier accès calcule la valeur (aire={aire1:.4f}) : OK")

        aire2 = c.aire
        assert aire1 == aire2
        assert c._calculs == 1, f"Recalcul inattendu ({c._calculs})"
        print("  ✓ Deuxième accès utilise le cache : OK")

        assert "aire" in c.__dict__
        print("  ✓ Valeur dans instance.__dict__ : OK")

        c2 = Cercle(10.0)
        assert c2.aire != aire1
        assert c._calculs == 1  # Cache de c non affecté
        print("  ✓ Instances indépendantes : OK")

        assert isinstance(Cercle.__dict__["aire"], cached_property)
        print("  ✓ Accès sur la classe retourne le descripteur : OK")

    except Exception as e:
        erreurs.append(f"cached_property : {e}")
        print(f"  ✗ {e}")

    print("\n" + "=" * 60)
    if erreurs:
        print(f"❌ {len(erreurs)} erreur(s) : {erreurs}")
    else:
        print("✅ Tous les tests passent !")
    print("=" * 60)


if __name__ == "__main__":
    lancer_tests()
