"""
Redis caching utilities
"""
import json
import hashlib
from functools import wraps
from typing import Optional, Callable
from fastapi import Request
from app.core.redis import get_redis
import logging

logger = logging.getLogger("shimmer")


def make_cache_key(prefix: str, request: Request) -> str:
    """Generate cache key from prefix + request path + sorted query params"""
    path = request.url.path
    query = str(sorted(request.query_params.items()))
    raw = f"{prefix}:{path}:{query}"
    return f"cache:{hashlib.md5(raw.encode()).hexdigest()}"


def cache_response(key_prefix: str, expire_seconds: int = 300):
    """Decorator to cache endpoint responses in Redis"""
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract request from kwargs
            request = kwargs.get('request') or next(
                (a for a in args if isinstance(a, Request)), None
            )
            if not request:
                return await func(*args, **kwargs)

            redis = await get_redis()
            if not redis:
                return await func(*args, **kwargs)

            cache_key = make_cache_key(key_prefix, request)

            # Try cache
            try:
                cached = await redis.get(cache_key)
                if cached:
                    logger.debug(f"Cache hit: {cache_key}")
                    return json.loads(cached)
            except Exception as e:
                logger.debug(f"Cache read error: {e}")
                pass

            # Execute and cache
            result = await func(*args, **kwargs)

            try:
                # Only cache dict/list results
                if isinstance(result, (dict, list)):
                    await redis.setex(cache_key, expire_seconds, json.dumps(result, default=str, ensure_ascii=False))
                    logger.debug(f"Cache set: {cache_key} (TTL={expire_seconds}s)")
            except Exception as e:
                logger.debug(f"Cache write error: {e}")
                pass

            return result
        return wrapper
    return decorator


async def invalidate_cache(pattern: str):
    """Delete all cache keys matching pattern"""
    redis = await get_redis()
    if not redis:
        return
    try:
        keys = []
        async for key in redis.scan_iter(f"cache:*{pattern}*"):
            keys.append(key)
        if keys:
            await redis.delete(*keys)
            logger.info(f"Invalidated {len(keys)} cache keys matching '{pattern}'")
    except Exception as e:
        logger.error(f"Cache invalidation error: {e}")


async def set_cache(key: str, value, expire_seconds: int = 300):
    """Directly set a cache value"""
    redis = await get_redis()
    if not redis:
        return
    try:
        await redis.setex(f"cache:{key}", expire_seconds, json.dumps(value, default=str, ensure_ascii=False))
        logger.debug(f"Cache set: {key} (TTL={expire_seconds}s)")
    except Exception as e:
        logger.debug(f"Cache write error: {e}")
        pass


async def get_cache(key: str) -> Optional[dict]:
    """Directly get a cache value"""
    redis = await get_redis()
    if not redis:
        return None
    try:
        cached = await redis.get(f"cache:{key}")
        return json.loads(cached) if cached else None
    except Exception as e:
        logger.debug(f"Cache read error: {e}")
        return None
