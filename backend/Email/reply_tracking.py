import imaplib
import os
import ssl
from datetime import datetime, timezone
from email import policy
from email.parser import BytesParser
from email.utils import getaddresses
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.auth.database import get_db
from backend.auth.router import get_current_user
from backend.Executions.models import EmployeeSimulationResult, SimulationExecution
from backend.Executions.event_service import claim_behavior_once, record_behavior_event
from backend.Executions.outcome_service import update_employee_outcome
from backend.Requests.models import RequestEmployee, SimulationRequest

router = APIRouter(prefix="/email-replies", tags=["Email Replies"])

def is_employee_reply(raw_headers: bytes, message_id: str, employee_email: str) -> bool:
    message = BytesParser(policy=policy.default).parsebytes(raw_headers)
    senders = [address.casefold() for _, address in getaddresses(message.get_all("From", []))]
    if senders != [employee_email.casefold()]:
        return False
    if str(message.get("Auto-Submitted", "no")).lower() != "no":
        return False
    if message.get("X-Autoreply") or message.get("X-Autorespond"):
        return False
    references = " ".join(str(value) for key in ("In-Reply-To", "References")
                          for value in message.get_all(key, []))
    return message_id in references.split()

def check_mailbox(message_id: str, employee_email: str) -> bool:
    host = os.getenv("IMAP_HOST")
    username = os.getenv("IMAP_USERNAME")
    password = os.getenv("IMAP_PASSWORD")
    if not all((host, username, password)):
        raise HTTPException(503, "Reply tracking requires IMAP_HOST, IMAP_USERNAME and IMAP_PASSWORD.")
    try:
        with imaplib.IMAP4_SSL(host, int(os.getenv("IMAP_PORT", "993")),
                              ssl_context=ssl.create_default_context(), timeout=20) as mailbox:
            mailbox.login(username, password)
            configured = os.getenv("IMAP_MAILBOXES", "")
            mailbox_names = [
                value.strip()
                for value in configured.split(",")
                if value.strip()
            ] or [os.getenv("IMAP_MAILBOX", "INBOX")]
            if host.casefold().endswith("gmail.com"):
                mailbox_names.append("[Gmail]/Spam")
            selected_count = 0
            for mailbox_name in dict.fromkeys(mailbox_names):
                status, _ = mailbox.select(f'"{mailbox_name}"', readonly=True)
                if status != "OK":
                    continue
                selected_count += 1
                status, data = mailbox.uid(
                    "search", None, "OR", "HEADER", "In-Reply-To",
                    f'"{message_id}"', "HEADER", "References", f'"{message_id}"',
                )
                if status != "OK":
                    raise RuntimeError("Reply search failed")
                for uid in data[0].split():
                    status, parts = mailbox.uid("fetch", uid, "(BODY.PEEK[HEADER.FIELDS (FROM IN-REPLY-TO REFERENCES AUTO-SUBMITTED X-AUTOREPLY X-AUTORESPOND)])")
                    if status != "OK":
                        raise RuntimeError("Reply header fetch failed")
                    for part in parts:
                        if isinstance(part, tuple) and is_employee_reply(part[1], message_id, employee_email):
                            return True
            if selected_count == 0:
                raise RuntimeError("Cannot select any configured reply mailbox")
            return False
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(503, "Reply mailbox is unavailable; check IMAP configuration.") from None


@router.get("/{result_id}")
def get_email_reply_status(result_id: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    result = db.get(EmployeeSimulationResult, result_id)
    execution = db.get(SimulationExecution, result.execution_id) if result else None
    request = db.get(SimulationRequest, execution.request_id) if execution else None
    if request is None or (user.user_type != "admin" and request.requested_by != user.user_id):
        raise HTTPException(404, "Simulation result not found.")
    employee = db.get(RequestEmployee, result.employee_id)
    if employee is None:
        raise HTTPException(404, "Employee not found.")
    if execution.channel != "EMAIL" or execution.dry_run or not result.email_delivered:
        raise HTTPException(409, "Reply checks require a sent, non-dry-run email simulation.")
    replied = check_mailbox(
        f"<simulation.{result_id}@aegisphish.local>", employee.email
    )
    if replied and claim_behavior_once(db, result_id, "email_replied", "replied_at"):
        record_behavior_event(
            db,
            result_id,
            "EMAIL_REPLIED",
            {"detection": "imap_headers"},
        )
        update_employee_outcome(result)
        db.commit()
    return {
        "result_id": result_id,
        "replied": bool(result.email_replied),
        "replied_at": result.replied_at,
        "outcome": result.outcome,
        "source": "stored" if result.email_replied and not replied else "current_mailbox",
    }
