"""驗證排程編碼與限制，不要求每次都找到最佳解。"""

import unittest
from collections import Counter

from genetic_algorithm import GeneticAlgorithm
from main import SCHEDULE_DATA
from models import Chromosome, Gene, Individual


class ScheduleTest(unittest.TestCase):
    def test_fitness_prefers_shorter_completion_time(self):
        algorithm = GeneticAlgorithm("schedule", **SCHEDULE_DATA)
        oneMachine = Individual(Chromosome([Gene(0) for _ in range(600)]))
        splitMachines = Individual(Chromosome([Gene(0) for _ in range(300)] + [Gene(1) for _ in range(300)]))
        self.assertEqual(algorithm.evaluateFitness(oneMachine), -2800)
        self.assertEqual(algorithm.evaluateFitness(splitMachines), -1800)
        self.assertGreater(algorithm.evaluateFitness(splitMachines), algorithm.evaluateFitness(oneMachine))

    def test_evolved_schedule_assigns_all_jobs_to_available_resources(self):
        algorithm = GeneticAlgorithm("schedule", **SCHEDULE_DATA)
        best = algorithm.run(100, 100)
        genes = best.chromosome.genes
        self.assertEqual(len(genes), len(SCHEDULE_DATA["jobs"]))
        machineHours = [0] * SCHEDULE_DATA["machineCount"]
        quantities = Counter()
        for gene, (product, duration) in zip(genes, SCHEDULE_DATA["jobs"]):
            self.assertIn(gene.value, range(SCHEDULE_DATA["machineCount"]))
            # 固定一機一工人，各機器依序工作，兩種資源皆無重疊。
            self.assertLess(gene.value, SCHEDULE_DATA["workerCount"])
            machineHours[gene.value] += duration
            quantities[product] += 1
        self.assertEqual(quantities, {"A": 100, "B": 200, "C": 300})
        self.assertEqual(sum(machineHours), 2800)
        self.assertEqual(best.fitness, -max(machineHours))
        self.assertGreaterEqual(max(machineHours), 1400)


if __name__ == "__main__":
    unittest.main()
