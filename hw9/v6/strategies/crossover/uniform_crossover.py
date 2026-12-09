from __future__ import annotations

import random

from .crossover import Crossover
from ...models.population import Population


class UniformCrossover(Crossover):
    def crossover(self, parents: Population, rate: float) -> Population:
        if not 0 <= rate <= 1:
            raise ValueError('交配率必須介於 0 和 1')

        offspring = [parent.copy() for parent in parents.individuals]
        random.shuffle(offspring)
        for index in range(0, len(offspring) - 1, 2):
            first = offspring[index].chromosome.genes
            second = offspring[index + 1].chromosome.genes
            if len(first) != len(second):
                raise ValueError('交配雙方的染色體必須等長，且基因位置意義須相容')
            length = len(first)
            if not length or random.random() >= rate:
                continue
            for geneIndex in range(length):
                if random.random() < 0.5:
                    first[geneIndex], second[geneIndex] = second[geneIndex], first[geneIndex]
            offspring[index].fitness = float('-inf')
            offspring[index + 1].fitness = float('-inf')
        return Population(offspring)
