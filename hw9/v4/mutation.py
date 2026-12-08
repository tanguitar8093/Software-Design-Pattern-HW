"""變異策略；rate 是每個個體接受一次變異的機率。"""
from abc import ABC, abstractmethod
import random
from .models import Population


class Mutation(ABC):
    def mutate(self, offspring: Population, rate: float) -> Population:
        result = Population([individual.copy() for individual in offspring.individuals])
        for individual in result.individuals:
            if not individual.chromosome.genes or random.random() >= rate:
                continue
            self._mutate(individual)
            individual.fitness = float('-inf')
        return result

    @abstractmethod
    def _mutate(self, individual): ...


class RandomReplacement(Mutation):
    def _mutate(self, individual):
        index = random.randrange(len(individual.chromosome.genes))
        individual.chromosome.genes[index] = individual.randomGene(index)


class InversionMutation(Mutation):
    def _mutate(self, individual):
        genes = individual.chromosome.genes
        start, end = sorted(random.sample(range(len(genes) + 1), 2))
        genes[start:end] = reversed(genes[start:end])
