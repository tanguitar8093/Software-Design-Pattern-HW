from __future__ import annotations

from dataclasses import dataclass
import random

from .selection import Selection
from ...models.population import Population


@dataclass
class TournamentSelection(Selection):
    tournamentSize: int

    def select(self, population: Population) -> Population:
        if self.tournamentSize < 1:
            raise ValueError('錦標賽每組人數須為正整數')
        individuals = population.individuals
        if not individuals:
            raise ValueError('不能從空種群選擇父代')

        groupSize = min(self.tournamentSize, len(individuals))
        parents = []
        for _ in range(len(individuals)):
            contestants = random.sample(individuals, groupSize)
            winner = max(contestants, key=lambda individual: individual.fitness)
            parents.append(winner.copy())
        return Population(parents)
