from __future__ import annotations

import random

from ...models.population import Population
from .crossover import Crossover


class UniformCrossover(Crossover):
    def crossover(self, parents: Population, rate: float) -> Population:
        if not 0 <= rate <= 1:
            raise ValueError("交配率必須介於 0 和 1")

        offspring = [parent.copy() for parent in parents.individuals]
        random.shuffle(offspring)
        for index in range(0, len(offspring) - 1, 2):
            first = offspring[index].chromosome.genes
            second = offspring[index + 1].chromosome.genes
            # 只在雙方共有的位置選擇交換點，不要求染色體等長。
            length = min(len(first), len(second))
            if not length or random.random() >= rate:
                continue
            for geneIndex in range(length):
                if random.random() < 0.5:
                    first[geneIndex], second[geneIndex] = (
                        second[geneIndex],
                        first[geneIndex],
                    )
            offspring[index].fitness = float("-inf")
            offspring[index + 1].fitness = float("-inf")
        return Population(offspring)
