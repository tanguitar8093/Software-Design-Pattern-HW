"""單一基因值。"""
from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")

@dataclass
class Gene(Generic[T]):
    value: T
