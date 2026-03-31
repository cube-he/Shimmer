"""
Redis-based sliding window rate limiter
"""
import time
from fastapi import Request, HTTPException
from app.core.redis import get_redis
import logging

logger = logging.getLogger("shimmer")


class RateLimiter:
    def __init__(self, key_prefix: str, max_requests: int = 60, window_seconds: int = 60):
        self.key_prefix = key_prefix
        self.max_requests = max_requests
        self.window_seconds = window_seconds

    async def __call__(self, request: Request):
        redis = await get_redis()
        if not redis:
            return  # Skip rate limiting if Redis unavailable

        # Build key from IP + user_id if available
        client_ip = request.client.host if request.client else "unknown"
        user_id = getattr(request.state, 'user_id', None)
        identifier = f"{client_ip}:{user_id}" if user_id else client_ip
        key = f"rate_limit:{self.key_prefix}:{identifier}"

        now = time.time()
        window_start = now - self.window_seconds

        try:
            pipe = redis.pipeline()
            # Remove old entries
            pipe.zremrangebyscore(key, 0, window_start)
            # Add current request
            pipe.zadd(key, {str(now): now})
            # Count requests in window
            pipe.zcard(key)
            # Set expiry
            pipe.expire(key, self.window_seconds + 1)
            results = await pipe.execute()

            request_count = results[2]
            remaining = max(0, self.max_requests - request_count)
            reset_time = int(now + self.window_seconds)

            # Add rate limit headers to response (via request state)
            request.state.rate_limit_headers = {
                "X-RateLimit-Limit": str(self.max_requests),
                "X-RateLimit-Remaining": str(remaining),
                "X-RateLimit-Reset": str(reset_time),
            }

            if request_count > self.max_requests:
                raise HTTPException(
                    status_code=429,
                    detail="请求过于频繁，请稍后再试",
                    headers={
                        "Retry-After": str(self.window_seconds),
                        **request.state.rate_limit_headers,
                    }
                )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Rate limiter error: {e}")
            # Don't block requests if Redis fails
            pass


# Pre-configured rate limiters
default_rate_limit = RateLimiter("default", max_requests=60, window_seconds=60)
auth_rate_limit = RateLimiter("auth", max_requests=5, window_seconds=60)
ai_rate_limit = RateLimiter("ai", max_requests=10, window_seconds=60)
upload_rate_limit = RateLimiter("upload", max_requests=10, window_seconds=300)
