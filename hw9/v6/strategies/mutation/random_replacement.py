from __future__ import annotations

from copy import deepcopy
import random

from .mutation import Mutation
from ...models.population import Population


class RandomReplacement(Mutation):
    def mutate(self, offspring: Population, rate: float) -> Population:
        if not 0 <= rate <= 1:
            raise ValueError('變異率必須介於 0 和 1')

        individuals = [individual.copy() for individual in offspring.individuals]
        for individual in individuals:
            genes = individual.chromosome.genes
            if not genes or random.random() >= rate:
                continue
            index = random.randrange(len(genes))
            # 未定義新值的產生方式，先從原種群的相同位置抽取基因。
            # 前提是種群中相同位置的基因意義相容；替換可能抽到相同值。
            # 限制：無法產生該位置未曾出現的新值。
            # 建議：未來若允許擴充介面，可注入依情境產生合法基因值的函式。
            candidates = [
                source.chromosome.genes[index]
                for source in offspring.individuals
                if len(source.chromosome.genes) > index
            ]
            genes[index] = deepcopy(random.choice(candidates))
            individual.fitness = float('-inf')
        return Population(individuals)
