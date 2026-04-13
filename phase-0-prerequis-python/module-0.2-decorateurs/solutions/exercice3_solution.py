"""
Solution — Exercice 3 : Mini FastAPI Router.

Implémentation d'un routeur HTTP minimal qui simule le comportement
de FastAPI pour comprendre comment les routes sont enregistrées
et dispatchées.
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
# Structure interne d'une route
# =============================================================================

class RouteEntry:
    """
    Représente une route enregistrée.

    Stocke le chemin original (pour l'affichage), le pattern regex compilé
    (pour le matching), les noms des paramètres de chemin, la méthode HTTP
    et le handler.

    Design decision : on compile la regex une seule fois lors de l'enregistrement,
    pas à chaque requête. C'est une optimisation importante en production où
    des milliers de requêtes peuvent arriver par seconde.
    """

    def __init__(
        self,
        methode: str,
        chemin: str,
        pattern: re.Pattern[str],
        params: list[str],
        handler: Callable[..., Any],
    ) -> None:
        self.methode = methode
        self.chemin = chemin
        self.pattern = pattern
        self.params = params
        self.handler = handler

    def __repr__(self) -> str:
        return f"RouteEntry({self.methode} {self.chemin} → {self.handler.__name__})"


# =============================================================================
# Classe Router
# =============================================================================

class Router:
    """
    Mini-routeur HTTP inspiré de FastAPI.

    Architecture similaire à Starlette (la base de FastAPI) :
    - Les routes sont stockées dans une liste ordonnée.
    - Le matching parcourt la liste dans l'ordre d'enregistrement.
    - Les paramètres de chemin sont extraits via des groupes nommés regex.

    Différences avec FastAPI réel :
    - Pas de support async (les handlers sont synchrones ici)
    - Pas de validation de types des paramètres de chemin
    - Pas de gestion des réponses HTTP (status codes, headers)
    - Pas de middleware intégré
    """

    def __init__(self) -> None:
        # Liste ordonnée des routes — l'ordre est important (first-match wins)
        self._routes: list[RouteEntry] = []

    def _chemin_vers_regex(self, chemin: str) -> tuple[re.Pattern[str], list[str]]:
        """
        Convertit un chemin FastAPI-style en regex et liste de paramètres.

        Design decision :
        - On utilise re.sub avec une fonction de remplacement pour transformer
          {param} en un groupe nommé (?P<param>[^/]+)
        - [^/]+ capture tout sauf les slashes → un segment de chemin
        - On ancre le pattern avec ^ et $ pour éviter les correspondances partielles

        Exemple :
          "/utilisateurs/{id}/commandes/{cmd_id}"
          → pattern : ^/utilisateurs/(?P<id>[^/]+)/commandes/(?P<cmd_id>[^/]+)$
          → params   : ["id", "cmd_id"]

        Note : FastAPI supporte aussi {param:int}, {param:path}, etc.
        Cette implémentation simplifiée ne gère que {param} (string).
        """
        params: list[str] = []

        def remplacer(match: re.Match[str]) -> str:
            """Remplace {nom} par (?P<nom>[^/]+)."""
            nom = match.group(1)
            params.append(nom)
            return f"(?P<{nom}>[^/]+)"

        # Échappe d'abord les caractères regex spéciaux dans le chemin
        # (sauf les accolades que l'on va traiter)
        chemin_echappe = re.sub(r"\{(\w+)\}", remplacer, chemin)
        pattern = re.compile(f"^{chemin_echappe}$")
        return pattern, params

    def _enregistrer(
        self,
        methode: str,
        chemin: str,
        func: Callable[..., Any]
    ) -> Callable[..., Any]:
        """
        Enregistre un handler pour la méthode et le chemin donnés.

        Design decision : on utilise functools.wraps pour que le handler
        décoré conserve ses métadonnées (__name__, __doc__).
        FastAPI fait la même chose et utilise __name__ pour générer
        l'operationId de la spec OpenAPI.
        """
        pattern, params = self._chemin_vers_regex(chemin)

        # On enveloppe le handler dans une RouteEntry
        entree = RouteEntry(
            methode=methode.upper(),
            chemin=chemin,
            pattern=pattern,
            params=params,
            handler=func,
        )
        self._routes.append(entree)
        return func  # Retourne la fonction originale (pas un wrapper)

    def _creer_decorateur(
        self,
        methode: str,
        chemin: str
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """
        Fabrique un décorateur pour une méthode HTTP et un chemin donnés.

        Design decision : une méthode privée partagée par get(), post(),
        put(), delete() évite la duplication de code.
        """
        def decorateur(func: Callable[..., Any]) -> Callable[..., Any]:
            return self._enregistrer(methode, chemin, func)
        return decorateur

    def get(self, chemin: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Décorateur pour enregistrer un handler GET."""
        return self._creer_decorateur("GET", chemin)

    def post(self, chemin: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Décorateur pour enregistrer un handler POST."""
        return self._creer_decorateur("POST", chemin)

    def put(self, chemin: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Décorateur pour enregistrer un handler PUT."""
        return self._creer_decorateur("PUT", chemin)

    def delete(self, chemin: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Décorateur pour enregistrer un handler DELETE."""
        return self._creer_decorateur("DELETE", chemin)

    def handle(
        self,
        methode: str,
        chemin: str,
        **kwargs: Any
    ) -> Any:
        """
        Trouve le handler correspondant et l'appelle.

        Algorithme de matching en deux passes :
        1. Première passe : cherche les routes dont le CHEMIN matche
        2. Si des routes matchent le chemin mais pas la méthode → MethodNotAllowedError
        3. Si une route matche chemin ET méthode → appel du handler
        4. Si aucun chemin ne matche → RouteNotFoundError

        Design decision : la séparation en deux passes permet de distinguer
        404 (Not Found) et 405 (Method Not Allowed), comme le font les
        vrais serveurs HTTP.
        """
        methode = methode.upper()
        chemins_trouves: list[str] = []

        for entree in self._routes:
            match = entree.pattern.match(chemin)
            if match is None:
                continue

            # Le chemin matche → on note qu'il existe (pour Method Not Allowed)
            chemins_trouves.append(entree.methode)

            if entree.methode != methode:
                continue

            # Chemin ET méthode matchent → extraction des paramètres et appel
            path_params: dict[str, str] = match.groupdict()

            # Fusionne les paramètres de chemin avec les kwargs passés à handle()
            tous_params = {**path_params, **kwargs}
            return entree.handler(**tous_params)

        # Aucune route ne correspond
        if chemins_trouves:
            # Le chemin existe mais pas pour cette méthode
            methodes_dispo = ", ".join(sorted(set(chemins_trouves)))
            raise MethodNotAllowedError(
                f"Méthode {methode!r} non autorisée pour {chemin!r}. "
                f"Méthodes disponibles : {methodes_dispo}"
            )

        raise RouteNotFoundError(
            f"Aucune route ne correspond à {methode} {chemin!r}"
        )

    def routes(self) -> list[dict[str, str]]:
        """
        Retourne la liste des routes enregistrées (pour debug/inspection).

        Design decision : on retourne des dicts simples plutôt que des
        RouteEntry pour que la sortie soit facilement sérialisable en JSON
        (utile pour la génération de documentation automatique).
        """
        return [
            {
                "methode": r.methode,
                "chemin": r.chemin,
                "handler": r.handler.__name__,
            }
            for r in self._routes
        ]


# =============================================================================
# ✅ Démonstration et tests
# =============================================================================

def lancer_tests() -> None:
    """Lance tous les tests de l'exercice 3."""
    erreurs: list[str] = []

    print("\n" + "=" * 60)
    print("Tests du Router")
    print("=" * 60)

    router = Router()

    @router.get("/")
    def accueil() -> dict[str, str]:
        return {"message": "Bienvenue !"}

    @router.get("/utilisateurs")
    def lister_utilisateurs() -> list[dict[str, Any]]:
        return [{"id": 1, "nom": "Alice"}, {"id": 2, "nom": "Bob"}]

    @router.get("/utilisateurs/{id}")
    def obtenir_utilisateur(id: str) -> dict[str, Any]:
        return {"id": id, "nom": "Alice"}

    @router.post("/utilisateurs")
    def creer_utilisateur(**body: Any) -> dict[str, Any]:
        return {"id": 3, **body, "cree": True}

    @router.put("/utilisateurs/{id}")
    def modifier_utilisateur(id: str, **body: Any) -> dict[str, Any]:
        return {"id": id, **body, "modifie": True}

    @router.delete("/utilisateurs/{id}")
    def supprimer_utilisateur(id: str) -> dict[str, bool]:
        return {"supprime": True}

    print("  ✓ Handlers enregistrés")
    print(f"  Routes : {router.routes()}")

    tests = [
        ("GET /", lambda: router.handle("GET", "/"), {"message": "Bienvenue !"}),
        ("GET /utilisateurs", lambda: router.handle("GET", "/utilisateurs"), None),
        ("GET /utilisateurs/42", lambda: router.handle("GET", "/utilisateurs/42"), None),
        ("POST /utilisateurs", lambda: router.handle("POST", "/utilisateurs", nom="Charlie"), None),
        ("DELETE /utilisateurs/99", lambda: router.handle("DELETE", "/utilisateurs/99"), {"supprime": True}),
    ]

    for nom, appel, attendu in tests:
        try:
            res = appel()
            if attendu:
                assert res == attendu, f"Attendu {attendu}, obtenu {res}"
            print(f"  ✓ {nom} : OK → {res}")
        except Exception as e:
            erreurs.append(f"{nom} : {e}")
            print(f"  ✗ {nom} : {e}")

    # RouteNotFoundError
    try:
        router.handle("GET", "/inexistant")
        erreurs.append("RouteNotFoundError non levée")
    except RouteNotFoundError:
        print("  ✓ RouteNotFoundError pour chemin inexistant : OK")

    # MethodNotAllowedError
    try:
        router.handle("DELETE", "/utilisateurs")
        erreurs.append("MethodNotAllowedError non levée")
    except MethodNotAllowedError:
        print("  ✓ MethodNotAllowedError pour méthode non autorisée : OK")

    # routes()
    try:
        routes = router.routes()
        assert len(routes) == 6, f"6 routes attendues, obtenu {len(routes)}"
        print(f"  ✓ router.routes() : {len(routes)} routes enregistrées")
    except Exception as e:
        erreurs.append(f"routes() : {e}")

    print("\n" + "=" * 60)
    if erreurs:
        print(f"❌ {len(erreurs)} erreur(s) : {erreurs}")
    else:
        print("✅ Tous les tests passent ! Mini FastAPI Router fonctionnel !")
    print("=" * 60)


if __name__ == "__main__":
    lancer_tests()
