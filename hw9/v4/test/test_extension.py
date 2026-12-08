"""驗證多種答案與基因型態、解碼、深複製及演化策略。"""
import unittest

from hw9.v4.genetic_algorithm import GeneticAlgorithm
from hw9.v4.selection import TournamentSelection, RankSelection
from hw9.v4.crossover import SinglePointCrossover, TwoPointCrossover, UniformCrossover
from hw9.v4.mutation import InversionMutation
from hw9.v4.main import SCHEDULE_DATA, RECOMMENDATION_DATA

from hw9.v4 import models, factories, mutation
from hw9.v4.test import fixtures


class ExtensionTest(unittest.TestCase):
    def test_three_answer_types_use_shared_pipeline(self):
        cases = [
            (fixtures.IntegerIndividualFactory, 8, int),
            (fixtures.IntegerArrayIndividualFactory, ((-3, 5),) * 3, list),
            (fixtures.WordIndividualFactory, fixtures.Word('abc'), fixtures.Word),
        ]
        for factory_type, problem, answer_type in cases:
            for selection in (TournamentSelection, RankSelection):
                for crossover in (SinglePointCrossover, TwoPointCrossover, UniformCrossover):
                    for mutate in (mutation.RandomReplacement, InversionMutation):
                        with self.subTest(factory=factory_type.__name__, selection=selection,
                                          crossover=crossover, mutation=mutate):
                            factory = factory_type(problem)
                            algorithm = GeneticAlgorithm(factory, selection(),
                                                         crossover(), mutate())
                            best = algorithm.run(20, 8, crossoverRate=1, mutationRate=1)
                            self.assertTrue(best.isFeasible())
                            self.assertIs(type(best), type(factory.createFallbackIndividual()))
                            self.assertIs(type(best.decode()), answer_type)
                            self.assertEqual(best.fitness, best.evaluateFitness())
                            self.assertGreaterEqual(best.fitness,
                                                    factory.createFallbackIndividual().evaluateFitness())

    def test_decoding_known_values_and_independent_copies(self):
        cases = [
            (fixtures.IntegerIndividual(13, 4), 13),
            (fixtures.IntegerArrayIndividual([-3, 2, 5], ((-3, 5),) * 3), [-3, 2, 5]),
            (fixtures.WordIndividual(fixtures.Word('abc'), fixtures.Word('abc')),
             fixtures.Word('abc')),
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
        original = fixtures.IntegerArrayIndividual([0, 10], ((0, 0), (10, 10)))
        original.chromosome.genes.reverse()
        self.assertFalse(original.isFeasible())
        copied = original.copy()
        self.assertFalse(copied.isFeasible())
        self.assertEqual(copied.evaluateFitness(), float('-inf'))
        factory = fixtures.IntegerArrayIndividualFactory(((0, 0), (10, 10)))
        algorithm = GeneticAlgorithm(factory, TournamentSelection(),
                                     SinglePointCrossover(), InversionMutation())
        self.assertEqual(algorithm.run(20, 8, mutationRate=1).decode(), [0, 10])

    def test_existing_scenarios_still_work_and_decode(self):
        cases = [
            (factories.SchedulingIndividualFactory, SCHEDULE_DATA),
            (factories.ShoppingIndividualFactory, RECOMMENDATION_DATA),
        ]
        for factory_type, settings in cases:
            factory = factory_type(**settings)
            algorithm = GeneticAlgorithm(factory, TournamentSelection(),
                                         SinglePointCrossover(), mutation.RandomReplacement())
            best = algorithm.run(20, 5)
            self.assertIsInstance(best, models.Individual)
            self.assertTrue(best.isFeasible())
            self.assertEqual(best.fitness, best.evaluateFitness())
            answer = best.decode()
            self.assertIs(type(answer), list)
            self.assertTrue(all(type(item) is dict for item in answer))
            if 'products' in settings:
                self.assertLessEqual(sum(p['price'] for p in answer), settings['budget'])
                self.assertLessEqual(sum(p['weight'] for p in answer), settings['capacity'])
            else:
                self.assertEqual(len(answer), len(settings['jobs']))
                self.assertEqual(-float(max(job['end'] for job in answer)), best.fitness)
                for machine in range(settings['machineCount']):
                    jobs = [job for job in answer if job['machine'] == machine]
                    self.assertTrue(all(a['end'] <= b['start'] for a, b in zip(jobs, jobs[1:])))


if __name__ == '__main__':
    unittest.main()
