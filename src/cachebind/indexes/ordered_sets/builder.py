"""Build a registered ordered-set index from its parts."""

from collections.abc import Hashable

from redis import Redis
from redis.asyncio import Redis as AsyncRedis

from cachebind.indexes.ordered_sets.async_index import AsyncOrderedSetIndex
from cachebind.indexes.ordered_sets.index import OrderedSetIndex
from cachebind.indexes.registry import register_index
from cachebind.serializers.serializer import Serializer
from cachebind.etc.breadcrumbs import Breadcrumbs, ColonBreadcrumbs
from cachebind.storage.ordered_sets.async_storage import AsyncOrderedSetStorage
from cachebind.storage.ordered_sets.storage import OrderedSetStorage


def build_ordered_set_index[
    MemberType,
    StorageType: Hashable,
    Storage: OrderedSetStorage[Redis, StorageType],
](
    key: str,
    *,
    member_type: type[MemberType],
    serializer: Serializer[MemberType, StorageType],
    storage: Storage,
    breadcrumbs: Breadcrumbs | None = None,
) -> OrderedSetIndex[Redis, MemberType, StorageType]:
    """Register a sync ordered-set index for ``Redis`` clients and return it."""
    index = OrderedSetIndex(
        key=key,
        client_type=Redis,
        member=member_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=ColonBreadcrumbs() if breadcrumbs is None else breadcrumbs,
    )
    register_index(Redis, key, index)
    return index


def build_async_ordered_set_index[
    MemberType,
    StorageType: Hashable,
    Storage: AsyncOrderedSetStorage[AsyncRedis, StorageType],
](
    key: str,
    *,
    member_type: type[MemberType],
    serializer: Serializer[MemberType, StorageType],
    storage: Storage,
    breadcrumbs: Breadcrumbs | None = None,
) -> AsyncOrderedSetIndex[AsyncRedis, MemberType, StorageType]:
    """Register an async ordered-set index for ``AsyncRedis`` clients and return it."""
    index = AsyncOrderedSetIndex(
        key=key,
        client_type=AsyncRedis,
        member=member_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=ColonBreadcrumbs() if breadcrumbs is None else breadcrumbs,
    )
    register_index(AsyncRedis, key, index)
    return index
