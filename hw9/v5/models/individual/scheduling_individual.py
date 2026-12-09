"""每個基因直接是一件生產工作，包含資源分配與起訖時間。"""
from collections import Counter
from copy import copy as shallowcopy
from .individual import Individual


class SchedulingIndividual(Individual[dict]):
    def __init__(self, chromosome, settings, fitness=float('-inf')):
        super().__init__(chromosome, fitness)
        self.settings = settings

    def copy(self):
        copied = shallowcopy(self)
        copied.chromosome = self.chromosome.copy()
        return copied

    def isFeasible(self):
        required = Counter(self.settings['jobs'])
        actual = Counter()
        for gene in self.chromosome.genes:
            task = gene.value
            if not isinstance(task, dict):
                return False
            product, duration = task.get('product'), task.get('duration')
            if type(product) is not str or type(duration) not in (int, float):
                return False
            machine, worker = task.get('machine'), task.get('worker')
            if (type(machine) is not int or type(worker) is not int
                    or not 0 <= machine < self.settings['machineCount']
                    or not 0 <= worker < self.settings['workerCount']):
                return False
            actual[(product, duration)] += 1
        return actual == required

    def evaluateFitness(self):
        if not self.isFeasible():
            return float('-inf')
        # 直接安排工作時間，更新原有工作資料，機器與工人均不得重疊。
        machineAvailable = [0] * self.settings['machineCount']
        workerAvailable = [0] * self.settings['workerCount']
        for gene in self.chromosome.genes:
            task = gene.value
            machine, worker = task['machine'], task['worker']
            task['start'] = max(machineAvailable[machine], workerAvailable[worker])
            task['end'] = task['start'] + task['duration']
            machineAvailable[machine] = task['end']
            workerAvailable[worker] = task['end']
        return -float(max(machineAvailable, default=0))
