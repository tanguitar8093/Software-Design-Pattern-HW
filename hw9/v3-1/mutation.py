"""只改 RandomReplacement；Mutation 的機率、複製流程沿用 v3。"""
from hw9.v3.mutation import Mutation


class RandomReplacement(Mutation):
    def _mutate(self, individual):
        index = self.rng.randrange(len(individual.chromosome.genes))
        # v3：randint(0, individual.geneLimit(index))。
        # 現在由具體產品提供新基因，不假設基因是整數。
        individual.chromosome.genes[index] = individual.randomGene(index, self.rng)
