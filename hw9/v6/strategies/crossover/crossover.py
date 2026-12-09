from __future__ import annotations

from abc import ABC, abstractmethod

from ...models.population import Population


class Crossover(ABC):
    @abstractmethod
    def crossover(self, parents: Population, rate: float) -> Population:
        ...
