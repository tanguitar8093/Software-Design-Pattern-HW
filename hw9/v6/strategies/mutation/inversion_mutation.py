from __future__ import annotations

from .mutation import Mutation
from ...models.population import Population


class InversionMutation(Mutation):
    def mutate(self, offspring: Population, rate: float) -> Population:
        ...
