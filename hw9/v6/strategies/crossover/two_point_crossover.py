from __future__ import annotations

from .crossover import Crossover
from ...models.population import Population


class TwoPointCrossover(Crossover):
    def crossover(self, parents: Population, rate: float) -> Population:
        ...
