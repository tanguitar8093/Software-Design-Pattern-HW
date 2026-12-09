from __future__ import annotations

from typing import Generic, TypeVar

T = TypeVar("T")


class Gene(Generic[T]):
    value: T
