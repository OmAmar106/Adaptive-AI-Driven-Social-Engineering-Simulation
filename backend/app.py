from contextlib import asynccontextmanager

from fastapi import FastAPI

try:
    from .auth.database import init_db
    from .auth.router import router as auth_router
    from .Requests.router import router as requests_router
    from .Redis.redis_client import redis_client
except ImportError:
    from auth.database import init_db
    from auth.router import router as auth_router
    from Requests.router import router as requests_router
    from Redis.redis_client import redis_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    await redis_client.connect()
    app.state.redis = redis_client.get_client()
    yield
    await redis_client.close()


app = FastAPI(title="Adaptive AI-Driven Social Engineering Simulation", lifespan=lifespan)
app.include_router(auth_router)
app.include_router(requests_router)