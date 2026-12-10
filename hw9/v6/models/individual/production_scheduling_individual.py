from __future__ import annotations

from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
from numbers import Number

from .individual import Individual


# 圖中引用 ProductionJob，但未定義其結構；暫沿用 v5 的工作字典。
# jobs 每筆代表一件需求（product、duration），重複筆數代表需求量；
# 基因值另含 machine、worker、start、end，資源編號從 0 開始。
# 這些是未展開型別的資料約定，不另新增圖外的類別或屬性。
ProductionJob = dict[str, str | int | float]


@dataclass
class ProductionSchedulingIndividual(Individual):
    jobs: list[ProductionJob]
    machineCount: int
    workerCount: int

    def evaluateFitness(self) -> Number:
        if not self.isFeasible():
            return float("-inf")
        # 圖中未指定排程時間的產生方式；沿用 v5，按基因順序安排，
        # 等指定機器與工人都空閒才開始，並直接更新工作資料。
        machineAvailable = [0.0] * self.machineCount
        workerAvailable = [0.0] * self.workerCount
        for gene in self.chromosome.genes:
            task = gene.value
            machine = task["machine"]
            worker = task["worker"]
            task["start"] = max(
                machineAvailable[machine], workerAvailable[worker]
            )
            task["end"] = task["start"] + task["duration"]
            machineAvailable[machine] = task["end"]
            workerAvailable[worker] = task["end"]
        # 題目缺少金額成本公式；暫以完工時間的負值評分，越短越好。
        return -max(machineAvailable, default=0.0)

    def isFeasible(self) -> bool:
        if self.machineCount < 1 or self.workerCount < 1:
            return False
        required = Counter(
            (job["product"], job["duration"]) for job in self.jobs
        )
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
