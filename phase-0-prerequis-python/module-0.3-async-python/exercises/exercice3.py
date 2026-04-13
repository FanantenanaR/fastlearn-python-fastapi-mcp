"""
Exercice 3 — Async Pipeline
=============================

Objectif : Implémenter un pipeline de traitement de données asynchrone
utilisant asyncio.Queue pour connecter des étapes de transformation.

Architecture du pipeline :
                                                    ┌──────────┐
  ┌──────────┐   Queue   ┌──────────┐   Queue   ┌──┤Collecteur│
  │Producteur├──────────►│Filtreur  ├──────────►│  └──────────┘
  └──────────┘           └──────────┘           │
                                                 │  ┌──────────┐
                                                 └─►│Résultats │
                                                    └──────────┘

Pipeline complet :
  Source → [Filtre] → [Transformateur] → [Enrichisseur] → Collecteur

Instructions :
1. Implémenter `Etape` : classe de base pour les étapes du pipeline
2. Implémenter `Producteur` : génère des données et les place dans la queue
3. Implémenter `Filtreur` : filtre les éléments selon un critère
4. Implémenter `Transformateur` : applique une transformation sur chaque élément
5. Implémenter `Enrichisseur` : enrichit les données avec des informations supplémentaires
6. Implémenter `Collecteur` : collecte les résultats finaux
7. Implémenter `Pipeline` : orchestre toutes les étapes

Rappels :
- asyncio.Queue : file FIFO thread-safe pour async
- await queue.put(item) : ajouter un item
- item = await queue.get() : retirer un item (attend si vide)
- queue.task_done() : signaler qu'un item a été traité
- await queue.join() : attendre que tous les items soient traités
- Utiliser None comme "sentinel" pour signaler la fin du flux
"""

import asyncio
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable


# ---------------------------------------------------------------------------
# Structures de données
# ---------------------------------------------------------------------------

@dataclass
class Element:
    """Représente un élément de données traversant le pipeline."""
    id: int
    valeur: int
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    timestamp_creation: float = field(default_factory=time.monotonic)

    def ajouter_tag(self, tag: str) -> "Element":
        """Ajoute un tag et retourne self pour le chaînage."""
        self.tags.append(tag)
        return self

    def ajouter_metadata(self, cle: str, valeur: Any) -> "Element":
        """Ajoute une métadonnée et retourne self."""
        self.metadata[cle] = valeur
        return self


# Sentinel pour signaler la fin d'un flux dans une queue
SENTINEL = None


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 1 : Classe de base Etape
# ---------------------------------------------------------------------------

class Etape(ABC):
    """
    Classe de base abstraite pour une étape du pipeline.

    TODO :
    1. __init__ prend : nom (str), queue_entree (asyncio.Queue | None),
       queue_sortie (asyncio.Queue | None)
    2. Méthode abstraite `traiter(element: Element) -> Element | None`
       - Retourne l'element transformé, ou None pour le filtrer
    3. Méthode `executer()` qui :
       - Lit les éléments de queue_entree en boucle
       - Appelle traiter() sur chaque élément
       - Si le résultat n'est pas None ET queue_sortie existe : met dans queue_sortie
       - Arrête quand elle reçoit le SENTINEL
       - Propage le SENTINEL dans queue_sortie si elle existe
    4. Propriété `nom` qui retourne le nom de l'étape

    Note : La méthode executer() doit être async.
    """

    @abstractmethod
    async def traiter(self, element: Element) -> Element | None:
        """Traite un élément. Retourne None pour filtrer l'élément."""
        ...

    async def executer(self) -> None:
        """Exécute la boucle principale de l'étape."""
        raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 2 : Producteur
# ---------------------------------------------------------------------------

class Producteur:
    """
    Génère des éléments et les place dans la queue de sortie.

    TODO :
    1. __init__ prend : source (list[int]), queue_sortie (asyncio.Queue),
       delai (float = 0.05) — délai entre chaque production
    2. Méthode `produire()` (async) qui :
       - Pour chaque valeur dans source : crée un Element et le place dans queue_sortie
       - Ajoute un délai `delai` entre chaque élément
       - À la fin, place SENTINEL dans queue_sortie
    3. Propriétés : `nb_produits` (int) — nombre d'éléments produits
    """

    async def produire(self) -> None:
        raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 3 : Filtreur
# ---------------------------------------------------------------------------

