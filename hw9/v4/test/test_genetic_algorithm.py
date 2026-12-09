"""驗證工廠生命週期、策略行為、產品複製及可行答案保留。"""
import unittest
from unittest.mock import patch
from hw9.v4.models import Chromosome, Gene, Individual, Population, SchedulingIndividual, ShoppingIndividual
from hw9.v4.factories import SchedulingIndividualFactory, ShoppingIndividualFactory
from hw9.v4.genetic_algorithm import GeneticAlgorithm
from hw9.v4.genetic_algorithm.selection import TournamentSelection, RankSelection
from hw9.v4.genetic_algorithm.crossover import SinglePointCrossover, TwoPointCrossover, UniformCrossover
from hw9.v4.genetic_algorithm.mutation import InversionMutation
from hw9.v4.main import (SCHEDULE_DATA, RECOMMENDATION_DATA,
    buildSchedulingAlgorithm, buildShoppingAlgorithm, describeSchedule, describeShopping,
    SCHEDULE_PARAMETERS, RECOMMENDATION_PARAMETERS)


class GeneticAlgorithmTest(unittest.TestCase):
    def setUp(self):
        self.settings = RECOMMENDATION_DATA
        self.factory = ShoppingIndividualFactory(**self.settings)
        self.algorithm = self.build(self.settings, self.factory)

    def build(self, settings, factory, selection=TournamentSelection,
              crossover=SinglePointCrossover, mutation=InversionMutation):
        selectionStrategy = (selection(RECOMMENDATION_PARAMETERS['tournamentSize'])
                             if selection is TournamentSelection else selection())
        return GeneticAlgorithm(factory, selectionStrategy,
                                crossover(), mutation())

    def individual(self, values, settings=None):
        settings = self.settings if settings is None else settings
        chromosome = Chromosome([Gene(value) for value in values])
        return (SchedulingIndividual(chromosome, settings) if 'jobs' in settings
                else ShoppingIndividual(chromosome, settings))

    def evaluate(self, individual):
        return individual.evaluateFitness()

    def feasible(self, individual):
        return individual.isFeasible()

    def mutate(self, strategy, population, rate):
        return strategy.mutate(population, rate)

    def test_factory_builds_independent_individuals_and_genes(self):
        first, second = self.factory.createIndividual(), self.factory.createIndividual()
        before = [g.value for g in second.chromosome.genes]
        self.assertIsNot(first, second)
        self.assertIsNot(first.chromosome, second.chromosome)
        for left, right in zip(first.chromosome.genes, second.chromosome.genes):
            self.assertIsNot(left, right)
        first.chromosome.genes[0].value = 999
        self.assertEqual([g.value for g in second.chromosome.genes], before)

    def test_initialize_calls_factory_for_each_slot(self):
        with patch.object(self.factory, 'createIndividual', wraps=self.factory.createIndividual) as create:
            population = self.algorithm.initializePopulation(11)
        self.assertEqual(create.call_count, 11)
        self.assertEqual(len({id(i) for i in population.individuals}), 11)

    def test_copy_preserves_kind_fitness_and_deep_copies(self):
        original = self.individual([2, 0, 0, 1, 1, 0])
        original.fitness = self.evaluate(original)
        copied = original.copy()
        self.assertIs(type(copied), type(original))
        self.assertEqual(copied.fitness, original.fitness)
        copied.chromosome.genes[0].value = 999
        self.assertEqual(original.chromosome.genes[0].value, 2)

    def test_abstract_product_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            Individual(Chromosome([Gene(0)]))
        individual = self.factory.createIndividual()
        self.assertIs(type(individual), ShoppingIndividual)
        self.assertIs(individual.copy().settings, individual.settings)


    def test_recommendation_fitness_matches_example(self):
        example = self.individual([2, 0, 0, 1, 1, 0])
        self.assertAlmostEqual(self.evaluate(example), 2.4)
        self.assertTrue(self.feasible(example))
        summary = describeShopping(self.settings, example)
        self.assertEqual((summary['cost'], summary['weight']), (680, 14))

    def test_infeasible_shopping_has_no_fitness(self):
        overBudget = self.individual([0, 0, 0, 3, 0, 0])
        overCapacity = self.individual([0, 0, 0, 0, 3, 0])
        self.assertEqual(self.evaluate(overBudget), float('-inf'))
        self.assertEqual(self.evaluate(overCapacity), float('-inf'))
        self.assertFalse(self.feasible(overBudget))
        self.assertFalse(self.feasible(overCapacity))

    def test_malformed_individuals_are_not_feasible(self):
        for values in ([0], [-1, 0, 0, 0, 0, 0], [0.5, 0, 0, 0, 0, 0]):
            with self.subTest(values=values):
                individual = self.individual(values)
                self.assertFalse(self.feasible(individual))
                self.assertEqual(self.evaluate(individual), float('-inf'))

    def test_schedule_encoding_and_fitness_match_expected_values(self):
        settings, algorithm = buildSchedulingAlgorithm()
        factory = algorithm.individualFactory
        self.assertEqual(len(factory.createIndividual().chromosome.genes), 600)
        first = self.individual([(0, 0)] * 600, settings)
        second = self.individual([(0, 0)] * 300 + [(1, 1)] * 300, settings)
        self.assertEqual(self.evaluate(first), -2800)
        self.assertEqual(self.evaluate(second), -1800)
        invalid = self.individual([(2, 0)] * 600, settings)
        self.assertFalse(self.feasible(invalid))

    def test_each_crossover_inherits_genes_without_mutating_parents(self):
        for cls in (SinglePointCrossover, TwoPointCrossover, UniformCrossover):
            with self.subTest(strategy=cls.__name__):
                parents = Population([self.individual([0] * 6), self.individual([1] * 6)])
                children = cls().crossover(parents, 1)
                for index in range(6):
                    self.assertEqual(sorted(i.chromosome.genes[index].value
                                            for i in children.individuals), [0, 1])
                self.assertEqual([g.value for g in parents.individuals[0].chromosome.genes], [0] * 6)
                self.assertEqual([g.value for g in parents.individuals[1].chromosome.genes], [1] * 6)
                self.assertTrue(all(type(i) is type(parents.individuals[0]) for i in children.individuals))

    def test_single_point_really_exchanges_a_segment(self):
        parents = Population([self.individual([0] * 6), self.individual([1] * 6)])
        children = SinglePointCrossover().crossover(parents, 1)
        for child in children.individuals:
            self.assertEqual({g.value for g in child.chromosome.genes}, {0, 1})

    def test_inversion_reverses_segment_without_mutating_parent(self):
        original = self.individual([0, 1, 2, 3, 0, 1])
        strategy = InversionMutation()
        with patch('hw9.v4.genetic_algorithm.mutation.random.sample', return_value=[1, 4]):
            result = self.mutate(strategy, Population([original]), 1)
        self.assertEqual([g.value for g in result.individuals[0].chromosome.genes], [0, 3, 2, 1, 0, 1])
        self.assertEqual([g.value for g in original.chromosome.genes], [0, 1, 2, 3, 0, 1])

    def test_selection_clones_parents_and_uses_fitness(self):
        population = Population([self.individual([0] * 6), self.individual([1] * 6)])
        population.individuals[0].fitness = 0
        population.individuals[1].fitness = 1
        result = TournamentSelection(RECOMMENDATION_PARAMETERS['tournamentSize']).select(population)
        self.assertTrue(all(i.fitness == 1 for i in result.individuals))
        result.individuals[0].chromosome.genes[0].value = 9
        self.assertEqual(population.individuals[1].chromosome.genes[0].value, 1)

    def test_all_strategy_combinations_keep_odd_population_size_and_product_kind(self):
        for selection in (TournamentSelection, RankSelection):
            for crossover in (SinglePointCrossover, TwoPointCrossover, UniformCrossover):
                for mutation in (InversionMutation,):
                    with self.subTest(selection=selection, crossover=crossover, mutation=mutation):
                        algorithm = self.build(self.settings, self.factory, selection, crossover, mutation)
                        with patch.object(algorithm, 'evaluatePopulation', wraps=algorithm.evaluatePopulation) as evaluate:
                            best = algorithm.run(11, 2, 1, 1)
                        self.assertEqual(evaluate.call_count, 3)  # 初始、兩代
                        for call in evaluate.call_args_list:
                            self.assertEqual(len(call.args[0].individuals), 11)
                            self.assertTrue(all(type(i) is type(best) for i in call.args[0].individuals))
                        self.assertTrue(self.feasible(best))
                        self.assertEqual(best.fitness, self.evaluate(best))

    def test_zero_iterations_skips_all_strategies(self):
        with patch.object(self.algorithm.selection, 'select') as select:
            best = self.algorithm.run(2, 0, RECOMMENDATION_PARAMETERS['crossoverRate'], RECOMMENDATION_PARAMETERS['mutationRate'])
        select.assert_not_called()
        self.assertEqual(best.fitness, self.evaluate(best))

    def test_zero_rates_copy_without_changing_values(self):
        original = self.individual([1] * 6)
        parents = Population([original, original.copy()])
        for cls in (SinglePointCrossover, TwoPointCrossover, UniformCrossover):
            children = cls().crossover(parents, 0)
            self.assertTrue(all([g.value for g in i.chromosome.genes] == [1] * 6 for i in children.individuals))
        for cls in (InversionMutation,):
            result = self.mutate(cls(), parents, 0)
            self.assertTrue(all([g.value for g in i.chromosome.genes] == [1] * 6 for i in result.individuals))


    def test_infeasible_offspring_keeps_selected_parents(self):
        feasible = self.individual([2, 0, 0, 1, 1, 0])
        invalid = self.individual([0, 0, 0, 3, 0, 0])
        with patch.object(self.algorithm, 'initializePopulation', return_value=Population([feasible, feasible.copy()])), \
             patch.object(self.algorithm.mutation, 'mutate', return_value=Population([invalid, invalid.copy()])):
            best = self.algorithm.run(2, 2, RECOMMENDATION_PARAMETERS['crossoverRate'], RECOMMENDATION_PARAMETERS['mutationRate'])
        self.assertEqual([g.value for g in best.chromosome.genes], [2, 0, 0, 1, 1, 0])
        self.assertAlmostEqual(best.fitness, 2.4)

    def test_returns_best_feasible_individual_from_final_population(self):
        feasible = self.individual([2, 0, 0, 1, 1, 0])
        invalid = self.individual([0, 0, 0, 3, 0, 0])
        final = Population([invalid, invalid.copy()])
        with patch.object(self.algorithm, 'initializePopulation',
                          return_value=Population([feasible, feasible.copy()])), \
             patch.object(self.algorithm.mutation, 'mutate', return_value=final), \
             patch.object(self.algorithm, 'findBestIndividual',
                          wraps=self.algorithm.findBestIndividual) as find:
            best = self.algorithm.run(2, 1, RECOMMENDATION_PARAMETERS['crossoverRate'], RECOMMENDATION_PARAMETERS['mutationRate'])
        find.assert_called_once_with(final)
        self.assertEqual(len(final.individuals), 2)
        self.assertTrue(any(i.isFeasible() and i.fitness == best.fitness
                            for i in final.individuals))
        self.assertAlmostEqual(best.fitness, 2.4)

    def test_evolved_schedule_covers_all_jobs_without_resource_overlap(self):
        settings, algorithm = buildSchedulingAlgorithm()
        best = algorithm.run(11, 3, SCHEDULE_PARAMETERS['crossoverRate'],
                             SCHEDULE_PARAMETERS['mutationRate'])
        summary = describeSchedule(settings, best)
        self.assertEqual(len(summary['schedule']), 600)
        self.assertEqual(sum(summary['machineHours']), 2800)
        self.assertGreaterEqual(summary['makespan'], 1400)
        self.assertEqual(best.fitness, -summary['makespan'])
        for resource, count in (('machine', 2), ('worker', 4)):
            for identifier in range(1, count + 1):
                tasks = [task for task in summary['schedule'] if task[resource] == identifier]
                self.assertTrue(all(left['end'] <= right['start']
                                    for left, right in zip(tasks, tasks[1:])))

    def test_invalid_run_configuration_is_rejected(self):
        for args in ((1, 1, RECOMMENDATION_PARAMETERS['crossoverRate'], RECOMMENDATION_PARAMETERS['mutationRate']),
                     (2, -1, RECOMMENDATION_PARAMETERS['crossoverRate'], RECOMMENDATION_PARAMETERS['mutationRate']),
                     (2, 1, -0.1, RECOMMENDATION_PARAMETERS['mutationRate']), (2, 1, RECOMMENDATION_PARAMETERS['crossoverRate'], 1.1),
                     (2, 0.5, RECOMMENDATION_PARAMETERS['crossoverRate'], RECOMMENDATION_PARAMETERS['mutationRate']),
                     (True, 1, RECOMMENDATION_PARAMETERS['crossoverRate'], RECOMMENDATION_PARAMETERS['mutationRate'])):
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.algorithm.run(*args)



if __name__ == '__main__':
    unittest.main()
