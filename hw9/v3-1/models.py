"""差異版：只列變更類別；舊具體個體的評分與驗證直接沿用 v3。"""
from __future__ import annotations

from abc import ABC, abstractmethod
from copy import deepcopy
from dataclasses import dataclass
from random import Random
from typing import Generic, TypeVar

from hw9.v3.models import (
    SchedulingIndividual as V3SchedulingIndividual,
    ShoppingIndividual as V3ShoppingIndividual,
)

T = TypeVar('T')


@dataclass
class Gene(Generic[T]):
    #可為 bool、int、字母或領域值。
    value: T


@dataclass
class Chromosome(Generic[T]):
    genes: list[Gene[T]]

    def copy(self) -> Chromosome[T]:
        # v3 只建立新 Gene，若 value 是可變物件仍會共用；現在連值一起複製。
        return deepcopy(self)


class Individual(ABC, Generic[T]):
    """Product：共同介面不再要求所有基因都具有整數上限。"""

    def __init__(self, chromosome: Chromosome[T], fitness: float = float('-inf')):
        self.chromosome = chromosome
        self.fitness = fitness

    @abstractmethod
    def randomGene(self, index: int, rng: Random) -> Gene[T]:
        """回傳獨立的新基因；局部合法不保證整體可行，仍由評分與驗證處理。"""

    @abstractmethod
    def decode(self):
        """將演化後的染色體解碼為情境答案。"""

    @abstractmethod
    def evaluateFitness(self) -> float: ...

    @abstractmethod
    def isFeasible(self) -> bool: ...

    @abstractmethod
    def copy(self) -> Individual[T]: ...


@dataclass(frozen=True)
class ScheduledJob:
    product: str
    machine: int
    worker: int
    start: int
    end: int


@dataclass(frozen=True)
class ProductionSchedule:
    jobs: tuple[ScheduledJob, ...]


class SchedulingIndividual(V3SchedulingIndividual, Individual[int]):
    """ConcreteProduct：只覆寫有變動的方法，其餘沿用 v3。

    此處繼承舊實作是為了讓差異檔不重複貼出原評分、驗證與建構子。
    """

    def randomGene(self, index: int, rng: Random) -> Gene[int]:
        return Gene(rng.randint(0, self.problem.geneLimit(index)))

    def decode(self) -> ProductionSchedule:
        if not self.isFeasible():
            raise ValueError('無法將不可行染色體解碼為排程')
        loads = [0] * self.problem.machineCount
        jobs = []
        for gene, (product, duration) in zip(self.chromosome.genes, self.problem.jobs):
            machine = gene.value
            start = loads[machine]
            loads[machine] += duration
            # 沿用 v3 每台機器固定一名工人的假設，索引從 0 開始。
            jobs.append(ScheduledJob(product, machine, machine, start, loads[machine]))
        return ProductionSchedule(tuple(jobs))

    def copy(self) -> SchedulingIndividual:
        return SchedulingIndividual(self.chromosome.copy(), self.problem, self.fitness)


class ShoppingIndividual(V3ShoppingIndividual, Individual[int]):
    """ConcreteProduct：新增解碼／基因生成；保留原評分與驗證。"""

    def randomGene(self, index: int, rng: Random) -> Gene[int]:
        return Gene(rng.randint(0, self.problem.geneLimit(index)))

    def decode(self) -> list[dict]:
        if not self.isFeasible():
            raise ValueError('無法將不可行染色體解碼為購物清單')
        # 每件商品是一個獨立字典；購買兩件就回傳兩個商品。
        return [dict(product)
                for gene, product in zip(self.chromosome.genes, self.problem.products)
                for _ in range(gene.value)]

    def copy(self) -> ShoppingIndividual:
        return ShoppingIndividual(self.chromosome.copy(), self.problem, self.fitness)
