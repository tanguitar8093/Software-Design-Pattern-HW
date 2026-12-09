"""共用演化流程：不以問題字串或策略代碼做分支。"""
from ..models import Individual, Population
from ..factories import IndividualFactory
from .selection import Selection
from .crossover import Crossover
from .mutation import Mutation


class GeneticAlgorithm:
    def __init__(self, individualFactory: IndividualFactory,
                 selection: Selection, crossover: Crossover, mutation: Mutation):
        self.individualFactory = individualFactory
        self.selection = selection
        self.crossover = crossover
        self.mutation = mutation

    def initializePopulation(self, size: int) -> Population:
        return Population([self.individualFactory.createIndividual() for _ in range(size)])

    def evaluatePopulation(self, population: Population) -> None:
        for individual in population.individuals:
            individual.fitness = individual.evaluateFitness()

    def findBestIndividual(self, population: Population) -> Individual:
        feasible = [individual for individual in population.individuals if individual.isFeasible()]
        if not feasible:
            raise ValueError('種群沒有可行個體')
        return max(feasible, key=lambda individual: individual.fitness).copy()

    def terminationCondition(self, iteration: int, maximumIterations: int) -> bool:
        return iteration >= maximumIterations

    def run(self, populationSize: int, maximumIterations: int,
            crossoverRate: float, mutationRate: float) -> Individual:
        if type(populationSize) is not int or populationSize < 2:
            raise ValueError('種群至少兩個個體')
        if type(maximumIterations) is not int or maximumIterations < 0:
            raise ValueError('迭代次數須為非負整數')
        if not 0 <= crossoverRate <= 1 or not 0 <= mutationRate <= 1:
            raise ValueError('交配率與變異率必須介於 0 和 1')
        currentPopulation = self.initializePopulation(populationSize)
        self.evaluatePopulation(currentPopulation)
        iteration = 0
        while not self.terminationCondition(iteration, maximumIterations):
            parents = self.selection.select(currentPopulation)
            offspring = self.crossover.crossover(parents, crossoverRate)
            nextPopulation = self.mutation.mutate(offspring, mutationRate)
            # 不可行子代不進入下一代，該位置保留一個已選出的父代。
            for index, individual in enumerate(nextPopulation.individuals):
                if not individual.isFeasible():
                    nextPopulation.individuals[index] = parents.individuals[index].copy()
            self.evaluatePopulation(nextPopulation)
            currentPopulation = nextPopulation
            iteration += 1
        return self.findBestIndividual(currentPopulation)
