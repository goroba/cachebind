"""Shared ordered-set index attributes."""

from __future__ import annotations

from collections.abc import Hashable

from cachebind.etc.breadcrumbs import Breadcrumbs
from cachebind.indexes.base import Index
from cachebind.serializers.serializer import Serializer
from cachebind.storage.ordered_sets.async_storage import AsyncOrderedSetStorage
from cachebind.storage.ordered_sets.storage import OrderedSetStorage


class OrderedSetBase[ClientType, MemberType, StorageType: Hashable](Index):
    """Member, serializer, storage key, and storage for an ordered-set index.

    ``key`` is the ordered set name. ``storage`` stores serialized members and scores.
    Each call receives the storage client.
    """

    member: type[MemberType]
    serializer: Serializer[MemberType, StorageType]
    storage: (
        OrderedSetStorage[ClientType, StorageType]
        | AsyncOrderedSetStorage[ClientType, StorageType]
    )

    def __init__(
        self,
        *,
        key: str,
        client_type: type,
        member: type[MemberType],
        serializer: Serializer[MemberType, StorageType],
        storage: (
            OrderedSetStorage[ClientType, StorageType]
            | AsyncOrderedSetStorage[ClientType, StorageType]
        ),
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
