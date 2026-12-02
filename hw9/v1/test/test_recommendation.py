"""驗證推薦限制與評分，不把某張購物清單當作唯一正解。"""

import unittest

from genetic_algorithm import GeneticAlgorithm
from main import RECOMMENDATION_DATA
from models import Chromosome, Gene, Individual


class RecommendationTest(unittest.TestCase):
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
