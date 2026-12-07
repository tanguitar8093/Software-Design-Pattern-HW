"""變異策略；rate 是每個個體接受一次變異的機率。"""
from abc import ABC, abstractmethod
from random import Random
from .models import Population
from .problems import OptimizationProblem


class Mutation(ABC):
    def __init__(self, rng: Random | None = None):
        self.rng = rng if rng is not None else Random()

    def mutate(self, offspring: Population, problem: OptimizationProblem, rate: float) -> Population:
        result = Population([individual.copy() for individual in offspring.individuals])
        for individual in result.individuals:
            if not individual.chromosome.genes or self.rng.random() >= rate:
                continue
            self._mutate(individual, problem)
            individual.fitness = float('-inf')
        return result

    @abstractmethod
    def _mutate(self, individual, problem): ...


class RandomReplacement(Mutation):
    def _mutate(self, individual, problem):
        index = self.rng.randrange(len(individual.chromosome.genes))
        individual.chromosome.genes[index].value = self.rng.randint(0, problem.geneLimit(index))


class InversionMutation(Mutation):
    def _mutate(self, individual, problem):
        genes = individual.chromosome.genes
        start, end = sorted(self.rng.sample(range(len(genes) + 1), 2))
        genes[start:end] = reversed(genes[start:end])
