"""基因演算法的初始化、評估、篩選、交配與變異流程。"""

from __future__ import annotations

import random

from models import Chromosome, Gene, Individual, Population


class GeneticAlgorithm:
    # 篩選：1 錦標賽、2 排序；交配：1 單點、2 雙點、3 均勻；
    # 變異：1 隨機替換、2 反轉一段基因的排列順序。
    def __init__(self, problem: str, *,
                 machineCount: int = 0, workerCount: int = 0,
                 jobs: list[tuple[str, int]] | None = None,
                 products: list[dict] | None = None,
                 budget: int = 0, capacity: int = 0,
                 preferences: dict[str, float] | None = None):
        if problem not in ("schedule", "recommendation"):
            raise ValueError("problem 必須是 schedule 或 recommendation")
        if problem == "schedule" and (not jobs or machineCount < 1 or workerCount < machineCount):
            raise ValueError("排程須提供工作與機器，且每台機器至少配置一名工人")
        if problem == "recommendation" and (not products or not preferences or budget <= 0 or capacity <= 0):
            raise ValueError("推薦須提供商品、喜好度與正數的預算及承重")
        self.problem = problem
        self.maximumNumberOfIterations = 0
        self.machineCount = machineCount
        self.workerCount = workerCount
        self.jobs = list(jobs or [])
        self.products = [dict(product) for product in products or []]
        self.budget = budget
        self.capacity = capacity
        self.preferences = dict(preferences or {})


    # 取得指定位置基因的最大允許值。
    def _geneLimit(self, index: int) -> int:
        if self.problem == "schedule":
            return self.machineCount - 1
        product = self.products[index]
        return min(self.budget // product["price"], self.capacity // product["weight"])

    def initializePopulation(self, populationSize: int) -> Population:
        individuals = []
        length = len(self.jobs) if self.problem == "schedule" else len(self.products)
        for _ in range(populationSize):
            genes = [Gene(random.randint(0, self._geneLimit(i))) for i in range(length)]
            individuals.append(Individual(Chromosome(genes)))
        return Population(individuals)

    def evaluateFitness(self, individual: Individual) -> float:
        # 第一版評分選擇（題目未提供公式）：
        # 排程取負的最晚完工時間，讓時間越短、適應度越高。
        # 題目沒有成本單價，因此此版沒有另外計算生產成本。
        # 推薦加總「數量 × 類別喜好度」；超過預算或承重給負分。
        if self.problem == "schedule":
            loads = [0] * self.machineCount
            for gene, (_, duration) in zip(individual.chromosome.genes, self.jobs):
                loads[gene.value] += duration
            # 每台機器固定配置一名工人。
            return -float(max(loads))
        quantities = [gene.value for gene in individual.chromosome.genes]
        cost = sum(q * p["price"] for q, p in zip(quantities, self.products))
        weight = sum(q * p["weight"] for q, p in zip(quantities, self.products))
        if cost > self.budget or weight > self.capacity:
            return -(max(0, cost - self.budget) / self.budget
                     + max(0, weight - self.capacity) / self.capacity)
        return sum(q * self.preferences[p["category"]] for q, p in zip(quantities, self.products))

    def selection(self, population: Population, selectionMethod: int) -> Population:
        size = len(population.individuals)
        # 第一版設定：每次抽三名比賽，重複選取以產生足夠的配對父母。
        if selectionMethod == 1:
            parents = [
                max(random.sample(population.individuals, min(3, size)), key=lambda x: x.fitness)
                for _ in range(size)
            ]
        elif selectionMethod == 2:
            ranked = sorted(population.individuals, key=lambda x: x.fitness)
            parents = random.choices(ranked, weights=range(1, size + 1), k=size)
        else:
            raise ValueError("未知的篩選方法")
        return Population([parent.copy() for parent in parents])

    def crossover(self, parents: Population, crossoverMethod: int, crossoverRate: float) -> Population:
        offspring = [parent.copy() for parent in parents.individuals]
        random.shuffle(offspring)
        for i in range(0, len(offspring) - 1, 2):
            first = offspring[i].chromosome.genes
            second = offspring[i + 1].chromosome.genes
            if random.random() >= crossoverRate or len(first) < 2:
                continue
            if crossoverMethod == 1:
                indices = range(random.randrange(1, len(first)), len(first))
            elif crossoverMethod == 2:
                start, end = sorted(random.sample(range(len(first) + 1), 2))
                indices = range(start, end)
            elif crossoverMethod == 3:
                indices = [j for j in range(len(first)) if random.random() < 0.5]
            else:
                raise ValueError("未知的交配方法")
            for j in indices:
                first[j], second[j] = second[j], first[j]
        return Population(offspring)

    def mutate(self, offspring: Population, mutationMethod: int, mutationRate: float) -> Population:
        # mutationRate 是每個個體接受一次變異操作的機率。
        result = Population([individual.copy() for individual in offspring.individuals])
        for individual in result.individuals:
            if random.random() >= mutationRate:
                continue
            genes = individual.chromosome.genes
            if mutationMethod == 1:
                index = random.randrange(len(genes))
                genes[index].value = random.randint(0, self._geneLimit(index))
            elif mutationMethod == 2:
                start, end = sorted(random.sample(range(len(genes) + 1), 2))
                genes[start:end] = reversed(genes[start:end])
                # 只反轉排列；若推薦結果超出預算或承重，由適應度扣分。
            else:
                raise ValueError("未知的變異方法")
        return result

    def terminationCondition(self, iteration: int, maximumNumberOfIterations: int) -> bool:
        return iteration >= maximumNumberOfIterations

    def findBestIndividual(self, population: Population) -> Individual:
        return max(population.individuals, key=lambda individual: individual.fitness).copy()

    def _isFeasibleRecommendation(self, individual: Individual) -> bool:
        quantities = [gene.value for gene in individual.chromosome.genes]
        cost = sum(q * p["price"] for q, p in zip(quantities, self.products))
        weight = sum(q * p["weight"] for q, p in zip(quantities, self.products))
        return cost <= self.budget and weight <= self.capacity

    def run(self, populationSize: int, maximumNumberOfIterations: int,
            selectionMethod: int = 1, crossoverMethod: int = 1,
            crossoverRate: float = 0.8, mutationMethod: int = 1,
            mutationRate: float = 0.2) -> Individual:
        if populationSize < 2 or maximumNumberOfIterations < 0:
            raise ValueError("種群至少兩個個體，迭代次數不可為負")
        if not 0 <= crossoverRate <= 1 or not 0 <= mutationRate <= 1:
            raise ValueError("交配率與變異率必須介於 0 和 1")
        if selectionMethod not in (1, 2) or crossoverMethod not in (1, 2, 3) or mutationMethod not in (1, 2):
            raise ValueError("演算法方法代碼不合法")
        self.maximumNumberOfIterations = maximumNumberOfIterations
        currentPopulation = self.initializePopulation(populationSize)
        for individual in currentPopulation.individuals:
            individual.fitness = self.evaluateFitness(individual)
        if self.problem == "recommendation":
            # 空清單一定不超限；即使隨機種群全超限，也有可行答案。
            bestFeasible = Individual(Chromosome([Gene(0) for _ in self.products]))
            bestFeasible.fitness = self.evaluateFitness(bestFeasible)
            for individual in currentPopulation.individuals:
                if (self._isFeasibleRecommendation(individual)
                        and individual.fitness > bestFeasible.fitness):
                    bestFeasible = individual.copy()
        iteration = 0
        while not self.terminationCondition(iteration, maximumNumberOfIterations):
            parents = self.selection(currentPopulation, selectionMethod)
            offspring = self.crossover(parents, crossoverMethod, crossoverRate)
            newPopulation = self.mutate(offspring, mutationMethod, mutationRate)
            for individual in newPopulation.individuals:
                individual.fitness = self.evaluateFitness(individual)
                if (self.problem == "recommendation"
                        and self._isFeasibleRecommendation(individual)
                        and individual.fitness > bestFeasible.fitness):
                    bestFeasible = individual.copy()
            currentPopulation = newPopulation
            iteration += 1
        if self.problem == "recommendation":
            return bestFeasible
        return self.findBestIndividual(currentPopulation)
