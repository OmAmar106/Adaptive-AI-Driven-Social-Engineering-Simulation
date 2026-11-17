import os
import socketio
redis_url = os.getenv(
    "REDIS_URL",
    "redis://localhost:6379/0",
)
publisher = socketio.AsyncRedisManager(
    redis_url,
    write_only=True,
)

async def publish_employee_event(
    result_id: str,
    event: str,
    data: dict,
):
    """Publish a real-time event to one employee's simulation room."""
    if not result_id:
        raise ValueError("result_id is required")
    if not event:
        raise ValueError("event name is required")
    await publisher.emit(
        event,
        data,
        room=f"employee:{result_id}",
    )