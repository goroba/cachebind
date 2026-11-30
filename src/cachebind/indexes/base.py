"""Shared index registration."""

from __future__ import annotations

import copy
from typing import Any, Self

from cachebind.etc.breadcrumbs import Breadcrumbs, NoopBreadcrumbs


class Index:
    """Storage key, serializer, storage, and client type for one cache binding.

    Indexes that share a storage client type share one registry.
    Register instances with `register_index` or a `build_*` helper.
    """

    key: str
    client_type: type
    serializer: Any
    storage: Any
    breadcrumbs: Breadcrumbs

    def __init__(
        self,
        *,
        key: str,
        client_type: type,
        serializer: Any,
        storage: Any,
        breadcrumbs: Breadcrumbs | None = None,
    ) -> None:
        self.key = key
        self.client_type = client_type
        self.serializer = serializer
        self.storage = storage
        self.breadcrumbs = breadcrumbs if breadcrumbs is not None else NoopBreadcrumbs()

    def detach(self, key: str) -> Self:
        """Return an unregistered copy of this index bound to ``key``."""
        clone = copy.copy(self)
        clone.key = key
        return clone
