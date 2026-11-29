# Distributed Lock

A lock keeper holds named locks in key-value storage. Each lock is one field. The storage name is `lock_keeper:{name}` (`name` defaults to `"default"`). The field is the lock id, and the stored value is the holder token.

Acquire reads the field through the storage. When the field is missing, the keeper stores the token with `ttl`. When the field is present, acquire returns `False`. Release reads the field and deletes it only when the value is still this holder's token. A field that expired and was taken by someone else stays in place.

`ttl` is a positive number of seconds. `token` is the holder id. `acquire` returns `False` immediately when another holder owns the field. Cachebind does not sleep or retry inside the keeper.

## One flush of last visits

The write-back guide collects last-visit times and later copies them to the database with `snapshot`. Several processes can run that job on the same timer. Two snapshots at once can save the same visit twice, or drop a snapshot the other flush has not finished. The lock is the job name. The process that takes it runs the flush. The others return.

`client` is an async Redis client with `decode_responses=True`. `ttl` is long enough for one flush. If that process stops, the field expires and a later tick can run. `last_visits` is the index from the write-back guide.

```python
from uuid import UUID

from redis.asyncio import Redis as AsyncRedis

from cachebind import AsyncKeyValueLockKeeper
from cachebind.storage import AsyncRedisHashStorage

client = AsyncRedis(decode_responses=True)
locks = AsyncKeyValueLockKeeper(storage=AsyncRedisHashStorage(), name="jobs")

async def flush_last_visits() -> None:
    async with locks.async_lock(client, "flush:last_visits", ttl=120) as acquired:
        if not acquired:
            return
        async with last_visits.snapshot(client) as snapshot:
            async for user_id, visited_at in snapshot.iter(client):
                await save_last_visit(UUID(user_id), visited_at)
```

The field is `flush:last_visits` on the hash `lock_keeper:jobs`. Omit `token` and `lock` stores a random holder id. Pass `token` when you want a stable id, such as the hostname of this process.

Sync code uses `KeyValueLockKeeper` with `RedisHashStorage`. The call is not awaited. The block runs the same flush only when this process acquired the lock.

```python
from redis import Redis

from cachebind import KeyValueLockKeeper
from cachebind.storage import RedisHashStorage

client = Redis(decode_responses=True)
locks = KeyValueLockKeeper(storage=RedisHashStorage(), name="jobs")

def flush_last_visits() -> None:
    with locks.lock(client, "flush:last_visits", ttl=120) as acquired:
        if not acquired:
            return
        # snapshot last_visits and save each time
```

If the lock expires while the flush is still inside the block, release leaves the field alone when another token owns it. `release` returns `False` in that case.

String storage accepts the same keeper. Each field is then its own Redis key, `lock_keeper:jobs:flush:last_visits`.
