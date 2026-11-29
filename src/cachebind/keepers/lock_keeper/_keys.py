"""Lock keeper storage key helpers."""

LOCK_KEEPER_PREFIX = "lock_keeper"

DEFAULT_LOCK_KEEPER_NAME = "default"


def lock_keeper_key(name: str) -> str:
    """Key-value storage name for locks under a keeper name."""
    return f"{LOCK_KEEPER_PREFIX}:{name}"
