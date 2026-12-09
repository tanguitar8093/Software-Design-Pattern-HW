from __future__ import annotations

import random

from .selection import Selection
from ...models.population import Population


class RankSelection(Selection):
    def select(self, population: Population) -> Population:
        individuals = population.individuals
        if not individuals:
            raise ValueError('不能從空種群選擇父代')

        ranked = sorted(individuals, key=lambda individual: individual.fitness)
        parents = random.choices(
            ranked,
            weights=range(1, len(ranked) + 1),
            k=len(individuals),
        )
        return Population([parent.copy() for parent in parents])
