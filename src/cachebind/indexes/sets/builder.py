"""Build a registered set index from its parts."""

from collections.abc import Hashable

from redis import Redis
from redis.asyncio import Redis as AsyncRedis

from cachebind.indexes.registry import register_index
from cachebind.indexes.sets.async_index import AsyncSetIndex
from cachebind.indexes.sets.index import SetIndex
from cachebind.serializers.serializer import Serializer
from cachebind.etc.breadcrumbs import Breadcrumbs, ColonBreadcrumbs
from cachebind.storage.sets.async_storage import AsyncSetStorage
from cachebind.storage.sets.storage import SetStorage


def build_set_index[
    MemberType,
    StorageType: Hashable,
    Storage: SetStorage[Redis, StorageType],
](
    key: str,
    *,
    member_type: type[MemberType],
    serializer: Serializer[MemberType, StorageType],
    storage: Storage,
    breadcrumbs: Breadcrumbs | None = None,
) -> SetIndex[Redis, MemberType, StorageType]:
    """Register a sync set index for ``Redis`` clients and return it."""
    index = SetIndex(
        key=key,
        client_type=Redis,
        member=member_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=ColonBreadcrumbs() if breadcrumbs is None else breadcrumbs,
    )
    register_index(Redis, key, index)
    return index


def build_async_set_index[
    MemberType,
    StorageType: Hashable,
    Storage: AsyncSetStorage[AsyncRedis, StorageType],
](
    key: str,
    *,
    member_type: type[MemberType],
    serializer: Serializer[MemberType, StorageType],
    storage: Storage,
    breadcrumbs: Breadcrumbs | None = None,
) -> AsyncSetIndex[AsyncRedis, MemberType, StorageType]:
    """Register an async set index for ``AsyncRedis`` clients and return it."""
    index = AsyncSetIndex(
        key=key,
        client_type=AsyncRedis,
        member=member_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=ColonBreadcrumbs() if breadcrumbs is None else breadcrumbs,
    )
    register_index(AsyncRedis, key, index)
    return index
