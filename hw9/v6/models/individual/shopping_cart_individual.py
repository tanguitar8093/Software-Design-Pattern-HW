from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass

from ..product import Product
from .individual import Individual


@dataclass
class ShoppingCartIndividual(Individual):
    products: list[Product]
    budget: float
    capacity: float
    preferences: dict[str, float]

    def evaluateFitness(self) -> float:
        if not self.isFeasible():
            return float("-inf")
        # 以每件商品的類別喜好度加總作為推薦清單的適應度。
        # 一個基因是一件商品，重複商品表示購買多件。
        return sum(
            self.preferences[gene.value["category"]] for gene in self.chromosome.genes
        )

    def isFeasible(self) -> bool:
        cost = 0.0
        weight = 0.0
        for gene in self.chromosome.genes:
            product = gene.value
            if not isinstance(product, dict) or product not in self.products:
                return False
            price = product.get("price")
            productWeight = product.get("weight")
            category = product.get("category")
            if (
                not isinstance(price, (int, float))
                or not isinstance(productWeight, (int, float))
                or not isinstance(category, str)
                or category not in self.preferences
                or price < 0
                or productWeight < 0
            ):
                return False
            cost += price
            weight += productWeight
        return cost <= self.budget and weight <= self.capacity

    def copy(self) -> ShoppingCartIndividual:
        return deepcopy(self)
