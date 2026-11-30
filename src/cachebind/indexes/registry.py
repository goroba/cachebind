"""Indexes registered for one storage client type."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from cachebind.indexes.base import Index

_registries: dict[type, IndexRegistry] = {}


class IndexRegistry:
    """Indexes that share one storage client type."""

    def __init__(self, client_type: type) -> None:
        self.client_type = client_type
        self._indexes: dict[str, Index] = {}

    def get(self, name: str) -> Index:
        """Return the index registered under this name."""
        try:
            return self._indexes[name]
        except KeyError:
            raise KeyError(
                f"no index {name!r} registered for {self.client_type.__name__}"
            ) from None

    def set(self, name: str, index: Index) -> None:
        """Register an index under this name."""
        if name in self._indexes:
            raise ValueError(f"index key {name!r} is already registered")
        self._indexes[name] = index

    def remove(self, name: str) -> None:
        """Remove the index registered under this name."""
        try:
            del self._indexes[name]
        except KeyError:
            raise KeyError(
                f"no index {name!r} registered for {self.client_type.__name__}"
            ) from None

    def __contains__(self, name: object) -> bool:
        return name in self._indexes

    def __iter__(self) -> Iterator[str]:
        return iter(self._indexes)


def register_index(client_type: type, name: str, index: Index) -> None:
    """Register an index under ``name`` for this storage client type."""
    registry = _registries.get(client_type)
    if registry is None:
        registry = IndexRegistry(client_type)
        _registries[client_type] = registry
    registry.set(name, index)


def unregister_index(client_type: type, name: str) -> None:
    """Remove the index registered under ``name`` for this storage client type."""
    get_registry(client_type).remove(name)


def get_registry(client_type: type) -> IndexRegistry:
    """Return the registry of indexes for this storage client type."""
    try:
        return _registries[client_type]
    except KeyError:
        name = client_type.__name__ if isinstance(client_type, type) else repr(client_type)
        raise KeyError(f"no indexes registered for {name}") from None
