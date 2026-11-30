"""Rename live storage aside, register the detached index, and return it."""

from __future__ import annotations

from typing import TYPE_CHECKING

from cachebind.indexes.registry import register_index
from cachebind.utils.detach import async_detach, detach

if TYPE_CHECKING:
    from cachebind.indexes.base import Index


def move(client: object, index: Index, key: str) -> Index:
    """``detach`` then ``register_index`` under ``key``."""
    detached = detach(client, index, key)
    register_index(index.client_type, key, detached)
    return detached


async def async_move(client: object, index: Index, key: str) -> Index:
    """Async variant of ``move``."""
    detached = await async_detach(client, index, key)
    register_index(index.client_type, key, detached)
    return detached