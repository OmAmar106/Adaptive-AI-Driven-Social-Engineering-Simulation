import os
import redis.asyncio as redis
from redis.asyncio import Redis

class RedisClient:
    def __init__(self):
        self.redis:Redis| None = None

    async def connect(self):
        redis_url=os.getenv("REDIS_URL", "redis://localhost:6379/0")

        self.redis = redis.from_url(
            redis_url, 
            encoding="utf-8",
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
            health_check_interval=30,
        )

        await self.redis.ping()
        print("Connected to Redis")

    async def close(self):
        if self.redis:
            await self.redis.close()
            self.redis = None
            print("Redis connection closed")

    def get_client(self) -> Redis:
        if self.redis is None:
            raise RuntimeError("Redis client is not connected. Call connect() first.")
        return self.redis

redis_client = RedisClient()