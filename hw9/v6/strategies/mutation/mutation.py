from __future__ import annotations

from abc import ABC, abstractmethod

from ...models.population import Population


class Mutation(ABC):
    @abstractmethod
    def mutate(self, offspring: Population, rate: float) -> Population:
        ...
