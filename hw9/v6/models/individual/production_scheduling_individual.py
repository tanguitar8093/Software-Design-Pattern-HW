from __future__ import annotations

from numbers import Number

from .individual import Individual


class ProductionSchedulingIndividual(Individual):
    jobs: list[ProductionJob]
    machineCount: int
    workerCount: int

    def evaluateFitness(self) -> Number:
        ...

    def isFeasible(self) -> bool:
        ...

    def copy(self) -> ProductionSchedulingIndividual:
        ...
