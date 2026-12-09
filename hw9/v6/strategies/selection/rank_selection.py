from __future__ import annotations

from .selection import Selection
from ...models.population import Population


class RankSelection(Selection):
    def select(self, population: Population) -> Population:
        ...
