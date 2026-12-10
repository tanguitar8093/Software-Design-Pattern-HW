"""驗證題目限制、策略組合與共用演化流程。"""

from __future__ import annotations

import ast
import unittest
from collections import Counter
from copy import deepcopy
from itertools import pairwise
from pathlib import Path
from unittest.mock import patch

from hw9.v6.genetic_algorithm.genetic_algorithm import GeneticAlgorithm
from hw9.v6.main import (
    RECOMMENDATION_DATA,
    buildSchedulingAlgorithm,
    buildShoppingAlgorithm,
)
from hw9.v6.models.chromosome import Chromosome
from hw9.v6.models.gene import Gene
from hw9.v6.models.individual.shopping_cart_individual import (
    ShoppingCartIndividual,
)
from hw9.v6.models.population import Population
from hw9.v6.strategies.crossover.single_point_crossover import (
    SinglePointCrossover,
)
from hw9.v6.strategies.crossover.two_point_crossover import TwoPointCrossover
from hw9.v6.strategies.crossover.uniform_crossover import UniformCrossover
from hw9.v6.strategies.mutation.inversion_mutation import InversionMutation
from hw9.v6.strategies.selection.rank_selection import RankSelection
from hw9.v6.strategies.selection.tournament_selection import (
    TournamentSelection,
)


