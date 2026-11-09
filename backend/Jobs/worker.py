
import sys

from rq import Worker

from backend.auth.database import init_db
from backend.Jobs.queue import redis_connection


def main():
    if len(sys.argv) != 2:
        raise ValueError("Usage: python -m backend.Jobs.worker <queue_name>")

    queue_name = sys.argv[1]

    # Register all models and initialize database tables.
    init_db()

    # Start the requested RQ worker.
    worker = Worker(
        [queue_name],
        connection=redis_connection,
    )

    print(f"Starting RQ worker for queue: {queue_name}")
    worker.work()


if __name__ == "__main__":
    main()