import os
import re

import requests


def normalize_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone)
    if not 8 <= len(digits) <= 15:
        raise ValueError("Phone must include a country code and 8-15 digits.")
    return digits


def send_message(phone: str, *, body: str | None = None, template_name: str | None = None, language: str = "en_US") -> str:
    token = os.getenv("WHATSAPP_ACCESS_TOKEN")
    phone_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
    version = os.getenv("WHATSAPP_API_VERSION", "v27.0")
    if not token or not phone_id:
        raise ValueError("WhatsApp access token and phone number ID are required.")
    if not re.fullmatch(r"v\d+\.\d+", version):
        raise ValueError("Invalid WhatsApp API version.")
    payload = {"messaging_product": "whatsapp", "to": normalize_phone(phone)}
    if template_name:
        payload.update(type="template", template={"name": template_name, "language": {"code": language}})
        if body:
            payload["template"]["components"] = [{"type": "body", "parameters": [{"type": "text", "text": body}]}]
    elif body:
        payload.update(type="text", text={"preview_url": False, "body": body})
    else:
        raise ValueError("Message body or template name is required.")
    response = requests.post(
        f"https://graph.facebook.com/{version}/{phone_id}/messages",
        headers={"Authorization": f"Bearer {token}"}, json=payload, timeout=20,
    )
    response.raise_for_status()
    return response.json()["messages"][0]["id"]
