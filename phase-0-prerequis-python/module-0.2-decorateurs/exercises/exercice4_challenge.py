"""
Exercice 4 (Challenge) — Middleware Stack.

Objectif : Implémenter un système de middlewares empilables, similaire
aux middlewares ASGI de FastAPI/Starlette.

Architecture :
  Request → Middleware1 → Middleware2 → Middleware3 → Handler → Response

Chaque middleware peut :
  - Modifier la requête avant de la passer au suivant
  - Modifier la réponse avant de la retourner
  - Court-circuiter la chaîne (ex: AuthMiddleware rejette sans aller plus loin)

Vous devez implémenter :
  1. La classe Middleware (classe de base avec __call__)
  2. La classe MiddlewareStack (chaîne de middlewares)
  3. LoggingMiddleware (logue les requêtes/réponses)
  4. TimingMiddleware (mesure le temps de traitement)
  5. AuthMiddleware (vérifie le token dans les headers)

Règles :
  - Tous les types hints sont obligatoires.
  - Ne modifiez pas les sections "Tests" en bas de fichier.
"""

import time
import logging
from typing import Callable, Any

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

# Type alias
Request = dict[str, Any]
Response = dict[str, Any]
Handler = Callable[[Request], Response]


# =============================================================================
# TODO 1 : Classe de base Middleware
# =============================================================================

class Middleware:
    """
    Classe de base abstraite pour tous les middlewares.

    Un middleware est callable : il reçoit une requête et un handler
    (le prochain middleware ou le handler final) et retourne une réponse.

    Implémentation attendue :
      class MonMiddleware(Middleware):
          def __call__(self, request: Request, next_handler: Handler) -> Response:
              # Avant
              response = next_handler(request)
              # Après
              return response

    La méthode __call__ doit être implémentée par les sous-classes.
    """

    def __call__(self, request: Request, next_handler: Handler) -> Response:
        """
        Traite la requête et appelle le handler suivant.

        Args:
            request: La requête HTTP simulée (dict).
            next_handler: Le prochain middleware ou handler final.

        Returns:
            La réponse HTTP simulée (dict).
        """
        # TODO: La classe de base doit juste passer la requête au handler suivant
        raise NotImplementedError("Implémentez Middleware.__call__")


# =============================================================================
# TODO 2 : Classe MiddlewareStack
# =============================================================================

class MiddlewareStack:
    """
    Chaîne de middlewares qui enveloppe un handler final.

    Les middlewares sont appliqués dans l'ordre d'ajout.
    Exemple : stack.add(A).add(B).add(C) donne :
      Request → A → B → C → Handler → C → B → A → Response

    Interface :
      stack = MiddlewareStack(handler_final)
      stack.add(LoggingMiddleware())
      stack.add(TimingMiddleware())
      response = stack.handle(request)
    """

    def __init__(self, handler: Handler) -> None:
        """
        Args:
            handler: Le handler final (callable Request → Response).
        """
        # TODO: Initialisez la pile de middlewares
        raise NotImplementedError("Implémentez MiddlewareStack.__init__")

    def add(self, middleware: Middleware) -> "MiddlewareStack":
        """
        Ajoute un middleware à la pile.

        Returns:
            self pour permettre le chaînage : stack.add(A).add(B)
        """
        # TODO: Ajoutez le middleware à la pile
        raise NotImplementedError("Implémentez MiddlewareStack.add")

    def handle(self, request: Request) -> Response:
        """
        Traite une requête en passant par tous les middlewares.

        Construit la chaîne d'appels et l'exécute.
        """
        # TODO: Construisez et exécutez la chaîne de middlewares
        # Astuce : parcourez les middlewares en ordre inverse pour construire
        # la chaîne (chaque middleware enveloppe le suivant).
        raise NotImplementedError("Implémentez MiddlewareStack.handle")


# =============================================================================
# TODO 3 : LoggingMiddleware
# =============================================================================

class LoggingMiddleware(Middleware):
    """
    Middleware qui logue chaque requête et réponse.

    Logue avant : "[LOG] → METHOD /chemin"
    Logue après : "[LOG] ← STATUS (durée ms)"
    """

    def __call__(self, request: Request, next_handler: Handler) -> Response:
        """Logue la requête puis la réponse."""
        # TODO: Loguez la requête, appelez next_handler, loguez la réponse
        raise NotImplementedError("Implémentez LoggingMiddleware.__call__")


