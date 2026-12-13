import hashlib
import hmac
import json
import os
import time
from datetime import datetime, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.auth.database import SessionLocal, get_db
from backend.auth.router import require_admin
from backend.Executions.event_service import record_behavior_event
from backend.Executions.outcome_service import update_employee_outcome
from backend.Executions.models import EmployeeSimulationResult, SimulationExecution
from backend.Models.AI_model import AIModel
from backend.Requests.models import RequestEmployee, SimulationRequest
from backend.SMS.models import SimulatedSMS
from .client import normalize_phone, send_sms
from .models import TextBeeConversation, TextBeeMessage, TextBeeWebhookDelivery

router = APIRouter(prefix="/textbee", tags=["TextBee SMS"])


class TextBeeSendRequest(BaseModel):
    message: str = Field(min_length=1, max_length=9000)
    auto_reply: bool = False
    device_id: str | None = Field(default=None, max_length=100)


def _authorized_result(db: Session, result_id: str):
    result = db.get(EmployeeSimulationResult, result_id)
    execution = db.get(SimulationExecution, result.execution_id) if result else None
    simulation_request = db.get(SimulationRequest, execution.request_id) if execution else None
    employee = db.get(RequestEmployee, result.employee_id) if result else None
    if not all((result, execution, simulation_request, employee)):
        raise HTTPException(404, "Simulation employee not found.")
    if simulation_request.status != "APPROVED" or not simulation_request.authorization_confirmed:
        raise HTTPException(403, "Simulation is not approved and authorized.")
    if execution.dry_run:
        raise HTTPException(409, "Cannot send for a dry run execution.")
    if not employee.phone:
        raise HTTPException(400, "Employee phone is missing.")
    return result, employee


