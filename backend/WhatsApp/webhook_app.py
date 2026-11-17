"""Minimal public ASGI app for Meta callbacks, independent of Redis."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.auth.database import init_db
from .router import receive_webhook, verify_webhook
from backend.TextBee.router import receive_webhook as receive_textbee_webhook


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="WhatsApp webhook", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.add_api_route("/whatsapp/webhook", verify_webhook, methods=["GET"])
app.add_api_route("/whatsapp/webhook", receive_webhook, methods=["POST"])
app.add_api_route("/textbee/webhook", receive_textbee_webhook, methods=["POST"])
