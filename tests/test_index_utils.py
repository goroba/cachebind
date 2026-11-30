import asyncio
from uuid import uuid4

import fakeredis
import pytest
from redis import Redis
from redis.asyncio import Redis as AsyncRedis

from cachebind import (
    IntSerializer,
    async_copy,
    async_detach,
    async_move,
    build_async_key_value_index,
    build_key_value_index,
    copy,
    detach,
    get_registry,
    move,
    register_index,
    unregister_index,
)
from cachebind.storage.key_value.async_redis_hash_storage import AsyncRedisHashStorage
from cachebind.storage.key_value.async_redis_string_storage import AsyncRedisStringStorage
from cachebind.storage.key_value.redis_hash_storage import RedisHashStorage
from cachebind.storage.key_value.redis_string_storage import RedisStringStorage


def test_detach_moves_hash_aside() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    index = build_key_value_index(
        "utils_flush_hash",
        id_type=int,
        model_type=int,
        serializer=IntSerializer(),
        storage=RedisHashStorage(),
    )
    index.set(client, 1, 10)
    batch_key = f"utils_flush_hash:flush:{uuid4().hex}"
    batch = detach(client, index, batch_key)
    registry = get_registry(Redis)
    assert registry.get("utils_flush_hash") is index
    assert batch is not index
    assert batch.key == batch_key
    assert batch.key not in registry
    assert index.get(client, 1) is None
    assert batch.get(client, 1) == 10
    index.set(client, 2, 20)
    assert index.get(client, 2) == 20
    assert batch.get(client, 2) is None
    assert set(batch.iter(client)) == {("1", 10)}
    batch.drop(client)
    assert index.get(client, 2) == 20


def test_detach_missing_live_key() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    index = build_key_value_index(
        "utils_flush_missing",
        id_type=int,
        model_type=int,
        serializer=IntSerializer(),
        storage=RedisHashStorage(),
    )
    batch_key = f"utils_flush_missing:flush:{uuid4().hex}"
    batch = detach(client, index, batch_key)
    assert get_registry(Redis).get("utils_flush_missing") is index
    assert batch.key not in get_registry(Redis)
    assert index.get(client, 1) is None
    assert batch.get(client, 1) is None
    assert list(index.iter(client)) == []
    assert list(batch.iter(client)) == []


def test_copy_duplicates_hash_without_clearing_live() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    index = build_key_value_index(
        "utils_copy_hash",
        id_type=int,
        model_type=int,
        serializer=IntSerializer(),
        storage=RedisHashStorage(),
    )
    index.set(client, 1, 10)
    detached = copy(client, index, "utils_copy_hash:copy")
    assert index.get(client, 1) == 10
    assert detached.get(client, 1) == 10
    assert detached.key not in get_registry(Redis)
    detached.drop(client)
    assert index.get(client, 1) == 10


def test_async_copy_duplicates_hash_without_clearing_live() -> None:
    async def scenario() -> None:
        client = fakeredis.FakeAsyncRedis(decode_responses=True)
        index = build_async_key_value_index(
            "async_utils_copy_hash",
            id_type=int,
            model_type=int,
            serializer=IntSerializer(),
            storage=AsyncRedisHashStorage(),
        )
        try:
            await index.set(client, 1, 10)
            detached = await async_copy(client, index, "async_utils_copy_hash:copy")
            assert await index.get(client, 1) == 10
            assert await detached.get(client, 1) == 10
            await detached.drop(client)
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_string_storage_copy_rejected() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    index = build_key_value_index(
        "utils_copy_string",
        id_type=int,
        model_type=int,
        serializer=IntSerializer(),
        storage=RedisStringStorage(),
    )
    with pytest.raises(NotImplementedError):
        copy(client, index, "utils_copy_string:copy")


