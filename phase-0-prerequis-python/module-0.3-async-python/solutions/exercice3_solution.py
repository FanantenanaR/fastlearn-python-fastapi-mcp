"""
Solution — Exercice 3 : Async Pipeline
"""
import asyncio
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable

@dataclass
class Element:
    id: int
    valeur: int
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    timestamp_creation: float = field(default_factory=time.monotonic)

    def ajouter_tag(self, tag: str) -> "Element":
        self.tags.append(tag)
        return self

    def ajouter_metadata(self, cle: str, valeur: Any) -> "Element":
        self.metadata[cle] = valeur
        return self

SENTINEL = None

class Etape(ABC):
    def __init__(self, nom: str, queue_entree: asyncio.Queue | None, queue_sortie: asyncio.Queue | None) -> None:
        self._nom = nom
        self._queue_entree = queue_entree
        self._queue_sortie = queue_sortie
        self._nb_traites = 0

    @property
    def nom(self) -> str:
        return self._nom

    @abstractmethod
    async def traiter(self, element: Element) -> Element | None: ...

    async def executer(self) -> None:
        assert self._queue_entree is not None
        while True:
            item = await self._queue_entree.get()
            if item is SENTINEL:
                self._queue_entree.task_done()
                if self._queue_sortie is not None:
                    await self._queue_sortie.put(SENTINEL)
                break
            resultat = await self.traiter(item)
            if resultat is not None:
                self._nb_traites += 1
                if self._queue_sortie is not None:
                    await self._queue_sortie.put(resultat)
            self._queue_entree.task_done()


class Producteur:
    def __init__(self, source: list[int], queue_sortie: asyncio.Queue, delai: float = 0.05) -> None:
        self._source = source
        self._queue_sortie = queue_sortie
        self._delai = delai
        self._nb_produits = 0

    @property
    def nb_produits(self) -> int:
        return self._nb_produits

    async def produire(self) -> None:
        for i, val in enumerate(self._source):
            elem = Element(id=i, valeur=val)
            await self._queue_sortie.put(elem)
            self._nb_produits += 1
            await asyncio.sleep(self._delai)
        await self._queue_sortie.put(SENTINEL)


class Filtreur(Etape):
    def __init__(self, nom: str, queue_entree: asyncio.Queue, queue_sortie: asyncio.Queue, predicat: Callable[[Element], bool]) -> None:
        super().__init__(nom, queue_entree, queue_sortie)
        self._predicat = predicat
        self._nb_filtres = 0

    @property
    def nb_filtres(self) -> int:
        return self._nb_filtres

    async def traiter(self, element: Element) -> Element | None:
        if self._predicat(element):
            element.ajouter_tag("filtré:ok")
            return element
        self._nb_filtres += 1
        return None


class Transformateur(Etape):
    def __init__(self, nom: str, queue_entree: asyncio.Queue, queue_sortie: asyncio.Queue, transformation: Callable[[Element], Element]) -> None:
        super().__init__(nom, queue_entree, queue_sortie)
        self._transformation = transformation

    @property
    def nb_transformes(self) -> int:
        return self._nb_traites

    async def traiter(self, element: Element) -> Element | None:
        await asyncio.sleep(0.02)
        result = self._transformation(element)
        result.ajouter_tag(f"transformé:{self._nom}")
        return result


class Enrichisseur(Etape):
    def __init__(self, nom: str, queue_entree: asyncio.Queue, queue_sortie: asyncio.Queue, enrichisseur_fn: Callable[[Element], dict[str, Any]]) -> None:
        super().__init__(nom, queue_entree, queue_sortie)
        self._enrichisseur_fn = enrichisseur_fn

    async def traiter(self, element: Element) -> Element | None:
        await asyncio.sleep(0.03)
        metadata = self._enrichisseur_fn(element)
        for k, v in metadata.items():
            element.ajouter_metadata(k, v)
        element.ajouter_tag(f"enrichi:{self._nom}")
        return element


class Collecteur:
    def __init__(self, queue_entree: asyncio.Queue) -> None:
        self._queue_entree = queue_entree
        self._resultats: list[Element] = []

    @property
    def resultats(self) -> list[Element]:
        return self._resultats

    @property
    def nb_collectes(self) -> int:
        return len(self._resultats)

    async def collecter(self) -> None:
        while True:
            item = await self._queue_entree.get()
            if item is SENTINEL:
                self._queue_entree.task_done()
                break
            self._resultats.append(item)
            self._queue_entree.task_done()


class Pipeline:
    def __init__(self, source: list[int], filtre: Callable[[Element], bool],
                 transformation: Callable[[Element], Element],
                 enrichissement: Callable[[Element], dict[str, Any]],
                 taille_queue: int = 10) -> None:
        self._source = source
        self._debut: float = 0.0
        self._fin: float = 0.0

        q0: asyncio.Queue[Element | None] = asyncio.Queue(taille_queue)
        q1: asyncio.Queue[Element | None] = asyncio.Queue(taille_queue)
        q2: asyncio.Queue[Element | None] = asyncio.Queue(taille_queue)
        q3: asyncio.Queue[Element | None] = asyncio.Queue(taille_queue)

        self._producteur = Producteur(source, q0)
        self._filtreur = Filtreur("filtre", q0, q1, filtre)
        self._transformateur = Transformateur("transform", q1, q2, transformation)
        self._enrichisseur = Enrichisseur("enrichir", q2, q3, enrichissement)
        self._collecteur = Collecteur(q3)

    async def executer(self) -> list[Element]:
        self._debut = time.perf_counter()
        await asyncio.gather(
            self._producteur.produire(),
            self._filtreur.executer(),
            self._transformateur.executer(),
            self._enrichisseur.executer(),
            self._collecteur.collecter(),
        )
        self._fin = time.perf_counter()
        return self._collecteur.resultats

    def statistiques(self) -> dict[str, Any]:
        return {
            "produits": self._producteur.nb_produits,
            "filtres": self._filtreur.nb_filtres,
            "transformes": self._transformateur.nb_transformes,
            "collectes": self._collecteur.nb_collectes,
            "duree": round(self._fin - self._debut, 3),
        }


async def main() -> None:
    print("✅ SOLUTION — Exercice 3 : Async Pipeline")
    pipeline = Pipeline(
        source=list(range(1, 11)),
        filtre=lambda e: e.valeur % 2 == 0,
        transformation=lambda e: e.ajouter_metadata("carre", e.valeur ** 2),
        enrichissement=lambda e: {"double": e.valeur * 2},
    )
    resultats = await pipeline.executer()
    assert len(resultats) == 5
    print(f"✅ {len(resultats)} résultats — Stats : {pipeline.statistiques()}")

if __name__ == "__main__":
    asyncio.run(main())
