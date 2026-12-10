from __future__ import annotations

from collections import Counter
from copy import deepcopy
from dataclasses import dataclass

from ..production_job import ProductionJob
from .individual import Individual


@dataclass
class ProductionSchedulingIndividual(Individual):
    jobs: list[ProductionJob]
    machineCount: int
    workerCount: int

    def evaluateFitness(self) -> float:
        if not self.isFeasible():
            return float("-inf")
        # 按基因順序安排工作，等指定機器與工人都空閒才開始。
        machineAvailable = [0.0] * self.machineCount
        workerAvailable = [0.0] * self.workerCount
        for gene in self.chromosome.genes:
            task = gene.value
            machine = task["machine"]
            worker = task["worker"]
            task["start"] = max(machineAvailable[machine], workerAvailable[worker])
            task["end"] = task["start"] + task["duration"]
            machineAvailable[machine] = task["end"]
            workerAvailable[worker] = task["end"]
        # 適應度為完工時間的負值，完成全部需求的時間越短越好。
        return -max(machineAvailable, default=0.0)

    def isFeasible(self) -> bool:
        if self.machineCount < 1 or self.workerCount < 1:
            return False
        required = Counter((job["product"], job["duration"]) for job in self.jobs)
        actual = Counter()
        for gene in self.chromosome.genes:
            task = gene.value
            if not isinstance(task, dict):
                return False
            product = task.get("product")
            duration = task.get("duration")
            machine = task.get("machine")
            worker = task.get("worker")
            if (
                not isinstance(product, str)
                or not isinstance(duration, (int, float))
                or duration <= 0
                or type(machine) is not int
                or type(worker) is not int
                or not 0 <= machine < self.machineCount
                or not 0 <= worker < self.workerCount
            ):
                return False
            actual[(product, duration)] += 1
        # 驗證完整需求與資源分配；起訖時間由 evaluateFitness 重排，
        # 不把交配或變異後尚未更新的舊時間當作可行性的依據。
        return actual == required

    def copy(self) -> ProductionSchedulingIndividual:
        return deepcopy(self)