class GeneticAlgorithmTest(unittest.TestCase):
    def shopping(self, ids: list[int]) -> ShoppingCartIndividual:
        catalog = {p["id"]: p for p in RECOMMENDATION_DATA["products"]}
        return ShoppingCartIndividual(
            fitness=float("-inf"),
            chromosome=Chromosome([Gene(deepcopy(catalog[i])) for i in ids]),
            **deepcopy(RECOMMENDATION_DATA),
        )

    def test_example_shopping_list(self) -> None:
        individual = self.shopping([1, 1, 4, 5])
        products = [gene.value for gene in individual.chromosome.genes]
        self.assertTrue(individual.isFeasible())
        self.assertEqual(sum(p["price"] for p in products), 680)
        self.assertEqual(sum(p["weight"] for p in products), 14)
        self.assertAlmostEqual(individual.evaluateFitness(), 2.4)

    def test_shopping_rejects_budget_capacity_and_catalog_violations(self) -> None:
        for ids in ([4, 4, 4], [5, 5, 5]):
            individual = self.shopping(ids)
            self.assertFalse(individual.isFeasible())
            self.assertEqual(individual.evaluateFitness(), float("-inf"))
        individual = self.shopping([1])
        individual.chromosome.genes[0].value["price"] = 0
        self.assertFalse(individual.isFeasible())

    def test_shopping_factory_creates_independent_feasible_lists(self) -> None:
        factory, _ = buildShoppingAlgorithm()
        individual = factory.createIndividual()
        for _ in range(10):
            individual = factory.createIndividual()
            self.assertTrue(individual.isFeasible())
            self.assertEqual(individual.fitness, individual.evaluateFitness())
        copied = individual.copy()
        copied.products[0]["price"] = 999
        copied.preferences["A"] = 0
        self.assertEqual(individual.products[0]["price"], 100)
        self.assertEqual(factory.preferences["A"], 0.8)

    def test_full_scheduling_demand_and_resource_conflicts(self) -> None:
        factory, _ = buildSchedulingAlgorithm()
        individual = factory.createIndividual()
        self.assertTrue(individual.isFeasible())
        tasks = [gene.value for gene in individual.chromosome.genes]
        self.assertEqual(len(tasks), 600)
        self.assertEqual(
            Counter(t["product"] for t in tasks), {"A": 100, "B": 200, "C": 300}
        )
        self.assertEqual(sum(t["duration"] for t in tasks), 2800)
        self.assertEqual(individual.fitness, -max(t["end"] for t in tasks))
        for resource, count in (("machine", 2), ("worker", 4)):
            self.assertTrue(all(0 <= t[resource] < count for t in tasks))
            for identifier in range(count):
                selected = [t for t in tasks if t[resource] == identifier]
                self.assertTrue(
                    all(a["end"] <= b["start"] for a, b in pairwise(selected))
                )

    def test_scheduling_score_prefers_shorter_completion(self) -> None:
        factory, _ = buildSchedulingAlgorithm()
        individual = factory.createIndividual()
        for gene in individual.chromosome.genes:
            gene.value.update(machine=0, worker=0)
        self.assertEqual(individual.evaluateFitness(), -2800)
        for index, gene in enumerate(individual.chromosome.genes):
            gene.value.update(machine=index % 2, worker=index % 2)
        self.assertEqual(individual.evaluateFitness(), -1400)

    def test_scheduling_rejects_missing_demand_and_invalid_resources(self) -> None:
        factory, _ = buildSchedulingAlgorithm()
        individual = factory.createIndividual()
        individual.chromosome.genes.pop()
        self.assertFalse(individual.isFeasible())
        individual = factory.createIndividual()
        individual.chromosome.genes[0].value["worker"] = 4
        self.assertFalse(individual.isFeasible())
        self.assertEqual(individual.evaluateFitness(), float("-inf"))

    def test_all_existing_strategy_combinations_for_both_scenarios(self) -> None:
        for builder in (buildShoppingAlgorithm, buildSchedulingAlgorithm):
            factory, _ = builder()
            for selection in (TournamentSelection(3), RankSelection()):
                for crossover in (
                    SinglePointCrossover(),
                    TwoPointCrossover(),
                    UniformCrossover(),
                ):
                    with self.subTest(
                        scenario=builder.__name__,
                        selection=type(selection).__name__,
                        crossover=type(crossover).__name__,
                    ):
                        algorithm = GeneticAlgorithm(
                            factory, selection, crossover, InversionMutation()
                        )
                        with patch.object(
                            algorithm,
                            "evaluatePopulation",
                            wraps=algorithm.evaluatePopulation,
                        ) as evaluate:
                            best = algorithm.run(5, 2, 1, 1)
                        self.assertEqual(evaluate.call_count, 3)
                        self.assertTrue(
                            all(
                                len(c.args[0].individuals) == 5
                                for c in evaluate.call_args_list
                            )
                        )
                        self.assertTrue(best.isFeasible())
                        self.assertEqual(best.fitness, best.evaluateFitness())

    def test_infeasible_offspring_is_replaced_by_selected_parent(self) -> None:
        _, algorithm = buildShoppingAlgorithm()
        parent = self.shopping([1, 1, 4, 5])
        invalid = self.shopping([4, 4, 4])
        with (
            patch.object(
                algorithm,
                "initializePopulation",
                return_value=Population([parent, parent.copy()]),
            ),
            patch.object(
                algorithm._mutation,
                "mutate",
                return_value=Population([invalid, invalid.copy()]),
            ),
        ):
            best = algorithm.run(2, 1, 0, 1)
        self.assertTrue(best.isFeasible())
        self.assertAlmostEqual(best.fitness, 2.4)

    def test_zero_iterations_and_invalid_parameters(self) -> None:
        _, algorithm = buildShoppingAlgorithm()
        with patch.object(algorithm._selection, "select") as select:
            best = algorithm.run(2, 0, 0, 0)
        select.assert_not_called()
        self.assertTrue(best.isFeasible())
        for args in (
            (1, 1, 0.8, 0.2),
            (2, -1, 0.8, 0.2),
            (2, 1, -1, 0.2),
            (2, 1, 0.8, 2),
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                algorithm.run(*args)

    def test_crossover_and_mutation_preserve_parents(self) -> None:
        first, second = self.shopping([1, 1]), self.shopping([4, 5, 6])
        for strategy in (
            SinglePointCrossover(),
            TwoPointCrossover(),
            UniformCrossover(),
        ):
            children = strategy.crossover(Population([first, second]), 1)
            self.assertEqual(len(children.individuals), 2)
            children.individuals[0].chromosome.genes[0].value["price"] = 999
            self.assertEqual(first.chromosome.genes[0].value["price"], 100)
            self.assertEqual(second.chromosome.genes[0].value["price"], 300)
        with patch(
            "hw9.v6.strategies.mutation.inversion_mutation.random.sample",
            return_value=[0, 2],
        ):
            result = InversionMutation().mutate(Population([second]), 1)
        self.assertEqual(
            [g.value["id"] for g in result.individuals[0].chromosome.genes], [6, 5, 4]
        )
        self.assertEqual([g.value["id"] for g in second.chromosome.genes], [4, 5, 6])

    def test_package_class_and_method_structure(self) -> None:
        expected = {
            "GeneticAlgorithm": {
                "__init__",
                "run",
                "initializePopulation",
                "evaluatePopulation",
                "findBestIndividual",
                "terminationCondition",
            },
            "IndividualFactory": {"createIndividual"},
            "ShoppingCartFactory": {"createIndividual"},
            "ProductionSchedulingFactory": {"createIndividual"},
            "Individual": {"evaluateFitness", "isFeasible", "copy"},
            "ShoppingCartIndividual": {"evaluateFitness", "isFeasible", "copy"},
            "ProductionSchedulingIndividual": {"evaluateFitness", "isFeasible", "copy"},
            "Population": set(),
            "Gene": set(),
            "Chromosome": {"copy"},
            "Selection": {"select"},
            "TournamentSelection": {"select"},
            "RankSelection": {"select"},
            "Crossover": {"crossover"},
            "SinglePointCrossover": {"crossover"},
            "TwoPointCrossover": {"crossover"},
            "UniformCrossover": {"crossover"},
            "Mutation": {"mutate"},
            "InversionMutation": {"mutate"},
            "Product": set(),
            "ProductionJob": set(),
        }
        actual = {}
        root = Path(__file__).resolve().parents[1]
        for path in root.rglob("*.py"):
            if "test" in path.relative_to(root).parts:
                continue
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ClassDef):
                    actual[node.name] = {
                        item.name
                        for item in node.body
                        if isinstance(item, ast.FunctionDef)
                    }
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
