"""工廠決定如何建立，演算法決定何時與建立多少個。"""
from abc import ABC, abstractmethod
from random import Random
from .models import Chromosome, Gene, Individual
from .problems import OptimizationProblem, ProductionSchedulingProblem, ShoppingCartProblem


class IndividualFactory(ABC):
    def __init__(self, problem: OptimizationProblem, rng: Random | None = None):
        self.problem = problem
        self.rng = rng if rng is not None else Random()

    def _randomChromosome(self):
        return Chromosome([Gene(self.rng.randint(0, self.problem.geneLimit(index)))
                           for index in range(self.problem.geneCount())])

    def _zeroChromosome(self):
        return Chromosome([Gene(0) for _ in range(self.problem.geneCount())])

    @abstractmethod
    def createIndividual(self) -> Individual: ...

    @abstractmethod
    def createFallbackIndividual(self) -> Individual: ...


class SchedulingIndividualFactory(IndividualFactory):
    def __init__(self, problem: ProductionSchedulingProblem, rng: Random | None = None):
        super().__init__(problem, rng)

    def createIndividual(self) -> Individual:
        return Individual(self._randomChromosome())

    def createFallbackIndividual(self) -> Individual:
        return Individual(self._zeroChromosome())


class ShoppingIndividualFactory(IndividualFactory):
    def __init__(self, problem: ShoppingCartProblem, rng: Random | None = None):
        super().__init__(problem, rng)

    def createIndividual(self) -> Individual:
        return Individual(self._randomChromosome())

    def createFallbackIndividual(self) -> Individual:
        return Individual(self._zeroChromosome())
