from __future__ import annotations

from abc import ABC, abstractmethod
from numbers import Number

from ..chromosome import Chromosome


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
