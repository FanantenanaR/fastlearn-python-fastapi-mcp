"""
Exercice 3 — Mini App : Simuler le routing FastAPI.

Objectif : Comprendre comment FastAPI enregistre et dispatch les routes
en implémentant un mini-routeur from scratch.

Vous devez implémenter la classe Router avec :
  - @router.get(path)   → enregistre une route GET
  - @router.post(path)  → enregistre une route POST
  - @router.put(path)   → enregistre une route PUT
  - @router.delete(path)→ enregistre une route DELETE
  - router.handle(method, path, **kwargs) → trouve et appelle le bon handler

Le routeur doit :
  1. Enregistrer les handlers avec leur chemin et méthode HTTP
  2. Supporter les paramètres de chemin : /utilisateurs/{id}
  3. Extraire les paramètres de chemin et les passer au handler
  4. Lever RouteNotFoundError si aucune route ne correspond
  5. Lever MethodNotAllowedError si le chemin existe mais pas la méthode

Règles :
  - Tous les types hints sont obligatoires.
  - Ne modifiez pas les sections "Tests" en bas de fichier.
"""

import re
import functools
from typing import Callable, Any


# =============================================================================
# Exceptions personnalisées
# =============================================================================

class RouteNotFoundError(Exception):
    """Levée quand aucune route ne correspond au chemin demandé."""
    pass


class MethodNotAllowedError(Exception):
    """Levée quand le chemin existe mais pas pour la méthode HTTP demandée."""
    pass


# =============================================================================
# TODO : Implémentez la classe Router
# =============================================================================