@router.post("/simulations/{result_id}/send")
def send_simulation_sms(
    result_id: str,
    payload: TextBeeSendRequest,
    _=Depends(require_admin),
    db: Session = Depends(get_db),
):
    result, employee = _authorized_result(db, result_id)
    try:
        phone = normalize_phone(employee.phone)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    if db.get(TextBeeConversation, result_id):
        raise HTTPException(409, "TextBee SMS simulation already started for this result.")
    if db.scalar(select(TextBeeConversation).where(TextBeeConversation.phone == phone, TextBeeConversation.active == True)):
        raise HTTPException(409, "An active TextBee SMS simulation already uses this phone.")
    try:
        batch_id = send_sms(phone, payload.message, payload.device_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(502, f"TextBee rejected the message: {exc}") from exc
    db.add(TextBeeConversation(
        result_id=result_id,
        phone=phone,
        device_id=payload.device_id or os.getenv("TEXTBEE_DEVICE_ID"),
        auto_reply=payload.auto_reply,
    ))
    db.add(TextBeeMessage(
        result_id=result_id,
        sms_batch_id=batch_id,
        direction="outbound",
        body=payload.message,
        status="accepted",
        device_id=payload.device_id or os.getenv("TEXTBEE_DEVICE_ID"),
    ))
    record_behavior_event(db, result_id, "TEXTBEE_SMS_ACCEPTED", {"sms_batch_id": batch_id})
    db.commit()
    return {"result_id": result_id, "sms_batch_id": batch_id, "status": "accepted"}


@router.get("/simulations/{result_id}/messages")
def list_simulation_sms(result_id: str, _=Depends(require_admin), db: Session = Depends(get_db)):
    if not db.get(TextBeeConversation, result_id):
        raise HTTPException(404, "TextBee SMS simulation not found.")
    messages = db.scalars(
        select(TextBeeMessage)
        .where(TextBeeMessage.result_id == result_id)
        .order_by(TextBeeMessage.created_at)
    ).all()
    return [
        {
            "id": message.id,
            "direction": message.direction,
            "body": message.body,
            "status": message.status,
            "sms_batch_id": message.sms_batch_id,
            "created_at": message.created_at,
        }
        for message in messages
    ]


def _decide_reply(inbound: str, history: list[TextBeeMessage]) -> str | None:
    prompt = (
        "You are handling an authorized employee cybersecurity awareness SMS simulation. "
        "Decide whether a short SMS reply is needed. Never request passwords, OTPs, payment, "
        "or sensitive information. Never send links. Reply only with JSON containing "
        "reply_needed (boolean) and reply (string). If the employee opts out, reports, "
        "or reports the message, set reply_needed to false. If they ask whether this "
        "is a simulation, answer honestly and briefly.\n"
        f"Conversation: {[(item.direction, item.body[:300]) for item in history[-3:]]}\n"
        f"Latest employee reply: {inbound[:500]}"
    )
    decision = json.loads(
        AIModel().response(prompt, response_format={"type": "json_object"})
    )
    reply = decision.get("reply") if isinstance(decision, dict) and decision.get("reply_needed") is True else None
    return reply if isinstance(reply, str) and 1 <= len(reply.encode("utf-8")) <= 9000 else None


def _send_ai_reply(result_id: str, inbound: str) -> None:
    db = SessionLocal()
    try:
        conversation = db.get(TextBeeConversation, result_id)
        if conversation is None or not conversation.active or not conversation.auto_reply:
            return
        history = db.scalars(
            select(TextBeeMessage)
            .where(TextBeeMessage.result_id == result_id)
            .order_by(TextBeeMessage.created_at)
        ).all()
        try:
            reply = _decide_reply(inbound, history)
        except Exception:
            reply = (
                "Thanks for your response. This is an authorized security-awareness "
                "exercise; please do not share passwords, OTPs, or sensitive information."
            )
        if not reply:
            return
        batch_id = send_sms(conversation.phone, reply, conversation.device_id)
        db.add(TextBeeMessage(
            result_id=result_id,
            sms_batch_id=batch_id,
            direction="outbound",
            body=reply,
            status="accepted",
            device_id=conversation.device_id,
        ))
        record_behavior_event(db, result_id, "TEXTBEE_SMS_AUTO_REPLY", {"sms_batch_id": batch_id})
        db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()


def _verify_signature(raw: bytes, signature: str | None) -> bool:
    secret = os.getenv("TEXTBEE_WEBHOOK_SECRET")
    if not secret or not signature:
        return False
    parts = dict(item.strip().split("=", 1) for item in signature.split(",") if "=" in item)
    try:
        timestamp = int(parts["t"])
    except (KeyError, ValueError):
        return False
    if abs(time.time() - timestamp) > 300:
        return False
    expected = hmac.new(secret.encode(), str(timestamp).encode() + b"." + raw, hashlib.sha256).hexdigest()
    return hmac.compare_digest(parts.get("v1", ""), expected)


@router.post("/webhook")
async def receive_webhook(request: Request, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    raw = await request.body()
    if not _verify_signature(raw, request.headers.get("X-Textbee-Signature")):
        raise HTTPException(401, "Invalid TextBee webhook signature.")
    try:
        event = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise HTTPException(400, "Invalid webhook JSON.") from exc
    idempotency_key = event.get("idempotencyKey")
    if not isinstance(idempotency_key, str) or not idempotency_key:
        raise HTTPException(400, "TextBee webhook idempotencyKey is missing.")
    if db.get(TextBeeWebhookDelivery, idempotency_key):
        return {"ok": True, "duplicate": True}
    db.add(TextBeeWebhookDelivery(idempotency_key=idempotency_key))
    db.flush()
    event_name = event.get("webhookEvent")
    batch_id = event.get("smsBatchId")
    sms_id = event.get("smsId")
    if event_name in {"MESSAGE_SENT", "MESSAGE_DELIVERED", "MESSAGE_FAILED", "UNKNOWN_STATE"}:
        status = {"MESSAGE_SENT": "sent", "MESSAGE_DELIVERED": "delivered", "MESSAGE_FAILED": "failed", "UNKNOWN_STATE": "unknown"}[event_name]
        messages = db.scalars(
            select(TextBeeMessage).where(
                TextBeeMessage.sms_batch_id == batch_id,
                TextBeeMessage.direction == "outbound",
            )
        ).all()
        for message in messages:
            message.status = status
            if isinstance(sms_id, str):
                message.textbee_sms_id = sms_id
            simulated_sms = db.scalar(
                select(SimulatedSMS).where(
                    SimulatedSMS.result_id == message.result_id
                )
            )
            status_changed = simulated_sms is not None and simulated_sms.status != status.upper()
            if simulated_sms is not None:
                simulated_sms.status = status.upper()
                if status == "delivered":
                    if simulated_sms.delivered_at is None:
                        simulated_sms.delivered_at = datetime.now(timezone.utc)
                    result = db.get(EmployeeSimulationResult, message.result_id)
                    if result is not None:
                        update_employee_outcome(result, sms_delivered=True)
            if status_changed:
                record_behavior_event(db, message.result_id, f"TEXTBEE_SMS_{status.upper()}", {"sms_batch_id": batch_id, "sms_id": sms_id})
        db.commit()
        return {"ok": True}
    if event_name != "MESSAGE_RECEIVED":
        db.commit()
        return {"ok": True}
    sender = event.get("sender")
    body = event.get("message")
    if not isinstance(sender, str) or not isinstance(body, str) or not body.strip():
        raise HTTPException(400, "Incoming TextBee SMS is incomplete.")
    try:
        phone = normalize_phone(sender)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    conversation = db.scalar(select(TextBeeConversation).where(TextBeeConversation.phone == phone, TextBeeConversation.active == True))
    if not conversation:
        return {"ok": True}
    conversation.last_inbound_at = datetime.now(timezone.utc)
    db.add(TextBeeMessage(
        result_id=conversation.result_id,
        textbee_sms_id=sms_id if isinstance(sms_id, str) else None,
        idempotency_key=idempotency_key,
        direction="inbound",
        body=body[:9000],
        status="received",
        device_id=event.get("deviceId") if isinstance(event.get("deviceId"), str) else None,
    ))
    record_behavior_event(db, conversation.result_id, "TEXTBEE_SMS_REPLY", {"sms_id": sms_id})
    if body.strip().lower() in {"stop", "unsubscribe", "opt out", "opt-out"}:
        conversation.active = False
    db.commit()
    if conversation.active and conversation.auto_reply:
        background_tasks.add_task(_send_ai_reply, conversation.result_id, body)
    return {"ok": True}
