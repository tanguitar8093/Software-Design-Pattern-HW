from __future__ import annotations

from ..models.individual.individual import Individual
from ..models.population import Population


class GeneticAlgorithm:
    _selection: int
    _crossover: int
    _mutation: int

    def run(self, populationSize: int, maximumIterations: int,
            crossoverRate: float, mutationRate: float) -> Individual:
        ...

    def initializePopulation(self, size: int) -> Population:
        ...

    def evaluatePopulation(self, population: Population) -> None:
        ...

    def findBestIndividual(self, population: Population) -> Individual:
        ...

    def terminationCondition(self, iteration: int, maximumIterations: int) -> bool:
        ...
