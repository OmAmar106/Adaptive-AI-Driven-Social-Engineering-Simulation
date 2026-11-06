import os
from redis import Redis
from rq import Queue

redis_connection = Redis.from_url(
    os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    decode_responses=False,
)

simulation_queue = Queue(
    name="simulation-control",
    connection=redis_connection,
    default_timeout=300,
    default_result_ttl=86400,
)

email_queue = Queue(
    name="emails",
    connection=redis_connection,
    default_timeout=300,
    default_result_ttl=86400,
)