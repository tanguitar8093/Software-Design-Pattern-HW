"""個體的共同操作介面。"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from ..chromosome import Chromosome
from ..gene import T

A = TypeVar("A")

class Individual(ABC, Generic[T, A]):
    """T 為基因值型態，A 為解碼後的答案型態。"""

    def __init__(self, chromosome: Chromosome[T], fitness: float = float('-inf')):
        self.chromosome = chromosome
        self.fitness = fitness

    @abstractmethod
    def decode(self) -> A:
        """將可行染色體轉為情境答案。"""

    @abstractmethod
    def evaluateFitness(self) -> float: ...

    @abstractmethod
    def isFeasible(self) -> bool: ...

    @abstractmethod
    def copy(self) -> Individual[T, A]:
        """複製可變基因並保留型別與分數；不可行中間解也必須可複製。"""
