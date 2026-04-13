"""
Patterns async spécifiques à FastAPI.

Ce fichier explique le modèle de threading de FastAPI et démontre
les bonnes pratiques pour écrire des routes async efficaces.

Modèle de threading FastAPI :
──────────────────────────────
  ┌─────────────────────────────────────────────┐
  │           EVENT LOOP (thread principal)      │
  │                                              │
  │  async def route() → exécutée ICI           │
  │  (ne doit JAMAIS bloquer l'event loop)       │
  └──────────────────────┬──────────────────────┘
                         │ run_in_executor() automatique
  ┌──────────────────────▼──────────────────────┐
  │           THREAD POOL (anyio)               │
  │                                              │
  │  def route() → exécutée ICI (thread séparé) │
  │  (peut bloquer sans problème)               │
  └─────────────────────────────────────────────┘

Note : Ce fichier simule FastAPI sans le serveur réel.
       Pour exécuter les routes, utiliser uvicorn ou TestClient.
"""

import asyncio
import time
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator

# Simulation des imports FastAPI (remplacer par les vrais en production)
# from fastapi import FastAPI, BackgroundTasks
# from contextlib import asynccontextmanager
# import httpx


# ---------------------------------------------------------------------------
# Simulation des classes FastAPI pour la démonstration
# ---------------------------------------------------------------------------

class BackgroundTasksSimule:
    """Simule FastAPI BackgroundTasks."""

    def __init__(self) -> None:
        self._taches: list[tuple[Any, tuple[Any, ...], dict[str, Any]]] = []

    def add_task(self, func: Any, *args: Any, **kwargs: Any) -> None:
        self._taches.append((func, args, kwargs))

    async def executer(self) -> None:
        for func, args, kwargs in self._taches:
            if asyncio.iscoroutinefunction(func):
                await func(*args, **kwargs)
            else:
                await asyncio.to_thread(func, *args, **kwargs)


# ---------------------------------------------------------------------------
# Simulation d'une base de données async
# ---------------------------------------------------------------------------

class BDDAsync:
    """Simule une connexion de base de données asynchrone (asyncpg, etc.)."""

    async def requete(self, sql: str, *params: Any) -> list[dict[str, Any]]:
        """Simule une requête BDD asynchrone."""
        await asyncio.sleep(0.05)  # Simule la latence BDD
        return [{"id": 1, "data": f"résultat pour: {sql[:30]}"}]

    async def __aenter__(self) -> "BDDAsync":
        await asyncio.sleep(0.01)  # Connexion
        return self

    async def __aexit__(self, *args: Any) -> None:
        await asyncio.sleep(0.005)  # Déconnexion


# ---------------------------------------------------------------------------
# 1. async def vs def dans FastAPI
# ---------------------------------------------------------------------------

