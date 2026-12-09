from __future__ import annotations

from dataclasses import dataclass
from numbers import Number

from .individual_factory import IndividualFactory
from ..models.individual.shopping_cart_individual import ShoppingCartIndividual


@dataclass
class ShoppingCartFactory(IndividualFactory):
    products: list[Product]
    budget: Number
    capacity: Number
    preferences: dict[str, float]

    def createIndividual(self) -> ShoppingCartIndividual:
        ...
