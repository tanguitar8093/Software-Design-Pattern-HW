"""基因序列與深複製。"""
from __future__ import annotations
from copy import deepcopy
from dataclasses import dataclass
from typing import Generic

from .gene import Gene, T

@dataclass
class Chromosome(Generic[T]):
    genes: list[Gene[T]]

    def copy(self) -> Chromosome[T]:
        return Chromosome([Gene(deepcopy(gene.value)) for gene in self.genes])
