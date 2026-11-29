"""No-op jitter."""

from cachebind.etc.jitters.jitter import Jitter


class NoopJitter(Jitter):
    """Return ``value`` unchanged."""

    def apply(self, value: float) -> float:
        return value
