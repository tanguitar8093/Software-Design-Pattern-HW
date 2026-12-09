"""驗證直接持有商品與工作後，題目限制與共用演化流程仍成立。"""
import unittest
from collections import Counter
from unittest.mock import patch

from hw9.v5.models import Chromosome, Gene, Population, ShoppingIndividual
from hw9.v5.genetic_algorithm import GeneticAlgorithm
from hw9.v5.genetic_algorithm.selection import TournamentSelection, RankSelection
from hw9.v5.genetic_algorithm.crossover import SinglePointCrossover, TwoPointCrossover, UniformCrossover
from hw9.v5.genetic_algorithm.mutation import InversionMutation
from hw9.v5.main import (buildShoppingAlgorithm, buildSchedulingAlgorithm,
                         describeShopping, describeSchedule, RECOMMENDATION_DATA)


class GeneticAlgorithmTest(unittest.TestCase):
    def shopping(self, ids):
        products = {p['id']: p for p in RECOMMENDATION_DATA['products']}
        return ShoppingIndividual(Chromosome([Gene(dict(products[i])) for i in ids]),
                                  RECOMMENDATION_DATA)

    def test_example_is_a_direct_product_list(self):
        individual = self.shopping([1, 1, 4, 5])
        individual.fitness = individual.evaluateFitness()
        self.assertTrue(individual.isFeasible())
        self.assertAlmostEqual(individual.fitness, 2.4)
        summary = describeShopping(RECOMMENDATION_DATA, individual)
        self.assertEqual((summary['cost'], summary['weight']), (680, 14))
        self.assertEqual(summary['items'][0]['quantity'], 2)
        self.assertFalse(hasattr(individual, 'decode'))

    def test_budget_capacity_and_catalog_are_enforced(self):
        for ids in ([4, 4, 4], [5, 5, 5]):
            individual = self.shopping(ids)
            self.assertFalse(individual.isFeasible())
            self.assertEqual(individual.evaluateFitness(), float('-inf'))
        invalid = self.shopping([1])
        invalid.chromosome.genes[0].value['price'] = 0
        self.assertFalse(invalid.isFeasible())
        self.assertTrue(self.shopping([]).isFeasible())

    def test_factory_lifecycle_and_independent_domain_data(self):
        _, algorithm = buildShoppingAlgorithm()
        with patch.object(algorithm.individualFactory, 'createIndividual',
                          wraps=algorithm.individualFactory.createIndividual) as create:
            population = algorithm.initializePopulation(11)
        self.assertEqual(create.call_count, 11)
        self.assertTrue(all(i.isFeasible() for i in population.individuals))
        first = population.individuals[0]
        copied = first.copy()
        copied.chromosome.genes[0].value['price'] = 999
        self.assertNotEqual(first.chromosome.genes[0].value['price'], 999)
        self.assertNotEqual(RECOMMENDATION_DATA['products'][0]['price'], 999)

    def test_variable_length_single_point_exchanges_actual_products(self):
        first, second = self.shopping([1, 1]), self.shopping([4, 5, 6])
        with patch('hw9.v5.genetic_algorithm.crossover.random.shuffle'), \
             patch('hw9.v5.genetic_algorithm.crossover.random.randrange', return_value=1):
            children = SinglePointCrossover().crossover(Population([first, second]), 1)
        ids = [[g.value['id'] for g in i.chromosome.genes] for i in children.individuals]
        self.assertEqual(ids, [[1, 5, 6], [4, 1]])
        children.individuals[0].chromosome.genes[0].value['price'] = 999
        self.assertEqual(first.chromosome.genes[0].value['price'], 100)

    def test_inversion_preserves_products_and_does_not_mutate_parent(self):
        original = self.shopping([1, 4, 5])
        with patch('hw9.v5.genetic_algorithm.mutation.random.sample', return_value=[0, 3]):
            result = InversionMutation().mutate(Population([original]), 1)
        self.assertEqual([g.value['id'] for g in result.individuals[0].chromosome.genes], [5, 4, 1])
        self.assertEqual([g.value['id'] for g in original.chromosome.genes], [1, 4, 5])

    def assertSchedule(self, settings, individual):
        self.assertTrue(individual.isFeasible())
        summary = describeSchedule(settings, individual)
        self.assertEqual(Counter(t['product'] for t in summary['schedule']),
                         {'A': 100, 'B': 200, 'C': 300})
        self.assertEqual(sum(summary['machineHours']), 2800)
        self.assertGreaterEqual(summary['makespan'], 1400)
        self.assertEqual(individual.fitness, -summary['makespan'])
        for resource, count in (('machine', 2), ('worker', 4)):
            for identifier in range(1, count + 1):
                tasks = [t for t in summary['schedule'] if t[resource] == identifier]
                self.assertTrue(all(a['end'] <= b['start'] for a, b in zip(tasks, tasks[1:])))
        for gene, task in zip(individual.chromosome.genes, summary['schedule']):
            self.assertEqual(gene.value['start'], task['start'])
            self.assertEqual(gene.value['end'], task['end'])

    def test_schedule_scores_direct_tasks_and_checks_demand(self):
        settings, algorithm = buildSchedulingAlgorithm()
        individual = algorithm.individualFactory.createIndividual()
        for gene in individual.chromosome.genes:
            gene.value.update(machine=0, worker=0)
        individual.fitness = individual.evaluateFitness()
        self.assertEqual(individual.fitness, -2800)
        self.assertSchedule(settings, individual)
        individual.chromosome.genes[0].value['product'] = 'C'
        self.assertFalse(individual.isFeasible())
        self.assertFalse(hasattr(individual, 'decode'))

    def test_all_strategy_combinations_work_for_both_scenarios(self):
        for builder in (buildShoppingAlgorithm, buildSchedulingAlgorithm):
            settings, template = builder()
            for selection in (TournamentSelection(3), RankSelection()):
                for crossover in (SinglePointCrossover(), TwoPointCrossover(), UniformCrossover()):
                    for mutation in (InversionMutation(),):
                        with self.subTest(scenario=builder.__name__, selection=type(selection).__name__,
                                          crossover=type(crossover).__name__, mutation=type(mutation).__name__):
                            algorithm = GeneticAlgorithm(template.individualFactory, selection, crossover, mutation)
                            with patch.object(algorithm, 'evaluatePopulation', wraps=algorithm.evaluatePopulation) as evaluate:
                                best = algorithm.run(5, 2, 1, 1)
                            self.assertEqual(evaluate.call_count, 3)
                            self.assertTrue(all(len(c.args[0].individuals) == 5 for c in evaluate.call_args_list))
                            self.assertTrue(best.isFeasible())
                            self.assertEqual(best.fitness, best.evaluateFitness())
                            if builder is buildSchedulingAlgorithm:
                                self.assertSchedule(settings, best)

    def test_infeasible_offspring_retains_selected_parent(self):
        _, algorithm = buildShoppingAlgorithm()
        parent, invalid = self.shopping([1, 1, 4, 5]), self.shopping([4, 4, 4])
        with patch.object(algorithm, 'initializePopulation', return_value=Population([parent, parent.copy()])), \
             patch.object(algorithm.mutation, 'mutate', return_value=Population([invalid, invalid.copy()])):
            best = algorithm.run(2, 1, 1, 1)
        self.assertTrue(best.isFeasible())
        self.assertAlmostEqual(best.fitness, 2.4)

    def test_zero_iterations_and_invalid_configuration(self):
        _, algorithm = buildShoppingAlgorithm()
        with patch.object(algorithm.selection, 'select') as select:
            best = algorithm.run(2, 0, 0, 0)
        select.assert_not_called()
        self.assertTrue(best.isFeasible())
        for args in ((1, 1, .8, .2), (2, -1, .8, .2), (2, 1, -1, .2), (2, 1, .8, 2)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                algorithm.run(*args)


if __name__ == '__main__':
    unittest.main()
