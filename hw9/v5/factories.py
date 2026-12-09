"""具體工廠直接建立商品清單與生產工作。"""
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

    def createIndividual(self):
        genes = [Gene({'product': product, 'duration': duration,
                       'machine': random.randrange(self.settings['machineCount']),
                       'worker': random.randrange(self.settings['workerCount']),
                       'start': 0, 'end': 0})
                 for product, duration in self.settings['jobs']]
        individual = SchedulingIndividual(Chromosome(genes), self.settings)
        individual.fitness = individual.evaluateFitness()
        return individual


class ShoppingIndividualFactory(IndividualFactory):
    def __init__(self, products, budget, capacity, preferences):
        self.settings = {'products': products, 'budget': budget,
                         'capacity': capacity, 'preferences': preferences}

    def createIndividual(self):
        budget, capacity = self.settings['budget'], self.settings['capacity']
        genes = []
        while True:
            affordable = [p for p in self.settings['products']
                          if p['price'] <= budget and p['weight'] <= capacity]
            if not affordable:
                break
            product = random.choice(affordable)
            genes.append(Gene(dict(product)))
            budget -= product['price']
            capacity -= product['weight']
        return ShoppingIndividual(Chromosome(genes), self.settings)
