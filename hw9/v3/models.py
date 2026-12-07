"""每個個體獨占可變染色體；copy 必須深複製基因。"""
from __future__ import annotations
from dataclasses import dataclass
from abc import ABC, abstractmethod
from .problems import ProductionSchedulingProblem, ShoppingCartProblem, validEncoding


@dataclass
class Gene:
    value: int


@dataclass
class Chromosome:
    genes: list[Gene]

    def copy(self) -> Chromosome:
        return Chromosome([Gene(g.value) for g in self.genes])


class Individual(ABC):
    def __init__(self, chromosome: Chromosome, fitness: float = float('-inf')):
        self.chromosome = chromosome
        self.fitness = fitness

    @abstractmethod
    def evaluateFitness(self) -> float: ...

    @abstractmethod
    def isFeasible(self) -> bool: ...

    @abstractmethod
    def geneLimit(self, index: int) -> int: ...

    @abstractmethod
    def copy(self) -> Individual: ...


class SchedulingIndividual(Individual):
    def __init__(self, chromosome: Chromosome, problem: ProductionSchedulingProblem,
                 fitness: float = float('-inf')):
        super().__init__(chromosome, fitness)
        self.problem = problem

    def geneLimit(self, index: int) -> int:
        return self.problem.geneLimit(index)

    def copy(self) -> SchedulingIndividual:
        return SchedulingIndividual(self.chromosome.copy(), self.problem, self.fitness)

    def isFeasible(self) -> bool:
        return (validEncoding(self, self.problem.geneCount())
                and all(g.value < self.problem.machineCount for g in self.chromosome.genes))

    def evaluateFitness(self) -> float:
        if not self.isFeasible():
            return float('-inf')
        loads = [0] * self.problem.machineCount
        for gene, (_, duration) in zip(self.chromosome.genes, self.problem.jobs):
            loads[gene.value] += duration
        return -float(max(loads))


class ShoppingIndividual(Individual):
    def __init__(self, chromosome: Chromosome, problem: ShoppingCartProblem,
                 fitness: float = float('-inf')):
        super().__init__(chromosome, fitness)
        self.problem = problem

    def geneLimit(self, index: int) -> int:
        return self.problem.geneLimit(index)

    def copy(self) -> ShoppingIndividual:
        return ShoppingIndividual(self.chromosome.copy(), self.problem, self.fitness)

    def _totals(self):
        quantities = [gene.value for gene in self.chromosome.genes]
        return (sum(q * p['price'] for q, p in zip(quantities, self.problem.products)),
                sum(q * p['weight'] for q, p in zip(quantities, self.problem.products)))

    def isFeasible(self) -> bool:
        if not validEncoding(self, self.problem.geneCount()):
            return False
        cost, weight = self._totals()
        return cost <= self.problem.budget and weight <= self.problem.capacity

    def evaluateFitness(self) -> float:
        if not validEncoding(self, self.problem.geneCount()):
            return float('-inf')
        cost, weight = self._totals()
        if cost > self.problem.budget or weight > self.problem.capacity:
            return -(max(0, cost - self.problem.budget) / self.problem.budget
                     + max(0, weight - self.problem.capacity) / self.problem.capacity)
        return float(sum(gene.value * self.problem.preferences[p['category']]
                         for gene, p in zip(self.chromosome.genes, self.problem.products)))


@dataclass
class Population:
    individuals: list[Individual]
