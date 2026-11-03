"""Exotel bidirectional voice bridge.

Run the server:        python backend/Call/exotel_call.py
Call someone:          python backend/Call/exotel_call.py +919876543210
"""

import array
import asyncio
import base64
import json
import os
import sys
from pathlib import Path

import requests
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Models.model import Model

EXOTEL_ACCOUNT_SID = os.getenv("EXOTEL_ACCOUNT_SID")
EXOTEL_API_KEY = os.getenv("EXOTEL_API_KEY")
EXOTEL_API_TOKEN = os.getenv("EXOTEL_API_TOKEN")
EXOTEL_SUBDOMAIN = os.getenv("EXOTEL_SUBDOMAIN", "api.in.exotel.com")
EXOTEL_CALLER_ID = os.getenv("EXOTEL_CALLER_ID")
AI_BOT_STREAM_URL = os.getenv("AI_BOT_STREAM_URL")

SAMPLE_RATE = int(os.getenv("AUDIO_SAMPLE_RATE", "24000"))
VAD_THRESHOLD = int(os.getenv("VAD_THRESHOLD", "500"))
SILENCE_MS = int(os.getenv("SILENCE_MS", "700"))
PORT = int(os.getenv("PORT", "8765"))

model = Model()
app = FastAPI()


def call_number(to_number: str) -> dict:
    """Ask Exotel to dial a number and connect it to our WebSocket."""

    missing = [
        name
        for name, value in {
            "EXOTEL_ACCOUNT_SID": EXOTEL_ACCOUNT_SID,
            "EXOTEL_API_KEY": EXOTEL_API_KEY,
            "EXOTEL_API_TOKEN": EXOTEL_API_TOKEN,
            "EXOTEL_CALLER_ID": EXOTEL_CALLER_ID,
            "AI_BOT_STREAM_URL": AI_BOT_STREAM_URL,
        }.items()
        if not value
    ]
    if missing:
        raise ValueError(f"Missing .env values: {', '.join(missing)}")

    url = (
        f"https://{EXOTEL_SUBDOMAIN}/v1/Accounts/"
        f"{EXOTEL_ACCOUNT_SID}/Calls/connect"
    )
    response = requests.post(
        url,
        auth=(EXOTEL_API_KEY, EXOTEL_API_TOKEN),
        data={
            "From": to_number,
            "CallerId": EXOTEL_CALLER_ID,
            "StreamUrl": AI_BOT_STREAM_URL,
            "StreamType": "bidirectional",
            "Record": "true",
        },
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def speech_to_text(pcm: bytes) -> str:
    """TODO: plug in your speech-to-text engine here."""
    return ""


def text_to_speech(text: str) -> bytes:
    """TODO: plug in your text-to-speech engine here (return 24 kHz PCM16)."""
    return b""


def is_silent(pcm: bytes) -> bool:
    samples = array.array("h", pcm[: len(pcm) - len(pcm) % 2])
    return max((abs(sample) for sample in samples), default=0) < VAD_THRESHOLD


def pcm_chunks(pcm: bytes, size: int = 3200) -> list:
    chunks = [pcm[index : index + size] for index in range(0, len(pcm), size)]
    if chunks and len(chunks[-1]) % 320:
        chunks[-1] += b"\x00" * (320 - len(chunks[-1]) % 320)
    return chunks


async def send_audio(websocket: WebSocket, stream_sid: str, pcm: bytes) -> None:
    for chunk in pcm_chunks(pcm):
        await websocket.send_text(
            json.dumps(
                {
                    "event": "media",
                    "stream_sid": stream_sid,
                    "media": {"payload": base64.b64encode(chunk).decode()},
                }
            )
        )
        await asyncio.sleep(len(chunk) / (SAMPLE_RATE * 2))


@app.websocket("/media")
async def media(websocket: WebSocket) -> None:
    await websocket.accept()

    stream_sid = ""
    audio = bytearray()
    silence_ms = 0
    heard_speech = False

    async for raw_message in websocket.iter_text():
        event = json.loads(raw_message)
        event_name = event.get("event")

        if event_name == "start":
            stream_sid = event.get("stream_sid", "")
            continue

        if event_name == "media":
            chunk = base64.b64decode(event["media"]["payload"])
            audio.extend(chunk)

            if is_silent(chunk):
                silence_ms += len(chunk) / (SAMPLE_RATE * 2) * 1000
            else:
                heard_speech = True
                silence_ms = 0

            if heard_speech and silence_ms >= SILENCE_MS:
                user_text = await asyncio.to_thread(speech_to_text, bytes(audio))
                audio.clear()
                silence_ms = 0
                heard_speech = False

                if user_text:
                    reply = await asyncio.to_thread(
                        model.generate_response, user_text
                    )
                    print(f"Caller: {user_text}")
                    print(f"AI: {reply}")

                    reply_audio = await asyncio.to_thread(text_to_speech, reply)
                    await send_audio(websocket, stream_sid, reply_audio)
            continue

        if event_name == "stop":
            break

    await websocket.close()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(json.dumps(call_number(sys.argv[1]), indent=2))
    else:
        uvicorn.run(app, host="0.0.0.0", port=PORT)
