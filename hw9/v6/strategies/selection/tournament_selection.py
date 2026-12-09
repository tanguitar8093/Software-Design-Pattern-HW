from __future__ import annotations

from .selection import Selection
from ...models.population import Population


class TournamentSelection(Selection):
    tournamentSize: int

    def select(self, population: Population) -> Population:
        ...
