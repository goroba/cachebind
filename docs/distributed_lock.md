# Distributed Lock

A lock keeper holds named locks in key-value storage. Each lock is one field. The storage name is `lock_keeper:{name}` (`name` defaults to `"default"`). The field is the lock id, and the stored value is the holder token.

Acquire reads the field through the storage. When the field is missing, the keeper stores the token with `ttl`. When the field is present, acquire returns `False`. Release reads the field and deletes it only when the value is still this holder's token. A field that expired and was taken by someone else stays in place.

`ttl` is a positive number of seconds. `token` is the holder id. `acquire` returns `False` immediately when another holder owns the field. Cachebind does not sleep or retry inside the keeper.

## Singleton cron across replicas

Every app instance can run the same scheduled job. An hourly task might scan object storage for orphan uploads and delete them. Without coordination, every replica runs that sweep at once and wastes work while it hammers the same APIs.

Run the job on one replica per tick. Use one lock id for the cron name. Set `ttl` a little below the schedule interval so a crashed holder does not block the next tick for long. For an hourly job, `3300` seconds leaves room before the next hour.

`client` is an async Redis client with `decode_responses=True`.

```python
from redis.asyncio import Redis as AsyncRedis

from cachebind import AsyncKeyValueLockKeeper
from cachebind.storage import AsyncRedisHashStorage

client = AsyncRedis(decode_responses=True)
locks = AsyncKeyValueLockKeeper(storage=AsyncRedisHashStorage(), name="jobs")

async def hourly_orphan_upload_sweep() -> None:
    async with locks.async_lock(client, "cron:orphan-uploads", ttl=3300) as acquired:
        if not acquired:
            return
        await sweep_orphan_uploads()
```

The field is `cron:orphan-uploads` on the hash `lock_keeper:jobs`. Omit `token` and `async_lock` stores a random holder id. Pass `token` when you want a stable id, such as the hostname of this process.

Sync code uses `KeyValueLockKeeper` with `RedisHashStorage`. The call is not awaited.

```python
from redis import Redis

from cachebind import KeyValueLockKeeper
from cachebind.storage import RedisHashStorage

client = Redis(decode_responses=True)
locks = KeyValueLockKeeper(storage=RedisHashStorage(), name="jobs")

def hourly_orphan_upload_sweep() -> None:
    with locks.lock(client, "cron:orphan-uploads", ttl=3300) as acquired:
        if not acquired:
            return
        sweep_orphan_uploads()
```

If the lock expires while the sweep is still inside the block, release leaves the field alone when another token owns it. `release` returns `False` in that case.

String storage accepts the same keeper. Each field is then its own Redis key, `lock_keeper:jobs:cron:orphan-uploads`.
