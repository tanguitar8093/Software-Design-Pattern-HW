from __future__ import annotations

from abc import ABC, abstractmethod

from ..models.individual.individual import Individual


class IndividualFactory(ABC):
    @abstractmethod
    def createIndividual(self) -> Individual:
        ...
