"""僅供擴充契約測試使用的個體與工廠。"""
from dataclasses import dataclass
from copy import deepcopy
import random

from hw9.v4.factories import IndividualFactory
from hw9.v4.models import Chromosome, Gene, Individual


class IntegerIndividual(Individual[bool, int]):
    """非負整數答案；基因是位元，目標是最大化數值。"""

    def __init__(self, value: int, width: int = 8):
        if type(width) is not int or width < 1:
            raise ValueError('位元長度須為正整數')
        if type(value) is not int or not 0 <= value < 2 ** width:
            raise ValueError('整數須在位元可表示的範圍內')
        super().__init__(Chromosome([
            Gene(bool(value & (1 << shift))) for shift in reversed(range(width))]))

    def randomGene(self, index: int) -> Gene[bool]:
        return Gene(bool(random.getrandbits(1)))

    def isFeasible(self) -> bool:
        return bool(self.chromosome.genes) and all(
            type(g.value) is bool for g in self.chromosome.genes)

    def decode(self) -> int:
        if not self.isFeasible():
            raise ValueError('無效位元染色體')
        value = 0
        for gene in self.chromosome.genes:
            value = (value << 1) | int(gene.value)
        return value

    def evaluateFitness(self) -> float:
        return float(self.decode()) if self.isFeasible() else float('-inf')

    def copy(self):
        return deepcopy(self)


class IntegerIndividualFactory(IndividualFactory):
    def __init__(self, settings):
        self.settings = settings

    def createFallbackIndividual(self):
        return IntegerIndividual(0, self.settings)

    def createIndividual(self):
        result = self.createFallbackIndividual()
        result.chromosome = self._randomChromosome(result)
        return result


class IntegerArrayIndividual(Individual[int, list[int]]):
    """整數陣列答案；各位置有獨立的整數上下限。"""

    def __init__(self, values, bounds):
        self.bounds = tuple(tuple(pair) for pair in bounds)
        if not self.bounds or any(
            len(pair) != 2 or any(type(v) is not int for v in pair) or pair[0] > pair[1]
            for pair in self.bounds
        ):
            raise ValueError('各位置須提供整數下限與上限')
        super().__init__(Chromosome([Gene(value) for value in values]))
        if not self.isFeasible():
            raise ValueError('陣列不符合位置範圍')

    def randomGene(self, index: int) -> Gene[int]:
        return Gene(random.randint(*self.bounds[index]))

    def isFeasible(self) -> bool:
        return len(self.chromosome.genes) == len(self.bounds) and all(
            type(g.value) is int and low <= g.value <= high
            for g, (low, high) in zip(self.chromosome.genes, self.bounds))

    def decode(self) -> list[int]:
        if not self.isFeasible():
            raise ValueError('無效整數陣列染色體')
        return [g.value for g in self.chromosome.genes]

    def evaluateFitness(self) -> float:
        return float(sum(self.decode())) if self.isFeasible() else float('-inf')

    def copy(self):
        # 演化中的不可行個體也必須能複製，不能以 decode 當複製前提。
        return deepcopy(self)


class IntegerArrayIndividualFactory(IndividualFactory):
    def __init__(self, settings):
        self.settings = settings

    def createFallbackIndividual(self):
        return IntegerArrayIndividual([low for low, _ in self.settings], self.settings)

    def createIndividual(self):
        result = self.createFallbackIndividual()
        result.chromosome = self._randomChromosome(result)
        return result


@dataclass(frozen=True)
class Word:
    text: str


class WordIndividual(Individual[str, Word]):
    """領域物件答案 Word；基因直接使用 a/b/c，沒有整數轉碼。"""

    alphabet = ('a', 'b', 'c')

    def __init__(self, word: Word, target: Word):
        self.target = target
        super().__init__(Chromosome([Gene(letter) for letter in word.text]))
        if not self.isFeasible():
            raise ValueError('文字須非空、與目標等長且只含 a/b/c')

    def randomGene(self, index: int) -> Gene[str]:
        return Gene(random.choice(self.alphabet))

    def isFeasible(self) -> bool:
        return (bool(self.target.text)
                and all(c in self.alphabet for c in self.target.text)
                and len(self.chromosome.genes) == len(self.target.text)
                and all(g.value in self.alphabet for g in self.chromosome.genes))

    def decode(self) -> Word:
        if not self.isFeasible():
            raise ValueError('無效文字染色體')
        return Word(''.join(g.value for g in self.chromosome.genes))

    def evaluateFitness(self) -> float:
        if not self.isFeasible():
            return float('-inf')
        return float(sum(a == b for a, b in zip(self.decode().text, self.target.text)))

    def copy(self):
        return deepcopy(self)


class WordIndividualFactory(IndividualFactory):
    def __init__(self, settings):
        self.settings = settings

    def createFallbackIndividual(self):
        return WordIndividual(Word('a' * len(self.settings.text)), self.settings)

    def createIndividual(self):
        result = self.createFallbackIndividual()
        result.chromosome = self._randomChromosome(result)
        return result
