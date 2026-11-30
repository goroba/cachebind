"""Build a registered trie index from its parts."""

from collections.abc import Hashable

from redis import Redis
from redis.asyncio import Redis as AsyncRedis

from cachebind.indexes.registry import register_index
from cachebind.indexes.tries.async_index import AsyncTrieIndex
from cachebind.indexes.tries.index import TrieIndex
from cachebind.serializers.serializer import Serializer
from cachebind.etc.breadcrumbs import NoopBreadcrumbs
from cachebind.storage.tries.async_storage import AsyncTrieStorage
from cachebind.storage.tries.storage import TrieStorage


def build_trie_index[
    MemberType,
    StorageType: Hashable,
    Storage: TrieStorage[Redis, StorageType],
](
    key: str,
    *,
    member_type: type[MemberType],
    serializer: Serializer[MemberType, StorageType],
    storage: Storage,
) -> TrieIndex[Redis, MemberType, StorageType]:
    """Register a sync trie index for ``Redis`` clients and return it."""
    index = TrieIndex(
        key=key,
        client_type=Redis,
        member=member_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=NoopBreadcrumbs(),
    )
    register_index(Redis, key, index)
    return index


def build_async_trie_index[
    MemberType,
    StorageType: Hashable,
    Storage: AsyncTrieStorage[AsyncRedis, StorageType],
](
    key: str,
    *,
    member_type: type[MemberType],
    serializer: Serializer[MemberType, StorageType],
    storage: Storage,
) -> AsyncTrieIndex[AsyncRedis, MemberType, StorageType]:
    """Register an async trie index for ``AsyncRedis`` clients and return it."""
    index = AsyncTrieIndex(
        key=key,
        client_type=AsyncRedis,
        member=member_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=NoopBreadcrumbs(),
    )
    register_index(AsyncRedis, key, index)
    return index