def test_move_registers_detached_index() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    index = build_key_value_index(
        "utils_move_hash",
        id_type=int,
        model_type=int,
        serializer=IntSerializer(),
        storage=RedisHashStorage(),
    )
    index.set(client, 1, 10)
    detached = move(client, index, "utils_move_hash:detached")
    registry = get_registry(Redis)
    assert registry.get("utils_move_hash") is index
    assert registry.get("utils_move_hash:detached") is detached
    assert detached.get(client, 1) == 10
    detached.drop(client)
    unregister_index(Redis, "utils_move_hash:detached")
    assert "utils_move_hash:detached" not in registry
    index.set(client, 3, 30)
    detached = move(client, index, "utils_move_hash:detached")
    assert registry.get("utils_move_hash:detached") is detached
    detached.drop(client)
    unregister_index(Redis, "utils_move_hash:detached")


def test_async_move_registers_detached_index() -> None:
    async def scenario() -> None:
        client = fakeredis.FakeAsyncRedis(decode_responses=True)
        index = build_async_key_value_index(
            "async_utils_move_hash",
            id_type=int,
            model_type=int,
            serializer=IntSerializer(),
            storage=AsyncRedisHashStorage(),
        )
        try:
            await index.set(client, 1, 10)
            detached = await async_move(client, index, "async_utils_move_hash:detached")
            registry = get_registry(AsyncRedis)
            assert registry.get("async_utils_move_hash") is index
            assert registry.get("async_utils_move_hash:detached") is detached
            assert await detached.get(client, 1) == 10
            await detached.drop(client)
            unregister_index(AsyncRedis, "async_utils_move_hash:detached")
            assert "async_utils_move_hash:detached" not in registry
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_unregister_index_missing_raises() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    build_key_value_index(
        "utils_unregister_live",
        id_type=int,
        model_type=int,
        serializer=IntSerializer(),
        storage=RedisHashStorage(),
    )
    with pytest.raises(KeyError, match="no index"):
        unregister_index(Redis, "utils_unregister_missing")


def test_detach_rejects_registered_dest() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    live = build_key_value_index(
        "utils_flush_live",
        id_type=int,
        model_type=int,
        serializer=IntSerializer(),
        storage=RedisHashStorage(),
    )
    other = live.detach("utils_flush_other")
    register_index(Redis, "utils_flush_other", other)
    with pytest.raises(ValueError, match="already registered"):
        detach(client, live, "utils_flush_other")


def test_detach_rejects_same_key() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    index = build_key_value_index(
        "utils_flush_same",
        id_type=int,
        model_type=int,
        serializer=IntSerializer(),
        storage=RedisHashStorage(),
    )
    with pytest.raises(ValueError, match="must differ"):
        detach(client, index, "utils_flush_same")


def test_string_storage_detach_rejected() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    index = build_key_value_index(
        "utils_flush_string",
        id_type=int,
        model_type=int,
        serializer=IntSerializer(),
        storage=RedisStringStorage(),
    )
    with pytest.raises(NotImplementedError):
        detach(client, index, "utils_flush_string:flush:x")


def test_async_detach_moves_hash_aside() -> None:
    async def scenario() -> None:
        client = fakeredis.FakeAsyncRedis(decode_responses=True)
        index = build_async_key_value_index(
            "async_utils_flush_hash",
            id_type=int,
            model_type=int,
            serializer=IntSerializer(),
            storage=AsyncRedisHashStorage(),
        )
        try:
            await index.set(client, 1, 10)
            batch_key = f"async_utils_flush_hash:flush:{uuid4().hex}"
            batch = await async_detach(client, index, batch_key)
            registry = get_registry(AsyncRedis)
            assert registry.get("async_utils_flush_hash") is index
            assert batch.key not in registry
            assert await index.get(client, 1) is None
            assert await batch.get(client, 1) == 10
            await index.set(client, 2, 20)
            assert {item async for item in batch.iter(client)} == {("1", 10)}
            await batch.drop(client)
            assert await index.get(client, 2) == 20
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_async_string_storage_detach_rejected() -> None:
    async def scenario() -> None:
        client = fakeredis.FakeAsyncRedis(decode_responses=True)
        index = build_async_key_value_index(
            "async_utils_flush_string",
            id_type=int,
            model_type=int,
            serializer=IntSerializer(),
            storage=AsyncRedisStringStorage(),
        )
        try:
            with pytest.raises(NotImplementedError):
                await async_detach(client, index, "async_utils_flush_string:flush:x")
        finally:
            await client.aclose()

    asyncio.run(scenario())