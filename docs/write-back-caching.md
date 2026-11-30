# Write-Back Caching

An application can collect small writes in the cache and copy them to the database later. The cache takes the frequent writes. The database receives them in one pass.

Last visit is a typical case. Each time a user opens the app, store the time. A later job reads those times and saves them.

The job must not lose a visit that arrives while it is saving, and it must not delete a visit that has not been saved yet. `detach`, `iter`, and `drop` do that without calling storage from application code.

## Collect

Build the index once. The user id is a `UUID`. The value is a `datetime`. The storage is a Redis hash, so the whole index is one key.

```python
from datetime import datetime
from uuid import UUID

from cachebind import DatetimeSerializer, build_async_key_value_index
from cachebind.storage import AsyncRedisHashStorage

last_visits = build_async_key_value_index(
    "last_visits",
    id_type=UUID,
    model_type=datetime,
    serializer=DatetimeSerializer(),
    storage=AsyncRedisHashStorage(),
)
```

`build_async_key_value_index` registers `last_visits` for `AsyncRedis`. For another client type, construct a key-value index and call `register_index(client_type, "last_visits", index)`.

On each visit, store the current time. A second visit for the same user replaces the first. Leave the TTL unset, so a visit is still there when the job runs.

```python
from datetime import datetime, timezone

await last_visits.set(client, user_id, datetime.now(timezone.utc))
```

`client` is an async Redis client created with `decode_responses=True`.

## Flush

`await async_detach(client, last_visits, "last_visits:detached")` renames the live hash aside onto `last_visits:detached` and returns an unregistered index bound there. `last_visits` stays registered and still names the live key, which is empty after the rename. Visits that arrive during the flush call `last_visits.set` on that empty key and are not part of the detached data.

Use a Redis name that is not registered. This recipe uses `last_visits:detached`. If a previous flush failed after `async_detach` and before `drop`, that key may still exist. Check it first and bind with `last_visits.detach("last_visits:detached")` instead of calling `async_detach` again. Walk the detached index and save each time. The id comes back as text, which is how it was stored, so turn it back into a `UUID`. Call `drop` on the detached index only after every save succeeds.

```python
from uuid import UUID

from cachebind import async_detach

if await client.exists("last_visits:detached"):
    detached = last_visits.detach("last_visits:detached")
else:
    detached = await async_detach(client, last_visits, "last_visits:detached")
try:
    async for user_id, visited_at in detached.iter(client):
        await save_last_visit(UUID(user_id), visited_at)
except Exception:
    raise
else:
    await detached.drop(client)
```

`save_last_visit` writes one user to the database. Writing the same user again is safe when the database keeps the later time.

If a save fails, do not call `drop` on the detached index. The `detached` binding still refers to that data, so you can retry the loop or call `await detached.drop(client)` when you are done.

`drop` deletes only the `last_visits:detached` key. It does not touch `last_visits`, and it does not change the registry.

Sync code uses the same pattern with `detach`, `client.exists`, and `build_key_value_index`. The storage call is not awaited.

### Registered staging (`move`)

`await async_move(client, last_visits, "last_visits:detached")` is `async_detach` followed by `register_index`. The detached index is in `get_registry(AsyncRedis)` under that name, which is handy when other code should resolve it by key.

On retry, read the registry instead of calling `async_move` again. `async_move` would fail because the destination is already registered.

```python
from uuid import UUID

from cachebind import async_move, get_registry, unregister_index
from redis.asyncio import AsyncRedis

detached_key = "last_visits:detached"
registry = get_registry(AsyncRedis)
if detached_key in registry:
    detached = registry.get(detached_key)
else:
    detached = await async_move(client, last_visits, detached_key)
try:
    async for user_id, visited_at in detached.iter(client):
        await save_last_visit(UUID(user_id), visited_at)
except Exception:
    raise
else:
    await detached.drop(client)
    unregister_index(AsyncRedis, detached_key)
```

Use `move` when another module should resolve the staging batch from `get_registry` during the same flush or retry. After a successful save, `drop` removes the Redis key only; call `unregister_index` so the next flush can call `async_move` again.

`Index.detach(key)` only retargets an index object without moving Redis data. Use `detach` / `async_detach` from `cachebind.utils` to rename storage aside, or `move` / `async_move` to register the result. Staging inside `replace`, `merge`, and `update` uses key-only `Index.detach`; see [Leaderboard](leaderboard.md).

String storage cannot do this. It keeps a separate Redis key for each id, so `detach`, `iter`, and `drop` raise `NotImplementedError`. Use hash storage.

## Multi-instance flush

Several workers can share the same timer. If only one should run the database save on each tick, a distributed lock can gate the job:

```python
from uuid import UUID

from cachebind import AsyncKeyValueLockKeeper, async_detach
from cachebind.storage import AsyncRedisHashStorage

locks = AsyncKeyValueLockKeeper(storage=AsyncRedisHashStorage(), name="jobs")

detached_key = "last_visits:detached"


async def flush_last_visits() -> None:
    async with locks.async_lock(client, "flush:last_visits", ttl=120) as acquired:
        if not acquired:
            return
        if await client.exists(detached_key):
            detached = last_visits.detach(detached_key)
        else:
            detached = await async_detach(client, last_visits, detached_key)
        try:
            async for user_id, visited_at in detached.iter(client):
                await save_last_visit(UUID(user_id), visited_at)
        except Exception:
            raise
        else:
            await detached.drop(client)
```

More details are described in [Distributed Lock](distributed_lock.md).