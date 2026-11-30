"""Duplicate live storage onto another key and return an index bound there."""

from __future__ import annotations

from typing import TYPE_CHECKING

from cachebind.storage.copyable import AsyncCopyableStorage, CopyableStorage
from cachebind.utils.detach import validate_dest_key

if TYPE_CHECKING:
    from cachebind.indexes.base import Index


def copy(client: object, index: Index, key: str) -> Index:
    """Copy live storage onto ``key`` and return ``index.detach(key)``. Live data is unchanged."""
    validate_dest_key(index, key)
    if not isinstance(index.storage, CopyableStorage):
        raise NotImplementedError(
            f"{type(index.storage).__name__} cannot copy a single-key index"
        )
    index.storage.copy(client, index.key, key)
    return index.detach(key)


async def async_copy(client: object, index: Index, key: str) -> Index:
    """Async variant of ``copy``."""
    validate_dest_key(index, key)
    if not isinstance(index.storage, AsyncCopyableStorage):
        raise NotImplementedError(
            f"{type(index.storage).__name__} cannot copy a single-key index"
        )
    await index.storage.copy(client, index.key, key)
    return index.detach(key)