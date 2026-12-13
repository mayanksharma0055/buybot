"""Async Redis client + small caching helpers built on top of orjson."""

from typing import Any, Optional

import orjson
from redis.asyncio import ConnectionPool, Redis

from app.core.config import settings

_pool = ConnectionPool.from_url(settings.REDIS_URL, decode_responses=True)


def get_redis() -> Redis:
    return Redis(connection_pool=_pool)


async def cache_get(key: str) -> Optional[Any]:
    try:
        redis = get_redis()
        raw = await redis.get(key)
        if raw is None:
            return None
        try:
            return orjson.loads(raw)
        except orjson.JSONDecodeError:
            return raw
    except Exception:
        return None


async def cache_set(key: str, value: Any, ttl_seconds: Optional[int] = None) -> None:
    try:
        redis = get_redis()
        payload = orjson.dumps(value, default=str)
        await redis.set(key, payload, ex=ttl_seconds or settings.CACHE_TTL_SECONDS)
    except Exception:
        return


async def cache_delete(*keys: str) -> None:
    if not keys:
        return
    try:
        redis = get_redis()
        await redis.delete(*keys)
    except Exception:
        return


async def cache_delete_pattern(pattern: str) -> None:
    try:
        redis = get_redis()
        async for key in redis.scan_iter(match=pattern):
            await redis.delete(key)
    except Exception:
        return


def build_cache_key(*parts: Any) -> str:
    return "buybot:" + ":".join(str(p) for p in parts if p is not None)
