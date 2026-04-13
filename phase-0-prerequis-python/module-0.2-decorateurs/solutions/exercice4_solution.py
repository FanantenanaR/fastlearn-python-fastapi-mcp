"""
Solution — Exercice 4 (Challenge) : Middleware Stack.

Implémentation d'un système de middlewares empilables similaire
aux middlewares ASGI de FastAPI/Starlette.

Architecture :
  Request → [LoggingMiddleware → TimingMiddleware → AuthMiddleware] → Handler
                                                                    ↓
  Response ← [LoggingMiddleware ← TimingMiddleware ← AuthMiddleware] ←

Chaque middleware peut :
  - Modifier la requête (avant d'appeler next_handler)
  - Modifier la réponse (après l'appel)
  - Court-circuiter la chaîne (retourner sans appeler next_handler)
"""

import time
import logging
from typing import Callable, Any

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

# Type alias pour la lisibilité
Request = dict[str, Any]
Response = dict[str, Any]
Handler = Callable[[Request], Response]


# =============================================================================
# Classe de base Middleware
# =============================================================================

class Middleware:
    """
    Classe de base abstraite pour tous les middlewares.

    Design decision : on utilise une classe plutôt qu'une simple fonction
    pour deux raisons :
    1. Possibilité de stocker de la configuration dans __init__
    2. Facilité d'inspection (isinstance, type, etc.)

    La signature __call__(request, next_handler) est inspirée du pattern
    "handler chain" ou "chain of responsibility" (GoF).
    Dans ASGI (FastAPI/Starlette), la signature est :
      async def __call__(scope, receive, send) → None
    mais le principe est identique.
    """

    def __call__(self, request: Request, next_handler: Handler) -> Response:
        """
        Traite la requête et appelle le handler suivant.

        La classe de base passe simplement la requête au handler suivant,
        ce qui permet de l'utiliser comme middleware transparent.
        """
        return next_handler(request)


# =============================================================================
# Classe MiddlewareStack
# =============================================================================

class MiddlewareStack:
    """
    Chaîne de middlewares qui enveloppe un handler final.

    Design decision : Deux approches possibles pour construire la chaîne :
    1. Construction à l'avance dans add() → plus efficace si handle() est
       appelé beaucoup de fois, mais ne permet pas de modifier la pile après.
    2. Construction à la demande dans handle() → flexible, légèrement moins
       efficace. C'est l'approche choisie ici pour la clarté.

    Construction de la chaîne dans handle() :
      middlewares = [M1, M2, M3], handler = H

      Itération en ordre inverse :
        i=2 : next_handler = H
              chain = lambda req: M3(req, H)
        i=1 : next_handler = lambda req: M3(req, H)
              chain = lambda req: M2(req, lambda req: M3(req, H))
        i=0 : next_handler = ...
              chain = lambda req: M1(req, lambda req: M2(req, lambda req: M3(req, H)))

      Appel : chain(request)
        → M1(request, ...) → M1 appelle next_handler
        → M2(request, ...) → M2 appelle next_handler
        → M3(request, ...) → M3 appelle next_handler
        → H(request)       → résultat
        ← M3 reçoit et peut modifier la réponse
        ← M2 reçoit et peut modifier la réponse
        ← M1 reçoit et peut modifier la réponse
        ← réponse finale
    """

    def __init__(self, handler: Handler) -> None:
        """
        Args:
            handler: Le handler final (callable Request → Response).
        """
        self._handler: Handler = handler
        # Les middlewares sont stockés dans l'ordre d'ajout
        # M1, M2, M3 → exécution M1 → M2 → M3 → handler → M3 → M2 → M1
        self._middlewares: list[Middleware] = []

    def add(self, middleware: Middleware) -> "MiddlewareStack":
        """
        Ajoute un middleware à la pile.

        Design decision : retourner self permet le chaînage :
          stack.add(LoggingMiddleware()).add(TimingMiddleware())
        C'est le pattern "fluent interface" ou "builder".
        """
        self._middlewares.append(middleware)
        return self

    def handle(self, request: Request) -> Response:
        """
        Traite une requête en passant par tous les middlewares.

        Construit la chaîne d'appels de façon fonctionnelle :
        on part du handler final et on enveloppe chaque middleware
        autour de lui, en partant de la fin de la liste.
        """
        # Commence avec le handler final
        chain: Handler = self._handler

        # Parcours en ordre inverse pour construire la chaîne
        # On utilise une closure pour capturer correctement middleware et next_h
        for middleware in reversed(self._middlewares):
            # Capture 'middleware' et 'chain' dans la closure
            # Sans cette fonction auxiliaire, on aurait un bug classique de closure
            # où tous les lambda captureraient le même 'middleware' (le dernier)
            def creer_maillon(
                mw: Middleware,
                next_h: Handler
            ) -> Handler:
                """Crée un maillon de la chaîne avec les bonnes références."""
                def maillon(req: Request) -> Response:
                    return mw(req, next_h)
                return maillon

            chain = creer_maillon(middleware, chain)

        return chain(request)


