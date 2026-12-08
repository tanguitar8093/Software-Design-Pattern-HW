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
        # 基因包裝直接重建；值仍深複製，避免共用可變領域資料。
        memo = {}
        return Chromosome([Gene(deepcopy(gene.value, memo)) for gene in self.genes])
