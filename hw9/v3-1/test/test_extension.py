"""以真正的 v3 共用流程與策略驗證差異版，不複製它們。"""
import importlib
import unittest
from random import Random

from hw9.v3.genetic_algorithm import GeneticAlgorithm
from hw9.v3.selection import TournamentSelection, RankSelection
from hw9.v3.crossover import SinglePointCrossover, TwoPointCrossover, UniformCrossover
from hw9.v3.mutation import InversionMutation
from hw9.v3.main import SCHEDULE_DATA, RECOMMENDATION_DATA
from hw9.v3.problems import ProductionSchedulingProblem, ShoppingCartProblem

# 目錄依使用者要求命名 v3-1；importlib 可匯入含連字號的模組名稱。
models = importlib.import_module('hw9.v3-1.models')
factories = importlib.import_module('hw9.v3-1.factories')
mutation = importlib.import_module('hw9.v3-1.mutation')
examples = importlib.import_module('hw9.v3-1.examples')


class ExtensionTest(unittest.TestCase):
    def test_three_answer_types_use_unchanged_v3_pipeline(self):
        cases = [
            (examples.IntegerIndividualFactory, 8, int),
            (examples.IntegerArrayIndividualFactory, ((-3, 5),) * 3, list),
            (examples.WordIndividualFactory, examples.Word('abc'), examples.Word),
        ]
        for factory_type, problem, answer_type in cases:
            for selection in (TournamentSelection, RankSelection):
                for crossover in (SinglePointCrossover, TwoPointCrossover, UniformCrossover):
                    for mutate in (mutation.RandomReplacement, InversionMutation):
                        with self.subTest(factory=factory_type.__name__, selection=selection,
                                          crossover=crossover, mutation=mutate):
                            rng = Random(42)
                            factory = factory_type(problem, rng)
                            algorithm = GeneticAlgorithm(factory, selection(rng),
                                                         crossover(rng), mutate(rng))
                            best = algorithm.run(20, 8, crossoverRate=1, mutationRate=1)
                            self.assertTrue(best.isFeasible())
                            self.assertIs(type(best), type(factory.createFallbackIndividual()))
                            self.assertIs(type(best.decode()), answer_type)
                            self.assertEqual(best.fitness, best.evaluateFitness())
                            self.assertGreaterEqual(best.fitness,
                                                    factory.createFallbackIndividual().evaluateFitness())

    def test_decoding_known_values_and_independent_copies(self):
        cases = [
            (examples.IntegerIndividual(13, 4), 13),
            (examples.IntegerArrayIndividual([-3, 2, 5], ((-3, 5),) * 3), [-3, 2, 5]),
            (examples.WordIndividual(examples.Word('abc'), examples.Word('abc')),
             examples.Word('abc')),
        ]
        for individual, expected in cases:
            self.assertEqual(individual.decode(), expected)
            copied = individual.copy()
            self.assertIsNot(copied.chromosome, individual.chromosome)
            self.assertIsNot(copied.chromosome.genes[0], individual.chromosome.genes[0])
            copied.chromosome.genes.reverse()
            self.assertEqual(individual.decode(), expected)

    def test_gene_object_values_are_deep_copied(self):
        chromosome = models.Chromosome([models.Gene({'items': ['a']})])
        copied = chromosome.copy()
        copied.genes[0].value['items'].append('b')
        self.assertEqual(chromosome.genes[0].value, {'items': ['a']})

    def test_infeasible_intermediate_individual_can_be_copied_and_evaluated(self):
        original = examples.IntegerArrayIndividual([0, 10], ((0, 0), (10, 10)))
        original.chromosome.genes.reverse()
        self.assertFalse(original.isFeasible())
        copied = original.copy()
        self.assertFalse(copied.isFeasible())
        self.assertEqual(copied.evaluateFitness(), float('-inf'))
        rng = Random(42)
        factory = examples.IntegerArrayIndividualFactory(((0, 0), (10, 10)), rng)
        algorithm = GeneticAlgorithm(factory, TournamentSelection(rng),
                                     SinglePointCrossover(rng), InversionMutation(rng))
        self.assertEqual(algorithm.run(20, 8, mutationRate=1).decode(), [0, 10])

    def test_existing_scenarios_still_work_and_decode(self):
        cases = [
            (factories.SchedulingIndividualFactory,
             ProductionSchedulingProblem(**SCHEDULE_DATA), models.ProductionSchedule),
            (factories.ShoppingIndividualFactory,
             ShoppingCartProblem(**RECOMMENDATION_DATA), list),
        ]
        for factory_type, problem, answer_type in cases:
            rng = Random(42)
            factory = factory_type(problem, rng)
            algorithm = GeneticAlgorithm(factory, TournamentSelection(rng),
                                         SinglePointCrossover(rng), mutation.RandomReplacement(rng))
            best = algorithm.run(20, 5)
            self.assertIsInstance(best, models.Individual)
            self.assertTrue(best.isFeasible())
            self.assertEqual(best.fitness, best.evaluateFitness())
            answer = best.decode()
            self.assertIs(type(answer), answer_type)
            if answer_type is list:
                self.assertLessEqual(sum(p['price'] for p in answer), problem.budget)
                self.assertLessEqual(sum(p['weight'] for p in answer), problem.capacity)
            else:
                self.assertEqual(len(answer.jobs), problem.geneCount())
                self.assertEqual(-float(max(job.end for job in answer.jobs)), best.fitness)
                for machine in range(problem.machineCount):
                    jobs = [job for job in answer.jobs if job.machine == machine]
                    self.assertTrue(all(a.end <= b.start for a, b in zip(jobs, jobs[1:])))


if __name__ == '__main__':
    unittest.main()
