# 🚀 Module 0.3 — Python Asynchrone (async/await)

> **Prérequis :** Python 3.11+, compréhension des fonctions, décorateurs et générateurs.

---

## Sommaire

1. [Pourquoi l'async ?](#1-pourquoi-lasync-)
2. [Coroutines et l'event loop](#2-coroutines-et-levent-loop)
3. [async/await de base](#3-asyncawait-de-base)
4. [asyncio.gather() — parallélisme](#4-asynciogather--parallélisme)
5. [asyncio.create_task() — tâches en arrière-plan](#5-asynciocreate_task--tâches-en-arrière-plan)
6. [TaskGroup (Python 3.11+)](#6-taskgroup-python-311)
7. [Pièges classiques](#7-pièges-classiques)
8. [Async en FastAPI — règles d'or](#8-async-en-fastapi--règles-dor)
9. [Async context managers](#9-async-context-managers-async-with)
10. [Async iterators](#10-async-iterators-async-for)
11. [Semaphore et Lock](#11-semaphore-et-lock--contrôle-de-concurrence)
12. [Récapitulatif](#12-récapitulatif)

---

## 1. Pourquoi l'async ? 🤔

### Le problème du code synchrone (bloquant)

En Python classique, les opérations d'entrées/sorties (I/O) **bloquent** le thread entier pendant leur exécution. Le programme attend sans rien faire d'utile.

```python
import time

def fetch_user(user_id: int) -> dict:
    time.sleep(1)  # 😴 Bloque tout le thread pendant 1 seconde
    return {"id": user_id, "name": f"User {user_id}"}

def main_sync() -> None:
    start = time.perf_counter()
    users = []
    for i in range(5):
        users.append(fetch_user(i))  # Chaque appel attend le précédent
    elapsed = time.perf_counter() - start
    print(f"Sync: {elapsed:.2f}s pour {len(users)} utilisateurs")
    # ⏱️ Résultat : ~5 secondes

main_sync()
```

**Visualisation :**
```
Sync :
Thread 1 : [fetch_user(0)───][fetch_user(1)───][fetch_user(2)───] → 5s
```

### La solution async (non-bloquant)

```python
import asyncio

async def fetch_user_async(user_id: int) -> dict:
    await asyncio.sleep(1)  # ✅ Libère l'event loop pendant l'attente
    return {"id": user_id, "name": f"User {user_id}"}

async def main_async() -> None:
    start = time.perf_counter()
    users = await asyncio.gather(*[fetch_user_async(i) for i in range(5)])
    elapsed = time.perf_counter() - start
    print(f"Async: {elapsed:.2f}s pour {len(users)} utilisateurs")
    # ⏱️ Résultat : ~1 seconde !

asyncio.run(main_async())
```

**Visualisation :**
```
Async (concurrence) :
Event loop : [fetch(0)┐[fetch(1)┐[fetch(2)┐[fetch(3)┐[fetch(4)┐
             waiting  ↕ waiting  ↕ waiting  ↕ waiting  ↕ waiting  ↕
             [résultat──────────────────────────────────────────] → 1s
```

### Quand utiliser l'async ?

| Situation | Sync ou Async ? |
|-----------|-----------------|
| Requêtes HTTP (API externe) | ✅ **Async** |
| Requêtes base de données | ✅ **Async** |
| Lecture/écriture de fichiers | ✅ **Async** (avec aiofiles) |
| Calculs CPU intensifs (ML, compression) | ❌ **Sync** + multiprocessing |
| Scripts simples en ligne de commande | ❌ **Sync** (inutile complexifier) |

> **💡 Règle d'or :** L'async excelle pour les opérations **I/O-bound** (réseau, disque, BDD). Il n'aide **pas** les opérations **CPU-bound**.

---

## 2. Coroutines et l'event loop ⚙️

### Qu'est-ce qu'une coroutine ?

Une **coroutine** est une fonction capable de **suspendre** son exécution et de la **reprendre** plus tard, permettant à d'autres coroutines de s'exécuter entre-temps.

```python
import asyncio
import inspect

async def ma_coroutine() -> str:
    await asyncio.sleep(0.1)
    return "résultat"

# Une coroutine n'est PAS exécutée immédiatement
objet_coroutine = ma_coroutine()
print(type(objet_coroutine))              # <class 'coroutine'>
print(inspect.iscoroutine(objet_coroutine))  # True
print(inspect.iscoroutinefunction(ma_coroutine))  # True

# Il faut l'exécuter avec asyncio.run() ou await
resultat = asyncio.run(ma_coroutine())
print(resultat)  # "résultat"

# Nettoyage : fermer la coroutine non exécutée
objet_coroutine.close()
```

### L'event loop (boucle d'événements)

L'**event loop** est le chef d'orchestre de l'async Python. Il :
1. Maintient une **file de tâches** prêtes à s'exécuter
2. Exécute chaque tâche jusqu'à ce qu'elle rencontre un `await`
3. **Suspend** la tâche courante et passe à la suivante
4. **Reprend** la tâche suspendue quand son I/O est terminé

```python
import asyncio

async def tache(nom: str, duree: float) -> str:
    print(f"  ▶ {nom} démarre")
    await asyncio.sleep(duree)      # Suspension → event loop reprend la main
    print(f"  ✓ {nom} terminée")
    return f"résultat de {nom}"

async def demo_event_loop() -> None:
    # L'event loop exécute les tâches de façon concurrente
    loop = asyncio.get_event_loop()
    print(f"Event loop : {loop}")

    resultats = await asyncio.gather(
        tache("A", 0.3),
        tache("B", 0.1),
        tache("C", 0.2),
    )
    print(f"Résultats : {resultats}")
    # Ordre d'affichage : A démarre, B démarre, C démarre, B terminée, C terminée, A terminée

asyncio.run(demo_event_loop())
```

---

## 3. async/await de base 🔤

### Définir et appeler une coroutine

```python
import asyncio

# Définir une coroutine avec `async def`
async def saluer(nom: str) -> str:
    await asyncio.sleep(0.1)  # Simule une opération I/O
    return f"Bonjour, {nom} !"

# Point d'entrée : asyncio.run()
async def main() -> None:
    # Appeler avec `await`
    message: str = await saluer("Alice")
    print(message)  # "Bonjour, Alice !"

    # Plusieurs appels séquentiels
    for prenom in ["Bob", "Charlie", "Diana"]:
        msg = await saluer(prenom)  # ⚠️ Séquentiel, pas concurrent
        print(msg)

asyncio.run(main())
```

### Enchaîner des coroutines

```python
import asyncio
from typing import Optional

async def rechercher_utilisateur(user_id: int) -> Optional[dict]:
    await asyncio.sleep(0.1)  # Requête BDD simulée
    if user_id > 0:
        return {"id": user_id, "nom": "Alice", "role_id": 42}
    return None

async def rechercher_role(role_id: int) -> str:
    await asyncio.sleep(0.05)  # Autre requête BDD
    roles = {42: "admin", 1: "user", 99: "superadmin"}
    return roles.get(role_id, "inconnu")

async def profil_complet(user_id: int) -> dict:
    # Enchaînement séquentiel : chaque await attend le précédent
    utilisateur = await rechercher_utilisateur(user_id)
    if utilisateur is None:
        return {"erreur": "Utilisateur introuvable"}

    role = await rechercher_role(utilisateur["role_id"])
    return {**utilisateur, "role": role}

async def main() -> None:
    profil = await profil_complet(1)
    print(profil)  # {"id": 1, "nom": "Alice", "role_id": 42, "role": "admin"}

asyncio.run(main())
```

---

## 4. asyncio.gather() — parallélisme 🔀

`asyncio.gather()` lance plusieurs coroutines **en parallèle** et attend qu'elles soient toutes terminées.

```python
import asyncio
import time
from typing import Any

async def appel_api(endpoint: str, delai: float) -> dict:
    print(f"  → Requête vers {endpoint}")
    await asyncio.sleep(delai)
    print(f"  ← Réponse de {endpoint}")
    return {"endpoint": endpoint, "data": f"données de {endpoint}"}

async def demo_gather() -> None:
    start = time.perf_counter()

    # ✅ Concurrent : toutes les requêtes partent en même temps
    resultats: list[dict] = await asyncio.gather(
        appel_api("/users", 0.3),
        appel_api("/products", 0.2),
        appel_api("/orders", 0.4),
    )

    elapsed = time.perf_counter() - start
    print(f"\n⏱️  Durée : {elapsed:.2f}s (max des délais, pas la somme)")
    print(f"📦 {len(resultats)} résultats reçus")

    # Avec return_exceptions=True : les erreurs ne stoppent pas les autres
    resultats_safe: list[Any] = await asyncio.gather(
        appel_api("/users", 0.1),
        asyncio.sleep(0),  # Coroutine qui "réussit" immédiatement
        return_exceptions=True,
    )
    for r in resultats_safe:
        if isinstance(r, Exception):
            print(f"  ❌ Erreur : {r}")
        else:
            print(f"  ✅ Succès : {r}")

asyncio.run(demo_gather())
```

### gather() avec des types retournés différents

```python
import asyncio

async def get_nom() -> str:
    await asyncio.sleep(0.1)
    return "Alice"

async def get_age() -> int:
    await asyncio.sleep(0.1)
    return 30

async def get_tags() -> list[str]:
    await asyncio.sleep(0.1)
    return ["python", "async"]

async def main() -> None:
    # Python 3.11+ : les types sont bien inférés avec overloads
    nom, age, tags = await asyncio.gather(get_nom(), get_age(), get_tags())
    print(f"{nom}, {age} ans, tags: {tags}")

asyncio.run(main())
```

---

## 5. asyncio.create_task() — tâches en arrière-plan 🏃

`create_task()` lance une coroutine **immédiatement** en arrière-plan sans attendre son résultat tout de suite.

```python
import asyncio

async def traitement_lourd(nom: str, duree: float) -> str:
    print(f"  ⚙️  {nom} commence...")
    await asyncio.sleep(duree)
    print(f"  ✅ {nom} terminé")
    return f"résultat de {nom}"

async def demo_create_task() -> None:
    print("Lancement des tâches en arrière-plan...")

    # Crée les tâches : elles démarrent IMMÉDIATEMENT
    tache1: asyncio.Task[str] = asyncio.create_task(
        traitement_lourd("rapport", 1.0),
        name="tache-rapport"  # Nom optionnel pour le débogage
    )
    tache2: asyncio.Task[str] = asyncio.create_task(
        traitement_lourd("export", 0.5),
        name="tache-export"
    )

    # On peut faire d'autres choses pendant ce temps
    print("  💬 Traitement en cours, je fais autre chose...")
    await asyncio.sleep(0.2)
    print("  💬 Toujours en train de faire autre chose...")

    # Attente des résultats quand on en a besoin
    res1: str = await tache1
    res2: str = await tache2
    print(f"Résultats : {res1}, {res2}")

    # Annuler une tâche
    tache3: asyncio.Task[str] = asyncio.create_task(traitement_lourd("annulé", 10.0))
    await asyncio.sleep(0.1)
    tache3.cancel()
    try:
        await tache3
    except asyncio.CancelledError:
        print("  🚫 Tâche 3 annulée proprement")

asyncio.run(demo_create_task())
```

### Différence gather() vs create_task()

```python
import asyncio

async def exemple_differences() -> None:
    # gather() : Lance ET attend, tout en une ligne
    resultats = await asyncio.gather(coro_a(), coro_b())

    # create_task() : Lance maintenant, attend plus tard (contrôle fin)
    t1 = asyncio.create_task(coro_a())
    t2 = asyncio.create_task(coro_b())
    # ... code intermédiaire possible ...
    r1 = await t1
    r2 = await t2

async def coro_a() -> str:
    await asyncio.sleep(0.1)
    return "a"

async def coro_b() -> str:
    await asyncio.sleep(0.1)
    return "b"
```

---

## 6. TaskGroup (Python 3.11+) 🧩

`asyncio.TaskGroup` est la **méthode moderne et recommandée** pour gérer un groupe de tâches. Elle garantit qu'en cas d'erreur, toutes les autres tâches sont annulées.

```python
import asyncio

async def fetch(url: str) -> str:
    await asyncio.sleep(0.2)  # Simule une requête HTTP
    return f"contenu de {url}"

async def demo_taskgroup() -> None:
    resultats: list[str] = []

    # Syntaxe propre avec async with
    async with asyncio.TaskGroup() as tg:
        taches = [
            tg.create_task(fetch(f"https://api.example.com/{i}"))
            for i in range(5)
        ]

    # Toutes les tâches sont terminées ici (ou une exception a été levée)
    for tache in taches:
        resultats.append(tache.result())

    print(f"✅ {len(resultats)} URLs récupérées")

    # Gestion d'erreur : si une tâche échoue, toutes les autres sont annulées
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(fetch("/ok"))
            tg.create_task(coroutine_qui_echoue())
    except* ValueError as eg:  # ExceptionGroup (Python 3.11+)
        print(f"❌ Erreurs dans le groupe : {eg.exceptions}")

async def coroutine_qui_echoue() -> None:
    await asyncio.sleep(0.1)
    raise ValueError("Quelque chose a mal tourné !")

asyncio.run(demo_taskgroup())
```

---

## 7. Pièges classiques ⚠️

### ❌ Piège 1 : Appeler du code bloquant dans async

```python
import asyncio
import time

# ❌ MAUVAIS : bloque l'ENTIRE event loop
async def mauvais_exemple() -> str:
    time.sleep(2)  # 😱 Bloque tout ! Aucune autre coroutine ne peut s'exécuter
    return "résultat"

# ✅ BON : libère l'event loop
async def bon_exemple() -> str:
    await asyncio.sleep(2)  # ✅ L'event loop peut traiter d'autres tâches
    return "résultat"

# ✅ BON : pour du vrai blocking I/O (fichiers, BDD synchrone)
async def avec_executor() -> str:
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, time.sleep, 2)  # Thread séparé
    return "résultat"

# ✅ BON : syntaxe plus moderne (Python 3.9+)
async def avec_to_thread() -> str:
    await asyncio.to_thread(time.sleep, 2)  # Thread séparé
    return "résultat"
```

### ❌ Piège 2 : Oublier await

```python
import asyncio

async def recuperer_donnees() -> dict:
    await asyncio.sleep(0.1)
    return {"cle": "valeur"}

async def piege_oubli_await() -> None:
    # ❌ MAUVAIS : retourne un objet coroutine, pas le dict !
    donnees = recuperer_donnees()  # Pas de await → coroutine jamais exécutée
    print(type(donnees))  # <class 'coroutine'>
    # RuntimeWarning: coroutine 'recuperer_donnees' was never awaited

    # ✅ BON
    donnees_correctes = await recuperer_donnees()
    print(type(donnees_correctes))  # <class 'dict'>
```

### ❌ Piège 3 : Sequential au lieu de concurrent

```python
import asyncio
import time

async def fetch(i: int) -> str:
    await asyncio.sleep(1)
    return f"data_{i}"

# ❌ MAUVAIS : séquentiel déguisé en async (toujours 5 secondes)
async def sequential_mauvais() -> list[str]:
    resultats: list[str] = []
    for i in range(5):
        r = await fetch(i)  # Attend chaque fetch avant de passer au suivant
        resultats.append(r)
    return resultats

# ✅ BON : vraiment concurrent (1 seconde)
async def concurrent_bon() -> list[str]:
    return list(await asyncio.gather(*[fetch(i) for i in range(5)]))
```

### ❌ Piège 4 : CPU-bound dans async

```python
import asyncio

def calcul_intensif(n: int) -> int:
    """Calcul CPU-bound (pas I/O-bound)."""
    return sum(range(n))

# ❌ MAUVAIS : bloque l'event loop pendant le calcul
async def cpu_dans_async() -> int:
    return calcul_intensif(10_000_000)  # 😱 Bloque tout pendant ~1s

# ✅ BON : délègue au ProcessPoolExecutor
async def cpu_avec_process_pool() -> int:
    import concurrent.futures
    loop = asyncio.get_event_loop()
    with concurrent.futures.ProcessPoolExecutor() as pool:
        resultat = await loop.run_in_executor(pool, calcul_intensif, 10_000_000)
    return resultat
```

---

## 8. Async en FastAPI — règles d'or 🏆

FastAPI gère deux types de routes différemment :

```python
from fastapi import FastAPI
import asyncio
import time

app = FastAPI()

# ✅ Route async : exécutée dans l'event loop principal
# Utiliser quand : requêtes BDD async, appels API async, opérations I/O async
@app.get("/async-route")
async def route_async() -> dict:
    await asyncio.sleep(0.1)  # Simule BDD async
    return {"message": "réponse async"}

# ✅ Route sync : exécutée dans un thread séparé par FastAPI
# Utiliser quand : bibliothèques synchrones (SQLAlchemy sync, requests, etc.)
@app.get("/sync-route")
def route_sync() -> dict:
    time.sleep(0.1)  # FastAPI exécute ceci dans un threadpool ✅
    return {"message": "réponse sync"}

# ❌ DANGEREUX : sync bloquant dans une route async
@app.get("/dangereux")
async def route_dangereuse() -> dict:
    time.sleep(1)  # 😱 Bloque l'ENTIRE event loop de FastAPI !
    return {"message": "bloqué"}

# ✅ CORRECT : utiliser asyncio.to_thread pour le blocking sync
@app.get("/correct")
async def route_correcte() -> dict:
    await asyncio.to_thread(time.sleep, 1)  # Thread séparé ✅
    return {"message": "non bloquant"}
```

### Règles d'or FastAPI

| Situation | À faire |
|-----------|---------|
| BDD async (asyncpg, motor, etc.) | `async def` + `await` |
| HTTP client (httpx.AsyncClient) | `async def` + `await` |
| BDD sync (SQLAlchemy classique) | `def` (FastAPI utilise un thread) |
| Code CPU-intensif | `def` + ProcessPoolExecutor |
| Bibliothèques sync dans async def | `await asyncio.to_thread(...)` |

---

## 9. Async context managers (async with) 🔒

```python
import asyncio
from contextlib import asynccontextmanager
from typing import AsyncGenerator, AsyncIterator

# Méthode 1 : Décorateur @asynccontextmanager
@asynccontextmanager
async def connexion_bdd(url: str) -> AsyncGenerator[dict, None]:
    print(f"  🔌 Connexion à {url}")
    connexion = {"url": url, "active": True}
    try:
        yield connexion  # Donne le contrôle au bloc `async with`
    finally:
        connexion["active"] = False
        print(f"  🔌 Déconnexion de {url}")
        await asyncio.sleep(0.01)  # Fermeture async

async def demo_context_manager() -> None:
    async with connexion_bdd("postgresql://localhost/mydb") as conn:
        print(f"  📊 Utilisation de la connexion : {conn}")
        await asyncio.sleep(0.1)  # Simule une requête

asyncio.run(demo_context_manager())

# Méthode 2 : Classe avec __aenter__ / __aexit__
class VerrouDistribue:
    def __init__(self, nom: str) -> None:
        self.nom = nom
        self._verrou = asyncio.Lock()

    async def __aenter__(self) -> "VerrouDistribue":
        await self._verrou.acquire()
        print(f"  🔐 Verrou '{self.nom}' acquis")
        return self

    async def __aexit__(self, exc_type: type | None, exc_val: Exception | None, exc_tb: object) -> bool:
        self._verrou.release()
        print(f"  🔓 Verrou '{self.nom}' libéré")
        return False  # Ne supprime pas les exceptions

async def demo_classe_context() -> None:
    verrou = VerrouDistribue("ressource-critique")
    async with verrou:
        print("  🛠️  Accès exclusif à la ressource")
        await asyncio.sleep(0.1)
```

---

## 10. Async iterators (async for) 🔄

```python
import asyncio
from typing import AsyncIterator, AsyncGenerator

# Méthode 1 : Générateur async (le plus simple)
async def flux_evenements(n: int) -> AsyncGenerator[dict, None]:
    for i in range(n):
        await asyncio.sleep(0.1)  # Simule un flux réseau (WebSocket, SSE)
        yield {"id": i, "data": f"événement_{i}"}

async def demo_async_generator() -> None:
    # async for consomme le générateur async
    async for evenement in flux_evenements(5):
        print(f"  📨 Reçu : {evenement}")

asyncio.run(demo_async_generator())

# Méthode 2 : Classe avec __aiter__ / __anext__
class PaginateurAsync:
    """Simule une pagination async d'une API."""

    def __init__(self, total_pages: int) -> None:
        self.total_pages = total_pages
        self._page_courante = 0

    def __aiter__(self) -> "PaginateurAsync":
        return self

    async def __anext__(self) -> list[dict]:
        if self._page_courante >= self.total_pages:
            raise StopAsyncIteration

        await asyncio.sleep(0.1)  # Simule appel API
        page = self._page_courante
        self._page_courante += 1
        return [{"id": page * 10 + i, "nom": f"item_{i}"} for i in range(10)]

async def demo_iterateur_classe() -> None:
    paginateur = PaginateurAsync(total_pages=3)
    async for items in paginateur:
        print(f"  📄 Page reçue : {len(items)} items, premier={items[0]}")

asyncio.run(demo_iterateur_classe())
```

---

## 11. Semaphore et Lock — contrôle de concurrence 🚦

```python
import asyncio
from typing import Optional

# Semaphore : limite le nombre de tâches concurrentes
async def demo_semaphore() -> None:
    semaphore = asyncio.Semaphore(3)  # Max 3 tâches simultanées

    async def tache_limitee(i: int) -> str:
        async with semaphore:  # Bloque si 3 tâches tournent déjà
            print(f"  🟢 Tâche {i} commence (slot acquis)")
            await asyncio.sleep(0.5)
            print(f"  🔴 Tâche {i} termine (slot libéré)")
            return f"résultat_{i}"

    resultats = await asyncio.gather(*[tache_limitee(i) for i in range(8)])
    print(f"✅ {len(resultats)} tâches terminées (max 3 en même temps)")

# Lock : exclusion mutuelle (une seule tâche à la fois)
async def demo_lock() -> None:
    lock = asyncio.Lock()
    compteur: int = 0

    async def incrementer() -> None:
        nonlocal compteur
        async with lock:  # Garantit l'accès exclusif
            valeur_actuelle = compteur
            await asyncio.sleep(0.01)  # Simule une opération
            compteur = valeur_actuelle + 1

    await asyncio.gather(*[incrementer() for _ in range(20)])
    print(f"✅ Compteur final : {compteur} (devrait être 20)")

# Event : signalisation entre coroutines
async def demo_event() -> None:
    event = asyncio.Event()
    resultats: list[str] = []

    async def producteur() -> None:
        await asyncio.sleep(0.5)  # Simule une initialisation
        resultats.append("données prêtes")
        event.set()  # Signale que les données sont prêtes

    async def consommateur(nom: str) -> None:
        await event.wait()  # Attend le signal
        print(f"  👤 {nom} : données disponibles → {resultats}")

    await asyncio.gather(
        producteur(),
        consommateur("Consommateur A"),
        consommateur("Consommateur B"),
    )

asyncio.run(demo_semaphore())
asyncio.run(demo_lock())
asyncio.run(demo_event())
```

---

## 12. Récapitulatif 📊

| Concept | Syntaxe | Usage |
|---------|---------|-------|
| Définir une coroutine | `async def f():` | Toute fonction async |
| Appeler une coroutine | `await f()` | Dans un contexte async |
| Lancer l'event loop | `asyncio.run(main())` | Point d'entrée principal |
| Parallélisme simple | `await asyncio.gather(f(), g())` | Plusieurs coroutines en parallèle |
| Tâche en arrière-plan | `t = asyncio.create_task(f())` | Lancer sans attendre tout de suite |
| Groupe de tâches (3.11+) | `async with asyncio.TaskGroup() as tg:` | Gestion propre d'erreurs |
| Contexte async | `async with ressource:` | Connexions, verrous |
| Itération async | `async for item in source:` | Flux, pagination |
| Limiter la concurrence | `asyncio.Semaphore(n)` | Rate limiting, pool de connexions |
| Exclusion mutuelle | `asyncio.Lock()` | Accès à ressource partagée |
| Signalisation | `asyncio.Event()` | Communication entre tâches |
| File de messages | `asyncio.Queue()` | Producteur/Consommateur |
| Code sync dans async | `await asyncio.to_thread(f)` | Bibliothèques bloquantes |

---

## 📁 Structure du module

```
module-0.3-async-python/
├── README.md                        ← Ce fichier
├── examples/
│   ├── sync_vs_async.py             ← Comparaison performances
│   ├── internals.py                 ← Mécanismes internes
│   ├── concurrency_patterns.py      ← Patterns de concurrence
│   ├── async_pitfalls.py            ← Pièges et solutions
│   ├── async_in_fastapi.py          ← Async avec FastAPI
│   ├── async_context.py             ← Context managers et itérateurs
│   └── concurrency_control.py       ← Semaphore, Lock, Event, Queue
├── exercises/
│   ├── exercice1.py                 ← Parallel Fetcher
│   ├── exercice2.py                 ← Async Cache / Memoize
│   ├── exercice3.py                 ← Async Pipeline
│   └── exercice4_challenge.py       ← Rate Limiter Async
└── solutions/
    ├── exercice1_solution.py
    ├── exercice2_solution.py
    ├── exercice3_solution.py
    └── exercice4_solution.py
```

---

## 🎯 Pour aller plus loin

- [Documentation asyncio officielle](https://docs.python.org/3/library/asyncio.html)
- [PEP 492 — Coroutines with async and await syntax](https://peps.python.org/pep-0492/)
- [PEP 525 — Asynchronous Generators](https://peps.python.org/pep-0525/)
- [PEP 3156 — Asynchronous IO Support Rebooted](https://peps.python.org/pep-3156/)
- [FastAPI — Concurrency and async/await](https://fastapi.tiangolo.com/async/)
