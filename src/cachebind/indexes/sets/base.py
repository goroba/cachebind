"""Shared set index attributes."""

from __future__ import annotations

from collections.abc import Hashable

from cachebind.etc.breadcrumbs import Breadcrumbs
from cachebind.indexes.base import Index
from cachebind.serializers.serializer import Serializer
from cachebind.storage.sets.async_storage import AsyncSetStorage
from cachebind.storage.sets.storage import SetStorage


class SetBase[ClientType, MemberType, StorageType: Hashable](Index):
    """Member, serializer, storage key, and storage for a set index.

    ``key`` is the set name. ``storage`` stores serialized members.
    Each call receives the storage client.
    """

    member: type[MemberType]
    serializer: Serializer[MemberType, StorageType]
    storage: SetStorage[ClientType, StorageType] | AsyncSetStorage[ClientType, StorageType]

    def __init__(
        self,
        *,
        key: str,
        client_type: type,
        member: type[MemberType],
        serializer: Serializer[MemberType, StorageType],
        storage: SetStorage[ClientType, StorageType] | AsyncSetStorage[ClientType, StorageType],
        breadcrumbs: Breadcrumbs | None = None,
    ) -> None:
        super().__init__(
            key=key,
            client_type=client_type,
            serializer=serializer,
            storage=storage,
            breadcrumbs=breadcrumbs,
        )
        self.member = member
