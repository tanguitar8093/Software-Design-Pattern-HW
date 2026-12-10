from __future__ import annotations

import random
from copy import deepcopy
from dataclasses import dataclass

from ..models.chromosome import Chromosome
from ..models.gene import Gene
from ..models.individual.production_scheduling_individual import (
    ProductionJob,
    ProductionSchedulingIndividual,
)
from .individual_factory import IndividualFactory


@dataclass
class ProductionSchedulingFactory(IndividualFactory):
    jobs: list[ProductionJob]
    machineCount: int
    workerCount: int

    def createIndividual(self) -> ProductionSchedulingIndividual:
        if (
            type(self.machineCount) is not int
            or type(self.workerCount) is not int
            or self.machineCount < 1
            or self.workerCount < 1
        ):
            raise ValueError("機器與工人數量須為正整數")

        # jobs 須先依輸入 quantity 展開；每筆工作產生一個基因，
        # 保留完整需求，不在工廠額外新增數量或設定屬性。
        genes = [
            Gene(
                dict(
                    job,
                    machine=random.randrange(self.machineCount),
                    worker=random.randrange(self.workerCount),
                    start=0,
                    end=0,
                )
            )
            for job in self.jobs
        ]
        individual = ProductionSchedulingIndividual(
            fitness=float("-inf"),
            chromosome=Chromosome(genes),
            jobs=deepcopy(self.jobs),
            machineCount=self.machineCount,
            workerCount=self.workerCount,
        )
        if not individual.isFeasible():
            raise ValueError("生產工作不符合需求或資源限制")
        # 評分會更新起訖時間，確保機器與工人的使用互不重疊。
        individual.fitness = individual.evaluateFitness()
        return individual
