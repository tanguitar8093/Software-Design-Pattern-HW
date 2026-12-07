"""交配策略共用配對與機率流程，子類別決定交換哪些位置。"""
from abc import ABC, abstractmethod
from random import Random
from .models import Population


class Crossover(ABC):
    def __init__(self, rng: Random | None = None):
        self.rng = rng if rng is not None else Random()

    def crossover(self, parents: Population, rate: float) -> Population:
        offspring = [parent.copy() for parent in parents.individuals]
        self.rng.shuffle(offspring)
        for i in range(0, len(offspring) - 1, 2):
            first = offspring[i].chromosome.genes
            second = offspring[i + 1].chromosome.genes
            if len(first) != len(second):
                raise ValueError('交配父母必須使用相同長度與意義的編碼')
            if self.rng.random() >= rate or len(first) < 2:
                continue
            for index in self._indices(len(first)):
                first[index], second[index] = second[index], first[index]
            offspring[i].fitness = offspring[i + 1].fitness = float('-inf')
        return Population(offspring)

    @abstractmethod
    def _indices(self, length: int): ...


class SinglePointCrossover(Crossover):
    def _indices(self, length):
        return range(self.rng.randrange(1, length), length)


class TwoPointCrossover(Crossover):
    def _indices(self, length):
        start, end = sorted(self.rng.sample(range(length + 1), 2))
        return range(start, end)


class UniformCrossover(Crossover):
    def _indices(self, length):
        return [index for index in range(length) if self.rng.random() < 0.5]