# =============================================================================
# LoggingMiddleware
# =============================================================================

class LoggingMiddleware(Middleware):
    """
    Middleware qui logue chaque requête et réponse.

    Design decision : on logue AVANT d'appeler next_handler (requête) et
    APRÈS (réponse). Si next_handler lève une exception, le log "après"
    n'est pas affiché — c'est intentionnel pour ne pas masquer l'erreur.
    En production, on ajouterait un try/finally pour loguer même en cas d'erreur.
    """

    def __call__(self, request: Request, next_handler: Handler) -> Response:
        method = request.get("method", "?")
        path = request.get("path", "/")
        logger.info("[LOG] → %s %s", method, path)

        response = next_handler(request)

        status = response.get("status", "?")
        logger.info("[LOG] ← %s (status=%s)", path, status)
        return response


# =============================================================================
# TimingMiddleware
# =============================================================================

class TimingMiddleware(Middleware):
    """
    Middleware qui mesure le temps de traitement.

    Design decision : on stocke le temps dans la réponse sous la clé
    'X-Processing-Time' (en ms, comme un header HTTP custom).
    On utilise time.perf_counter() pour une mesure haute résolution.
    """

    def __call__(self, request: Request, next_handler: Handler) -> Response:
        debut = time.perf_counter()
        response = next_handler(request)
        duree_ms = (time.perf_counter() - debut) * 1000

        # Ajoute le temps de traitement à la réponse
        response["X-Processing-Time"] = round(duree_ms, 4)
        logger.debug("[TIMER] %s ms", duree_ms)
        return response


# =============================================================================
# AuthMiddleware
# =============================================================================

class AuthMiddleware(Middleware):
    """
    Middleware d'authentification.

    Design decision :
    - Court-circuit : si le token est invalide, on retourne immédiatement
      une réponse 401 SANS appeler next_handler. C'est fondamental pour
      la sécurité : les middlewares suivants (et le handler) ne sont jamais
      atteints sans authentification valide.
    - TOKENS_VALIDES est un set pour un lookup O(1).
    - En production, on vérifierait un JWT ou ferait un appel à un service d'auth.
    """

    TOKENS_VALIDES: set[str] = {"secret-token-alice", "secret-token-bob"}

    def __call__(self, request: Request, next_handler: Handler) -> Response:
        headers = request.get("headers", {})
        token = headers.get("Authorization", "")

        if token not in self.TOKENS_VALIDES:
            logger.warning("[AUTH] Token invalide ou absent : %r", token)
            # Court-circuit : on ne passe pas au handler suivant
            return {
                "status": 401,
                "error": "Unauthorized",
                "message": "Token d'authentification manquant ou invalide.",
            }

        logger.debug("[AUTH] Token valide : %r", token)
        return next_handler(request)


# =============================================================================
# ✅ Démonstration et tests
# =============================================================================

