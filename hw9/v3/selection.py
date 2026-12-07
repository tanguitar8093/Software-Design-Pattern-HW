"""選擇策略：沿用 v1 的三人錦標賽與排名權重。"""
from abc import ABC, abstractmethod
from random import Random
from .models import Population


class Selection(ABC):
    def __init__(self, rng: Random | None = None):
        self.rng = rng if rng is not None else Random()

    @abstractmethod
    def select(self, population: Population) -> Population: ...


class TournamentSelection(Selection):
    def select(self, population: Population) -> Population:
        size = len(population.individuals)
        if not size:
            raise ValueError('不能從空種群選擇父母')
        parents = [max(self.rng.sample(population.individuals, min(3, size)),
                       key=lambda individual: individual.fitness) for _ in range(size)]
        return Population([parent.copy() for parent in parents])


class RankSelection(Selection):
    def select(self, population: Population) -> Population:
        size = len(population.individuals)
        if not size:
            raise ValueError('不能從空種群選擇父母')
        ranked = sorted(population.individuals, key=lambda individual: individual.fitness)
        parents = self.rng.choices(ranked, weights=range(1, size + 1), k=size)
        return Population([parent.copy() for parent in parents])