# =============================================================================
# TODO 4 : TimingMiddleware
# =============================================================================

class TimingMiddleware(Middleware):
    """
    Middleware qui mesure le temps de traitement.

    Ajoute 'X-Processing-Time' (en ms) dans la réponse.
    """

    def __call__(self, request: Request, next_handler: Handler) -> Response:
        """Mesure le temps et l'ajoute à la réponse."""
        # TODO: Mesurez le temps, appelez next_handler, ajoutez le temps à la réponse
        raise NotImplementedError("Implémentez TimingMiddleware.__call__")


# =============================================================================
# TODO 5 : AuthMiddleware
# =============================================================================

class AuthMiddleware(Middleware):
    """
    Middleware d'authentification.

    Vérifie que la requête contient un token valide dans headers["Authorization"].
    Si le token est absent ou invalide, retourne une réponse 401 sans appeler
    le reste de la chaîne (court-circuit).
    """

    TOKENS_VALIDES: set[str] = {"secret-token-alice", "secret-token-bob"}

    def __call__(self, request: Request, next_handler: Handler) -> Response:
        """
        Vérifie l'authentification.

        Court-circuite la chaîne si le token est invalide.
        """
        # TODO: Vérifiez request.get("headers", {}).get("Authorization")
        # Si token absent ou invalide : retournez {"status": 401, "error": "Unauthorized"}
        # Sinon : appelez next_handler(request) et retournez la réponse
        raise NotImplementedError("Implémentez AuthMiddleware.__call__")


# =============================================================================
# ✅ TESTS — Ne pas modifier cette section
# =============================================================================

