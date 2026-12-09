from __future__ import annotations

from numbers import Number

from .individual import Individual


class ShoppingCartIndividual(Individual):
    products: list[Product]
    budget: Number
    capacity: Number
    preferences: dict[str, float]

    def evaluateFitness(self) -> Number:
        ...

    def isFeasible(self) -> bool:
        ...

    def copy(self) -> ShoppingCartIndividual:
        ...