def lancer_tests() -> None:
    """Lance tous les tests de l'exercice 4."""
    erreurs: list[str] = []

    print("\n" + "=" * 60)
    print("Tests du Middleware Stack")
    print("=" * 60)

    def handler_utilisateurs(request: Request) -> Response:
        return {
            "status": 200,
            "body": [{"id": 1, "nom": "Alice"}, {"id": 2, "nom": "Bob"}],
        }

    # Test 1 : sans middlewares
    try:
        stack = MiddlewareStack(handler_utilisateurs)
        res = stack.handle({"method": "GET", "path": "/utilisateurs", "headers": {}})
        assert res["status"] == 200
        print("  ✓ MiddlewareStack sans middleware : OK")
    except Exception as e:
        erreurs.append(f"Base : {e}")
        print(f"  ✗ {e}")

    # Test 2 : TimingMiddleware
    try:
        stack2 = MiddlewareStack(handler_utilisateurs)
        stack2.add(TimingMiddleware())
        res2 = stack2.handle({"method": "GET", "path": "/utilisateurs", "headers": {}})
        assert "X-Processing-Time" in res2
        assert isinstance(res2["X-Processing-Time"], float)
        print(f"  ✓ TimingMiddleware → X-Processing-Time={res2['X-Processing-Time']} ms : OK")
    except Exception as e:
        erreurs.append(f"TimingMiddleware : {e}")
        print(f"  ✗ {e}")

    # Test 3 : LoggingMiddleware
    try:
        stack3 = MiddlewareStack(handler_utilisateurs)
        stack3.add(LoggingMiddleware())
        res3 = stack3.handle({"method": "GET", "path": "/utilisateurs", "headers": {}})
        assert res3["status"] == 200
        print("  ✓ LoggingMiddleware : OK")
    except Exception as e:
        erreurs.append(f"LoggingMiddleware : {e}")
        print(f"  ✗ {e}")

    # Test 4 : AuthMiddleware (token valide)
    try:
        stack4 = MiddlewareStack(handler_utilisateurs)
        stack4.add(AuthMiddleware())
        res4 = stack4.handle({
            "method": "GET", "path": "/utilisateurs",
            "headers": {"Authorization": "secret-token-alice"},
        })
        assert res4["status"] == 200
        print("  ✓ AuthMiddleware token valide → 200 : OK")
    except Exception as e:
        erreurs.append(f"Auth valide : {e}")
        print(f"  ✗ {e}")

    # Test 5 : AuthMiddleware (court-circuit)
    try:
        stack5 = MiddlewareStack(handler_utilisateurs)
        stack5.add(AuthMiddleware())
        res5 = stack5.handle({"method": "GET", "path": "/utilisateurs", "headers": {}})
        assert res5["status"] == 401
        print("  ✓ AuthMiddleware sans token → 401 : OK")
    except Exception as e:
        erreurs.append(f"Auth refus : {e}")
        print(f"  ✗ {e}")

    # Test 6 : pile complète avec chaînage fluent
    try:
        stack6 = (
            MiddlewareStack(handler_utilisateurs)
            .add(LoggingMiddleware())
            .add(TimingMiddleware())
            .add(AuthMiddleware())
        )

        res6 = stack6.handle({
            "method": "GET", "path": "/utilisateurs",
            "headers": {"Authorization": "secret-token-bob"},
        })
        assert res6["status"] == 200
        assert "X-Processing-Time" in res6
        print(f"  ✓ Pile complète (Log+Timer+Auth) token valide → 200 : OK")

        res6b = stack6.handle({"method": "GET", "path": "/utilisateurs", "headers": {}})
        assert res6b["status"] == 401
        print("  ✓ Pile complète sans token → 401 (court-circuit) : OK")
    except Exception as e:
        erreurs.append(f"Pile complète : {e}")
        print(f"  ✗ {e}")

    print("\n" + "=" * 60)
    if erreurs:
        print(f"❌ {len(erreurs)} erreur(s) : {erreurs}")
    else:
        print("✅ Tous les tests passent ! Middleware Stack fonctionnel !")
    print("=" * 60)


if __name__ == "__main__":
    lancer_tests()
