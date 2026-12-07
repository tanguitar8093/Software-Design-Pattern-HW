"""每個個體獨占可變染色體；copy 必須深複製基因。"""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class Gene:
    value: int


@dataclass
class Chromosome:
    genes: list[Gene]

    def copy(self) -> Chromosome:
        return Chromosome([Gene(g.value) for g in self.genes])


@dataclass
class Individual:
    chromosome: Chromosome
    fitness: float = float('-inf')

    def copy(self) -> Individual:
        return Individual(self.chromosome.copy(), self.fitness)


@dataclass
class Population:
    individuals: list[Individual]
