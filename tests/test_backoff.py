import pytest

from cachebind.etc.backoffs import Backoff, CustomBackoff, ExponentialBackoff, LinearBackoff


def test_backoff_cannot_be_instantiated() -> None:
    with pytest.raises(TypeError):
        Backoff()


def test_linear_default_sequence() -> None:
    assert list(LinearBackoff()) == pytest.approx([0.1, 0.2, 0.3, 0.4, 0.5])


def test_exponential_default_sequence() -> None:
    assert list(ExponentialBackoff()) == [0.05, 0.1, 0.2, 0.4, 0.8]


def test_linear_attempts_truncates() -> None:
    assert list(LinearBackoff(start=1, step=1, attempts=3)) == [1, 2, 3]


def test_exponential_attempts_truncates() -> None:
    assert list(ExponentialBackoff(start=1, factor=2, attempts=3)) == [1, 2, 4]


def test_spent_iterator_yields_nothing_and_new_instance_repeats() -> None:
    backoff = LinearBackoff(attempts=2)
    assert list(backoff) == [0.1, 0.2]
    assert list(backoff) == []
    assert list(LinearBackoff(attempts=2)) == [0.1, 0.2]


def test_custom_callable() -> None:
    delays = list(CustomBackoff(lambda n: 0.2 * (n + 1), attempts=3))
    assert delays == pytest.approx([0.2, 0.4, 0.6])


def test_custom_sequence() -> None:
    assert list(CustomBackoff([0.5, 1.0, 1.5])) == [0.5, 1.0, 1.5]


def test_custom_sequence_shorter_than_attempts() -> None:
    assert list(CustomBackoff([0.5, 1.0], attempts=5)) == [0.5, 1.0]


def test_linear_rejects_negative_start() -> None:
    with pytest.raises(ValueError):
        LinearBackoff(start=-0.1)


def test_linear_rejects_negative_step() -> None:
    with pytest.raises(ValueError):
        LinearBackoff(step=-0.1)


def test_exponential_rejects_factor_below_one() -> None:
    with pytest.raises(ValueError):
        ExponentialBackoff(factor=0.5)


def test_rejects_non_positive_attempts() -> None:
    with pytest.raises(ValueError):
        LinearBackoff(attempts=0)
    with pytest.raises(ValueError):
        ExponentialBackoff(attempts=0)
    with pytest.raises(ValueError):
        CustomBackoff([0.1], attempts=0)


def test_custom_rejects_negative_delay() -> None:
    with pytest.raises(ValueError):
        next(CustomBackoff(lambda n: -1.0))
    with pytest.raises(ValueError):
        next(CustomBackoff([-0.1]))
