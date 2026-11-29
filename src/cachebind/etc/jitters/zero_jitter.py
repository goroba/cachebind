"""Zero jitter."""

from cachebind.etc.jitters.jitter import Jitter


class ZeroJitter(Jitter):
    """Always return ``0``."""

    def apply(self, value: float) -> float:
        return 0.0