class Filtreur(Etape):
    """
    Filtre les éléments selon un prédicat.

    TODO :
    1. __init__ prend : nom, queue_entree, queue_sortie,
       predicat (Callable[[Element], bool]) — garde si True, filtre si False
    2. Implémenter traiter() :
       - Si predicat(element) est True : retourner l'element (avec tag "filtré:ok")
       - Sinon : retourner None (l'élément est supprimé du flux)
    3. Propriété `nb_filtres` : nombre d'éléments filtrés (retirés)
    """

    async def traiter(self, element: Element) -> Element | None:
        raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 4 : Transformateur
# ---------------------------------------------------------------------------

class Transformateur(Etape):
    """
    Applique une transformation sur chaque élément.

    TODO :
    1. __init__ prend : nom, queue_entree, queue_sortie,
       transformation (Callable[[Element], Element]) — fonction de transformation
    2. Implémenter traiter() :
       - Simuler un petit délai async (0.02s) pour le traitement
       - Appeler transformation(element) et retourner le résultat
       - Ajouter le tag "transformé:{nom}"
    3. Propriété `nb_transformes` : nombre d'éléments transformés
    """

    async def traiter(self, element: Element) -> Element | None:
        raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 5 : Enrichisseur
# ---------------------------------------------------------------------------

class Enrichisseur(Etape):
    """
    Enrichit les éléments avec des données supplémentaires (ex: appel API).

    TODO :
    1. __init__ prend : nom, queue_entree, queue_sortie,
       enrichisseur_fn (Callable[[Element], dict]) — retourne les métadonnées à ajouter
    2. Implémenter traiter() :
       - Simuler un délai async (0.03s) pour simuler un appel à une API
       - Appeler enrichisseur_fn(element) pour obtenir les métadonnées
       - Ajouter chaque métadonnée à element.metadata
       - Ajouter le tag "enrichi:{nom}"
       - Retourner l'element enrichi
    """

    async def traiter(self, element: Element) -> Element | None:
        raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 6 : Collecteur
# ---------------------------------------------------------------------------

class Collecteur:
    """
    Collecte les résultats finaux du pipeline.

    TODO :
    1. __init__ prend : queue_entree (asyncio.Queue)
    2. Méthode `collecter()` (async) qui :
       - Lit les éléments de queue_entree jusqu'au SENTINEL
       - Stocke chaque élément dans self._resultats
       - Appelle queue_entree.task_done() pour chaque élément
    3. Propriété `resultats` : retourne la liste des éléments collectés
    4. Propriété `nb_collectes` : nombre d'éléments collectés
    """

    async def collecter(self) -> None:
        raise NotImplementedError("À implémenter !")

    @property
    def resultats(self) -> list[Element]:
        raise NotImplementedError("À implémenter !")

    @property
    def nb_collectes(self) -> int:
        raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# À IMPLÉMENTER — Partie 7 : Pipeline
# ---------------------------------------------------------------------------

class Pipeline:
    """
    Orchestre toutes les étapes du pipeline.

    TODO :
    1. __init__ : crée les queues entre les étapes, initialise les composants
    2. Méthode `executer()` (async) qui :
       - Lance toutes les étapes en parallèle avec asyncio.gather()
       - Retourne les résultats collectés
    3. Méthode `statistiques()` qui retourne un dict avec :
       - "produits" : nombre d'éléments produits
       - "filtres" : nombre d'éléments filtrés
       - "transformes" : nombre d'éléments transformés
       - "collectes" : nombre d'éléments collectés
       - "duree" : durée totale en secondes

    Exemple d'utilisation :
        pipeline = Pipeline(
            source=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
            filtre=lambda e: e.valeur % 2 == 0,  # Garder les pairs
            transformation=lambda e: e.ajouter_metadata("carre", e.valeur ** 2),
            enrichissement=lambda e: {"pair": True, "racine": e.valeur ** 0.5},
        )
        resultats = await pipeline.executer()
    """

    def __init__(
        self,
        source: list[int],
        filtre: Callable[[Element], bool],
        transformation: Callable[[Element], Element],
        enrichissement: Callable[[Element], dict[str, Any]],
        taille_queue: int = 10,
    ) -> None:
        raise NotImplementedError("À implémenter !")

    async def executer(self) -> list[Element]:
        raise NotImplementedError("À implémenter !")

    def statistiques(self) -> dict[str, Any]:
        raise NotImplementedError("À implémenter !")


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

async def tester_element() -> None:
    """Test de la structure Element."""
    print("Test 0 : Element")
    e = Element(id=1, valeur=42)
    e.ajouter_tag("test").ajouter_metadata("info", "valeur")
    assert "test" in e.tags
    assert e.metadata["info"] == "valeur"
    print("  ✅ Element OK")


