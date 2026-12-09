"""個體直接持有答案資料，不提供另一套答案轉換介面。"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Generic
from ..chromosome import Chromosome
from ..gene import T


class Individual(ABC, Generic[T]):
    def __init__(self, chromosome: Chromosome[T], fitness: float = float('-inf')):
        self.chromosome = chromosome
        self.fitness = fitness

    @abstractmethod
    def evaluateFitness(self) -> float: ...

    @abstractmethod
    def isFeasible(self) -> bool: ...

    @abstractmethod
    def copy(self) -> Individual[T]: ...