async def demo_async_vs_sync_routes() -> None:
    """
    Explique quand utiliser async def vs def dans FastAPI.

    RÈGLE D'OR FastAPI :
    ─────────────────────
    async def  → Pour tout ce qui est async natif (httpx, asyncpg, motor, etc.)
    def        → Pour les bibliothèques sync (requests, SQLAlchemy classique)
                 FastAPI l'exécutera automatiquement dans un thread séparé
    """
    print("=" * 60)
    print("1. async def vs def en FastAPI")
    print("=" * 60)

    # ─── Route async : pour les I/O async ───
    async def route_async_bonne() -> dict[str, str]:
        """
        ✅ Route async correcte.
        Utiliser quand : httpx, asyncpg, motor, aioredis, etc.
        FastAPI exécute cette fonction dans l'event loop principal.
        """
        await asyncio.sleep(0.1)  # Simule httpx ou asyncpg
        return {"status": "ok", "mode": "async"}

    # ─── Route sync : pour les bibliothèques sync ───
    def route_sync_bonne() -> dict[str, str]:
        """
        ✅ Route sync correcte.
        Utiliser quand : requests, SQLAlchemy sync, boto3, etc.
        FastAPI exécute cette fonction dans un ThreadPoolExecutor automatiquement.
        """
        time.sleep(0.1)  # FastAPI met ça dans un thread → ne bloque pas l'event loop
        return {"status": "ok", "mode": "sync (thread)"}

    # ─── ❌ Route async avec code bloquant ───
    async def route_async_mauvaise() -> dict[str, str]:
        """
        ❌ NE PAS FAIRE : code bloquant dans une route async.
        time.sleep() bloque l'event loop ENTIER de FastAPI !
        Toutes les autres requêtes sont gelées.
        """
        time.sleep(0.1)  # 😱 Bloque TOUT FastAPI
        return {"status": "ok", "mode": "DANGEREUX"}

    # ─── ✅ Solution pour code sync dans async def ───
    async def route_async_avec_sync_safe() -> dict[str, str]:
        """
        ✅ CORRECT : déléguer le code sync à un thread.
        Utiliser asyncio.to_thread() ou run_in_executor().
        """
        await asyncio.to_thread(time.sleep, 0.1)  # Thread séparé ✅
        return {"status": "ok", "mode": "async + to_thread"}

    # Test des routes
    print("\n  Simulation des routes :")
    debut = time.perf_counter()
    r1 = await route_async_bonne()
    print(f"  ✅ Route async    : {r1} ({time.perf_counter() - debut:.2f}s)")

    debut = time.perf_counter()
    r2 = await asyncio.to_thread(route_sync_bonne)  # Simule FastAPI thread pool
    print(f"  ✅ Route sync     : {r2} ({time.perf_counter() - debut:.2f}s)")

    debut = time.perf_counter()
    r3 = await route_async_avec_sync_safe()
    print(f"  ✅ Route to_thread: {r3} ({time.perf_counter() - debut:.2f}s)")


# ---------------------------------------------------------------------------
# 2. Requêtes BDD asynchrones
# ---------------------------------------------------------------------------

async def demo_bdd_async() -> None:
    """Démontre les patterns de requêtes BDD asynchrones."""
    print("\n" + "=" * 60)
    print("2. Requêtes BDD asynchrones")
    print("=" * 60)

    bdd = BDDAsync()

    # ─── Pattern 1 : Requêtes séquentielles (simples) ───
    print("\n  2a. Requêtes séquentielles (ordre garanti) :")
    async with bdd as connexion:
        utilisateur = await connexion.requete("SELECT * FROM users WHERE id = ?", 1)
        commandes = await connexion.requete("SELECT * FROM orders WHERE user_id = ?", 1)
    print(f"  Utilisateur : {utilisateur[0]['data']}")
    print(f"  Commandes   : {commandes[0]['data']}")

    # ─── Pattern 2 : Requêtes parallèles (indépendantes) ───
    print("\n  2b. Requêtes parallèles (quand indépendantes) :")
    debut = time.perf_counter()
    async with bdd as connexion:
        users, produits, stats = await asyncio.gather(
            connexion.requete("SELECT * FROM users LIMIT 10"),
            connexion.requete("SELECT * FROM products LIMIT 10"),
            connexion.requete("SELECT COUNT(*) FROM orders"),
        )
    duree = time.perf_counter() - debut
    print(f"  3 requêtes en parallèle : {duree:.2f}s")

    # ─── Pattern 3 : Pagination async ───
    print("\n  2c. Pagination asynchrone :")

    async def paginer(
        table: str,
        taille_page: int,
        nb_pages: int,
    ) -> list[list[dict[str, Any]]]:
        """Récupère plusieurs pages en parallèle."""
        pages: list[list[dict[str, Any]]] = await asyncio.gather(*[
            bdd.requete(
                f"SELECT * FROM {table} LIMIT ? OFFSET ?",
                taille_page,
                i * taille_page,
            )
            for i in range(nb_pages)
        ])
        return pages

    pages = await paginer("utilisateurs", taille_page=10, nb_pages=3)
    print(f"  {len(pages)} pages récupérées en parallèle")