class Router:
    """
    Mini-routeur HTTP inspiré de FastAPI.

    Enregistre des handlers pour des combinaisons (méthode, chemin)
    et les dispatche lors de l'appel à handle().

    Exemple d'utilisation :
        router = Router()

        @router.get("/utilisateurs")
        def lister_utilisateurs() -> list[dict]:
            return [{"id": 1, "nom": "Alice"}]

        @router.get("/utilisateurs/{id}")
        def obtenir_utilisateur(id: int) -> dict:
            return {"id": id, "nom": "Alice"}

        # Dispatch
        resultat = router.handle("GET", "/utilisateurs")
        resultat = router.handle("GET", "/utilisateurs/42")
    """

    def __init__(self) -> None:
        # TODO: Initialisez la structure de données pour stocker les routes
        # Suggestion : une liste de RouteEntry ou un dict imbriqué
        # Chaque route a : methode, chemin, pattern regex, handler, paramètres
        raise NotImplementedError("Implémentez Router.__init__")

    def _chemin_vers_regex(self, chemin: str) -> tuple[re.Pattern[str], list[str]]:
        """
        Convertit un chemin FastAPI-style en regex et liste de paramètres.

        Exemple :
            "/utilisateurs/{id}/commandes/{cmd_id}"
            → (re.compile(r"^/utilisateurs/(?P<id>[^/]+)/commandes/(?P<cmd_id>[^/]+)$"),
               ["id", "cmd_id"])
        """
        # TODO: Implémentez la conversion
        # Astuce : utilisez re.sub pour remplacer {param} par un groupe nommé regex
        raise NotImplementedError("Implémentez _chemin_vers_regex")

    def _enregistrer(
        self,
        methode: str,
        chemin: str,
        func: Callable[..., Any]
    ) -> Callable[..., Any]:
        """Enregistre un handler pour la méthode et le chemin donnés."""
        # TODO: Implémentez l'enregistrement
        raise NotImplementedError("Implémentez _enregistrer")

    def get(self, chemin: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Décorateur pour enregistrer un handler GET."""
        # TODO: Retournez un décorateur qui appelle self._enregistrer("GET", chemin, func)
        raise NotImplementedError("Implémentez router.get")

    def post(self, chemin: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Décorateur pour enregistrer un handler POST."""
        # TODO
        raise NotImplementedError("Implémentez router.post")

    def put(self, chemin: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Décorateur pour enregistrer un handler PUT."""
        # TODO
        raise NotImplementedError("Implémentez router.put")

    def delete(self, chemin: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Décorateur pour enregistrer un handler DELETE."""
        # TODO
        raise NotImplementedError("Implémentez router.delete")

    def handle(
        self,
        methode: str,
        chemin: str,
        **kwargs: Any
    ) -> Any:
        """
        Trouve le handler correspondant et l'appelle.

        1. Parcourt les routes enregistrées
        2. Essaie de matcher le chemin avec la regex
        3. Si le chemin match mais pas la méthode → MethodNotAllowedError
        4. Si le chemin match et la méthode aussi → appelle le handler
           avec les paramètres de chemin extraits + kwargs
        5. Si aucune route ne matche → RouteNotFoundError

        Args:
            methode: Méthode HTTP ("GET", "POST", etc.)
            chemin: Chemin de la requête ("/utilisateurs/42")
            **kwargs: Paramètres supplémentaires passés au handler

        Returns:
            La valeur retournée par le handler.
        """
        # TODO: Implémentez le dispatch
        raise NotImplementedError("Implémentez Router.handle")

    def routes(self) -> list[dict[str, str]]:
        """
        Retourne la liste des routes enregistrées.

        Returns:
            Liste de dicts avec les clés 'methode', 'chemin', 'handler'.
        """
        # TODO
        raise NotImplementedError("Implémentez Router.routes")


# =============================================================================
# ✅ TESTS — Ne pas modifier cette section
# =============================================================================

def lancer_tests() -> None:
    """Lance tous les tests de l'exercice 3."""
    erreurs: list[str] = []

    print("\n" + "=" * 60)
    print("Tests du Router")
    print("=" * 60)

    try:
        router = Router()

        # Définition des handlers
        @router.get("/")
        def accueil() -> dict[str, str]:
            """Page d'accueil."""
            return {"message": "Bienvenue !"}

        @router.get("/utilisateurs")
        def lister_utilisateurs() -> list[dict[str, Any]]:
            """Liste tous les utilisateurs."""
            return [
                {"id": 1, "nom": "Alice"},
                {"id": 2, "nom": "Bob"},
            ]

        @router.get("/utilisateurs/{id}")
        def obtenir_utilisateur(id: str) -> dict[str, Any]:
            """Retourne un utilisateur par son ID."""
            return {"id": id, "nom": "Alice"}

        @router.post("/utilisateurs")
        def creer_utilisateur(**body: Any) -> dict[str, Any]:
            """Crée un nouvel utilisateur."""
            return {"id": 3, **body, "cree": True}

        @router.put("/utilisateurs/{id}")
        def modifier_utilisateur(id: str, **body: Any) -> dict[str, Any]:
            """Modifie un utilisateur."""
            return {"id": id, **body, "modifie": True}

        @router.delete("/utilisateurs/{id}")
        def supprimer_utilisateur(id: str) -> dict[str, bool]:
            """Supprime un utilisateur."""
            return {"supprime": True}

        print("  ✓ Handlers enregistrés sans erreur")

    except NotImplementedError:
        erreurs.append("Router non implémenté")
        print("  ✗ Router non implémenté — arrêt des tests")
        _afficher_resume(erreurs)
        return
    except Exception as e:
        erreurs.append(f"Enregistrement : {e}")
        print(f"  ✗ Enregistrement : {e}")
        _afficher_resume(erreurs)
        return

    # Route simple
    try:
        res = router.handle("GET", "/")
        assert res == {"message": "Bienvenue !"}, f"Obtenu : {res}"
        print("  ✓ GET / : OK")
    except Exception as e:
        erreurs.append(f"GET / : {e}")
        print(f"  ✗ GET / : {e}")

    # Liste sans paramètres
    try:
        res = router.handle("GET", "/utilisateurs")
        assert isinstance(res, list) and len(res) == 2, f"Obtenu : {res}"
        print("  ✓ GET /utilisateurs : OK")
    except Exception as e:
        erreurs.append(f"GET /utilisateurs : {e}")
        print(f"  ✗ GET /utilisateurs : {e}")

    # Paramètre de chemin
    try:
        res = router.handle("GET", "/utilisateurs/42")
        assert res.get("id") == "42", f"id attendu '42', obtenu: {res}"
        print("  ✓ GET /utilisateurs/42 (paramètre de chemin) : OK")
    except Exception as e:
        erreurs.append(f"GET /utilisateurs/42 : {e}")
        print(f"  ✗ GET /utilisateurs/42 : {e}")

    # POST avec kwargs
    try:
        res = router.handle("POST", "/utilisateurs", nom="Charlie", age=25)
        assert res.get("cree") is True, f"Obtenu : {res}"
        assert res.get("nom") == "Charlie", f"Obtenu : {res}"
        print("  ✓ POST /utilisateurs avec body : OK")
    except Exception as e:
        erreurs.append(f"POST /utilisateurs : {e}")
        print(f"  ✗ POST /utilisateurs : {e}")

    # DELETE
    try:
        res = router.handle("DELETE", "/utilisateurs/99")
        assert res.get("supprime") is True, f"Obtenu : {res}"
        print("  ✓ DELETE /utilisateurs/99 : OK")
    except Exception as e:
        erreurs.append(f"DELETE /utilisateurs/99 : {e}")
        print(f"  ✗ DELETE /utilisateurs/99 : {e}")

    # RouteNotFoundError
    try:
        router.handle("GET", "/inexistant")
        erreurs.append("RouteNotFoundError non levée")
        print("  ✗ RouteNotFoundError non levée pour /inexistant")
    except RouteNotFoundError:
        print("  ✓ RouteNotFoundError pour chemin inexistant : OK")
    except Exception as e:
        erreurs.append(f"RouteNotFoundError : {e}")
        print(f"  ✗ Mauvaise exception : {e}")

    # MethodNotAllowedError
    try:
        router.handle("DELETE", "/utilisateurs")   # POST existe, pas DELETE
        erreurs.append("MethodNotAllowedError non levée")
        print("  ✗ MethodNotAllowedError non levée pour DELETE /utilisateurs")
    except MethodNotAllowedError:
        print("  ✓ MethodNotAllowedError pour méthode non autorisée : OK")
    except Exception as e:
        erreurs.append(f"MethodNotAllowedError : {e}")
        print(f"  ✗ Mauvaise exception : {e}")

    # routes() retourne les routes enregistrées
    try:
        routes = router.routes()
        assert isinstance(routes, list), "routes() doit retourner une liste"
        assert len(routes) == 6, f"6 routes attendues, obtenu {len(routes)}"
        print(f"  ✓ router.routes() retourne {len(routes)} routes : OK")
    except Exception as e:
        erreurs.append(f"routes() : {e}")
        print(f"  ✗ routes() : {e}")

    _afficher_resume(erreurs)


def _afficher_resume(erreurs: list[str]) -> None:
    print("\n" + "=" * 60)
    if erreurs:
        print(f"❌ {len(erreurs)} erreur(s) :")
        for err in erreurs:
            print(f"   - {err}")
    else:
        print("✅ Tous les tests passent ! Mini FastAPI Router fonctionnel !")
    print("=" * 60)


if __name__ == "__main__":
    lancer_tests()
