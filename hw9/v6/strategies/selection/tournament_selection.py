from __future__ import annotations

from dataclasses import dataclass

from .selection import Selection
from ...models.population import Population


@dataclass
class TournamentSelection(Selection):
    tournamentSize: int

    def select(self, population: Population) -> Population:
        ...
