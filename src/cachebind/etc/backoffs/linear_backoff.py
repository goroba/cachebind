"""Linear backoff."""

from cachebind.etc.backoffs.backoff import Backoff, check_attempts, check_non_negative


class LinearBackoff(Backoff):
    """Yield ``start + n * step`` for ``n = 0 .. attempts - 1``."""

    def __init__(self, start: float = 0.1, step: float = 0.1, attempts: int = 5) -> None:
        check_non_negative("start", start)
        check_non_negative("step", step)
        check_attempts(attempts)
        self._start = start
        self._step = step
        self._attempts = attempts
        self._index = 0

    def __next__(self) -> float:
        if self._index >= self._attempts:
            raise StopIteration
        delay = self._start + self._index * self._step
        self._index += 1
        return delay
