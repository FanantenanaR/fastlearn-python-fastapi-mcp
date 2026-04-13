"""
Async context managers et async iterators.

Ce fichier démontre :
- async with via @asynccontextmanager
- Classes avec __aenter__ / __aexit__
- async for via des générateurs async
- Classes avec __aiter__ / __anext__
"""

import asyncio
import time
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator, AsyncIterator, Optional


# ---------------------------------------------------------------------------
# 1. async with — @asynccontextmanager
# ---------------------------------------------------------------------------

@asynccontextmanager
async def connexion_database(
    url: str,
    timeout: float = 5.0,
) -> AsyncGenerator[dict[str, Any], None]:
    """
    Gestionnaire de contexte async pour une connexion BDD.

    Garantit que la connexion est TOUJOURS fermée,
    même en cas d'exception dans le bloc with.
    """
    conn: dict[str, Any] = {}
    print(f"  🔌 Connexion à {url}...")
    try:
        await asyncio.sleep(0.05)  # Simule l'établissement de la connexion
        conn = {
            "url": url,
            "active": True,
            "timeout": timeout,
            "queries_count": 0,
        }
        print(f"  ✅ Connecté à {url}")
        yield conn  # Fournit la connexion au bloc `async with`
    except Exception as e:
        print(f"  ❌ Erreur dans le bloc with : {e}")
        raise  # Propage l'exception
    finally:
        # Ce bloc s'exécute TOUJOURS (succès ou erreur)
        conn["active"] = False
        await asyncio.sleep(0.02)  # Simule la fermeture de connexion
        print(f"  🔌 Déconnecté de {url} ({conn.get('queries_count', 0)} requêtes)")


@asynccontextmanager
async def transaction(
    connexion: dict[str, Any],
) -> AsyncGenerator[dict[str, Any], None]:
    """Gestionnaire de transaction BDD imbriqué."""
    print(f"  📝 BEGIN TRANSACTION")
    try:
        yield connexion
        await asyncio.sleep(0.01)  # Simule le COMMIT
        print(f"  ✅ COMMIT")
    except Exception:
        await asyncio.sleep(0.01)  # Simule le ROLLBACK
        print(f"  🔄 ROLLBACK")
        raise


async def demo_asynccontextmanager() -> None:
    """Démontre l'utilisation de @asynccontextmanager."""
    print("=" * 60)
    print("1. @asynccontextmanager — Gestionnaires de contexte async")
    print("=" * 60)

    # ─── Utilisation basique ───
    print("\n  1a. Utilisation basique :")
    async with connexion_database("postgresql://localhost/mydb") as conn:
        print(f"  📊 Connexion active : {conn['active']}")
        await asyncio.sleep(0.1)  # Simule des opérations
        conn["queries_count"] += 3
        print(f"  📊 {conn['queries_count']} requêtes exécutées")
    print(f"  📊 Après le bloc : active = {conn['active']}")

    # ─── Context managers imbriqués ───
    print("\n  1b. Context managers imbriqués :")
    async with connexion_database("postgresql://localhost/shopdb") as conn:
        async with transaction(conn) as tx:
            await asyncio.sleep(0.05)  # Simule INSERT
            tx["queries_count"] += 1
            print(f"  📊 INSERT exécuté")
        # La transaction est committée ici

    # ─── Gestion d'erreur ───
    print("\n  1c. Gestion d'erreur (rollback automatique) :")
    try:
        async with connexion_database("postgresql://localhost/testdb") as conn:
            async with transaction(conn) as tx:
                tx["queries_count"] += 1
                raise ValueError("Violation de contrainte d'intégrité !")
    except ValueError as e:
        print(f"  ✓ Exception gérée : {e}")


# ---------------------------------------------------------------------------
# 2. Classe avec __aenter__ / __aexit__
# ---------------------------------------------------------------------------

class PoolConnexions:
    """
    Pool de connexions implémenté comme async context manager.

    Démontre la syntaxe __aenter__ / __aexit__ directement dans une classe.
    """

    def __init__(self, taille_max: int = 5) -> None:
        self.taille_max = taille_max
        self._connexions_disponibles: asyncio.Semaphore = asyncio.Semaphore(taille_max)
        self._actif = False
        self._connexions_creees = 0

    async def __aenter__(self) -> "PoolConnexions":
        """Initialise le pool à l'entrée du bloc with."""
        print(f"  🏊 Initialisation du pool ({self.taille_max} connexions max)...")
        await asyncio.sleep(0.05)  # Simule la création du pool
        self._actif = True
        print(f"  ✅ Pool prêt")
        return self

    async def __aexit__(
        self,
        exc_type: Optional[type],
        exc_val: Optional[BaseException],
        exc_tb: Optional[object],
    ) -> bool:
        """Ferme le pool à la sortie du bloc with."""
        print(f"  🏊 Fermeture du pool ({self._connexions_creees} connexions créées)...")
        await asyncio.sleep(0.03)
        self._actif = False
        print(f"  ✅ Pool fermé")
        return False  # Ne supprime pas les exceptions

    @asynccontextmanager
    async def acquérir(self) -> AsyncGenerator[dict[str, Any], None]:
        """Acquiert une connexion du pool."""
        if not self._actif:
            raise RuntimeError("Le pool est fermé !")

        async with self._connexions_disponibles:  # Limite la concurrence
            self._connexions_creees += 1
            conn_id = self._connexions_creees
            print(f"  🔗 Connexion #{conn_id} acquise")
            try:
                yield {"id": conn_id, "active": True}
            finally:
                print(f"  🔗 Connexion #{conn_id} libérée")


