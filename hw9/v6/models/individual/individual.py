from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from numbers import Number

from ..chromosome import Chromosome


@dataclass
class Individual(ABC):
    fitness: Number
    chromosome: Chromosome

    @abstractmethod
    def evaluateFitness(self) -> Number:
        ...

    @abstractmethod
    def isFeasible(self) -> bool:
        ...

    @abstractmethod
    def copy(self) -> Individual:
        ...
