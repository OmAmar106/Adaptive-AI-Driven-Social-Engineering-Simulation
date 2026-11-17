"""Minimal public ASGI app for signed TextBee callback delivery."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.auth.database import init_db
from .router import receive_webhook


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="TextBee webhook", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.add_api_route("/textbee/webhook", receive_webhook, methods=["POST"])
