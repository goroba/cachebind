"""Register indexes for non-Redis client types in tests."""

from collections.abc import Hashable
from typing import Any

from cachebind.indexes.key_value.async_index import AsyncKeyValueIndex
from cachebind.indexes.key_value.index import KeyValueIndex
from cachebind.indexes.ordered_sets.async_index import AsyncOrderedSetIndex
from cachebind.indexes.ordered_sets.index import OrderedSetIndex
from cachebind.indexes.registry import register_index
from cachebind.indexes.sets.async_index import AsyncSetIndex
from cachebind.indexes.sets.index import SetIndex
from cachebind.indexes.tries.async_index import AsyncTrieIndex
from cachebind.indexes.tries.index import TrieIndex
from cachebind.etc.breadcrumbs import Breadcrumbs, ColonBreadcrumbs, NoopBreadcrumbs
from cachebind.serializers.serializer import Serializer


def build_key_value_index[
    ClientType,
    IdType: Hashable,
    ModelType,
    StorageType,
](
    key: str,
    *,
    client_type: type[ClientType],
    id_type: type[IdType],
    model_type: type[ModelType],
    serializer: Serializer[ModelType, StorageType],
    storage: Any,
    breadcrumbs: Breadcrumbs | None = None,
) -> KeyValueIndex[ClientType, IdType, ModelType, StorageType]:
    index = KeyValueIndex(
        key=key,
        client_type=client_type,
        identifier=id_type,
        model=model_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=ColonBreadcrumbs() if breadcrumbs is None else breadcrumbs,
    )
    register_index(client_type, key, index)
    return index


def build_async_key_value_index[
    ClientType,
    IdType: Hashable,
    ModelType,
    StorageType,
](
    key: str,
    *,
    client_type: type[ClientType],
    id_type: type[IdType],
    model_type: type[ModelType],
    serializer: Serializer[ModelType, StorageType],
    storage: Any,
    breadcrumbs: Breadcrumbs | None = None,
) -> AsyncKeyValueIndex[ClientType, IdType, ModelType, StorageType]:
    index = AsyncKeyValueIndex(
        key=key,
        client_type=client_type,
        identifier=id_type,
        model=model_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=ColonBreadcrumbs() if breadcrumbs is None else breadcrumbs,
    )
    register_index(client_type, key, index)
    return index


def build_set_index[ClientType, MemberType, StorageType: Hashable](
    key: str,
    *,
    client_type: type[ClientType],
    member_type: type[MemberType],
    serializer: Serializer[MemberType, StorageType],
    storage: Any,
    breadcrumbs: Breadcrumbs | None = None,
) -> SetIndex[ClientType, MemberType, StorageType]:
    index = SetIndex(
        key=key,
        client_type=client_type,
        member=member_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=ColonBreadcrumbs() if breadcrumbs is None else breadcrumbs,
    )
    register_index(client_type, key, index)
    return index


def build_async_set_index[ClientType, MemberType, StorageType: Hashable](
    key: str,
    *,
    client_type: type[ClientType],
    member_type: type[MemberType],
    serializer: Serializer[MemberType, StorageType],
    storage: Any,
    breadcrumbs: Breadcrumbs | None = None,
) -> AsyncSetIndex[ClientType, MemberType, StorageType]:
    index = AsyncSetIndex(
        key=key,
        client_type=client_type,
        member=member_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=ColonBreadcrumbs() if breadcrumbs is None else breadcrumbs,
    )
    register_index(client_type, key, index)
    return index


def build_ordered_set_index[ClientType, MemberType, StorageType: Hashable](
    key: str,
    *,
    client_type: type[ClientType],
    member_type: type[MemberType],
    serializer: Serializer[MemberType, StorageType],
    storage: Any,
    breadcrumbs: Breadcrumbs | None = None,
) -> OrderedSetIndex[ClientType, MemberType, StorageType]:
    index = OrderedSetIndex(
        key=key,
        client_type=client_type,
        member=member_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=ColonBreadcrumbs() if breadcrumbs is None else breadcrumbs,
    )
    register_index(client_type, key, index)
    return index


def build_async_ordered_set_index[ClientType, MemberType, StorageType: Hashable](
    key: str,
    *,
    client_type: type[ClientType],
    member_type: type[MemberType],
    serializer: Serializer[MemberType, StorageType],
    storage: Any,
    breadcrumbs: Breadcrumbs | None = None,
) -> AsyncOrderedSetIndex[ClientType, MemberType, StorageType]:
    index = AsyncOrderedSetIndex(
        key=key,
        client_type=client_type,
        member=member_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=ColonBreadcrumbs() if breadcrumbs is None else breadcrumbs,
    )
    register_index(client_type, key, index)
    return index


def build_trie_index[ClientType, MemberType, StorageType: Hashable](
    key: str,
    *,
    client_type: type[ClientType],
    member_type: type[MemberType],
    serializer: Serializer[MemberType, StorageType],
    storage: Any,
) -> TrieIndex[ClientType, MemberType, StorageType]:
    index = TrieIndex(
        key=key,
        client_type=client_type,
        member=member_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=NoopBreadcrumbs(),
    )
    register_index(client_type, key, index)
    return index


def build_async_trie_index[ClientType, MemberType, StorageType: Hashable](
    key: str,
    *,
    client_type: type[ClientType],
    member_type: type[MemberType],
    serializer: Serializer[MemberType, StorageType],
    storage: Any,
) -> AsyncTrieIndex[ClientType, MemberType, StorageType]:
    index = AsyncTrieIndex(
        key=key,
        client_type=client_type,
        member=member_type,
        serializer=serializer,
        storage=storage,
        breadcrumbs=NoopBreadcrumbs(),
    )
    register_index(client_type, key, index)
    return index
