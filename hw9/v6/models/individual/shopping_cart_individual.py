from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from numbers import Number

from .individual import Individual


# 圖中引用 Product，但未定義其結構；暫沿用 v5 的商品字典，
# 包含 id、price、weight、category，不另新增圖外的類別或屬性。
Product = dict[str, str | float]


@dataclass
class ShoppingCartIndividual(Individual):
    products: list[Product]
    budget: Number
    capacity: Number
    preferences: dict[str, float]

    def evaluateFitness(self) -> Number:
        if not self.isFeasible():
            return float("-inf")
        # 題目未給定目標函數公式；以每件商品的類別喜好度加總。
        # 一個基因是一件商品，重複商品表示購買多件。
        return sum(
            self.preferences[gene.value["category"]]
            for gene in self.chromosome.genes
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
