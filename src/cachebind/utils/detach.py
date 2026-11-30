"""Rename live storage aside and return an index bound to the new key."""

from __future__ import annotations

from typing import TYPE_CHECKING

from cachebind.indexes._replace import _missing_rename_source
from cachebind.indexes.registry import get_registry

if TYPE_CHECKING:
    from cachebind.indexes.base import Index


def validate_dest_key(index: Index, key: str) -> None:
    if key == index.key:
        raise ValueError("dest key must differ from the live index key")
    if key in get_registry(index.client_type):
        raise ValueError(f"index key {key!r} is already registered")


def detach(client: object, index: Index, key: str) -> Index:
    """Rename live storage onto ``key`` and return ``index.detach(key)``."""
    validate_dest_key(index, key)
    try:
        index.storage.replace(client, index.key, key)
    except Exception as exc:
        if not _missing_rename_source(exc):
            raise
    return index.detach(key)


async def async_detach(client: object, index: Index, key: str) -> Index:
    """Async variant of ``detach``."""
    validate_dest_key(index, key)
    try:
        await index.storage.replace(client, index.key, key)
    except Exception as exc:
        if not _missing_rename_source(exc):
            raise
    return index.detach(key)