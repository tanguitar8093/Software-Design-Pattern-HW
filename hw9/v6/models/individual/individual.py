from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from ..chromosome import Chromosome


@dataclass
class Individual(ABC):
    fitness: float
    chromosome: Chromosome

    @abstractmethod
    def evaluateFitness(self) -> float: ...

    @abstractmethod
    def isFeasible(self) -> bool: ...

    @abstractmethod
    def copy(self) -> Individual: ...