async def demo_classe_context_manager() -> None:
    """Démontre l'utilisation d'une classe comme context manager async."""
    print("\n" + "=" * 60)
    print("2. Classe __aenter__ / __aexit__")
    print("=" * 60)

    async with PoolConnexions(taille_max=3) as pool:
        # Utilisation concurrente du pool (limité à 3)
        async def utiliser_connexion(i: int) -> None:
            async with pool.acquérir() as conn:
                await asyncio.sleep(0.1)  # Simule une requête
                print(f"  📊 Requête {i} via connexion #{conn['id']}")

        print("\n  Lancement de 6 opérations concurrentes (pool de 3) :")
        await asyncio.gather(*[utiliser_connexion(i) for i in range(6)])


# ---------------------------------------------------------------------------
# 3. async for — Générateurs async
# ---------------------------------------------------------------------------

async def flux_websocket(nb_messages: int) -> AsyncGenerator[dict[str, Any], None]:
    """
    Simule un flux de messages WebSocket.
    Le générateur async permet de traiter chaque message à son arrivée.
    """
    for i in range(nb_messages):
        await asyncio.sleep(0.1)  # Simule l'attente d'un message réseau
        yield {
            "id": i,
            "type": "message",
            "contenu": f"Message #{i}",
            "timestamp": time.time(),
        }


async def generer_nombres(debut: int, fin: int, pas: float = 0.05) -> AsyncGenerator[int, None]:
    """Générateur async simple de nombres avec délai."""
    for n in range(debut, fin):
        await asyncio.sleep(pas)
        yield n


async def lire_fichier_async(chemin: str) -> AsyncGenerator[str, None]:
    """
    Simule la lecture ligne par ligne d'un fichier de façon async.
    (En production, utiliser aiofiles)
    """
    lignes_simulees = [
        f"Ligne {i}: données de configuration pour {chemin}"
        for i in range(1, 6)
    ]
    for ligne in lignes_simulees:
        await asyncio.sleep(0.02)  # Simule I/O disque async
        yield ligne


async def demo_generateurs_async() -> None:
    """Démontre l'utilisation de générateurs async avec async for."""
    print("\n" + "=" * 60)
    print("3. async for — Générateurs async")
    print("=" * 60)

    # ─── Boucle async for basique ───
    print("\n  3a. Flux WebSocket :")
    async for message in flux_websocket(nb_messages=4):
        print(f"  📨 Reçu : {message['contenu']}")

    # ─── Accumulation de résultats ───
    print("\n  3b. Accumulation via async for :")
    nombres_pairs: list[int] = []
    async for n in generer_nombres(0, 10):
        if n % 2 == 0:
            nombres_pairs.append(n)
    print(f"  📊 Nombres pairs : {nombres_pairs}")

    # ─── Lecture de fichier async ───
    print("\n  3c. Lecture de fichier async :")
    async for ligne in lire_fichier_async("/etc/config.ini"):
        print(f"  📄 {ligne}")

    # ─── List comprehension async ───
    print("\n  3d. List comprehension async (Python 3.6+) :")
    cubes = [n ** 3 async for n in generer_nombres(1, 6, pas=0.01)]
    print(f"  🔢 Cubes : {cubes}")

    # ─── Chaînage de générateurs async ───
    print("\n  3e. Générateur async avec transformation :")

    async def doubler(source: AsyncGenerator[int, None]) -> AsyncGenerator[int, None]:
        """Transforme chaque valeur d'un générateur async."""
        async for val in source:
            yield val * 2

    valeurs_doublees: list[int] = []
    async for v in doubler(generer_nombres(1, 6, pas=0.01)):
        valeurs_doublees.append(v)
    print(f"  🔢 Valeurs doublées : {valeurs_doublees}")


# ---------------------------------------------------------------------------
# 4. Classe avec __aiter__ / __anext__
# ---------------------------------------------------------------------------

