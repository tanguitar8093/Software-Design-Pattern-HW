"""共用演化流程：不以問題字串或策略代碼做分支。"""
from .models import Individual, Population
from .factories import IndividualFactory
from .selection import Selection
from .crossover import Crossover
from .mutation import Mutation
from .problems import OptimizationProblem


class GeneticAlgorithm:
    def __init__(self, problem: OptimizationProblem, individualFactory: IndividualFactory,
                 selection: Selection, crossover: Crossover, mutation: Mutation):
        if individualFactory.problem is not problem:
            raise ValueError('演算法與工廠須持有同一份問題資料')
        self.problem = problem
        self.individualFactory = individualFactory
        self.selection = selection
        self.crossover = crossover
        self.mutation = mutation

    def initializePopulation(self, size: int) -> Population:
        return Population([self.individualFactory.createIndividual() for _ in range(size)])

    def evaluatePopulation(self, population: Population) -> None:
        for individual in population.individuals:
            individual.fitness = self.problem.evaluateFitness(individual)

    def findBestIndividual(self, population: Population) -> Individual:
        feasible = [individual for individual in population.individuals if self.problem.isFeasible(individual)]
        if not feasible:
            raise ValueError('種群沒有可行個體')
        return max(feasible, key=lambda individual: individual.fitness).copy()

    def terminationCondition(self, iteration: int, maximumIterations: int) -> bool:
        return iteration >= maximumIterations

    def run(self, populationSize: int, maximumIterations: int,
            crossoverRate: float = 0.8, mutationRate: float = 0.2) -> Individual:
        if type(populationSize) is not int or populationSize < 2:
            raise ValueError('種群至少兩個個體')
        if type(maximumIterations) is not int or maximumIterations < 0:
            raise ValueError('迭代次數須為非負整數')
        if not 0 <= crossoverRate <= 1 or not 0 <= mutationRate <= 1:
            raise ValueError('交配率與變異率必須介於 0 和 1')
        # 保底個體不占種群名額；推薦全零、排程全部分配機器 0。
        fallback = self.individualFactory.createFallbackIndividual()
        self.evaluatePopulation(Population([fallback]))
        if not self.problem.isFeasible(fallback):
            raise ValueError('工廠的保底個體必須可行')
        best = fallback.copy()
        currentPopulation = self.initializePopulation(populationSize)
        self.evaluatePopulation(currentPopulation)
        iteration = 0
        while True:
            for individual in currentPopulation.individuals:
                if self.problem.isFeasible(individual) and individual.fitness > best.fitness:
                    best = individual.copy()
            if self.terminationCondition(iteration, maximumIterations):
                return best
            parents = self.selection.select(currentPopulation)
            offspring = self.crossover.crossover(parents, crossoverRate)
            currentPopulation = self.mutation.mutate(offspring, self.problem, mutationRate)
            self.evaluatePopulation(currentPopulation)
            iteration += 1
