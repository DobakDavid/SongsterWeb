import json
from typing import Any

import redis.asyncio as aioredis

from app.core.config import settings

_pool: aioredis.Redis | None = None


def get_redis_pool() -> aioredis.Redis:
    global _pool
    if _pool is None:
        _pool = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            max_connections=20,
        )
    return _pool


async def get_redis() -> aioredis.Redis:
    return get_redis_pool()


class RedisCache:
    def __init__(self, redis: aioredis.Redis, prefix: str = ""):
        self._redis = redis
        self._prefix = prefix

    def _key(self, key: str) -> str:
        return f"{self._prefix}:{key}" if self._prefix else key

    async def get(self, key: str) -> Any | None:
        raw = await self._redis.get(self._key(key))
        return json.loads(raw) if raw is not None else None

    async def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        serialized = json.dumps(value)
        if ttl:
            await self._redis.setex(self._key(key), ttl, serialized)
        else:
            await self._redis.set(self._key(key), serialized)

    async def delete(self, key: str) -> None:
        await self._redis.delete(self._key(key))

    async def exists(self, key: str) -> bool:
        return bool(await self._redis.exists(self._key(key)))

    async def expire(self, key: str, ttl: int) -> None:
        await self._redis.expire(self._key(key), ttl)

    async def publish(self, channel: str, message: Any) -> None:
        await self._redis.publish(channel, json.dumps(message))
