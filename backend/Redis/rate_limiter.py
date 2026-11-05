from fastapi import HTTPException, Request


RATE_LIMIT_SCRIPT = """
local current = redis.call('INCR', KEYS[1])

if current == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end

local ttl = redis.call('TTL', KEYS[1])

return {current, ttl}
"""


def rate_limit(
    limit: int = 5,
    window_seconds: int = 60,
    key_prefix: str = "rate_limit",
):
    async def limiter(request: Request):
        client = request.app.state.redis

        client_ip = (
            request.client.host
            if request.client
            else "unknown"
        )

        redis_key = f"{key_prefix}:{client_ip}"

        current, ttl = await client.eval(
            RATE_LIMIT_SCRIPT,
            1,
            redis_key,
            window_seconds,
        )

        if current > limit:
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please try again later.",
                headers={
                    "Retry-After": str(max(ttl, 1))
                },
            )

    return limiter
