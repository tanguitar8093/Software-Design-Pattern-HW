"""問題資料與整數位置編碼；輸入會複製成唯讀資料。"""
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from math import isfinite
from types import MappingProxyType
from typing import Mapping


def _integer(value, minimum=0):
    return type(value) is int and value >= minimum


def validEncoding(individual, length):
    genes = individual.chromosome.genes
    return len(genes) == length and all(_integer(gene.value) for gene in genes)


class OptimizationProblem(ABC):
    @abstractmethod
    def geneCount(self) -> int: ...

    @abstractmethod
    def geneLimit(self, index: int) -> int: ...


@dataclass(frozen=True)
class ProductionSchedulingProblem(OptimizationProblem):
    machineCount: int
    workerCount: int
    jobs: tuple[tuple[str, int], ...]

    def __post_init__(self):
        object.__setattr__(self, 'jobs', tuple(tuple(job) for job in self.jobs))
        if (not _integer(self.machineCount, 1)
                or not _integer(self.workerCount, self.machineCount)
                or not self.jobs
                or any(len(job) != 2 or not _integer(job[1], 1) for job in self.jobs)):
            raise ValueError('須提供正整數工時的工作，每台機器至少配置一名工人')

    def geneCount(self) -> int:
        return len(self.jobs)

    def geneLimit(self, index: int) -> int:
        if not 0 <= index < self.geneCount():
            raise IndexError(index)
        return self.machineCount - 1


@dataclass(frozen=True)
class ShoppingCartProblem(OptimizationProblem):
    products: tuple[Mapping, ...]
    budget: int
    capacity: int
    preferences: Mapping[str, float]

    def __post_init__(self):
        object.__setattr__(self, 'products', tuple(MappingProxyType(dict(p)) for p in self.products))
        object.__setattr__(self, 'preferences', MappingProxyType(dict(self.preferences)))
        if not self.products or not _integer(self.budget, 1) or not _integer(self.capacity, 1):
            raise ValueError('須提供商品與正整數的預算、承重')
        ids = []
        for product in self.products:
            if (not {'id', 'price', 'weight', 'category'} <= product.keys()
                    or not _integer(product['price'], 1)
                    or not _integer(product['weight'], 1)):
                raise ValueError('商品須有 id、category 與正整數 price、weight')
            preference = self.preferences.get(product['category'])
            if (isinstance(preference, bool) or not isinstance(preference, (int, float))
                    or not isfinite(preference) or not 0 <= preference <= 1):
                raise ValueError('每個商品類別都須有 0 到 1 的喜好度')
            ids.append(product['id'])
        if len(set(ids)) != len(ids):
            raise ValueError('商品 id 不可重複')

    def geneCount(self) -> int:
        return len(self.products)

    def geneLimit(self, index: int) -> int:
        if not 0 <= index < self.geneCount():
            raise IndexError(index)
        product = self.products[index]
        return min(self.budget // product['price'], self.capacity // product['weight'])

