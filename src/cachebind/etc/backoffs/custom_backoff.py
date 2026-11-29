"""Custom backoff."""

from collections.abc import Callable, Iterable, Iterator

from cachebind.etc.backoffs.backoff import Backoff, check_attempts, check_non_negative


class CustomBackoff(Backoff):
    """Yield delays from a formula or a sequence, at most ``attempts`` times.

    A callable is invoked with the 0-based attempt index. An iterable is
    consumed in order and ends the iterator early when it runs out.
    """

    def __init__(
        self,
        delays: Callable[[int], float] | Iterable[float],
        attempts: int = 5,
    ) -> None:
        check_attempts(attempts)
        self._remaining = attempts
        if callable(delays):
            self._values: Iterator[float] = (delays(index) for index in range(attempts))
        else:
            self._values = iter(delays)

    def __next__(self) -> float:
        if self._remaining == 0:
            raise StopIteration
        try:
            delay = next(self._values)
        except StopIteration:
            self._remaining = 0
            raise
        check_non_negative("delay", delay)
        self._remaining -= 1
        return delay
