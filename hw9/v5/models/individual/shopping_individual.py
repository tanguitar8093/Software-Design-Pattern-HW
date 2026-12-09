"""每個基因直接是一件商品，重複商品表示購買多件。"""
from copy import copy as shallowcopy
from .individual import Individual


class ShoppingIndividual(Individual[dict]):
    def __init__(self, chromosome, settings, fitness=float('-inf')):
        super().__init__(chromosome, fitness)
        self.settings = settings

    def copy(self):
        copied = shallowcopy(self)
        copied.chromosome = self.chromosome.copy()
        return copied

    def isFeasible(self):
        products = [gene.value for gene in self.chromosome.genes]
        if any(product not in self.settings['products'] for product in products):
            return False
        return (sum(p['price'] for p in products) <= self.settings['budget']
                and sum(p['weight'] for p in products) <= self.settings['capacity'])

    def evaluateFitness(self):
        if not self.isFeasible():
            return float('-inf')
        return sum(self.settings['preferences'][gene.value['category']]
                   for gene in self.chromosome.genes)
