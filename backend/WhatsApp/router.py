import hashlib
import hmac
import json
import os
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.auth.database import get_db
from backend.auth.router import require_admin
from backend.Executions.event_service import record_behavior_event
from backend.Executions.models import EmployeeSimulationResult, SimulationExecution
from backend.Models.AI_model import AIModel
from backend.Requests.models import RequestEmployee, SimulationRequest
from .client import normalize_phone, send_message
from .models import WhatsAppConversation, WhatsAppMessage

router = APIRouter(prefix="/whatsapp", tags=["WhatsApp"])


class StartMessage(BaseModel):
    template_name: str = Field(min_length=1, max_length=100)
    language: str = "en_US"
    content: str = Field(min_length=1, max_length=1024, description="One approved template body variable containing the generated simulation text.")
    auto_reply: bool = False


@router.post("/simulations/{result_id}/send")
def start_simulation(result_id: str, payload: StartMessage, _=Depends(require_admin), db: Session = Depends(get_db)):
    result = db.get(EmployeeSimulationResult, result_id)
    execution = db.get(SimulationExecution, result.execution_id) if result else None
    request = db.get(SimulationRequest, execution.request_id) if execution else None
    employee = db.get(RequestEmployee, result.employee_id) if result else None
    if not all((result, execution, request, employee)):
        raise HTTPException(404, "Simulation employee not found.")
    if request.status != "APPROVED" or not request.authorization_confirmed:
        raise HTTPException(403, "Simulation is not approved and authorized.")
    if execution.dry_run:
        raise HTTPException(409, "Cannot send for a dry run execution.")
    if not employee.phone:
        raise HTTPException(400, "Employee phone is missing.")
    try:
        phone = normalize_phone(employee.phone)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    if db.get(WhatsAppConversation, result_id):
        raise HTTPException(409, "WhatsApp simulation already started for this result.")
    # Avoid ambiguous routing when an employee belongs to more than one simulation.
    if db.scalar(select(WhatsAppConversation).where(WhatsAppConversation.phone == phone, WhatsAppConversation.active == True)):
        raise HTTPException(409, "An active WhatsApp simulation already uses this phone.")
    try:
        meta_id = send_message(phone, body=payload.content, template_name=payload.template_name, language=payload.language)
    except Exception as exc:
        raise HTTPException(502, f"Meta rejected the message: {exc}") from exc
    db.add(WhatsAppConversation(result_id=result_id, phone=phone, auto_reply=payload.auto_reply))
    db.add(WhatsAppMessage(result_id=result_id, meta_message_id=meta_id, direction="outbound", body=payload.content, status="accepted"))
    record_behavior_event(db, result_id, "WHATSAPP_SENT", {"message_id": meta_id})
    db.commit()
    return {"result_id": result_id, "message_id": meta_id, "status": "accepted"}


@router.get("/simulations/{result_id}/messages")
def list_messages(result_id: str, _=Depends(require_admin), db: Session = Depends(get_db)):
    if not db.get(WhatsAppConversation, result_id):
        raise HTTPException(404, "WhatsApp simulation not found.")
    messages = db.scalars(select(WhatsAppMessage).where(WhatsAppMessage.result_id == result_id).order_by(WhatsAppMessage.created_at)).all()
    return [{"id": m.id, "direction": m.direction, "body": m.body, "status": m.status, "created_at": m.created_at} for m in messages]


@router.get("/webhook")
def verify_webhook(
    mode: str | None = Query(None, alias="hub.mode"),
    token: str | None = Query(None, alias="hub.verify_token"),
    challenge: str | None = Query(None, alias="hub.challenge"),
):
    expected = os.getenv("WHATSAPP_VERIFY_TOKEN")
    if not expected or mode != "subscribe" or not token or not hmac.compare_digest(token, expected) or challenge is None:
        raise HTTPException(403, "Webhook verification failed.")
    return Response(content=challenge, media_type="text/plain")


