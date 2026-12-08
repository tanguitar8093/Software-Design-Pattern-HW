"""購物個體、基因生成、評分與解碼。"""
from __future__ import annotations
from math import isfinite
from copy import copy as shallowcopy
import random
from types import MappingProxyType
from typing import Mapping

from .chromosome import Chromosome
from .gene import Gene
from .individual import Individual
from ..validation import _integer, validEncoding

class ShoppingIndividual(Individual[int, list[dict]]):
    def __init__(self, chromosome: Chromosome, settings: Mapping,
                 fitness: float = float('-inf')):
        super().__init__(chromosome, fitness)
        self.settings = _shoppingSettings(settings)

    def randomGene(self, index: int) -> Gene[int]:
        product = self.settings['products'][index]
        limit = min(self.settings['budget'] // product['price'],
                    self.settings['capacity'] // product['weight'])
        return Gene(random.randint(0, limit))

    def copy(self) -> ShoppingIndividual:
        copied = shallowcopy(self)
        copied.chromosome = self.chromosome.copy()
        return copied

    def _totals(self):
        quantities = [gene.value for gene in self.chromosome.genes]
        return (sum(q * p['price'] for q, p in zip(quantities, self.settings['products'])),
                sum(q * p['weight'] for q, p in zip(quantities, self.settings['products'])))

    def isFeasible(self) -> bool:
        if not validEncoding(self, len(self.settings['products'])):
            return False
        cost, weight = self._totals()
        return cost <= self.settings['budget'] and weight <= self.settings['capacity']

    def evaluateFitness(self) -> float:
        if not validEncoding(self, len(self.settings['products'])):
            return float('-inf')
        cost, weight = self._totals()
        if cost > self.settings['budget'] or weight > self.settings['capacity']:
            return -(max(0, cost - self.settings['budget']) / self.settings['budget']
                     + max(0, weight - self.settings['capacity']) / self.settings['capacity'])
        return float(sum(gene.value * self.settings['preferences'][p['category']]
                         for gene, p in zip(self.chromosome.genes, self.settings['products'])))

    def decode(self) -> list[dict]:
        if not self.isFeasible():
            raise ValueError('無法將不可行染色體解碼為購物清單')
        # 每件商品是一個獨立字典；購買兩件就回傳兩個商品。
        return [dict(product)
                for gene, product in zip(self.chromosome.genes, self.settings['products'])
                for _ in range(gene.value)]


def _shoppingSettings(settings):
    products = tuple(MappingProxyType(dict(p)) for p in settings['products'])
    preferences = MappingProxyType(dict(settings['preferences']))
    budget, capacity = settings['budget'], settings['capacity']
    if not products or not _integer(budget, 1) or not _integer(capacity, 1):
        raise ValueError('須提供商品與正整數的預算、承重')
    ids = []
    for product in products:
        if (not {'id', 'price', 'weight', 'category'} <= product.keys()
                or not _integer(product['price'], 1) or not _integer(product['weight'], 1)):
            raise ValueError('商品須有 id、category 與正整數 price、weight')
        preference = preferences.get(product['category'])
        if (isinstance(preference, bool) or not isinstance(preference, (int, float))
                or not isfinite(preference) or not 0 <= preference <= 1):
            raise ValueError('每個商品類別都須有 0 到 1 的喜好度')
        ids.append(product['id'])
    if len(set(ids)) != len(ids):
        raise ValueError('商品 id 不可重複')
    return MappingProxyType({'products': products, 'budget': budget, 'capacity': capacity,
                             'preferences': preferences})
