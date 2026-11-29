"""Backoff."""

from abc import ABC, abstractmethod
from collections.abc import Iterator


class Backoff(ABC, Iterator[float]):
    """Yield successive sleep times in seconds.

    The iterator is one-shot. After it ends, iterating the same instance
    yields nothing. Construct a new instance to start over.
    """

    def __iter__(self) -> Iterator[float]:
        return self

    @abstractmethod
    def __next__(self) -> float:
        """Return the next sleep time in seconds."""
        ...


def check_attempts(attempts: int) -> None:
    """Raise ``ValueError`` unless ``attempts`` is a positive integer."""
    if isinstance(attempts, bool) or not isinstance(attempts, int) or attempts < 1:
        raise ValueError(f"attempts must be a positive int, got {attempts!r}")


def check_non_negative(name: str, value: float) -> None:
    """Raise ``ValueError`` unless ``value`` is a number greater than or equal to zero."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise ValueError(f"{name} must be >= 0, got {value!r}")


def check_factor(factor: float) -> None:
    """Raise ``ValueError`` unless ``factor`` is a number greater than or equal to one."""
    if isinstance(factor, bool) or not isinstance(factor, (int, float)) or factor < 1:
        raise ValueError(f"factor must be >= 1, got {factor!r}")