# ---------------------------------------------------------------------------
# 3. Appels HTTP async avec httpx
# ---------------------------------------------------------------------------

async def demo_http_async() -> None:
    """Démontre les appels HTTP async (simulation sans httpx réel)."""
    print("\n" + "=" * 60)
    print("3. HTTP async (simulation httpx)")
    print("=" * 60)

    # Simulation d'un client httpx
    class ClientHTTPSimule:
        """Simule httpx.AsyncClient."""

        async def get(self, url: str) -> dict[str, Any]:
            await asyncio.sleep(0.15)  # Simule latence HTTP
            return {"url": url, "status": 200, "body": f"réponse de {url.split('/')[-1]}"}

        async def __aenter__(self) -> "ClientHTTPSimule":
            return self

        async def __aexit__(self, *args: Any) -> None:
            pass  # Fermeture de la session HTTP

    print("\n  ✅ Pattern recommandé : client partagé avec lifespan")
    print("  (Évite de créer/détruire une connexion TCP à chaque requête)")

    # Simulation route FastAPI qui appelle des APIs externes
    async def route_api_externe() -> dict[str, Any]:
        """Route FastAPI typique faisant des appels à des APIs externes."""
        async with ClientHTTPSimule() as client:
            # Appels parallèles à des APIs externes
            user, config, flags = await asyncio.gather(
                client.get("https://api.users.internal/me"),
                client.get("https://api.config.internal/settings"),
                client.get("https://api.flags.internal/features"),
            )
        return {
            "user": user["body"],
            "config": config["body"],
            "flags": flags["body"],
        }

    debut = time.perf_counter()
    resultat = await route_api_externe()
    duree = time.perf_counter() - debut
    print(f"  Résultat : {resultat}")
    print(f"  Durée : {duree:.2f}s (3 API calls en parallèle)")


# ---------------------------------------------------------------------------
# 4. Background Tasks
# ---------------------------------------------------------------------------

async def demo_background_tasks() -> None:
    """Démontre les tâches en arrière-plan FastAPI."""
    print("\n" + "=" * 60)
    print("4. Background Tasks")
    print("=" * 60)

    # Tâches qui s'exécutent APRÈS la réponse HTTP
    async def envoyer_email(email: str, sujet: str) -> None:
        """Simule l'envoi d'email en arrière-plan."""
        await asyncio.sleep(0.5)  # Appel SMTP async
        print(f"  📧 Email envoyé à {email} : '{sujet}'")

    async def journaliser_action(user_id: int, action: str) -> None:
        """Simule la journalisation en arrière-plan."""
        await asyncio.sleep(0.1)
        print(f"  📝 Log : user {user_id} → {action}")

    def nettoyer_cache(cle: str) -> None:
        """Simule le nettoyage de cache (sync)."""
        time.sleep(0.1)
        print(f"  🗑️  Cache nettoyé : {cle}")

    # Simulation d'une route avec BackgroundTasks
    async def route_inscription(email: str) -> dict[str, str]:
        """
        Route FastAPI typique avec tâches en arrière-plan.
        La réponse est envoyée immédiatement, les tâches continuent.
        """
        background = BackgroundTasksSimule()

        # Enregistrer les tâches (pas encore exécutées)
        background.add_task(envoyer_email, email, "Bienvenue !")
        background.add_task(journaliser_action, 1, f"inscription:{email}")
        background.add_task(nettoyer_cache, "users:list")

        # La réponse est envoyée ici (tâches lancées après)
        reponse = {"message": f"Inscription réussie pour {email}"}

        # Simulation : FastAPI exécute les tâches après envoi de la réponse
        print(f"\n  ➡️  Réponse envoyée : {reponse}")
        print(f"  ⚙️  Exécution des tâches en arrière-plan...")
        await background.executer()

        return reponse

    debut = time.perf_counter()
    r = await route_inscription("alice@example.com")
    duree = time.perf_counter() - debut
    print(f"  Durée totale : {duree:.2f}s")


