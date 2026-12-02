"""檢查遺傳操作本身，避免只驗證最後印出的數字。"""

import unittest
from unittest.mock import patch

from genetic_algorithm import GeneticAlgorithm
from main import RECOMMENDATION_DATA
from models import Chromosome, Gene, Individual, Population


class GeneticAlgorithmTest(unittest.TestCase):
    def setUp(self):
        self.algorithm = GeneticAlgorithm("recommendation", **RECOMMENDATION_DATA)

    def test_crossover_inherits_parent_genes_without_changing_parents(self):
        for method in (1, 2, 3):
            with self.subTest(method=method):
                parents = Population([
                    Individual(Chromosome([Gene(0) for _ in range(6)])),
                    Individual(Chromosome([Gene(1) for _ in range(6)])),
                ])
                children = self.algorithm.crossover(parents, method, 1)
                self.assertEqual(len(children.individuals), 2)
                for index in range(6):
                    self.assertEqual(sorted(child.chromosome.genes[index].value
                                            for child in children.individuals), [0, 1])
                for value, parent in enumerate(parents.individuals):
                    self.assertEqual([gene.value for gene in parent.chromosome.genes], [value] * 6)

    def test_single_point_crossover_actually_exchanges_genes(self):
        parents = Population([
            Individual(Chromosome([Gene(0) for _ in range(6)])),
            Individual(Chromosome([Gene(1) for _ in range(6)])),
        ])
        children = self.algorithm.crossover(parents, 1, 1)
        for child in children.individuals:
            self.assertEqual({gene.value for gene in child.chromosome.genes}, {0, 1})

    def test_replacement_mutation_preserves_parent(self):
        original = Individual(Chromosome([Gene(0) for _ in range(6)]))
        with patch("genetic_algorithm.random.randrange", return_value=2), \
                patch("genetic_algorithm.random.randint", return_value=1):
            mutated = self.algorithm.mutate(Population([original]), 1, 1)
        self.assertEqual([gene.value for gene in mutated.individuals[0].chromosome.genes], [0, 0, 1, 0, 0, 0])
        self.assertEqual([gene.value for gene in original.chromosome.genes], [0] * 6)

    def test_inversion_reverses_selected_segment(self):
        original = Individual(Chromosome([Gene(value) for value in [0, 1, 2, 3, 0, 1]]))
        with patch("genetic_algorithm.random.sample", return_value=[1, 4]):
            mutated = self.algorithm.mutate(Population([original]), 2, 1)
        self.assertEqual([gene.value for gene in mutated.individuals[0].chromosome.genes], [0, 3, 2, 1, 0, 1])

    def test_run_executes_each_generation_and_returns_an_evaluated_individual(self):
        with patch.object(self.algorithm, "selection", wraps=self.algorithm.selection) as selection, \
                patch.object(self.algorithm, "crossover", wraps=self.algorithm.crossover) as crossover, \
                patch.object(self.algorithm, "mutate", wraps=self.algorithm.mutate) as mutate:
            best = self.algorithm.run(11, 3)
        self.assertEqual(selection.call_count, 3)
        self.assertEqual(crossover.call_count, 3)
        self.assertEqual(mutate.call_count, 3)
        self.assertEqual(best.fitness, self.algorithm.evaluateFitness(best))


if __name__ == "__main__":
    unittest.main()
