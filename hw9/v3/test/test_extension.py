"""以先前討論的角色配點需求驗證擴充，不修改共用演算法或策略。"""
import unittest
from random import Random
from hw9.v3.models import Individual, Chromosome, Gene
from hw9.v3.problems import OptimizationProblem, validEncoding
from hw9.v3.factories import IndividualFactory
from hw9.v3.genetic_algorithm import GeneticAlgorithm
from hw9.v3.selection import TournamentSelection
from hw9.v3.crossover import SinglePointCrossover
from hw9.v3.mutation import RandomReplacement


class CharacterBuildProblem(OptimizationProblem):
    totalPoints = 30
    limits = (20, 20, 15)

    def geneCount(self):
        return 3

    def geneLimit(self, index):
        return self.limits[index]


class CharacterBuildIndividual(Individual):
    def __init__(self, chromosome, problem, fitness=float('-inf')):
        super().__init__(chromosome, fitness)
        self.problem = problem

    def geneLimit(self, index):
        return self.problem.geneLimit(index)

    def copy(self):
        return CharacterBuildIndividual(self.chromosome.copy(), self.problem, self.fitness)

    def isFeasible(self):
        if not validEncoding(self, 3):
            return False
        values = [g.value for g in self.chromosome.genes]
        return (sum(values) <= self.problem.totalPoints
                and all(value <= limit for value, limit in zip(values, self.problem.limits)))

    def evaluateFitness(self):
        if not self.isFeasible():
            return -1.0
        attack, defense, agility = [g.value for g in self.chromosome.genes]
        return float(attack * 3 + defense * 2 + agility * 2 + min(attack, agility))


class CharacterBuildIndividualFactory(IndividualFactory):
    def createIndividual(self):
        return CharacterBuildIndividual(self._randomChromosome(), self.problem)

    def createFallbackIndividual(self):
        return CharacterBuildIndividual(self._zeroChromosome(), self.problem)


class ExtensionTest(unittest.TestCase):
    def test_character_problem_extends_existing_algorithm_and_strategies(self):
        rng = Random(42)
        problem = CharacterBuildProblem()
        factory = CharacterBuildIndividualFactory(problem, rng)
        algorithm = GeneticAlgorithm(factory, TournamentSelection(rng),
                                     SinglePointCrossover(rng), RandomReplacement(rng))
        best = algorithm.run(20, 5)
        self.assertIs(type(best), CharacterBuildIndividual)
        self.assertTrue(best.isFeasible())
        self.assertEqual(best.fitness, best.evaluateFitness())
        self.assertGreater(best.fitness, 0)
        example = CharacterBuildIndividual(Chromosome([Gene(10), Gene(8), Gene(12)]), problem)
        self.assertEqual(example.evaluateFitness(), 80)
