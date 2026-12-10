from __future__ import annotations

from ..models.individual.individual import Individual
from ..models.population import Population
from ..strategies.crossover.crossover import Crossover
from ..strategies.mutation.mutation import Mutation
from ..strategies.selection.selection import Selection


class GeneticAlgorithm:
    _selection: Selection
    _crossover: Crossover
    _mutation: Mutation

    def run(
        self,
        populationSize: int,
        maximumIterations: int,
        crossoverRate: float,
        mutationRate: float,
    ) -> Individual:
        # TODO: 待種群初始化與策略設定方式確定後，串接完整演化流程：
        # 初始化種群 → 評分 → 依序篩選、交配、變異及重新評分，
        # 直到 terminationCondition 成立，再回傳 findBestIndividual。
        # TODO: 圖中未定義不可行子代的處理方式，暫不補入替換規則。
        ...

    def initializePopulation(self, size: int) -> Population:
        # TODO: 圖中有 IndividualFactory 關聯，但未定義對應屬性或
        # 傳入方式；待確認如何取得工廠，再建立 size 個個體。
        ...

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

    def terminationCondition(
        self, iteration: int, maximumIterations: int
    ) -> bool:
        return iteration >= maximumIterations
