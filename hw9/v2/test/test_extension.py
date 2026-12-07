"""以先前討論的角色配點需求驗證擴充，不修改共用演算法或策略。"""
import unittest
from random import Random
from hw9.v2.models import Individual, Chromosome, Gene
from hw9.v2.problems import OptimizationProblem, validEncoding
from hw9.v2.factories import IndividualFactory
from hw9.v2.genetic_algorithm import GeneticAlgorithm
from hw9.v2.selection import TournamentSelection
from hw9.v2.crossover import SinglePointCrossover
from hw9.v2.mutation import RandomReplacement


class CharacterBuildProblem(OptimizationProblem):
    totalPoints = 30
    limits = (20, 20, 15)

    def geneCount(self):
        return 3

    def geneLimit(self, index):
        return self.limits[index]

    def isFeasible(self, individual):
        if not validEncoding(individual, 3):
            return False
        values = [g.value for g in individual.chromosome.genes]
        return (sum(values) <= self.totalPoints
                and all(value <= limit for value, limit in zip(values, self.limits)))

    def evaluateFitness(self, individual):
        if not self.isFeasible(individual):
            return -1.0
        attack, defense, agility = [g.value for g in individual.chromosome.genes]
        return float(attack * 3 + defense * 2 + agility * 2 + min(attack, agility))


class CharacterBuildIndividualFactory(IndividualFactory):
    def createIndividual(self):
        return Individual(self._randomChromosome())

    def createFallbackIndividual(self):
        return Individual(self._zeroChromosome())


class ExtensionTest(unittest.TestCase):
    def test_character_problem_extends_existing_algorithm_and_strategies(self):
        rng = Random(42)
        problem = CharacterBuildProblem()
        factory = CharacterBuildIndividualFactory(problem, rng)
        algorithm = GeneticAlgorithm(problem, factory, TournamentSelection(rng),
                                     SinglePointCrossover(rng), RandomReplacement(rng))
        best = algorithm.run(20, 5)
        self.assertIs(type(best), Individual)
        self.assertTrue(problem.isFeasible(best))
        self.assertEqual(best.fitness, problem.evaluateFitness(best))
        self.assertGreater(best.fitness, 0)
        example = Individual(Chromosome([Gene(10), Gene(8), Gene(12)]))
        self.assertEqual(problem.evaluateFitness(example), 80)
