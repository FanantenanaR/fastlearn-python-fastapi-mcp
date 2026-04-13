# 📋 Plan de Cours Complet — FastAPI + MCP : Du Débutant à l'Expert

## 🗺️ Vue d'Ensemble

```
🟢 Phase 0: Prérequis Python (Type hints, Async, Pydantic intro)
│
├── 🔵 PARCOURS FASTAPI
│   ├── Phase 1: 🐣 Débutant (Hello World → CRUD → Depends)
│   ├── Phase 2: 🔧 Fondamentaux (Architecture, Pydantic V2, Config)
│   ├── Phase 3: ⚡ Intermédiaire (DB, Auth, WebSockets, Async)
│   └── Phase 4: 🏆 Expert (Performance, Tests, Docker, CI/CD)
│
├── 🟣 PARCOURS MCP
│   ├── Phase 5: 🐣 Débutant (Concepts, Tools, Resources, Prompts)
│   └── Phase 6: 🏆 Avancé (Transports, Client, Sécurité, Multi-serveurs)
│
└── 🔴 Phase 7: FUSION FastAPI × MCP
    ├── Architecture hybride REST + MCP
    ├── Projet Agent IA complet
    └── 🎯 Simulation Live Coding Expert
```

## 📊 Tableau Récapitulatif

| Phase | Titre | Durée | Modules |
|-------|-------|-------|---------|
| Phase 0 | Prérequis Python | ~1 semaine | 5 modules |
| Phase 1 | FastAPI Débutant | ~2 semaines | 7 modules |
| Phase 2 | FastAPI Fondamentaux | ~2 semaines | 5 modules |
| Phase 3 | FastAPI Intermédiaire | ~2 semaines | 5 modules |
| Phase 4 | FastAPI Expert | ~2 semaines | 5 modules |
| Phase 5 | MCP Débutant | ~2 semaines | 7 modules |
| Phase 6 | MCP Avancé | ~2 semaines | 5 modules |
| Phase 7 | FastAPI × MCP | ~2 semaines | 5 modules |
| **Total** | | **~15 semaines** | **44 modules** |

---

## 🟢 PHASE 0 — Prérequis Python pour FastAPI & MCP *(Semaine 1)*

> *S'assurer que les bases Python critiques sont verrouillées*

| # | Module | Contenu clé |
|---|--------|-------------|
| 0.1 | **Type Hints avancés** | `typing` module, `Optional`, `Union`, `Literal`, `TypeVar`, `Generic`, `Protocol`, `TypeAlias`, `Annotated` |
| 0.2 | **Décorateurs & Métaclasses** | Décorateurs avec arguments, `functools.wraps`, décorateurs de classe, bases des métaclasses, `__init_subclass__` |
| 0.3 | **Async Python** | `async/await`, `asyncio.run()`, coroutines, `asyncio.gather`, `TaskGroup`, event loop, semaphore/lock |
| 0.4 | **Dataclasses & Pydantic intro** | `@dataclass`, `__post_init__`, transition vers Pydantic `BaseModel`, validation basique |
| 0.5 | **Gestion de packages** | `pip`, `venv`, `uv`, `pyproject.toml`, structure d'un package Python propre |

🏗️ **Mini-projet Phase 0** : Système de validation typé avec décorateurs et async

---

## 🔵 PHASE 1 — FastAPI Débutant *(Semaine 2-3)*

> *Tes premiers pas avec FastAPI, comprendre la magie*

| # | Module | Contenu clé |
|---|--------|-------------|
| 1.1 | **Hello FastAPI** | Installation, premier endpoint `GET`, `uvicorn`, `/docs` Swagger UI, `/redoc` |
| 1.2 | **Méthodes HTTP & Routes** | `@app.get/post/put/patch/delete`, codes de statut HTTP |
| 1.3 | **Path & Query Parameters** | Path params (`/users/{id}`), query params, valeurs par défaut, paramètres optionnels |
| 1.4 | **Request Body & Pydantic** | `BaseModel` pour le body, validation 422, nested models |
| 1.5 | **Responses** | `response_model`, `status_code`, `JSONResponse`, headers |
| 1.6 | **Premiers CRUD** | API CRUD complète en mémoire, test avec Swagger UI |
| 1.7 | **Introduction aux Dépendances** | `Depends()` basique, fonctions partagées |

🏗️ **Mini-projet Phase 1** : API Todo List CRUD complète avec validation Pydantic

---

## 🔵 PHASE 2 — FastAPI Fondamentaux Avancés *(Semaine 4-5)*

> *Structurer comme un pro*

