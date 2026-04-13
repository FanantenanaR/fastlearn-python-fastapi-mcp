"""
Exercice 2 — Décorateurs avancés.

Implémentez les deux décorateurs suivants :

  1. @validate_types  — valide les annotations de type à l'exécution (version avancée)
  2. @cached_property — propriété calculée une seule fois puis mise en cache

Règles :
  - Utilisez functools.wraps pour préserver les métadonnées.
  - Tous les types hints sont obligatoires.
  - Ne modifiez pas les sections "Tests" en bas de fichier.
"""

import functools
import inspect
from typing import Callable, TypeVar, ParamSpec, Any, get_type_hints

P = ParamSpec("P")
R = TypeVar("R")


# =============================================================================
# Décorateur 1 : @validate_types (version avancée)
# =============================================================================
# Par rapport à l'exercice 1, cette version est plus robuste :
#   - Utilise get_type_hints() pour résoudre les annotations forward references
#   - Gère les types Union (int | str)
#   - Gère les valeurs par défaut (les paramètres avec défaut non passés sont OK)
#   - Génère un message d'erreur détaillé :
#     "diviser(): argument 'b' attendu float, reçu str ('hello')"
# =============================================================================

def validate_types(func: Callable[P, R]) -> Callable[P, R]:
    """
    Décorateur avancé de validation des types.

    Utilise get_type_hints() et inspect.signature() pour une validation
    précise tenant compte des valeurs par défaut et des forward references.
    """
    # TODO: Implémentez ce décorateur
    #
    # Étapes suggérées :
    # 1. Récupérez la signature : sig = inspect.signature(func)
    # 2. Récupérez les hints : hints = get_type_hints(func)
    # 3. Dans le wrapper, liez les arguments : bound = sig.bind(*args, **kwargs)
    #    puis bound.apply_defaults()
    # 4. Pour chaque paramètre dans bound.arguments :
    #    - Vérifiez si le type est dans hints
    #    - Vérifiez avec isinstance(valeur, type_attendu)
    #    - Levez TypeError si le type ne correspond pas
    raise NotImplementedError("Implémentez validate_types")


# =============================================================================
# Descripteur 2 : @cached_property
# =============================================================================
# Comportement attendu :
#   - S'utilise comme @property, mais calcule la valeur UNE SEULE FOIS
#   - La valeur est stockée dans __dict__ de l'instance (pas de la classe)
#   - Les appels suivants lisent directement depuis __dict__ (O(1), pas d'appel)
#   - Implémenté comme un DESCRIPTEUR (classe avec __get__)
#   - Doit fonctionner avec des méthodes prenant uniquement 'self'
#
# Exemple d'utilisation :
#   class Cercle:
#       def __init__(self, rayon: float) -> None:
#           self.rayon = rayon
#
#       @cached_property
#       def aire(self) -> float:
#           import math
#           return math.pi * self.rayon ** 2
#
#   c = Cercle(5.0)
#   print(c.aire)  # Calcule et met en cache
#   print(c.aire)  # Lit depuis le cache (méthode NON appelée une 2ème fois)
# =============================================================================

class cached_property:
    """
    Descripteur qui calcule la valeur d'une propriété une seule fois
    et la met en cache dans l'instance.

    Similaire à functools.cached_property (disponible depuis Python 3.8),
    mais implémenté manuellement pour comprendre le mécanisme.
    """

    # TODO: Implémentez ce descripteur
    #
    # Un descripteur doit implémenter __get__(self, obj, objtype).
    # Pour mettre en cache dans l'instance :
    #   obj.__dict__[self._nom_attribut] = valeur_calculee
    # Une fois stocké dans __dict__, Python utilisera __dict__ en priorité
    # sur le descripteur lors du prochain accès (mécanisme Python).
    #
    # Étapes :
    # 1. __init__(self, func) : stocker la fonction, copier les métadonnées
    # 2. __set_name__(self, owner, name) : Python appelle cette méthode
    #    automatiquement avec le nom de l'attribut → stocker dans self._nom
    # 3. __get__(self, obj, objtype) :
    #    - Si obj is None (accès sur la classe) → retourner self
    #    - Calculer la valeur : valeur = self._func(obj)
    #    - Mettre en cache : obj.__dict__[self._nom] = valeur
    #    - Retourner la valeur

    def __init__(self, func: Callable[..., Any]) -> None:
        raise NotImplementedError("Implémentez cached_property.__init__")

    def __set_name__(self, owner: type, name: str) -> None:
        raise NotImplementedError("Implémentez cached_property.__set_name__")

    def __get__(self, obj: Any, objtype: type | None = None) -> Any:
        raise NotImplementedError("Implémentez cached_property.__get__")


# =============================================================================
# ✅ TESTS — Ne pas modifier cette section
# =============================================================================

