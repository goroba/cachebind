import asyncio
from collections.abc import Mapping, Sequence

import fakeredis
import pytest
from redis import Redis
from redis.asyncio import Redis as AsyncRedis

from cachebind import AsyncKeyValueLockKeeper, KeyValueLockKeeper
from cachebind.storage import (
    AsyncRedisHashStorage,
    AsyncRedisStringStorage,
    RedisHashStorage,
    RedisStringStorage,
)
from cachebind.storage.key_value.async_storage import AsyncKeyValueStorage
from cachebind.storage.key_value.storage import KeyValueStorage


class Memory:
    pass


class MemoryLockStorage(KeyValueStorage[Memory, str, str]):
    def __init__(self) -> None:
        self.fields: dict[tuple[str, str], str] = {}

    def get(self, client: Memory, name: str, field: str) -> str | None:
        del client
        return self.fields.get((name, field))

    def set(
        self, client: Memory, name: str, field: str, value: str, *, ttl: int | None = None
    ) -> None:
        del client, ttl
        self.fields[(name, field)] = value

    def delete(self, client: Memory, name: str, field: str) -> None:
        del client
        self.fields.pop((name, field), None)

    def mdelete(self, client: Memory, name: str, fields: Sequence[str]) -> None:
        for field in fields:
            self.delete(client, name, field)

    def exists(self, client: Memory, name: str, field: str) -> bool:
        return self.get(client, name, field) is not None

    def mget(self, client: Memory, name: str, fields: Sequence[str]) -> list[str | None]:
        return [self.get(client, name, field) for field in fields]

    def mset(
        self, client: Memory, name: str, items: Mapping[str, str], *, ttl: int | None = None
    ) -> None:
        for field, value in items.items():
            self.set(client, name, field, value, ttl=ttl)


class AsyncMemoryLockStorage(AsyncKeyValueStorage[Memory, str, str]):
    def __init__(self) -> None:
        self.fields: dict[tuple[str, str], str] = {}

    async def get(self, client: Memory, name: str, field: str) -> str | None:
        del client
        return self.fields.get((name, field))

    async def set(
        self, client: Memory, name: str, field: str, value: str, *, ttl: int | None = None
    ) -> None:
        del client, ttl
        self.fields[(name, field)] = value

    async def delete(self, client: Memory, name: str, field: str) -> None:
        del client
        self.fields.pop((name, field), None)

    async def mdelete(self, client: Memory, name: str, fields: Sequence[str]) -> None:
        for field in fields:
            await self.delete(client, name, field)

    async def exists(self, client: Memory, name: str, field: str) -> bool:
        return await self.get(client, name, field) is not None

    async def mget(
        self, client: Memory, name: str, fields: Sequence[str]
    ) -> list[str | None]:
        return [await self.get(client, name, field) for field in fields]

    async def mset(
        self, client: Memory, name: str, items: Mapping[str, str], *, ttl: int | None = None
    ) -> None:
        for field, value in items.items():
            await self.set(client, name, field, value, ttl=ttl)


def test_memory_acquire_release_and_context() -> None:
    storage = MemoryLockStorage()
    keeper = KeyValueLockKeeper(storage=storage)
    client = Memory()
    slot = ("lock_keeper:default", "driver-13")

    assert keeper.acquire(client, "driver-13", token="client-1", ttl=30) is True
    assert storage.fields[slot] == "client-1"
    assert keeper.acquire(client, "driver-13", token="client-2", ttl=30) is False
    assert keeper.release(client, "driver-13", token="client-2") is False
    assert storage.fields[slot] == "client-1"
    assert keeper.release(client, "driver-13", token="client-1") is True
    assert slot not in storage.fields
    assert keeper.release(client, "driver-13", token="client-1") is False

    with keeper.lock(client, "driver-13", ttl=30) as acquired:
        assert acquired is True
        assert storage.fields[slot] != ""
    assert slot not in storage.fields

    with keeper.lock(client, "driver-13", ttl=30, token="client-1"):
        with keeper.lock(client, "driver-13", ttl=30, token="client-2") as acquired:
            assert acquired is False
        assert storage.fields[slot] == "client-1"
    assert slot not in storage.fields

    with pytest.raises(RuntimeError):
        with keeper.lock(client, "driver-13", ttl=30, token="client-1") as acquired:
            assert acquired is True
            raise RuntimeError("boom")
    assert slot not in storage.fields


def test_memory_rejects_bad_lock_token_and_ttl() -> None:
    keeper = KeyValueLockKeeper(storage=MemoryLockStorage())
    client = Memory()
    with pytest.raises(TypeError):
        keeper.acquire(client, "", token="client-1", ttl=30)
    with pytest.raises(TypeError):
        keeper.acquire(client, "driver-13", token="", ttl=30)
    with pytest.raises(ValueError):
        keeper.acquire(client, "driver-13", token="client-1", ttl=0)


def test_async_memory_context_releases_on_exception() -> None:
    async def scenario() -> None:
        storage = AsyncMemoryLockStorage()
        keeper = AsyncKeyValueLockKeeper(storage=storage, name="drivers")
        client = Memory()
        slot = ("lock_keeper:drivers", "driver-13")
        with pytest.raises(RuntimeError):
            async with keeper.async_lock(client, "driver-13", ttl=30, token="client-1") as acquired:
                assert acquired is True
                raise RuntimeError("boom")
        assert slot not in storage.fields

    asyncio.run(scenario())


def test_redis_hash_and_string_locks() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    hashes = KeyValueLockKeeper(storage=RedisHashStorage())
    assert hashes.acquire(client, "driver-13", token="client-1", ttl=30) is True
    assert client.hget("lock_keeper:default", "driver-13") == "client-1"
    assert hashes.acquire(client, "driver-13", token="client-2", ttl=30) is False
    assert hashes.release(client, "driver-13", token="client-2") is False
    assert client.hget("lock_keeper:default", "driver-13") == "client-1"
    assert hashes.release(client, "driver-13", token="client-1") is True
    assert client.hget("lock_keeper:default", "driver-13") is None

    strings = KeyValueLockKeeper(storage=RedisStringStorage(), name="jobs")
    assert strings.acquire(client, "driver-13", token="client-1", ttl=30) is True
    assert client.get("lock_keeper:jobs:driver-13") == "client-1"
    assert strings.release(client, "driver-13", token="other") is False
    assert client.get("lock_keeper:jobs:driver-13") == "client-1"
    assert strings.release(client, "driver-13", token="client-1") is True
    assert client.get("lock_keeper:jobs:driver-13") is None


def test_async_redis_hash_and_string_locks() -> None:
    async def scenario() -> None:
        client = fakeredis.FakeAsyncRedis(decode_responses=True)
        hashes = AsyncKeyValueLockKeeper(storage=AsyncRedisHashStorage())
        assert await hashes.acquire(client, "driver-13", token="client-1", ttl=30) is True
        assert await client.hget("lock_keeper:default", "driver-13") == "client-1"
        assert await hashes.release(client, "driver-13", token="client-2") is False
        assert await hashes.release(client, "driver-13", token="client-1") is True
        assert await client.hget("lock_keeper:default", "driver-13") is None

        strings = AsyncKeyValueLockKeeper(storage=AsyncRedisStringStorage())
        assert await strings.acquire(client, "driver-13", token="client-1", ttl=30) is True
        assert await client.get("lock_keeper:default:driver-13") == "client-1"
        assert await strings.release(client, "driver-13", token="client-1") is True
        assert await client.get("lock_keeper:default:driver-13") is None

    asyncio.run(scenario())