| # | Module | Contenu clé |
|---|--------|-------------|
| 2.1 | **Architecture & Structure de projet** | Multi-fichiers, `APIRouter`, préfixes, tags, versioning |
| 2.2 | **Pydantic V2 en profondeur** | `field_validator`, `model_validator`, serialization custom, discriminated unions |
| 2.3 | **Dependency Injection avancée** | Sous-dépendances, `yield` dependencies, scopes, override |
| 2.4 | **Gestion des erreurs** | Exception handlers, `HTTPException`, middleware d'erreurs, RFC 7807 |
| 2.5 | **Configuration & Environnement** | Pydantic `BaseSettings`, `.env`, multi-environnement |

🏗️ **Mini-projet Phase 2** : API bibliothèque avec architecture propre et config multi-env

---

## ⚡ PHASE 3 — FastAPI Intermédiaire *(Semaine 6-7)*

> *Base de données, auth, temps réel*

| # | Module | Contenu clé |
|---|--------|-------------|
| 3.1 | **Async en profondeur** | Event loop, `asyncio.gather`, sync vs async, `run_in_executor` |
| 3.2 | **Base de données** | SQLAlchemy 2.0 async, Alembic migrations, repository pattern |
| 3.3 | **Authentification & Sécurité** | OAuth2 + JWT, bcrypt, scopes, API keys, CORS |
| 3.4 | **Background Tasks** | `BackgroundTasks`, Celery/ARQ, tâches périodiques |
| 3.5 | **WebSockets** | Connexions temps réel, rooms, broadcasting |

🏗️ **Mini-projet Phase 3** : API e-commerce avec auth JWT, DB PostgreSQL, WebSocket

---

## 🏆 PHASE 4 — FastAPI Expert *(Semaine 8-9)*

> *Performance, tests, production*

| # | Module | Contenu clé |
|---|--------|-------------|
| 4.1 | **Middleware & Lifespan** | Middleware custom, lifespan context manager, Request/Response |
| 4.2 | **Performance & Optimisation** | Redis caching, pagination cursor-based, `StreamingResponse` |
| 4.3 | **Testing Expert** | `pytest` + `httpx.AsyncClient`, fixtures, mocking, locust |
| 4.4 | **OpenAPI & Documentation** | Schema customisation, exemples, SDK client |
| 4.5 | **Déploiement Production** | Docker multi-stage, Gunicorn + Uvicorn, CI/CD |

🏗️ **Mini-projet Phase 4** : API haute performance, tests 90%+ coverage, Dockerisée

---

## 🟣 PHASE 5 — MCP Débutant *(Semaine 10-11)*

> *Comprendre le Model Context Protocol depuis zéro*

| # | Module | Contenu clé |
|---|--------|-------------|
| 5.1 | **C'est quoi MCP ?** | Architecture Host→Client→Server, JSON-RPC 2.0, cas d'usage |
| 5.2 | **L'écosystème MCP** | Claude Desktop, VS Code, Cursor, MCP Inspector |
| 5.3 | **Premier serveur MCP** | SDK Python, `@mcp.tool()`, Hello World, MCP Inspector |
| 5.4 | **Tools — Les bases** | Déclarer des tools, typage, descriptions, retourner texte/images |
| 5.5 | **Resources — Les bases** | Exposer des données, URI `resource://`, lecture fichiers |
| 5.6 | **Prompts — Les bases** | Templates, arguments, listing |
| 5.7 | **Transports — stdio** | Transport `stdio`, configuration Claude Desktop, `mcp.json` |

🏗️ **Mini-projet Phase 5** : Serveur MCP "Assistant Fichiers"

---

## 🟣 PHASE 6 — MCP Avancé *(Semaine 12-13)*

> *Maîtrise complète du protocole*

| # | Module | Contenu clé |
|---|--------|-------------|
| 6.1 | **Transports avancés** | SSE, Streamable HTTP, choix du transport |
| 6.2 | **MCP Client Python** | Client MCP, session management, capability negotiation |
| 6.3 | **Sampling & Logging** | Demander au LLM via sampling, structured logging |
| 6.4 | **Sécurité MCP** | OAuth 2.1, validation inputs, sandboxing, permissions |
| 6.5 | **Multi-serveurs & Orchestration** | Plusieurs serveurs MCP, routing, agrégation |

🏗️ **Mini-projet Phase 6** : Serveur MCP "Database Explorer"

---

## 🔴 PHASE 7 — FastAPI × MCP : L'Intégration Expert *(Semaine 14-15)*

> *La fusion ultime*

| # | Module | Contenu clé |
|---|--------|-------------|
| 7.1 | **Serveur MCP sur FastAPI** | MCP endpoint FastAPI, SSE + Streamable HTTP |
| 7.2 | **Architecture hybride** | REST + MCP sur même app, partage de dépendances |
| 7.3 | **Agent IA complet** | FastAPI + MCP server + LLM client, orchestration |
| 7.4 | **Production patterns** | Cross-protocol error handling, OpenTelemetry, scaling |
| 7.5 | **Live Coding Simulation** | Exercices chronométrés, refactoring, code review |

🏗️ **Projet Final** : Agent IA full-stack — FastAPI REST + serveur MCP + client LLM
