"""工廠保存情境設定，建立具體個體與初始染色體。"""
from abc import ABC, abstractmethod

from .models import (
    Chromosome, Gene, Individual, SchedulingIndividual, ShoppingIndividual,
    _schedulingSettings, _shoppingSettings,
)


class IndividualFactory(ABC):
    def _randomChromosome(self, prototype: Individual) -> Chromosome:
        return Chromosome([prototype.randomGene(index)
                           for index in range(len(prototype.chromosome.genes))])

    @abstractmethod
    def createIndividual(self) -> Individual: ...

    @abstractmethod
    def createFallbackIndividual(self) -> Individual: ...


class SchedulingIndividualFactory(IndividualFactory):
    def __init__(self, machineCount, workerCount, jobs):
        self.settings = _schedulingSettings({
            'machineCount': machineCount, 'workerCount': workerCount, 'jobs': jobs})

    def createIndividual(self) -> SchedulingIndividual:
        prototype = self.createFallbackIndividual()
        return SchedulingIndividual(self._randomChromosome(prototype), self.settings)

    def createFallbackIndividual(self) -> SchedulingIndividual:
        return SchedulingIndividual(
            Chromosome([Gene(0) for _ in self.settings['jobs']]), self.settings)


class ShoppingIndividualFactory(IndividualFactory):
    def __init__(self, products, budget, capacity, preferences):
        self.settings = _shoppingSettings({
            'products': products, 'budget': budget, 'capacity': capacity,
            'preferences': preferences})

    def createIndividual(self) -> ShoppingIndividual:
        prototype = self.createFallbackIndividual()
        return ShoppingIndividual(self._randomChromosome(prototype), self.settings)

    def createFallbackIndividual(self) -> ShoppingIndividual:
        return ShoppingIndividual(
            Chromosome([Gene(0) for _ in self.settings['products']]), self.settings)
