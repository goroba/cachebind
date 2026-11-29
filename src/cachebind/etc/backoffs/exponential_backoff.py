"""Exponential backoff."""

from cachebind.etc.backoffs.backoff import Backoff, check_attempts, check_factor, check_non_negative


class ExponentialBackoff(Backoff):
    """Yield ``start * factor**n`` for ``n = 0 .. attempts - 1``."""

    def __init__(self, start: float = 0.05, factor: float = 2.0, attempts: int = 5) -> None:
        check_non_negative("start", start)
        check_factor(factor)
        check_attempts(attempts)
        self._start = start
        self._factor = factor
        self._attempts = attempts
        self._index = 0

    def __next__(self) -> float:
        if self._index >= self._attempts:
            raise StopIteration
        delay = self._start * self._factor**self._index
        self._index += 1
        return delay
