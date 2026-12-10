from __future__ import annotations

import random
from copy import deepcopy
from dataclasses import dataclass
from numbers import Number

from ..models.chromosome import Chromosome
from ..models.gene import Gene
from ..models.individual.shopping_cart_individual import (
    Product,
    ShoppingCartIndividual,
)
from .individual_factory import IndividualFactory


@dataclass
class ShoppingCartFactory(IndividualFactory):
    products: list[Product]
    budget: Number
    capacity: Number
    preferences: dict[str, float]

    def createIndividual(self) -> ShoppingCartIndividual:
        if self.budget < 0 or self.capacity < 0:
            raise ValueError("預算與承重不得為負數")
        for product in self.products:
            if product["price"] < 0 or product["weight"] < 0:
                raise ValueError("商品價格與重量不得為負數")
            # 價格和重量皆為零時無法以剩餘預算或承重終止購買。
            if product["price"] == 0 and product["weight"] == 0:
                raise ValueError("商品價格與重量不得同時為零")
            if product["category"] not in self.preferences:
                raise ValueError("商品類別缺少喜好度")

        budget = self.budget
        capacity = self.capacity
        genes: list[Gene] = []
        while True:
            affordable = [
                product
                for product in self.products
                if product["price"] <= budget
                and product["weight"] <= capacity
            ]
            if not affordable:
                break
            product = random.choice(affordable)
            # 每次選取代表購買一件，允許同一商品重複出現。
            genes.append(Gene(dict(product)))
            budget -= product["price"]
            capacity -= product["weight"]

        individual = ShoppingCartIndividual(
            fitness=float("-inf"),
            chromosome=Chromosome(genes),
            products=deepcopy(self.products),
            budget=self.budget,
            capacity=self.capacity,
            preferences=deepcopy(self.preferences),
        )
        individual.fitness = individual.evaluateFitness()
        return individual