# ---------------------------------------------------------------------------
# 5. Lifespan Events (startup/shutdown)
# ---------------------------------------------------------------------------

async def demo_lifespan() -> None:
    """Démontre les événements lifespan de FastAPI."""
    print("\n" + "=" * 60)
    print("5. Lifespan Events (startup/shutdown)")
    print("=" * 60)

    # État partagé de l'application
    etat_app: dict[str, Any] = {}

    @asynccontextmanager
    async def lifespan(app: Any) -> AsyncGenerator[None, None]:
        """
        Gestionnaire de cycle de vie de l'application FastAPI.

        Code AVANT yield : startup (démarrage)
        Code APRÈS yield  : shutdown (arrêt)

        Remplace les anciens @app.on_event("startup") et @app.on_event("shutdown")
        """
        print("\n  🚀 STARTUP — Initialisation des ressources...")

        # Initialisation du pool de connexions BDD
        print("  📦 Connexion au pool BDD...")
        await asyncio.sleep(0.1)  # Simule la connexion
        etat_app["pool_bdd"] = BDDAsync()
        print("  ✅ Pool BDD prêt")

        # Initialisation du client HTTP partagé
        print("  🌐 Initialisation du client HTTP...")
        await asyncio.sleep(0.05)
        etat_app["http_client"] = {"sessions": 10, "actif": True}
        print("  ✅ Client HTTP prêt")

        print("  ✅ Application démarrée !\n")

        yield  # ← L'application tourne ici

        print("\n  🔄 SHUTDOWN — Nettoyage des ressources...")
        await asyncio.sleep(0.1)  # Simule la fermeture
        etat_app["http_client"]["actif"] = False
        print("  ✅ Client HTTP fermé")
        etat_app.clear()
        print("  ✅ Pool BDD fermé")
        print("  ✅ Application arrêtée proprement")

    # Simulation du cycle de vie FastAPI
    print("\n  Simulation du cycle de vie FastAPI :")
    print("  (En production : utilisé avec app = FastAPI(lifespan=lifespan))")

    async with lifespan(None):
        # Simulation de quelques requêtes pendant que l'app tourne
        print("  📨 Traitement des requêtes...")
        await asyncio.sleep(0.2)
        print(f"  📊 État de l'app : pool_bdd={'connecté' if 'pool_bdd' in etat_app else 'non'}")
        print("  📨 Fin du traitement")


# ---------------------------------------------------------------------------
# Point d'entrée principal
# ---------------------------------------------------------------------------

async def main() -> None:
    """Exécute toutes les démonstrations."""
    print("🚀 PATTERNS ASYNC POUR FASTAPI")
    print()

    await demo_async_vs_sync_routes()
    await demo_bdd_async()
    await demo_http_async()
    await demo_background_tasks()
    await demo_lifespan()

    print("\n" + "=" * 60)
    print("📋 RÈGLES D'OR FastAPI")
    print("=" * 60)
    print("""
  ✅ Utiliser async def quand :
     - Requêtes BDD async (asyncpg, motor, tortoise-orm)
     - Appels HTTP async (httpx.AsyncClient)
     - Opérations Redis async (aioredis)
     - WebSockets

  ✅ Utiliser def quand :
     - SQLAlchemy classique (sync)
     - boto3, stripe, twilio (libs sync)
     - FastAPI l'exécute dans un thread automatiquement

  ❌ NE JAMAIS faire en async def :
     - time.sleep() → utiliser await asyncio.sleep()
     - requests.get() → utiliser httpx.AsyncClient
     - open() lourd → utiliser aiofiles
     - Calcul CPU-bound → utiliser asyncio.to_thread()
    """)


if __name__ == "__main__":
    asyncio.run(main())
