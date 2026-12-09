from __future__ import annotations

from dataclasses import dataclass

from .individual.individual import Individual


@dataclass
class Population:
    individuals: list[Individual]
