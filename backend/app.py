from contextlib import asynccontextmanager

from fastapi import FastAPI

try:
    from .auth.database import init_db
    from .auth.router import router as auth_router
    from .Requests.router import router as requests_router
except ImportError:
    from auth.database import init_db
    from auth.router import router as auth_router
    from Requests.router import router as requests_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Adaptive AI-Driven Social Engineering Simulation", lifespan=lifespan)
app.include_router(auth_router)
app.include_router(requests_router)