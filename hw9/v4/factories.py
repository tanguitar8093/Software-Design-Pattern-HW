"""具體工廠根據情境資料建立候選答案。"""
from abc import ABC, abstractmethod
import random

from .models import Chromosome, Gene, Individual, SchedulingIndividual, ShoppingIndividual


class IndividualFactory(ABC):
    @abstractmethod
    def createIndividual(self) -> Individual: ...


class SchedulingIndividualFactory(IndividualFactory):
    def __init__(self, machineCount, workerCount, jobs):
        self.settings = {'machineCount': machineCount, 'workerCount': workerCount,
                         'jobs': jobs}

    def createIndividual(self) -> SchedulingIndividual:
        # 每件工作分配一台機器與一名工人。
        genes = [Gene((random.randrange(self.settings['machineCount']),
                       random.randrange(self.settings['workerCount'])))
                 for _ in self.settings['jobs']]
        return SchedulingIndividual(Chromosome(genes), self.settings)


class ShoppingIndividualFactory(IndividualFactory):
    def __init__(self, products, budget, capacity, preferences):
        self.settings = {'products': products, 'budget': budget,
                         'capacity': capacity, 'preferences': preferences}

    def createIndividual(self) -> ShoppingIndividual:
        # 依剩餘預算與承重產生數量，整份初始清單符合限制。
        products = self.settings['products']
        budget, capacity = self.settings['budget'], self.settings['capacity']
        genes = [Gene(0) for _ in products]
        indices = list(range(len(products)))
        random.shuffle(indices)
        for index in indices:
            product = products[index]
            limit = min(budget // product['price'], capacity // product['weight'])
            quantity = random.randint(0, limit)
            genes[index] = Gene(quantity)
            budget -= quantity * product['price']
            capacity -= quantity * product['weight']
        return ShoppingIndividual(Chromosome(genes), self.settings)
