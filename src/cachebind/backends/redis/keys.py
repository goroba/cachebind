"""Redis key lifecycle operations."""

from cachebind.backends.redis.types import AsyncRedis, Redis


def replace_key(client: Redis, source: str, dest: str) -> None:
    """Rename ``source`` onto ``dest``. ``dest`` is overwritten atomically."""
    if source == dest:
        raise ValueError("source and dest must differ")
    client.rename(source, dest)


async def async_replace_key(client: AsyncRedis, source: str, dest: str) -> None:
    """Rename ``source`` onto ``dest``. ``dest`` is overwritten atomically."""
    if source == dest:
        raise ValueError("source and dest must differ")
    await client.rename(source, dest)


def copy_key(client: Redis, source: str, dest: str) -> None:
    """Duplicate ``source`` onto ``dest``. A missing ``source`` is a no-op."""
    if source == dest:
        raise ValueError("source and dest must differ")
    payload = client.dump(source)
    if payload is None:
        return
    client.restore(dest, 0, payload, replace=True)


async def async_copy_key(client: AsyncRedis, source: str, dest: str) -> None:
    """Duplicate ``source`` onto ``dest``. A missing ``source`` is a no-op."""
    if source == dest:
        raise ValueError("source and dest must differ")
    payload = await client.dump(source)
    if payload is None:
        return
    await client.restore(dest, 0, payload, replace=True)


__all__ = [
    "async_copy_key",
    "async_replace_key",
    "copy_key",
    "replace_key",
]