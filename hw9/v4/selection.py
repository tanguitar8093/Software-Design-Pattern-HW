"""選擇策略：三人錦標賽與排名權重。"""
from abc import ABC, abstractmethod
import random
from .models import Population


class Selection(ABC):
    @abstractmethod
    def select(self, population: Population) -> Population: ...


class TournamentSelection(Selection):
    def select(self, population: Population) -> Population:
        size = len(population.individuals)
        if not size:
            raise ValueError('不能從空種群選擇父母')
        parents = [max(random.sample(population.individuals, min(3, size)),
                       key=lambda individual: individual.fitness) for _ in range(size)]
        return Population([parent.copy() for parent in parents])


class RankSelection(Selection):
    def select(self, population: Population) -> Population:
        size = len(population.individuals)
        if not size:
            raise ValueError('不能從空種群選擇父母')
        ranked = sorted(population.individuals, key=lambda individual: individual.fitness)
        parents = random.choices(ranked, weights=range(1, size + 1), k=size)
        return Population([parent.copy() for parent in parents])
