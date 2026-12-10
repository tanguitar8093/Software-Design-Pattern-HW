from __future__ import annotations

import random

from ...models.population import Population
from .mutation import Mutation


class InversionMutation(Mutation):
    def mutate(self, offspring: Population, rate: float) -> Population:
        if not 0 <= rate <= 1:
            raise ValueError("變異率必須介於 0 和 1")

        individuals = [individual.copy() for individual in offspring.individuals]
        for individual in individuals:
            genes = individual.chromosome.genes
            if len(genes) < 2 or random.random() >= rate:
                continue
            start, end = sorted(random.sample(range(len(genes)), 2))
            genes[start : end + 1] = reversed(genes[start : end + 1])
            individual.fitness = float("-inf")
        return Population(individuals)
