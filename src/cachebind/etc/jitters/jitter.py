"""Jitter."""

from abc import ABC, abstractmethod


class Jitter(ABC):
    """Perturb a number. The spread is fixed at construction."""

    @abstractmethod
    def apply(self, value: float) -> float:
        """Return a jittered ``value``."""
        ...