class PaginateurAPI:
    """
    Itérateur async qui pagine les résultats d'une API.
    Implémente le protocole d'itération async via __aiter__ / __anext__.
    """

    def __init__(
        self,
        endpoint: str,
        taille_page: int = 10,
        nb_pages_max: int = 3,
    ) -> None:
        self.endpoint = endpoint
        self.taille_page = taille_page
        self.nb_pages_max = nb_pages_max
        self._page_courante = 0
        self._total_items = 0

    def __aiter__(self) -> "PaginateurAPI":
        """Retourne l'itérateur lui-même."""
        self._page_courante = 0
        return self

    async def __anext__(self) -> list[dict[str, Any]]:
        """Retourne la prochaine page ou lève StopAsyncIteration."""
        if self._page_courante >= self.nb_pages_max:
            raise StopAsyncIteration

        # Simule un appel API paginé
        await asyncio.sleep(0.1)
        page = self._page_courante
        self._page_courante += 1

        items = [
            {
                "id": page * self.taille_page + i,
                "nom": f"item_{page}_{i}",
                "source": self.endpoint,
            }
            for i in range(self.taille_page)
        ]
        self._total_items += len(items)
        return items

    @property
    def total_items_recus(self) -> int:
        return self._total_items


class PlageAsync:
    """
    Équivalent async de range() — démontre __aiter__/__anext__ minimal.
    """

    def __init__(self, debut: int, fin: int, pas: int = 1) -> None:
        self.debut = debut
        self.fin = fin
        self.pas = pas
        self._courant = debut

    def __aiter__(self) -> "PlageAsync":
        self._courant = self.debut
        return self

    async def __anext__(self) -> int:
        if self._courant >= self.fin:
            raise StopAsyncIteration
        valeur = self._courant
        self._courant += self.pas
        await asyncio.sleep(0)  # Point de cession à l'event loop
        return valeur


async def demo_iterateurs_async() -> None:
    """Démontre les classes d'itérateurs async."""
    print("\n" + "=" * 60)
    print("4. Classes __aiter__ / __anext__")
    print("=" * 60)

    # ─── Paginateur API ───
    print("\n  4a. PaginateurAPI — pagination automatique :")
    paginateur = PaginateurAPI(
        endpoint="https://api.example.com/products",
        taille_page=5,
        nb_pages_max=3,
    )

    async for page in paginateur:
        print(f"  📄 Page reçue : {len(page)} items, premier={page[0]['nom']}")

    print(f"  📊 Total items reçus : {paginateur.total_items_recus}")

    # ─── Réutilisation de l'itérateur ───
    print("\n  4b. Réutilisation de l'itérateur :")
    print("  Première itération :")
    async for page in paginateur:
        print(f"  📄 Page {paginateur._page_courante - 1}")

    # ─── PlageAsync ───
    print("\n  4c. PlageAsync — analogue async de range() :")
    resultats: list[int] = []
    async for n in PlageAsync(0, 5):
        resultats.append(n)
    print(f"  📊 PlageAsync(0, 5) : {resultats}")

    resultats_pas = [n async for n in PlageAsync(0, 20, pas=4)]
    print(f"  📊 PlageAsync(0, 20, 4) : {resultats_pas}")


# ---------------------------------------------------------------------------
# 5. Combinaison — context manager + itérateur
# ---------------------------------------------------------------------------

async def demo_combinaison() -> None:
    """Démontre la combinaison context manager + itérateur."""
    print("\n" + "=" * 60)
    print("5. Combinaison — Context manager + Itérateur")
    print("=" * 60)

    @asynccontextmanager
    async def curseur_bdd(
        table: str,
        limite: int = 100,
    ) -> AsyncGenerator["AsyncGenerator[dict[str, Any], None]", None]:
        """Context manager qui fournit un curseur itérable async."""
        print(f"  🔌 Ouverture du curseur sur '{table}'...")
        await asyncio.sleep(0.05)

        async def iterer() -> AsyncGenerator[dict[str, Any], None]:
            for i in range(limite):
                await asyncio.sleep(0.02)
                yield {"id": i, "table": table, "valeur": f"data_{i}"}

        try:
            yield iterer()
        finally:
            print(f"  🔌 Fermeture du curseur sur '{table}'")

    print("\n  Lecture paginée via curseur async :")
    async with curseur_bdd("utilisateurs", limite=5) as curseur:
        async for ligne in curseur:
            print(f"  📊 {ligne}")


# ---------------------------------------------------------------------------
# Point d'entrée principal
# ---------------------------------------------------------------------------

async def main() -> None:
    """Exécute toutes les démonstrations."""
    print("🔄 ASYNC CONTEXT MANAGERS ET ITERATORS")
    print()

    await demo_asynccontextmanager()
    await demo_classe_context_manager()
    await demo_generateurs_async()
    await demo_iterateurs_async()
    await demo_combinaison()

    print("\n✅ Toutes les démonstrations terminées !")


if __name__ == "__main__":
    asyncio.run(main())
