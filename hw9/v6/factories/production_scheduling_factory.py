from __future__ import annotations

from dataclasses import dataclass

from .individual_factory import IndividualFactory
from ..models.individual.production_scheduling_individual import ProductionSchedulingIndividual


@dataclass
class ProductionSchedulingFactory(IndividualFactory):
    jobs: list[ProductionJob]
    machineCount: int
    workerCount: int

    def createIndividual(self) -> ProductionSchedulingIndividual:
        ...
