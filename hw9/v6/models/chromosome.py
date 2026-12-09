from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass

from .gene import Gene


@dataclass
class Chromosome:
    genes: list[Gene]

    def copy(self) -> Chromosome:
        return deepcopy(self)
