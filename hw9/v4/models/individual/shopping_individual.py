"""購物個體、基因生成、評分與解碼。"""
from __future__ import annotations
from copy import copy as shallowcopy

from ..chromosome import Chromosome
from .individual import Individual


class ShoppingIndividual(Individual[int, list[dict]]):
    def __init__(self, chromosome: Chromosome, settings: dict,
                 fitness: float = float('-inf')):
        super().__init__(chromosome, fitness)
        self.settings = settings

    def copy(self) -> ShoppingIndividual:
        copied = shallowcopy(self)
        copied.chromosome = self.chromosome.copy()
        return copied

    def _totals(self):
        quantities = [gene.value for gene in self.chromosome.genes]
        return (sum(q * p['price'] for q, p in zip(quantities, self.settings['products'])),
                sum(q * p['weight'] for q, p in zip(quantities, self.settings['products'])))

    def _hasValidQuantities(self) -> bool:
        genes = self.chromosome.genes
        return (
            len(genes) == len(self.settings['products'])
            and all(type(g.value) is int and g.value >= 0 for g in genes)
        )

    def isFeasible(self) -> bool:
        if not self._hasValidQuantities():
            return False
        cost, weight = self._totals()
        return cost <= self.settings['budget'] and weight <= self.settings['capacity']

    def evaluateFitness(self) -> float:
        if not self.isFeasible():
            return float('-inf')
        return float(sum(gene.value * self.settings['preferences'][p['category']]
                         for gene, p in zip(self.chromosome.genes, self.settings['products'])))

    def decode(self) -> list[dict]:
        if not self.isFeasible():
            raise ValueError('無法將不可行染色體解碼為購物清單')
        # 每件商品是一個獨立字典；購買兩件就回傳兩個商品。
        return [dict(product)
                for gene, product in zip(self.chromosome.genes, self.settings['products'])
                for _ in range(gene.value)]
