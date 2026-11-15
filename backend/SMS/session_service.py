from datetime import datetime, timedelta, timezone
import jwt
from sqlalchemy.orm import Session
from backend.auth.security import SECRET_KEY, ALGORITHM
from backend.Executions.models import (
    EmployeeSimulationResult,
    SimulationExecution,
)
from backend.Requests.models import RequestEmployee, SimulationRequest
from backend.SMS.token_service import (consume_invitation,hash_invitation_token)
from backend.SMS.models import (SMSInvitation,SimulatedSMS)

SMS_SESSION_EXPIRE_MINUTES = 30

def exchange_invitation_for_session(
    db: Session,
    invitation_token: str,
) -> str | None:
    """Validate and consume an SMS invitation, then issue a short-lived employee session token. The caller is responsible for committing the transaction."""
    if not invitation_token:
        return None
    token_hash = hash_invitation_token(invitation_token)
    invitation = (
        db.query(SMSInvitation)
        .filter(SMSInvitation.token_hash == token_hash)
        .first()
    )
    if invitation is None:
        return None
    result = db.get(
        EmployeeSimulationResult,
        invitation.result_id,
    )
    if result is None:
        return None
    execution = db.get(
        SimulationExecution,
        result.execution_id,
    )
    employee = db.get(
        RequestEmployee,
        result.employee_id,
    )
    if execution is None or employee is None:
        return None
    request = db.get(SimulationRequest, execution.request_id)
    if request is None:
        return None
    if request.status != "APPROVED":
        return None
    if not request.authorization_confirmed:
        return None
    sms = (
        db.query(SimulatedSMS)
        .filter(SimulatedSMS.result_id == result.result_id)
        .first()
    )
    if sms is None:
        return None
    if execution.execution_mode not in ("ASSESSMENT", "ADAPTIVE"):
        return None
    if execution.status not in ("QUEUED", "RUNNING", "COMPLETED"):
        return None
    if result.status not in ("QUEUED", "RUNNING", "COMPLETED"):
        return None
    consumed_result_id = consume_invitation(
        db,
        invitation_token,
    )
    if consumed_result_id != result.result_id:
        return None
    now = datetime.now(timezone.utc)
    payload = {
        "sub": employee.id,
        "result_id": result.result_id,
        "execution_id": execution.execution_id,
        "purpose": "sms_session",
        "iat": now,
        "exp": now + timedelta(
            minutes=SMS_SESSION_EXPIRE_MINUTES
        ),
    }
    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM,
    )

def decode_sms_session_token(token: str) -> dict | None:
    """
    Validate an SMS session token and its intended purpose.
    """
    if not token:
        return None
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )
        if payload.get("purpose") != "sms_session":
            return None
        required_fields = (
            "sub",
            "result_id",
            "execution_id",
        )
        if any(not payload.get(field) for field in required_fields):
            return None
        return payload
    except jwt.InvalidTokenError:
        return None