from __future__ import annotations

from .gene import Gene


class Chromosome:
    genes: list[Gene]

    def copy(self) -> Chromosome:
        ...
