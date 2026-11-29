"""Lock keeper."""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager, contextmanager
from uuid import uuid4


class LockKeeper[ClientType](ABC):
    """Hold named locks in storage."""

    @abstractmethod
    def acquire(self, client: ClientType, lock: str, *, token: str, ttl: int) -> bool:
        """Try to take ``lock`` for ``ttl`` seconds. Return ``False`` when it is already held."""
        ...

    @abstractmethod
    def release(self, client: ClientType, lock: str, *, token: str) -> bool:
        """Release ``lock`` when ``token`` still matches."""
        ...

    @contextmanager
    def lock(
        self, client: ClientType, lock: str, *, ttl: int, token: str | None = None
    ) -> Iterator[bool]:
        """Acquire ``lock`` and release it when the block exits.

        Yields ``True`` when this call took the lock. Yields ``False`` when another
        holder already owns it, and does not release their lock.
        """
        held = uuid4().hex if token is None else token
        acquired = self.acquire(client, lock, token=held, ttl=ttl)
        try:
            yield acquired
        finally:
            if acquired:
                self.release(client, lock, token=held)


class AsyncLockKeeper[ClientType](ABC):
    """Asynchronous lock keeper."""

    @abstractmethod
    async def acquire(self, client: ClientType, lock: str, *, token: str, ttl: int) -> bool:
        """Try to take ``lock`` for ``ttl`` seconds. Return ``False`` when it is already held."""
        ...

    @abstractmethod
    async def release(self, client: ClientType, lock: str, *, token: str) -> bool:
        """Release ``lock`` when ``token`` still matches."""
        ...

    @asynccontextmanager
    async def async_lock(
        self, client: ClientType, lock: str, *, ttl: int, token: str | None = None
    ) -> AsyncIterator[bool]:
        """Acquire ``lock`` and release it when the block exits.

        Yields ``True`` when this call took the lock. Yields ``False`` when another
        holder already owns it, and does not release their lock.
        """
        held = uuid4().hex if token is None else token
        acquired = await self.acquire(client, lock, token=held, ttl=ttl)
        try:
            yield acquired
        finally:
            if acquired:
                await self.release(client, lock, token=held)
