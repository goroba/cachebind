"""Ratio jitter."""

import random

from cachebind.etc.jitters.jitter import Jitter


class RatioJitter(Jitter):
    """Add a symmetric fraction of ``value`` on each call.

    ``ratio`` is fixed at construction. Each ``apply`` draws again inside
    ``[-spread, spread)``, where ``spread`` is ``abs(value) * ratio``.
    """

    def __init__(self, ratio: float = 0.1, rng: random.Random | None = None) -> None:
        if isinstance(ratio, bool) or not isinstance(ratio, (int, float)) or not 0 <= ratio < 1:
            raise ValueError(f"ratio must be in [0, 1), got {ratio!r}")
        self._ratio = ratio
        self._rng = rng if rng is not None else random.Random()

    def apply(self, value: float) -> float:
        spread = abs(value) * self._ratio
        if spread == 0:
            return value
        return value + self._rng.uniform(-spread, spread)
