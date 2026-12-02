"""基因演算法的領域資料類別。"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Gene:
    value: int


@dataclass
class Chromosome:
    genes: list[Gene]


@dataclass
class Individual:
    chromosome: Chromosome
    fitness: float = float("-inf")

    def copy(self) -> Individual:
        return Individual(
            Chromosome([Gene(gene.value) for gene in self.chromosome.genes]),
            self.fitness,
        )


@dataclass
class Population:
    individuals: list[Individual]


