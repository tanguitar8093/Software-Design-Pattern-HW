"""選擇策略：錦標賽與排名權重。"""
from abc import ABC, abstractmethod
import random
from ..models import Population


class Selection(ABC):
    @abstractmethod
    def select(self, population: Population) -> Population: ...


class TournamentSelection(Selection):
    def __init__(self, tournamentSize: int):
        if tournamentSize < 1:
            raise ValueError('錦標賽每組人數須為正整數')
        self.tournamentSize = tournamentSize

    def select(self, population: Population) -> Population:
        size = len(population.individuals)
        if not size:
            raise ValueError('不能從空種群選擇父母')
        parents = [max(random.sample(population.individuals, min(self.tournamentSize, size)),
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