def decide_reply(inbound: str, history: list[WhatsAppMessage]) -> str | None:
    prompt = (
        "You are handling an authorized employee cybersecurity awareness simulation. "
        "Decide whether a short reply is needed. Never ask for passwords, OTPs, payment, "
        "or sensitive data. Never send links. Reply ONLY with JSON containing "
        "reply_needed (boolean) and reply (string). If the employee opts out, reports, "
        "or asks if this is a simulation, set reply_needed false.\n"
        f"Conversation: {[(m.direction, m.body[:500]) for m in history[-6:]]}\n"
        f"Latest employee reply: {inbound[:1000]}"
    )
    decision = json.loads(AIModel().response(prompt))
    if not isinstance(decision, dict) or decision.get("reply_needed") is not True:
        return None
    reply = decision.get("reply")
    if not isinstance(reply, str) or not 1 <= len(reply) <= 1000:
        return None
    return reply


@router.post("/webhook")
async def receive_webhook(request: Request, db: Session = Depends(get_db)):
    secret = os.getenv("WHATSAPP_APP_SECRET")
    signature = request.headers.get("X-Hub-Signature-256", "")
    raw = await request.body()
    expected = "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest() if secret else ""
    if not secret or not hmac.compare_digest(signature, expected):
        raise HTTPException(403, "Invalid webhook signature.")
    payload = json.loads(raw)
    if payload.get("object") != "whatsapp_business_account":
        return {"ok": True}
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            if change.get("field") != "messages":
                continue
            value = change.get("value", {})
            print("PHONE NUMBER ID:", value.get("metadata", {}).get("phone_number_id"))
            print("INCOMING MESSAGES:", value.get("messages", []))
            print("MESSAGE STATUSES:", value.get("statuses", []))
            if str(value.get("metadata", {}).get("phone_number_id")) != os.getenv("WHATSAPP_PHONE_NUMBER_ID"):
                continue
            for status in value.get("statuses", []):
                message = db.scalar(select(WhatsAppMessage).where(WhatsAppMessage.meta_message_id == status.get("id")))
                if message and status.get("status") in {"sent", "delivered", "read", "failed"}:
                    message.status = status["status"]
            db.commit()
            for inbound in value.get("messages", []):
                if inbound.get("type") != "text" or not inbound.get("id"):
                    continue
                if db.scalar(select(WhatsAppMessage).where(WhatsAppMessage.meta_message_id == inbound["id"])):
                    continue
                try:
                    phone = normalize_phone(inbound["from"])
                except (ValueError, KeyError):
                    continue
                conversation = db.scalar(select(WhatsAppConversation).where(WhatsAppConversation.phone == phone, WhatsAppConversation.active == True))
                if not conversation:
                    continue
                body = inbound.get("text", {}).get("body", "")[:4000]
                conversation.last_inbound_at = datetime.now(timezone.utc)
                db.add(WhatsAppMessage(result_id=conversation.result_id, meta_message_id=inbound["id"], direction="inbound", body=body, status="received"))
                record_behavior_event(db, conversation.result_id, "WHATSAPP_REPLY", {"message_id": inbound["id"]})
                db.commit()
                normalized = body.strip().lower()
                if normalized in {"stop", "unsubscribe", "opt out", "opt-out"}:
                    conversation.active = False
                    db.commit()
                    continue
                if not conversation.auto_reply or not body:
                    continue
                history = db.scalars(select(WhatsAppMessage).where(WhatsAppMessage.result_id == conversation.result_id).order_by(WhatsAppMessage.created_at)).all()
                try:
                    reply = decide_reply(body, history)
                    if reply:
                        meta_id = send_message(phone, body=reply)
                        db.add(WhatsAppMessage(result_id=conversation.result_id, meta_message_id=meta_id, direction="outbound", body=reply, status="accepted"))
                        db.commit()
                except Exception:
                    # The inbound message remains recorded even if AI or Meta is unavailable.
                    db.rollback()
    return {"ok": True}
