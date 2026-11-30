"""Breadcrumbs encode an index and an identifier into one string."""

from cachebind.etc.breadcrumbs.colon_breadcrumbs import ColonBreadcrumbs
from cachebind.etc.breadcrumbs.noop_breadcrumbs import NoopBreadcrumbs
from cachebind.etc.breadcrumbs.breadcrumbs import Breadcrumbs

__all__ = [
    "Breadcrumbs",
    "ColonBreadcrumbs",
    "NoopBreadcrumbs",
]
