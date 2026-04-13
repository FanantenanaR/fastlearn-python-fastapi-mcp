"""
Décorateurs avec arguments — Fabriques de décorateurs.

Quand un décorateur a besoin de paramètres de configuration, on utilise
trois niveaux d'imbrication :

    fabrique(config)  →  decorateur(func)  →  wrapper(*args, **kwargs)

Ce patron est fondamental : c'est exactement ainsi que @app.get("/")
fonctionne dans FastAPI.
"""

import time
import functools
from typing import Callable, TypeVar, Any, ParamSpec
from datetime import datetime

P = ParamSpec("P")
R = TypeVar("R")


# =============================================================================
# 1. retry(max_attempts, delay) — réessaie automatiquement en cas d'erreur
# =============================================================================

def retry(
    max_attempts: int = 3,
    delay: float = 1.0,
    exceptions: tuple[type[Exception], ...] = (Exception,)
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    Fabrique de décorateur : réessaie la fonction en cas d'exception.

    Args:
        max_attempts: Nombre maximum de tentatives (défaut: 3).
        delay: Délai en secondes entre les tentatives (défaut: 1.0).
        exceptions: Tuple des types d'exceptions à attraper.

    Example:
        @retry(max_attempts=5, delay=0.5, exceptions=(ConnectionError,))
        def appel_api() -> dict:
            ...
    """
    # Niveau 2 : le décorateur reçoit la fonction
    def decorateur(func: Callable[P, R]) -> Callable[P, R]:

        # Niveau 3 : le wrapper est appelé à la place de func
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            derniere_exc: Exception | None = None

            for tentative in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as exc:
                    derniere_exc = exc
                    print(
                        f"[RETRY] {func.__name__} — "
                        f"Tentative {tentative}/{max_attempts} échouée : {exc}"
                    )
                    if tentative < max_attempts:
                        time.sleep(delay)

            # Toutes les tentatives ont échoué
            raise RuntimeError(
                f"{func.__name__} a échoué après {max_attempts} tentatives"
            ) from derniere_exc

        return wrapper

    return decorateur


# Simulation d'un service instable
_compteur_echecs: dict[str, int] = {}


@retry(max_attempts=3, delay=0.0, exceptions=(ConnectionError,))
def appel_api_instable(endpoint: str) -> dict[str, str]:
    """Simule un appel API qui échoue les 2 premières fois."""
    _compteur_echecs.setdefault(endpoint, 0)
    _compteur_echecs[endpoint] += 1
    if _compteur_echecs[endpoint] < 3:
        raise ConnectionError(f"Serveur {endpoint!r} indisponible")
    return {"statut": "ok", "endpoint": endpoint}


# =============================================================================
# 2. cache_with_ttl(ttl_seconds) — cache avec expiration temporelle
# =============================================================================

def cache_with_ttl(ttl_seconds: float) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    Fabrique de décorateur : met en cache les résultats avec un TTL.

    Chaque résultat est mis en cache pour 'ttl_seconds' secondes.
    Après expiration, la fonction est rappelée et le cache est rafraîchi.

    Args:
        ttl_seconds: Durée de vie du cache en secondes.
    """
    def decorateur(func: Callable[P, R]) -> Callable[P, R]:
        # Le cache est partagé par toutes les instances du wrapper
        cache: dict[str, tuple[R, float]] = {}

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            # Créer une clé de cache à partir des arguments
            cle = str(args) + str(sorted(kwargs.items()))  # type: ignore[union-attr]
            maintenant = time.monotonic()

            if cle in cache:
                valeur, expiration = cache[cle]
                if maintenant < expiration:
                    print(f"[CACHE HIT] {func.__name__}({cle}) → depuis le cache")
                    return valeur
                else:
                    print(f"[CACHE EXPIRED] {func.__name__}({cle}) → cache expiré")

            # Cache miss ou expiré : appel réel
            print(f"[CACHE MISS] {func.__name__}({cle}) → appel réel")
            resultat: R = func(*args, **kwargs)
            cache[cle] = (resultat, maintenant + ttl_seconds)
            return resultat

        # Expose le cache pour les tests et l'introspection
        wrapper.cache = cache  # type: ignore[attr-defined]
        wrapper.clear_cache = cache.clear  # type: ignore[attr-defined]
        return wrapper

    return decorateur


@cache_with_ttl(ttl_seconds=5.0)
def obtenir_taux_change(devise: str) -> float:
    """Simule une récupération de taux de change (appel réseau coûteux)."""
    time.sleep(0.01)  # Simule la latence réseau
    taux: dict[str, float] = {"EUR": 1.0, "USD": 1.08, "GBP": 0.85}
    return taux.get(devise, 1.0)


# =============================================================================
# 3. require_permission(permission) — contrôle d'accès déclaratif
# =============================================================================

# Simule le contexte d'authentification (en prod, ce serait dans un thread-local
# ou une variable de contexte)
_utilisateur_courant: dict[str, Any] = {}


def definir_utilisateur_courant(nom: str, permissions: list[str]) -> None:
    """Définit l'utilisateur courant pour la simulation."""
    _utilisateur_courant.clear()
    _utilisateur_courant.update({"nom": nom, "permissions": permissions})


def require_permission(permission: str) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    Fabrique de décorateur : vérifie qu'un utilisateur a la permission requise.

    Lève PermissionError si l'utilisateur n'a pas la permission.

    Args:
        permission: La permission requise (ex: "admin", "read:users").

    Example:
        @require_permission("admin")
        def supprimer_utilisateur(user_id: int) -> None:
            ...
    """
    def decorateur(func: Callable[P, R]) -> Callable[P, R]:

        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            utilisateur = _utilisateur_courant.get("nom", "anonyme")
            permissions = _utilisateur_courant.get("permissions", [])

            if permission not in permissions:
                raise PermissionError(
                    f"L'utilisateur '{utilisateur}' n'a pas la permission "
                    f"'{permission}' pour appeler {func.__name__}"
                )

            print(f"[AUTH] '{utilisateur}' ✓ permission '{permission}'")
            return func(*args, **kwargs)

        # Expose la permission requise pour l'introspection
        wrapper.required_permission = permission  # type: ignore[attr-defined]
        return wrapper

    return decorateur


@require_permission("admin")
def supprimer_tous_les_utilisateurs() -> str:
    """Supprime tous les utilisateurs (réservé aux admins)."""
    return "Tous les utilisateurs ont été supprimés."


@require_permission("read:users")
def lister_utilisateurs() -> list[str]:
    """Liste les utilisateurs."""
    return ["Alice", "Bob", "Charlie"]


# =============================================================================
# Démonstration
# =============================================================================

if __name__ == "__main__":
    print("=" * 55)
    print("1. retry(max_attempts=3, delay=0.0)")
    print("=" * 55)
    try:
        resultat = appel_api_instable("/api/data")
        print(f"Succès : {resultat}")
    except RuntimeError as e:
        print(f"Échec définitif : {e}")

    print("\n" + "=" * 55)
    print("2. cache_with_ttl(ttl_seconds=5.0)")
    print("=" * 55)
    print(f"EUR : {obtenir_taux_change('EUR')}")  # Cache miss → appel réel
    print(f"EUR : {obtenir_taux_change('EUR')}")  # Cache hit
    print(f"USD : {obtenir_taux_change('USD')}")  # Cache miss → appel réel
    print(f"USD : {obtenir_taux_change('USD')}")  # Cache hit

    print("\n" + "=" * 55)
    print("3. require_permission('admin')")
    print("=" * 55)

    # Test sans permissions
    definir_utilisateur_courant("alice", ["read:users"])
    try:
        supprimer_tous_les_utilisateurs()
    except PermissionError as e:
        print(f"Refus : {e}")

    # Test avec la permission correcte
    try:
        print(lister_utilisateurs())
    except PermissionError as e:
        print(f"Refus : {e}")

    # Test avec les bonnes permissions
    definir_utilisateur_courant("admin", ["admin", "read:users"])
    print(supprimer_tous_les_utilisateurs())

    print("\n" + "=" * 55)
    print("Attributs exposés par les décorateurs")
    print("=" * 55)
    print(f"obtenir_taux_change.cache       = {obtenir_taux_change.cache}")  # type: ignore[attr-defined]
    print(f"supprimer_tous.required_permission = "
          f"{supprimer_tous_les_utilisateurs.required_permission}")          # type: ignore[attr-defined]
    print(f"lister_utilisateurs.required_permission = "
          f"{lister_utilisateurs.required_permission}")                      # type: ignore[attr-defined]