def lancer_tests() -> None:
    """Lance tous les tests de l'exercice 2."""
    erreurs: list[str] = []

    # ------------------------------------------------------------------
    # Tests de validate_types (version avancée)
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Tests de @validate_types (version avancée)")
    print("=" * 60)

    try:
        @validate_types
        def calculer_imc(poids_kg: float, taille_m: float) -> float:
            """Calcule l'IMC."""
            return poids_kg / (taille_m ** 2)

        imc = calculer_imc(70.0, 1.75)
        assert round(imc, 2) == 22.86, f"IMC attendu 22.86, obtenu {imc:.2f}"
        print("  ✓ Arguments valides (float) : OK")
    except NotImplementedError:
        erreurs.append("validate_types non implémenté")
        print("  ✗ validate_types non implémenté")
    except Exception as e:
        erreurs.append(f"validate_types valides : {e}")
        print(f"  ✗ Arguments valides : {e}")

    try:
        @validate_types
        def formater_nom(prenom: str, nom: str, age: int) -> str:
            """Formate un nom complet."""
            return f"{prenom} {nom} ({age} ans)"

        # Type incorrect pour 'age'
        formater_nom("Alice", "Dupont", "trente")  # type: ignore[arg-type]
        erreurs.append("validate_types avancé : TypeError non levée")
        print("  ✗ TypeError non levée pour int reçu str")
    except NotImplementedError:
        print("  ✗ validate_types non implémenté (ignoré)")
    except TypeError as e:
        assert "age" in str(e).lower(), f"Message d'erreur doit mentionner 'age': {e}"
        print(f"  ✓ TypeError levée avec bon message : OK")
    except Exception as e:
        erreurs.append(f"validate_types TypeError : {e}")
        print(f"  ✗ Mauvaise exception : {e}")

    try:
        @validate_types
        def avec_defaut(x: int, y: int = 10) -> int:
            """Fonction avec valeur par défaut."""
            return x + y

        # Appel sans le paramètre optionnel
        res = avec_defaut(5)
        assert res == 15, f"Attendu 15, obtenu {res}"
        print("  ✓ Paramètre avec défaut non passé : OK")
    except NotImplementedError:
        print("  ✗ validate_types non implémenté (ignoré)")
    except Exception as e:
        erreurs.append(f"validate_types défaut : {e}")
        print(f"  ✗ Paramètre avec défaut : {e}")

    # ------------------------------------------------------------------
    # Tests de cached_property
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Tests de @cached_property")
    print("=" * 60)

    try:
        class Cercle:
            """Cercle avec aire et périmètre mis en cache."""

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
                """Périmètre du cercle (calculé une fois)."""
                import math
                self._calculs += 1
                return 2 * math.pi * self.rayon

        c = Cercle(5.0)

        # Premier accès → calcul
        aire1 = c.aire
        assert round(aire1, 4) == round(3.14159265 * 25, 4), "Aire incorrecte"
        assert c._calculs == 1, f"Attendu 1 calcul, obtenu {c._calculs}"
        print(f"  ✓ Premier accès calcule la valeur : OK (aire={aire1:.4f})")

        # Deuxième accès → cache
        aire2 = c.aire
        assert aire1 == aire2, "Les deux accès doivent retourner la même valeur"
        assert c._calculs == 1, (
            f"Le cache devrait éviter le recalcul, mais {c._calculs} calculs effectués"
        )
        print("  ✓ Deuxième accès utilise le cache (pas de recalcul) : OK")

        # Stocké dans __dict__ de l'instance
        assert "aire" in c.__dict__, "La valeur doit être dans c.__dict__"
        print("  ✓ Valeur stockée dans instance.__dict__ : OK")

        # Instances indépendantes
        c2 = Cercle(10.0)
        aire_c2 = c2.aire
        assert aire_c2 != aire1, "Instances différentes doivent avoir des caches différents"
        print("  ✓ Instances indépendantes ont des caches séparés : OK")

    except NotImplementedError:
        erreurs.append("cached_property non implémenté")
        print("  ✗ cached_property non implémenté")
    except Exception as e:
        erreurs.append(f"cached_property : {e}")
        print(f"  ✗ cached_property : {e}")

    try:
        # Accès sur la classe retourne le descripteur lui-même
        assert isinstance(Cercle.__dict__["aire"], cached_property), (  # type: ignore[possibly-undefined]
            "L'accès sur la classe doit retourner le descripteur"
        )
        print("  ✓ Accès sur la classe retourne le descripteur : OK")
    except NotImplementedError:
        print("  ✗ cached_property non implémenté (ignoré)")
    except Exception as e:
        erreurs.append(f"cached_property classe : {e}")
        print(f"  ✗ Accès sur la classe : {e}")

    # ------------------------------------------------------------------
    # Résumé
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    if erreurs:
        print(f"❌ {len(erreurs)} erreur(s) :")
        for err in erreurs:
            print(f"   - {err}")
    else:
        print("✅ Tous les tests passent ! Bravo !")
    print("=" * 60)


if __name__ == "__main__":
    lancer_tests()
