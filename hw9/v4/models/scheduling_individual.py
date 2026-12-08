"""排程個體、基因生成、評分與解碼。"""
from __future__ import annotations
from copy import copy as shallowcopy
import random
from types import MappingProxyType
from typing import Mapping

from .chromosome import Chromosome
from .gene import Gene
from .individual import Individual
from ..validation import _integer, validEncoding

class SchedulingIndividual(Individual[int, list[dict]]):
    def __init__(self, chromosome: Chromosome, settings: Mapping,
                 fitness: float = float('-inf')):
        super().__init__(chromosome, fitness)
        self.settings = _schedulingSettings(settings)

    def randomGene(self, index: int) -> Gene[int]:
        if not 0 <= index < len(self.settings['jobs']):
            raise IndexError(index)
        return Gene(random.randint(0, self.settings['machineCount'] - 1))

    def copy(self) -> SchedulingIndividual:
        copied = shallowcopy(self)
        copied.chromosome = self.chromosome.copy()
        return copied

    def isFeasible(self) -> bool:
        return (validEncoding(self, len(self.settings['jobs']))
                and all(g.value < self.settings['machineCount'] for g in self.chromosome.genes))

    def evaluateFitness(self) -> float:
        if not self.isFeasible():
            return float('-inf')
        loads = [0] * self.settings['machineCount']
        for gene, (_, duration) in zip(self.chromosome.genes, self.settings['jobs']):
            loads[gene.value] += duration
        return -float(max(loads))

    def decode(self) -> list[dict]:
        if not self.isFeasible():
            raise ValueError('無法將不可行染色體解碼為排程')
        loads = [0] * self.settings['machineCount']
        jobs = []
        for gene, (product, duration) in zip(self.chromosome.genes, self.settings['jobs']):
            machine = gene.value
            start = loads[machine]
            loads[machine] += duration
            # 每台機器固定一名工人，索引從 0 開始。
            jobs.append({'product': product, 'machine': machine, 'worker': machine,
                         'start': start, 'end': loads[machine]})
        return jobs


def _schedulingSettings(settings):
    machineCount = settings['machineCount']
    workerCount = settings['workerCount']
    jobs = tuple(tuple(job) for job in settings['jobs'])
    if (not _integer(machineCount, 1) or not _integer(workerCount, machineCount)
            or not jobs
            or any(len(job) != 2 or not _integer(job[1], 1) for job in jobs)):
        raise ValueError('須提供正整數工時的工作，每台機器至少配置一名工人')
    return MappingProxyType({'machineCount': machineCount, 'workerCount': workerCount,
                             'jobs': jobs})
