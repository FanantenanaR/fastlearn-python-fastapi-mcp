# 🟢 Phase 0 — Prérequis Python pour FastAPI & MCP

> *S'assurer que les bases Python critiques sont verrouillées avant de plonger dans FastAPI et MCP.*

## 🎯 Objectifs de la Phase

À la fin de cette phase, tu seras capable de :
- ✅ Utiliser les type hints avancés de Python (generics, protocols, annotated)
- ✅ Écrire et empiler des décorateurs complexes avec functools.wraps
- ✅ Maîtriser async/await, asyncio.gather, TaskGroup et la gestion de la concurrence
- ✅ Utiliser les dataclasses et Pydantic pour la validation de données
- ✅ Gérer un projet Python proprement avec venv/uv et pyproject.toml

## 📋 Prérequis

- Python 3.11+
- Notions solides en Python (fonctions, classes, modules, exceptions)

## 📚 Modules

| # | Module | Description | Statut |
|---|--------|-------------|--------|
| [0.1](./module-0.1-type-hints/) | **Type Hints Avancés** | Optional, Union, Literal, TypeVar, Generic, Protocol, Annotated | ✅ |
| [0.2](./module-0.2-decorateurs/) | **Décorateurs & Métaclasses** | Décorateurs args, functools.wraps, classe déco, métaclasses | ✅ |
| [0.3](./module-0.3-async-python/) | **Async Python** | async/await, gather, TaskGroup, semaphore, lock | ✅ |
| [0.4](./module-0.4-dataclasses-pydantic/) | **Dataclasses & Pydantic intro** | @dataclass, BaseModel, validation | 🚧 |
| [0.5](./module-0.5-gestion-packages/) | **Gestion de packages** | pip, venv, uv, pyproject.toml | 🚧 |

## 🏗️ Mini-Projet de Fin de Phase

**Système de validation typé avec décorateurs et async** :
- Un système de traitement de données avec type hints stricts
- Des décorateurs pour valider les entrées/sorties
- Un pipeline de traitement asynchrone

## ➡️ Prochaine Phase

Une fois cette phase terminée → [Phase 1 — FastAPI Débutant](../phase-1-fastapi-debutant/)
