import os
from datetime import datetime, timezone
from urllib.parse import urlparse

from dotenv import load_dotenv
from sqlalchemy import select

from backend.auth.database import SessionLocal
from backend.Executions.event_service import record_behavior_event
from backend.Executions.models import (
    EmailTracking,
    EmployeeSimulationResult,
    SimulationExecution,
)
from backend.Jobs.execution_status import refresh_execution_status
from backend.Requests.models import RequestEmployee
from backend.SMS.models import SimulatedSMS
from backend.TextBee.client import normalize_phone, send_sms
from backend.TextBee.models import TextBeeConversation, TextBeeMessage

load_dotenv()


def build_sms_message(employee_name: str, scenario: str, training_url: str) -> str:
    return (
        f"Hi {employee_name}, {scenario}. "
        f"Open this authorized security-awareness exercise: {training_url}"
    )


def run_sms_simulation(
    result_id: str,
    recipient: str,
    dry_run: bool = False,
):
    """Generate or send one authorized SMS simulation through TextBee."""
    db = SessionLocal()
    execution_id = None
    result_status = "FAILED"
    message = "SMS simulation failed."

    try:
        result = db.get(EmployeeSimulationResult, result_id)
        if result is None:
            raise ValueError(f"EmployeeSimulationResult with id {result_id} not found.")
        if result.status not in ("QUEUED", "ENQUEUED"):
            raise ValueError(
                f"EmployeeSimulationResult with id {result_id} is not eligible "
                f"for processing. Current status: {result.status}"
            )

        execution_id = result.execution_id
        execution = db.get(SimulationExecution, execution_id)
        employee = db.get(RequestEmployee, result.employee_id)
        if execution is None or employee is None:
            raise ValueError("Execution or employee record not found.")
        if execution.channel != "SMS":
            raise ValueError("Execution is not configured for SMS delivery.")
        if not recipient or recipient != employee.phone:
            raise ValueError("Employee phone number is missing or inconsistent.")
        if not result.selected_scenario:
            raise ValueError("The model-selected scenario is missing.")

        base_url = os.getenv("BACKEND_BASE_URL", "").rstrip("/")
        parsed_url = urlparse(base_url)
        if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
            raise ValueError("Invalid BACKEND_BASE_URL configuration")

        tracking = db.scalar(
            select(EmailTracking).where(EmailTracking.result_id == result_id)
        )
        if tracking is None:
            tracking = EmailTracking(result_id=result_id)
            db.add(tracking)
            db.flush()

        training_url = f"{base_url}/track/{tracking.token}"
        body = build_sms_message(employee.name, result.selected_scenario, training_url)
        sms = db.scalar(select(SimulatedSMS).where(SimulatedSMS.result_id == result_id))
        if sms is None:
            sms = SimulatedSMS(
                result_id=result_id,
                sender_name="Security Training",
                message_body=body,
                training_url=training_url,
                status="QUEUED",
            )
            db.add(sms)
        else:
            sms.message_body = body
            sms.training_url = training_url

        result.status = "RUNNING"
        db.commit()

        if dry_run:
            sms.status = "GENERATED"
            result.status = "COMPLETED"
            message = "SMS generated successfully. SMS was not sent."
        else:
            phone = normalize_phone(recipient)
            if db.get(TextBeeConversation, result_id):
                raise ValueError("TextBee SMS simulation already started for this result.")
            active = db.scalar(
                select(TextBeeConversation).where(
                    TextBeeConversation.phone == phone,
                    TextBeeConversation.active.is_(True),
                )
            )
            if active:
                raise ValueError("An active TextBee SMS simulation already uses this phone.")

            batch_id = send_sms(phone, body)
            device_id = os.getenv("TEXTBEE_DEVICE_ID")
            db.add(
                TextBeeConversation(
                    result_id=result_id,
                    phone=phone,
                    device_id=device_id,
                    auto_reply=True,
                    active=True,
                )
            )
            db.add(
                TextBeeMessage(
                    result_id=result_id,
                    sms_batch_id=batch_id,
                    direction="outbound",
                    body=body,
                    status="accepted",
                    device_id=device_id,
                )
            )
            sms.status = "ACCEPTED"
            record_behavior_event(
                db,
                result_id,
                "TEXTBEE_SMS_ACCEPTED",
                {"sms_batch_id": batch_id},
            )
            result.status = "COMPLETED"
            message = "SMS accepted by TextBee."

        result.outcome = "PENDING"
        result.completed_at = datetime.now(timezone.utc)
        result_status = result.status
        db.commit()

    except Exception as exc:
        db.rollback()
        result = db.get(EmployeeSimulationResult, result_id)
        if result is not None:
            execution_id = result.execution_id
            result.status = "FAILED"
            result.error_message = str(exc)
            result.completed_at = datetime.now(timezone.utc)
            sms = db.scalar(select(SimulatedSMS).where(SimulatedSMS.result_id == result_id))
            if sms is not None:
                sms.status = "FAILED"
            db.commit()
        raise
    finally:
        db.close()
        if execution_id is not None:
            refresh_db = SessionLocal()
            try:
                refresh_execution_status(refresh_db, execution_id)
            finally:
                refresh_db.close()

    return {
        "success": result_status == "COMPLETED",
        "dry_run": dry_run,
        "result_id": result_id,
        "recipient": recipient,
        "message": message,
    }
