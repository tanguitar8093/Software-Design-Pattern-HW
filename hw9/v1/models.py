"""基因演算法的領域資料類別。"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from typing import Generic, Self, TypeVar

GeneValue = TypeVar("GeneValue")


@dataclass
class Gene(Generic[GeneValue]):
    value: GeneValue


@dataclass
class Chromosome(Generic[GeneValue]):
    genes: list[Gene[GeneValue]]


@dataclass
class Individual(Generic[GeneValue]):
    chromosome: Chromosome[GeneValue]
    fitness: float = float("-inf")

    def copy(self) -> Self:
        return deepcopy(self)


@dataclass
class Population(Generic[GeneValue]):
    individuals: list[Individual[GeneValue]]
