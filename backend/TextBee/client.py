import os
import re

import requests

BASE_URL = "https://api.textbee.dev/api/v1"


def normalize_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone)
    if not 8 <= len(digits) <= 15:
        raise ValueError("Phone must include a country code and 8-15 digits.")
    return f"+{digits}"


def send_sms(phone: str, message: str, device_id: str | None = None) -> str:
    api_key = os.getenv("TEXTBEE_API_KEY")
    if not api_key:
        raise ValueError("TEXTBEE_API_KEY is required.")
    if not message or len(message.encode("utf-8")) > 9000:
        raise ValueError("SMS message must be between 1 and 9000 UTF-8 bytes.")
    payload = {"recipients": [normalize_phone(phone)], "message": message}
    selected_device = device_id or os.getenv("TEXTBEE_DEVICE_ID")
    if selected_device:
        payload["deviceId"] = selected_device
    response = requests.post(
        f"{BASE_URL}/gateway/send-sms",
        headers={"x-api-key": api_key, "Content-Type": "application/json"},
        json=payload,
        timeout=20,
    )
    response.raise_for_status()
    data = response.json().get("data", {})
    if not data.get("success") or not data.get("smsBatchId"):
        raise RuntimeError("TextBee did not return an SMS batch ID.")
    return data["smsBatchId"]
