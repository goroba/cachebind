"""Lock keeper argument checks."""


def validate_lock_name(lock: str) -> None:
    """Raise ``TypeError`` unless ``lock`` is a non-empty string."""
    if not isinstance(lock, str) or lock == "":
        raise TypeError(f"lock name must be a non-empty str, got {lock!r}")


def validate_lock_token(token: str) -> None:
    """Raise ``TypeError`` unless ``token`` is a non-empty string."""
    if not isinstance(token, str) or token == "":
        raise TypeError(f"lock token must be a non-empty str, got {token!r}")


def validate_lock_ttl(ttl: int) -> None:
    """Raise ``ValueError`` unless ``ttl`` is a positive integer."""
    if isinstance(ttl, bool) or not isinstance(ttl, int) or ttl < 1:
        raise ValueError(f"lock ttl must be a positive int, got {ttl!r}")
