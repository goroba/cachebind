"""Build a registered key-value index from its parts."""

from collections.abc import Hashable

from redis import Redis
from redis.asyncio import Redis as AsyncRedis

from cachebind.indexes.key_value.async_index import AsyncKeyValueIndex
from cachebind.indexes.key_value.index import KeyValueIndex
from cachebind.indexes.registry import register_index
from cachebind.serializers.serializer import Serializer
from cachebind.etc.breadcrumbs import Breadcrumbs, ColonBreadcrumbs
from cachebind.storage.key_value.async_storage import AsyncKeyValueStorage
from cachebind.storage.key_value.storage import KeyValueStorage


def build_key_value_index[
    IdType: Hashable,
    ModelType,
    StorageType,
    Storage: KeyValueStorage[Redis, str, StorageType],
](
    key: str,
    *,
    id_type: type[IdType],
    model_type: type[ModelType],
    serializer: Serializer[ModelType, StorageType],
    storage: Storage,
    breadcrumbs: Breadcrumbs | None = None,
) -> KeyValueIndex[Redis, IdType, ModelType, StorageType]:
    """Register a sync key-value index for ``Redis`` clients and return it."""
    index = KeyValueIndex(
        key=key,
        client_type=Redis,
        identifier=id_type,
        model=model_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=ColonBreadcrumbs() if breadcrumbs is None else breadcrumbs,
    )
    register_index(Redis, key, index)
    return index


def build_async_key_value_index[
    IdType: Hashable,
    ModelType,
    StorageType,
    Storage: AsyncKeyValueStorage[AsyncRedis, str, StorageType],
](
    key: str,
    *,
    id_type: type[IdType],
    model_type: type[ModelType],
    serializer: Serializer[ModelType, StorageType],
    storage: Storage,
    breadcrumbs: Breadcrumbs | None = None,
) -> AsyncKeyValueIndex[AsyncRedis, IdType, ModelType, StorageType]:
    """Register an async key-value index for ``AsyncRedis`` clients and return it."""
    index = AsyncKeyValueIndex(
        key=key,
        client_type=AsyncRedis,
        identifier=id_type,
        model=model_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=ColonBreadcrumbs() if breadcrumbs is None else breadcrumbs,
    )
    register_index(AsyncRedis, key, index)
    return index
