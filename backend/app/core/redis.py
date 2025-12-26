"""
Redis connection management for caching and real-time state.
"""
from typing import Optional
import redis.asyncio as redis
from redis.asyncio import Redis

from app.config import settings


# Global Redis client
redis_client: Optional[Redis] = None


async def init_redis() -> Redis:
    """Initialize Redis connection."""
    global redis_client
    redis_client = redis.from_url(
        settings.redis_url,
        encoding="utf-8",
        decode_responses=True
    )
    # Test connection
    await redis_client.ping()
    return redis_client


async def close_redis():
    """Close Redis connection."""
    global redis_client
    if redis_client:
        await redis_client.close()
        redis_client = None


async def get_redis() -> Redis:
    """Get Redis client instance."""
    if not redis_client:
        raise RuntimeError("Redis not initialized")
    return redis_client


class RedisCache:
    """
    Redis caching utilities for common operations.
    """
    
    def __init__(self, client: Redis):
        self.client = client
    
    async def get_device_state(self, device_id: str) -> Optional[dict]:
        """Get cached device state."""
        import json
        data = await self.client.get(f"device:state:{device_id}")
        return json.loads(data) if data else None
    
    async def set_device_state(
        self, 
        device_id: str, 
        state: dict, 
        ttl: int = 300
    ):
        """Cache device state with TTL."""
        import json
        await self.client.setex(
            f"device:state:{device_id}",
            ttl,
            json.dumps(state)
        )
    
    async def get_user_session(self, user_id: str) -> Optional[dict]:
        """Get user session data."""
        import json
        data = await self.client.get(f"session:{user_id}")
        return json.loads(data) if data else None
    
    async def invalidate_session(self, user_id: str):
        """Invalidate user session."""
        await self.client.delete(f"session:{user_id}")
    
    async def rate_limit_check(
        self, 
        key: str, 
        limit: int, 
        window: int
    ) -> bool:
        """
        Check rate limit using sliding window.
        Returns True if within limit, False if exceeded.
        """
        current = await self.client.incr(key)
        if current == 1:
            await self.client.expire(key, window)
        return current <= limit
