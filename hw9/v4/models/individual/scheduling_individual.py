"""排程個體：每個基因記錄一件工作的機器與工人分配。"""
from __future__ import annotations
from copy import copy as shallowcopy

from ..chromosome import Chromosome
from .individual import Individual


class SchedulingIndividual(Individual[tuple[int, int], list[dict]]):
    def __init__(self, chromosome: Chromosome, settings: dict,
                 fitness: float = float('-inf')):
        super().__init__(chromosome, fitness)
        self.settings = settings

    def copy(self) -> SchedulingIndividual:
        copied = shallowcopy(self)
        copied.chromosome = self.chromosome.copy()
        return copied

    def isFeasible(self) -> bool:
        if len(self.chromosome.genes) != len(self.settings['jobs']):
            return False
        for gene in self.chromosome.genes:
            if not isinstance(gene.value, tuple) or len(gene.value) != 2:
                return False
            machine, worker = gene.value
            if (type(machine) is not int or type(worker) is not int
                    or not 0 <= machine < self.settings['machineCount']
                    or not 0 <= worker < self.settings['workerCount']):
                return False
        return True

    def evaluateFitness(self) -> float:
        if not self.isFeasible():
            return float('-inf')
        return -float(max(job['end'] for job in self.decode()))

    def decode(self) -> list[dict]:
        if not self.isFeasible():
            raise ValueError('無法將不可行染色體解碼為排程')
        machineAvailable = [0] * self.settings['machineCount']
        workerAvailable = [0] * self.settings['workerCount']
        schedule = []
        for gene, (product, duration) in zip(self.chromosome.genes, self.settings['jobs']):
            machine, worker = gene.value
            start = max(machineAvailable[machine], workerAvailable[worker])
            end = start + duration
            machineAvailable[machine] = end
            workerAvailable[worker] = end
            schedule.append({'product': product, 'machine': machine, 'worker': worker,
                             'start': start, 'end': end})
        return schedule
