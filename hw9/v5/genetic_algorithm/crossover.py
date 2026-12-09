"""交配策略共用配對與機率流程，子類別決定交換哪些位置。"""
from abc import ABC, abstractmethod
import random
from ..models import Population


class Crossover(ABC):
    def crossover(self, parents: Population, rate: float) -> Population:
        offspring = [parent.copy() for parent in parents.individuals]
        random.shuffle(offspring)
        for i in range(0, len(offspring) - 1, 2):
            first = offspring[i].chromosome.genes
            second = offspring[i + 1].chromosome.genes
            length = max(len(first), len(second))
            if random.random() >= rate or length < 2:
                continue
            indices = set(self._indices(length))
            firstSource, secondSource = list(first), list(second)
            first[:] = [source[index] for index in range(length)
                        for source in [secondSource if index in indices else firstSource]
                        if index < len(source)]
            second[:] = [source[index] for index in range(length)
                         for source in [firstSource if index in indices else secondSource]
                         if index < len(source)]
            offspring[i].fitness = offspring[i + 1].fitness = float('-inf')
        return Population(offspring)

    @abstractmethod
    def _indices(self, length: int): ...


class SinglePointCrossover(Crossover):
    def _indices(self, length):
        return range(random.randrange(1, length), length)


class TwoPointCrossover(Crossover):
    def _indices(self, length):
        start, end = sorted(random.sample(range(length + 1), 2))
        return range(start, end)


class UniformCrossover(Crossover):
    def _indices(self, length):
        return [index for index in range(length) if random.random() < 0.5]
