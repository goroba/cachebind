import random

import pytest

from cachebind.etc.jitters import Jitter, NoopJitter, RatioJitter, ZeroJitter


def test_jitter_cannot_be_instantiated() -> None:
    with pytest.raises(TypeError):
        Jitter()


def test_ratio_rejects_out_of_range() -> None:
    with pytest.raises(ValueError):
        RatioJitter(-0.1)
    with pytest.raises(ValueError):
        RatioJitter(1)
    with pytest.raises(ValueError):
        RatioJitter(1.5)


def test_ratio_rejects_bool() -> None:
    with pytest.raises(ValueError):
        RatioJitter(False)
    with pytest.raises(ValueError):
        RatioJitter(True)


def test_seeded_draws_stay_inside_band_and_are_not_fixed() -> None:
    value = 10.0
    ratio = 0.2
    spread = abs(value) * ratio
    jitter = RatioJitter(ratio, rng=random.Random(0))
    first = jitter.apply(value)
    second = jitter.apply(value)
    assert value - spread <= first < value + spread
    assert value - spread <= second < value + spread
    assert first != second


def test_zero_spread_returns_value() -> None:
    assert RatioJitter(0).apply(5) == 5
    assert RatioJitter(0).apply(0) == 0
    assert RatioJitter(0.1).apply(0) == 0


def test_noop_returns_value() -> None:
    jitter = NoopJitter()
    assert jitter.apply(5) == 5
    assert jitter.apply(0) == 0
    assert jitter.apply(-3.5) == -3.5


def test_zero_returns_zero() -> None:
    jitter = ZeroJitter()
    assert jitter.apply(5) == 0
    assert jitter.apply(0) == 0
    assert jitter.apply(-3.5) == 0


def test_negative_value_stays_in_band() -> None:
    value = -10.0
    ratio = 0.2
    spread = abs(value) * ratio
    jitter = RatioJitter(ratio, rng=random.Random(1))
    result = jitter.apply(value)
    assert value - spread <= result < value + spread
