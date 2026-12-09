"""個體組成的種群。"""
from dataclasses import dataclass

from .individual.individual import Individual

@dataclass
class Population:
    individuals: list[Individual]