async def tester_producteur() -> None:
    """Test du Producteur."""
    print("\nTest 1 : Producteur")
    queue: asyncio.Queue[Element | None] = asyncio.Queue()
    prod = Producteur(source=[1, 2, 3], queue_sortie=queue, delai=0.01)

    await prod.produire()

    elements: list[Element] = []
    while True:
        item = queue.get_nowait()
        if item is SENTINEL:
            break
        elements.append(item)

    assert len(elements) == 3
    assert [e.valeur for e in elements] == [1, 2, 3]
    assert prod.nb_produits == 3
    print(f"  ✅ Producteur OK — {prod.nb_produits} éléments produits")


async def tester_filtreur() -> None:
    """Test du Filtreur."""
    print("\nTest 2 : Filtreur")
    entree: asyncio.Queue[Element | None] = asyncio.Queue()
    sortie: asyncio.Queue[Element | None] = asyncio.Queue()

    # Préparer les données d'entrée
    for i in range(1, 6):
        await entree.put(Element(id=i, valeur=i))
    await entree.put(SENTINEL)

    # Créer et exécuter le filtreur (garde les pairs)
    filtreur = Filtreur(
        nom="filtre-pairs",
        queue_entree=entree,
        queue_sortie=sortie,
        predicat=lambda e: e.valeur % 2 == 0,
    )
    await filtreur.executer()

    # Collecter les résultats
    elements: list[Element] = []
    while True:
        item = sortie.get_nowait()
        if item is SENTINEL:
            break
        elements.append(item)

    assert [e.valeur for e in elements] == [2, 4], f"Attendu [2, 4], obtenu {[e.valeur for e in elements]}"
    assert filtreur.nb_filtres == 3  # 1, 3, 5 filtrés
    print(f"  ✅ Filtreur OK — {len(elements)} gardés, {filtreur.nb_filtres} filtrés")


async def tester_pipeline_complet() -> None:
    """Test du pipeline complet."""
    print("\nTest 3 : Pipeline complet")

    source = list(range(1, 11))  # 1 à 10

    debut = time.perf_counter()
    pipeline = Pipeline(
        source=source,
        filtre=lambda e: e.valeur % 2 == 0,  # Garder les pairs : 2, 4, 6, 8, 10
        transformation=lambda e: e.ajouter_metadata("carre", e.valeur ** 2),
        enrichissement=lambda e: {"double": e.valeur * 2, "impair": False},
    )

    resultats = await pipeline.executer()
    duree = time.perf_counter() - debut

    # Vérifications
    assert len(resultats) == 5, f"Attendu 5 résultats (pairs), obtenu {len(resultats)}"
    valeurs = [e.valeur for e in resultats]
    assert all(v % 2 == 0 for v in valeurs), "Seuls les pairs doivent passer"

    for e in resultats:
        assert "carre" in e.metadata, "Doit avoir le carré"
        assert "double" in e.metadata, "Doit avoir le double"
        assert e.metadata["carre"] == e.valeur ** 2
        assert e.metadata["double"] == e.valeur * 2

    stats = pipeline.statistiques()
    assert stats["produits"] == 10
    assert stats["filtres"] == 5  # Les impairs
    assert stats["collectes"] == 5
    assert "duree" in stats

    print(f"  ✅ Pipeline OK — {len(resultats)} résultats en {duree:.2f}s")
    print(f"  📊 Stats : {stats}")


async def tester_pipeline_tous_filtres() -> None:
    """Test quand tous les éléments sont filtrés."""
    print("\nTest 4 : Pipeline — tous les éléments filtrés")

    pipeline = Pipeline(
        source=[1, 3, 5],
        filtre=lambda e: e.valeur % 2 == 0,  # Aucun pair
        transformation=lambda e: e,
        enrichissement=lambda e: {},
    )

    resultats = await pipeline.executer()
    assert len(resultats) == 0, "Aucun résultat attendu"
    print(f"  ✅ Pipeline avec filtre total OK")


async def main() -> None:
    """Exécute tous les tests."""
    print("🧪 EXERCICE 3 — Async Pipeline")
    print("=" * 50)

    try:
        await tester_element()
        await tester_producteur()
        await tester_filtreur()
        await tester_pipeline_complet()
        await tester_pipeline_tous_filtres()
        print("\n✅ Tous les tests passent ! Exercice terminé.")
    except NotImplementedError as e:
        print(f"\n⏳ À implémenter : {e}")
    except AssertionError as e:
        print(f"\n❌ Test échoué : {e}")


if __name__ == "__main__":
    asyncio.run(main())
