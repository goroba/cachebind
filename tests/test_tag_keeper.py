import asyncio

import fakeredis
import pytest

from cachebind import (
    AsyncSetTagKeeper,
    ColonBreadcrumbs,
    IntSerializer,
    SetTagKeeper,
    build_async_key_value_index,
    build_async_trie_index,
    build_key_value_index,
    build_trie_index,
)
from cachebind.storage import (
    AsyncRedisHashStorage,
    AsyncRedisSetStorage,
    AsyncRedisTrieStorage,
    RedisHashStorage,
    RedisSetStorage,
    RedisTrieStorage,
)


def test_tag_keeper_add_madd_evict() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    users = build_key_value_index(
        "keeper_users",
        id_type=int,
        model_type=int,
        serializer=IntSerializer(),
        storage=RedisHashStorage(),
        breadcrumbs=ColonBreadcrumbs(),
    )
    keeper = SetTagKeeper(storage=RedisSetStorage(), name="binding")

    tag = "checkout"
    set_key = "tag_keeper:binding:checkout"

    crumb1 = users.set(client, 1, 10)
    crumb2 = users.set(client, 2, 20)
    keeper.add(client, tag, crumb1)
    keeper.madd(client, tag, [crumb2])

    assert client.smembers(set_key) == {crumb1, crumb2}
    assert users.get(client, 1) == 10
    assert users.get(client, 2) == 20

    keeper.evict(client, tag)

    assert users.get(client, 1) is None
    assert users.get(client, 2) is None
    assert client.exists(set_key) == 0


def test_tag_keeper_default_name() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    keeper = SetTagKeeper(storage=RedisSetStorage())
    assert keeper.name == "default"
    keeper.add(client, "x", "users:1")
    assert client.smembers("tag_keeper:default:x") == {"users:1"}


def test_tag_keeper_skips_empty_breadcrumbs() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    keeper = SetTagKeeper(storage=RedisSetStorage(), name="skip")
    tag = "t"
    set_key = "tag_keeper:skip:t"

    keeper.add(client, tag, "")
    keeper.madd(client, tag, ["", ""])
    assert client.exists(set_key) == 0


def test_tag_keeper_missing_index_on_evict() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    keeper = SetTagKeeper(storage=RedisSetStorage(), name="missing")
    crumb = ColonBreadcrumbs().encode("no_such_index", "1")
    client.sadd("tag_keeper:missing:batch", crumb)
    with pytest.raises(KeyError, match="no_such_index"):
        keeper.evict(client, "batch")


def test_tag_keeper_trie_evict_raises() -> None:
    client = fakeredis.FakeRedis(decode_responses=True)
    build_trie_index(
        "keeper_trie",
        member_type=int,
        serializer=IntSerializer(),
        storage=RedisTrieStorage(),
    )
    keeper = SetTagKeeper(storage=RedisSetStorage(), name="trie_binding")
    crumb = ColonBreadcrumbs().encode("keeper_trie", "")
    client.sadd("tag_keeper:trie_binding:batch", crumb)
    with pytest.raises(NotImplementedError, match="evict is not supported for trie"):
        keeper.evict(client, "batch")


def test_async_tag_keeper_add_madd_evict() -> None:
    async def scenario() -> None:
        client = fakeredis.FakeAsyncRedis(decode_responses=True)
        users = build_async_key_value_index(
            "async_keeper_users",
            id_type=int,
            model_type=int,
            serializer=IntSerializer(),
            storage=AsyncRedisHashStorage(),
            breadcrumbs=ColonBreadcrumbs(),
        )
        keeper = AsyncSetTagKeeper(storage=AsyncRedisSetStorage(), name="async_binding")
        tag = "batch"
        set_key = "tag_keeper:async_binding:batch"

        crumb1 = await users.set(client, 3, 30)
        crumb2 = await users.set(client, 4, 40)
        await keeper.add(client, tag, crumb1)
        await keeper.madd(client, tag, [crumb2])

        assert await client.smembers(set_key) == {crumb1, crumb2}
        assert await users.get(client, 3) == 30

        await keeper.evict(client, tag)

        assert await users.get(client, 3) is None
        assert await users.get(client, 4) is None
        assert await client.exists(set_key) == 0

    asyncio.run(scenario())