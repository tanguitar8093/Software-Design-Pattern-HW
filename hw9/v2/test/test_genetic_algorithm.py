"""驗證工廠生命週期、策略行為、產品複製及可行答案保留。"""
import unittest
from random import Random
from unittest.mock import patch
from hw9.v2.models import Chromosome, Gene, Individual, Population
from hw9.v2.problems import ProductionSchedulingProblem, ShoppingCartProblem, OptimizationProblem
from hw9.v2.factories import SchedulingIndividualFactory, ShoppingIndividualFactory, IndividualFactory
from hw9.v2.genetic_algorithm import GeneticAlgorithm
from hw9.v2.selection import TournamentSelection, RankSelection
from hw9.v2.crossover import SinglePointCrossover, TwoPointCrossover, UniformCrossover
from hw9.v2.mutation import RandomReplacement, InversionMutation
from hw9.v2.main import (SCHEDULE_DATA, RECOMMENDATION_DATA,
    buildSchedulingAlgorithm, buildShoppingAlgorithm, describeSchedule, describeShopping)


class GeneticAlgorithmTest(unittest.TestCase):
    def setUp(self):
        self.problem = ShoppingCartProblem(**RECOMMENDATION_DATA)
        self.rng = Random(42)
        self.factory = ShoppingIndividualFactory(self.problem, self.rng)
        self.algorithm = self.build(self.problem, self.factory)

    def build(self, problem, factory, selection=TournamentSelection,
              crossover=SinglePointCrossover, mutation=RandomReplacement):
        return GeneticAlgorithm(problem, factory, selection(self.rng),
                                crossover(self.rng), mutation(self.rng))

    def individual(self, values, problem=None):
        problem = self.problem if problem is None else problem
        chromosome = Chromosome([Gene(value) for value in values])
        return Individual(chromosome)

    def evaluate(self, individual):
        return self.problemFor(individual).evaluateFitness(individual)

    def feasible(self, individual):
        return self.problemFor(individual).isFeasible(individual)

    def mutate(self, strategy, population, rate):
        return strategy.mutate(population, self.problem, rate)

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

    def problemFor(self, individual):
        return (ProductionSchedulingProblem(**SCHEDULE_DATA)
                if len(individual.chromosome.genes) == 600 else self.problem)

    def test_both_factories_return_shared_concrete_product(self):
        schedule = SchedulingIndividualFactory(ProductionSchedulingProblem(**SCHEDULE_DATA)).createIndividual()
        self.assertIs(type(schedule), Individual)
        self.assertIs(type(self.factory.createIndividual()), Individual)

    def test_mismatched_problem_and_factory_are_rejected(self):
        other = ShoppingCartProblem(**RECOMMENDATION_DATA)
        with self.assertRaises(ValueError):
            self.build(other, self.factory)


    def test_recommendation_fitness_matches_v1_example(self):
        example = self.individual([2, 0, 0, 1, 1, 0])
        self.assertAlmostEqual(self.evaluate(example), 2.4)
        self.assertTrue(self.feasible(example))
        summary = describeShopping(self.problem, example)
        self.assertEqual((summary['cost'], summary['weight']), (680, 14))

    def test_constraint_penalty_matches_v1(self):
        overBudget = self.individual([0, 0, 0, 3, 0, 0])
        overCapacity = self.individual([0, 0, 0, 0, 3, 0])
        self.assertAlmostEqual(self.evaluate(overBudget), -(200 / 700))
        self.assertAlmostEqual(self.evaluate(overCapacity), -(3 / 15))
        self.assertFalse(self.feasible(overBudget))
        self.assertFalse(self.feasible(overCapacity))

    def test_malformed_individuals_are_not_feasible(self):
        for values in ([0], [-1, 0, 0, 0, 0, 0], [0.5, 0, 0, 0, 0, 0]):
            with self.subTest(values=values):
                individual = self.individual(values)
                self.assertFalse(self.feasible(individual))
                self.assertEqual(self.evaluate(individual), float('-inf'))

    def test_schedule_encoding_and_fitness_match_v1(self):
        problem = ProductionSchedulingProblem(**SCHEDULE_DATA)
        factory = SchedulingIndividualFactory(problem, Random(1))
        self.assertEqual(len(factory.createIndividual().chromosome.genes), 600)
        first = self.individual([0] * 600, problem)
        second = self.individual([0] * 300 + [1] * 300, problem)
        self.assertEqual(self.evaluate(first), -2800)
        self.assertEqual(self.evaluate(second), -1800)
        invalid = self.individual([2] * 600, problem)
        self.assertFalse(self.feasible(invalid))

    def test_each_crossover_inherits_genes_without_mutating_parents(self):
        for cls in (SinglePointCrossover, TwoPointCrossover, UniformCrossover):
            with self.subTest(strategy=cls.__name__):
                parents = Population([self.individual([0] * 6), self.individual([1] * 6)])
                children = cls(Random(4)).crossover(parents, 1)
                for index in range(6):
                    self.assertEqual(sorted(i.chromosome.genes[index].value
                                            for i in children.individuals), [0, 1])
                self.assertEqual([g.value for g in parents.individuals[0].chromosome.genes], [0] * 6)
                self.assertEqual([g.value for g in parents.individuals[1].chromosome.genes], [1] * 6)
                self.assertTrue(all(type(i) is type(parents.individuals[0]) for i in children.individuals))

    def test_single_point_really_exchanges_a_segment(self):
        parents = Population([self.individual([0] * 6), self.individual([1] * 6)])
        children = SinglePointCrossover(Random(2)).crossover(parents, 1)
        for child in children.individuals:
            self.assertEqual({g.value for g in child.chromosome.genes}, {0, 1})

    def test_replacement_uses_gene_limit_and_does_not_mutate_parent(self):
        original = self.individual([0] * 6)
        strategy = RandomReplacement(Random(1))
        with patch.object(strategy.rng, 'randrange', return_value=2), \
             patch.object(strategy.rng, 'randint', return_value=1) as randint:
            result = self.mutate(strategy, Population([original]), 1)
        randint.assert_called_once_with(0, self.problem.geneLimit(2))
        self.assertEqual([g.value for g in result.individuals[0].chromosome.genes], [0, 0, 1, 0, 0, 0])
        self.assertEqual([g.value for g in original.chromosome.genes], [0] * 6)
        self.assertIs(type(result.individuals[0]), type(original))

    def test_inversion_reverses_segment_without_mutating_parent(self):
        original = self.individual([0, 1, 2, 3, 0, 1])
        strategy = InversionMutation(Random(1))
        with patch.object(strategy.rng, 'sample', return_value=[1, 4]):
            result = self.mutate(strategy, Population([original]), 1)
        self.assertEqual([g.value for g in result.individuals[0].chromosome.genes], [0, 3, 2, 1, 0, 1])
        self.assertEqual([g.value for g in original.chromosome.genes], [0, 1, 2, 3, 0, 1])

    def test_selection_clones_parents_and_uses_fitness(self):
        population = Population([self.individual([0] * 6), self.individual([1] * 6)])
        population.individuals[0].fitness = 0
        population.individuals[1].fitness = 1
        result = TournamentSelection(Random(1)).select(population)
        self.assertTrue(all(i.fitness == 1 for i in result.individuals))
        result.individuals[0].chromosome.genes[0].value = 9
        self.assertEqual(population.individuals[1].chromosome.genes[0].value, 1)

    def test_all_strategy_combinations_keep_odd_population_size_and_product_kind(self):
        for selection in (TournamentSelection, RankSelection):
            for crossover in (SinglePointCrossover, TwoPointCrossover, UniformCrossover):
                for mutation in (RandomReplacement, InversionMutation):
                    with self.subTest(selection=selection, crossover=crossover, mutation=mutation):
                        algorithm = self.build(self.problem, self.factory, selection, crossover, mutation)
                        with patch.object(algorithm, 'evaluatePopulation', wraps=algorithm.evaluatePopulation) as evaluate:
                            best = algorithm.run(11, 2, 1, 1)
                        self.assertEqual(evaluate.call_count, 4)  # 保底、初始、兩代
                        for call in evaluate.call_args_list[1:]:
                            self.assertEqual(len(call.args[0].individuals), 11)
                            self.assertTrue(all(type(i) is type(best) for i in call.args[0].individuals))
                        self.assertTrue(self.feasible(best))
                        self.assertEqual(best.fitness, self.evaluate(best))

    def test_zero_iterations_skips_all_strategies(self):
        with patch.object(self.algorithm.selection, 'select') as select:
            best = self.algorithm.run(2, 0)
        select.assert_not_called()
        self.assertEqual(best.fitness, self.evaluate(best))

    def test_zero_rates_copy_without_changing_values(self):
        original = self.individual([1] * 6)
        parents = Population([original, original.copy()])
        for cls in (SinglePointCrossover, TwoPointCrossover, UniformCrossover):
            children = cls(Random(1)).crossover(parents, 0)
            self.assertTrue(all([g.value for g in i.chromosome.genes] == [1] * 6 for i in children.individuals))
        for cls in (RandomReplacement, InversionMutation):
            result = self.mutate(cls(Random(1)), parents, 0)
            self.assertTrue(all([g.value for g in i.chromosome.genes] == [1] * 6 for i in result.individuals))

    def test_all_infeasible_candidates_return_zero_fallback(self):
        invalid = self.individual([0, 0, 0, 3, 0, 0])
        population = Population([invalid, invalid.copy()])
        with patch.object(self.algorithm, 'initializePopulation', return_value=population), \
             patch.object(self.algorithm.mutation, 'mutate', return_value=population):
            best = self.algorithm.run(2, 2)
        self.assertEqual([g.value for g in best.chromosome.genes], [0] * 6)
        self.assertEqual(best.fitness, 0)

    def test_retains_best_feasible_from_earlier_generation(self):
        feasible = self.individual([2, 0, 0, 1, 1, 0])
        invalid = self.individual([0, 0, 0, 3, 0, 0])
        with patch.object(self.algorithm, 'initializePopulation', return_value=Population([feasible, feasible.copy()])), \
             patch.object(self.algorithm.mutation, 'mutate', return_value=Population([invalid, invalid.copy()])):
            best = self.algorithm.run(2, 2)
        self.assertEqual([g.value for g in best.chromosome.genes], [2, 0, 0, 1, 1, 0])
        self.assertAlmostEqual(best.fitness, 2.4)

    def test_evolved_schedule_covers_all_jobs_without_resource_overlap(self):
        problem, algorithm = buildSchedulingAlgorithm(Random(42))
        best = algorithm.run(11, 3)
        summary = describeSchedule(problem, best)
        self.assertEqual(len(summary['schedule']), 600)
        self.assertEqual(sum(summary['machineHours']), 2800)
        self.assertGreaterEqual(summary['makespan'], 1400)
        self.assertEqual(best.fitness, -summary['makespan'])
        for machine in (1, 2):
            tasks = [task for task in summary['schedule'] if task['machine'] == machine]
            self.assertTrue(all(task['worker'] == machine for task in tasks))
            self.assertTrue(all(left['end'] <= right['start'] for left, right in zip(tasks, tasks[1:])))

    def test_random_seed_reproduces_solution(self):
        results = []
        for _ in range(2):
            problem, algorithm = buildShoppingAlgorithm(Random(17))
            result = algorithm.run(11, 3)
            results.append(([g.value for g in result.chromosome.genes], result.fitness))
        self.assertEqual(results[0], results[1])

    def test_invalid_run_configuration_is_rejected(self):
        for args in ((1, 1), (2, -1), (2, 1, -0.1), (2, 1, 0.8, 1.1), (2, 0.5), (True, 1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.algorithm.run(*args)

    def test_problem_snapshots_inputs_and_rejects_invalid_configuration(self):
        products = [dict(p) for p in RECOMMENDATION_DATA['products']]
        preferences = dict(RECOMMENDATION_DATA['preferences'])
        problem = ShoppingCartProblem(products, 700, 15, preferences)
        products[0]['price'] = 999
        preferences['A'] = 0
        self.assertEqual(problem.products[0]['price'], 100)
        self.assertEqual(problem.preferences['A'], 0.8)
        with self.assertRaises(TypeError):
            problem.products[0]['price'] = 2
        with self.assertRaises(ValueError):
            ProductionSchedulingProblem(2, 1, [('A', 2)])
        with self.assertRaises(ValueError):
            ShoppingCartProblem(products, 0, 15, preferences)


if __name__ == '__main__':
    unittest.main()