def lancer_tests() -> None:
    """Lance tous les tests de l'exercice 4."""
    erreurs: list[str] = []

    print("\n" + "=" * 60)
    print("Tests du Middleware Stack")
    print("=" * 60)

    # Handler final de test
    def handler_utilisateurs(request: Request) -> Response:
        """Handler final simulant une route /utilisateurs."""
        return {
            "status": 200,
            "body": [{"id": 1, "nom": "Alice"}, {"id": 2, "nom": "Bob"}],
        }

    # ---------------------------------------------------------------
    # Test 1 : MiddlewareStack de base (sans middlewares)
    # ---------------------------------------------------------------
    try:
        stack = MiddlewareStack(handler_utilisateurs)
        req: Request = {"method": "GET", "path": "/utilisateurs", "headers": {}}
        res = stack.handle(req)
        assert res.get("status") == 200, f"Status attendu 200, obtenu {res.get('status')}"
        print("  ✓ MiddlewareStack sans middleware : OK")
    except NotImplementedError:
        erreurs.append("MiddlewareStack non implémenté")
        print("  ✗ MiddlewareStack non implémenté — arrêt")
        _afficher_resume(erreurs)
        return
    except Exception as e:
        erreurs.append(f"MiddlewareStack de base : {e}")
        print(f"  ✗ MiddlewareStack de base : {e}")

    # ---------------------------------------------------------------
    # Test 2 : TimingMiddleware ajoute X-Processing-Time
    # ---------------------------------------------------------------
    try:
        stack2 = MiddlewareStack(handler_utilisateurs)
        stack2.add(TimingMiddleware())
        res2 = stack2.handle({"method": "GET", "path": "/utilisateurs", "headers": {}})
        assert "X-Processing-Time" in res2, (
            f"X-Processing-Time absent de la réponse : {res2}"
        )
        assert isinstance(res2["X-Processing-Time"], float), (
            "X-Processing-Time doit être un float (ms)"
        )
        print(f"  ✓ TimingMiddleware ajoute X-Processing-Time "
              f"({res2['X-Processing-Time']:.2f} ms) : OK")
    except NotImplementedError:
        erreurs.append("TimingMiddleware non implémenté")
        print("  ✗ TimingMiddleware non implémenté")
    except Exception as e:
        erreurs.append(f"TimingMiddleware : {e}")
        print(f"  ✗ TimingMiddleware : {e}")

    # ---------------------------------------------------------------
    # Test 3 : LoggingMiddleware (vérifie juste qu'il ne casse pas la chaîne)
    # ---------------------------------------------------------------
    try:
        stack3 = MiddlewareStack(handler_utilisateurs)
        stack3.add(LoggingMiddleware())
        res3 = stack3.handle({"method": "GET", "path": "/utilisateurs", "headers": {}})
        assert res3.get("status") == 200, f"Status attendu 200, obtenu {res3.get('status')}"
        print("  ✓ LoggingMiddleware ne casse pas la chaîne : OK")
    except NotImplementedError:
        erreurs.append("LoggingMiddleware non implémenté")
        print("  ✗ LoggingMiddleware non implémenté")
    except Exception as e:
        erreurs.append(f"LoggingMiddleware : {e}")
        print(f"  ✗ LoggingMiddleware : {e}")

    # ---------------------------------------------------------------
    # Test 4 : AuthMiddleware — accès autorisé
    # ---------------------------------------------------------------
    try:
        stack4 = MiddlewareStack(handler_utilisateurs)
        stack4.add(AuthMiddleware())
        req_auth = {
            "method": "GET",
            "path": "/utilisateurs",
            "headers": {"Authorization": "secret-token-alice"},
        }
        res4 = stack4.handle(req_auth)
        assert res4.get("status") == 200, f"Status attendu 200, obtenu {res4.get('status')}"
        print("  ✓ AuthMiddleware — token valide → accès autorisé : OK")
    except NotImplementedError:
        erreurs.append("AuthMiddleware non implémenté")
        print("  ✗ AuthMiddleware non implémenté")
    except Exception as e:
        erreurs.append(f"AuthMiddleware valide : {e}")
        print(f"  ✗ AuthMiddleware token valide : {e}")

    # ---------------------------------------------------------------
    # Test 5 : AuthMiddleware — accès refusé (court-circuit)
    # ---------------------------------------------------------------
    try:
        stack5 = MiddlewareStack(handler_utilisateurs)
        stack5.add(AuthMiddleware())
        req_noauth = {
            "method": "GET",
            "path": "/utilisateurs",
            "headers": {},
        }
        res5 = stack5.handle(req_noauth)
        assert res5.get("status") == 401, f"Status 401 attendu, obtenu {res5.get('status')}"
        print("  ✓ AuthMiddleware — pas de token → 401 Unauthorized : OK")
    except NotImplementedError:
        print("  ✗ AuthMiddleware non implémenté (ignoré)")
    except Exception as e:
        erreurs.append(f"AuthMiddleware refus : {e}")
        print(f"  ✗ AuthMiddleware sans token : {e}")

    # ---------------------------------------------------------------
    # Test 6 : Pile complète (LoggingMiddleware + TimingMiddleware + AuthMiddleware)
    # ---------------------------------------------------------------
    try:
        stack6 = MiddlewareStack(handler_utilisateurs)
        stack6.add(LoggingMiddleware()).add(TimingMiddleware()).add(AuthMiddleware())

        req_full = {
            "method": "GET",
            "path": "/utilisateurs",
            "headers": {"Authorization": "secret-token-bob"},
        }
        res6 = stack6.handle(req_full)

        assert res6.get("status") == 200, f"Status attendu 200, obtenu {res6.get('status')}"
        assert "X-Processing-Time" in res6, "X-Processing-Time absent"
        print(f"  ✓ Pile complète (Log + Timer + Auth) → 200 : OK")

        # Même pile, sans token
        req_full_noauth = {
            "method": "GET",
            "path": "/utilisateurs",
            "headers": {},
        }
        res6b = stack6.handle(req_full_noauth)
        assert res6b.get("status") == 401, f"Status 401 attendu, obtenu {res6b.get('status')}"
        print("  ✓ Pile complète sans token → 401 : OK")

    except NotImplementedError:
        erreurs.append("Pile complète non implémentée")
        print("  ✗ Pile complète non implémentée")
    except Exception as e:
        erreurs.append(f"Pile complète : {e}")
        print(f"  ✗ Pile complète : {e}")

    _afficher_resume(erreurs)


def _afficher_resume(erreurs: list[str]) -> None:
    print("\n" + "=" * 60)
    if erreurs:
        print(f"❌ {len(erreurs)} erreur(s) :")
        for err in erreurs:
            print(f"   - {err}")
    else:
        print("✅ Tous les tests passent ! Middleware Stack fonctionnel !")
    print("=" * 60)


if __name__ == "__main__":
    lancer_tests()
