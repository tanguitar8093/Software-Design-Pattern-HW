"""只列異動工廠：初始化依個體契約生成基因，不再固定 randint。"""
from abc import ABC, abstractmethod
from random import Random

from .models import Chromosome, Gene, Individual, SchedulingIndividual, ShoppingIndividual


class IndividualFactory(ABC):
    def __init__(self, problem, rng: Random | None = None):
        # problem 不再強迫實作整數範圍介面；內容由具體工廠與個體決定。
        self.problem = problem
        self.rng = rng if rng is not None else Random()

    def _randomChromosome(self, prototype: Individual) -> Chromosome:
        return Chromosome([prototype.randomGene(index, self.rng)
                           for index in range(len(prototype.chromosome.genes))])

    @abstractmethod
    def createIndividual(self) -> Individual: ...

    @abstractmethod
    def createFallbackIndividual(self) -> Individual: ...


class SchedulingIndividualFactory(IndividualFactory):
    def createIndividual(self) -> SchedulingIndividual:
        prototype = self.createFallbackIndividual()
        return SchedulingIndividual(self._randomChromosome(prototype), self.problem)

    def createFallbackIndividual(self) -> SchedulingIndividual:
        return SchedulingIndividual(
            Chromosome([Gene(0) for _ in range(self.problem.geneCount())]), self.problem)


class ShoppingIndividualFactory(IndividualFactory):
    def createIndividual(self) -> ShoppingIndividual:
        prototype = self.createFallbackIndividual()
        return ShoppingIndividual(self._randomChromosome(prototype), self.problem)

    def createFallbackIndividual(self) -> ShoppingIndividual:
        return ShoppingIndividual(
            Chromosome([Gene(0) for _ in range(self.problem.geneCount())]), self.problem)
