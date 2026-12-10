from __future__ import annotations

from ..factories.individual_factory import IndividualFactory
from ..models.individual.individual import Individual
from ..models.population import Population
from ..strategies.crossover.crossover import Crossover
from ..strategies.mutation.mutation import Mutation
from ..strategies.selection.selection import Selection


class GeneticAlgorithm:
    _individualFactory: IndividualFactory
    _selection: Selection
    _crossover: Crossover
    _mutation: Mutation

    def __init__(
        self,
        individualFactory: IndividualFactory,
        selection: Selection,
        crossover: Crossover,
        mutation: Mutation,
    ) -> None:
        self._individualFactory = individualFactory
        self._selection = selection
        self._crossover = crossover
        self._mutation = mutation

    def run(
        self,
        populationSize: int,
        maximumIterations: int,
        crossoverRate: float,
        mutationRate: float,
    ) -> Individual:
        if type(populationSize) is not int or populationSize < 2:
            raise ValueError("種群至少需要兩個個體")
        if type(maximumIterations) is not int or maximumIterations < 0:
            raise ValueError("迭代次數須為非負整數")
        if not 0 <= crossoverRate <= 1 or not 0 <= mutationRate <= 1:
            raise ValueError("交配率與變異率必須介於 0 和 1")

        currentPopulation = self.initializePopulation(populationSize)
        self.evaluatePopulation(currentPopulation)
        iteration = 0
        while not self.terminationCondition(iteration, maximumIterations):
            parents = self._selection.select(currentPopulation)
            offspring = self._crossover.crossover(parents, crossoverRate)
            nextPopulation = self._mutation.mutate(offspring, mutationRate)
            # 不可行子代以已選父代的副本替換，維持種群大小及可行性。
            for index, individual in enumerate(nextPopulation.individuals):
                if not individual.isFeasible():
                    nextPopulation.individuals[index] = parents.individuals[
                        index
                    ].copy()
            self.evaluatePopulation(nextPopulation)
            currentPopulation = nextPopulation
            iteration += 1
        return self.findBestIndividual(currentPopulation)

    def initializePopulation(self, size: int) -> Population:
        if type(size) is not int or size < 1:
            raise ValueError("種群大小須為正整數")
        return Population(
            [self._individualFactory.createIndividual() for _ in range(size)]
        )

    def evaluatePopulation(self, population: Population) -> None:
        for individual in population.individuals:
            individual.fitness = individual.evaluateFitness()

    def findBestIndividual(self, population: Population) -> Individual:
        feasible = [
            individual
            for individual in population.individuals
            if individual.isFeasible()
        ]
        if not feasible:
            raise ValueError("種群沒有可行個體")
        return max(feasible, key=lambda individual: individual.fitness).copy()

    def terminationCondition(self, iteration: int, maximumIterations: int) -> bool:
        return iteration >= maximumIterations
