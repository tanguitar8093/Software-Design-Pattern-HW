from __future__ import annotations

from abc import ABC, abstractmethod

from ...models.population import Population


class Selection(ABC):
    @abstractmethod
    def select(self, population: Population) -> Population:
        ...
