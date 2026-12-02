"""驗證推薦限制與評分，不把某張購物清單當作唯一正解。"""

import unittest
from unittest.mock import patch

from genetic_algorithm import GeneticAlgorithm
from main import RECOMMENDATION_DATA
from models import Chromosome, Gene, Individual, Population


class RecommendationTest(unittest.TestCase):
    def test_all_infeasible_candidates_return_empty_feasible_list(self):
        algorithm = GeneticAlgorithm("recommendation", **RECOMMENDATION_DATA)
        for quantities in ([0, 0, 0, 3, 0, 0], [0, 0, 0, 0, 3, 0]):
            for iterations in (0, 2):
                with self.subTest(quantities=quantities, iterations=iterations):
                    population = Population([
                        Individual(Chromosome([Gene(q) for q in quantities]))
                        for _ in range(2)
                    ])
                    with patch.object(algorithm, "initializePopulation", return_value=population):
                        best = algorithm.run(2, iterations, crossoverRate=0, mutationRate=0)
                    self.assertEqual([gene.value for gene in best.chromosome.genes], [0] * 6)
                    self.assertEqual(best.fitness, 0)

    def test_retains_feasible_recommendation_when_later_generations_exceed_limits(self):
        algorithm = GeneticAlgorithm("recommendation", **RECOMMENDATION_DATA)
        feasible = Individual(Chromosome([Gene(q) for q in [2, 0, 0, 1, 1, 0]]))
        infeasible = Individual(Chromosome([Gene(q) for q in [0, 0, 0, 3, 0, 0]]))
        with patch.object(algorithm, "initializePopulation", return_value=Population([feasible, feasible.copy()])), \
                patch.object(algorithm, "mutate", return_value=Population([infeasible, infeasible.copy()])):
            best = algorithm.run(2, 2)
        self.assertEqual([gene.value for gene in best.chromosome.genes], [2, 0, 0, 1, 1, 0])
        self.assertAlmostEqual(best.fitness, 2.4)

    def test_fitness_scores_preferences_and_penalizes_constraint_violations(self):
        algorithm = GeneticAlgorithm("recommendation", **RECOMMENDATION_DATA)
        # 題目給的清單：產品 1 × 2、產品 4 × 1、產品 5 × 1。
        example = Individual(Chromosome([Gene(q) for q in [2, 0, 0, 1, 1, 0]]))
        self.assertAlmostEqual(algorithm.evaluateFitness(example), 2 * 0.8 + 0.6 + 0.2)
        overBudget = Individual(Chromosome([Gene(q) for q in [0, 0, 0, 3, 0, 0]]))
        overCapacity = Individual(Chromosome([Gene(q) for q in [0, 0, 0, 0, 3, 0]]))
        self.assertLess(algorithm.evaluateFitness(overBudget), 0)
        self.assertLess(algorithm.evaluateFitness(overCapacity), 0)

    def test_evolved_recommendation_respects_budget_and_capacity(self):
        algorithm = GeneticAlgorithm("recommendation", **RECOMMENDATION_DATA)
        best = algorithm.run(100, 100)
        self.assertEqual(len(best.chromosome.genes), len(RECOMMENDATION_DATA["products"]))
        cost = weight = score = 0
        for gene, product in zip(best.chromosome.genes, RECOMMENDATION_DATA["products"]):
            self.assertIsInstance(gene.value, int)
            self.assertGreaterEqual(gene.value, 0)
            cost += product["price"] * gene.value
            weight += product["weight"] * gene.value
            score += RECOMMENDATION_DATA["preferences"][product["category"]] * gene.value
        self.assertGreater(score, 0)
        self.assertLessEqual(cost, RECOMMENDATION_DATA["budget"])
        self.assertLessEqual(weight, RECOMMENDATION_DATA["capacity"])
        self.assertAlmostEqual(best.fitness, score)


if __name__ == "__main__":
    unittest.main()
