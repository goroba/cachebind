"""Synchronous key-value lock keeper."""

from cachebind.indexes._builder import storage_client_type
from cachebind.keepers.lock_keeper._keys import DEFAULT_LOCK_KEEPER_NAME, lock_keeper_key
from cachebind.keepers.lock_keeper._validators import (
    validate_lock_name,
    validate_lock_token,
    validate_lock_ttl,
)
from cachebind.keepers.lock_keeper.lock_keeper import LockKeeper
from cachebind.storage.key_value.storage import KeyValueStorage


class KeyValueLockKeeper[ClientType](LockKeeper[ClientType]):
    """Store each lock as a field of ``lock_keeper:{name}``."""

    def __init__(
        self,
        *,
        storage: KeyValueStorage[ClientType, str, str],
        name: str = DEFAULT_LOCK_KEEPER_NAME,
    ) -> None:
        self.name = name
        self._storage = storage
        self._client_type = storage_client_type("lock_keeper", type(storage), KeyValueStorage)

    def acquire(self, client: ClientType, lock: str, *, token: str, ttl: int) -> bool:
        validate_lock_name(lock)
        validate_lock_token(token)
        validate_lock_ttl(ttl)
        name = lock_keeper_key(self.name)
        if self._storage.get(client, name, lock) is not None:
            return False
        self._storage.set(client, name, lock, token, ttl=ttl)
        return True

    def release(self, client: ClientType, lock: str, *, token: str) -> bool:
        validate_lock_name(lock)
        validate_lock_token(token)
        name = lock_keeper_key(self.name)
        if self._storage.get(client, name, lock) != token:
            return False
        self._storage.delete(client, name, lock)
        return True
