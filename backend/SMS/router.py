from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from backend.auth.database import get_db
from backend.SMS.session_service import (exchange_invitation_for_session,decode_sms_session_token,)
from backend.Executions.models import (EmployeeSimulationResult,SimulationExecution,)
from backend.Requests.models import (RequestEmployee,SimulationRequest,)
from backend.SMS.models import (SimulatedSMS, SMSInvitation)
from datetime import datetime,timezone
from backend.Executions.event_service import claim_behavior_once, record_behavior_event
from backend.Executions.outcome_service import update_employee_outcome
from backend.auth.router import require_admin
from backend.SMS.token_service import create_invitation

router = APIRouter(prefix="/sms", tags=["SMS"])
security = HTTPBearer(auto_error=False)

class SMSInvitationExchangeRequest(BaseModel):
    invitation_token: str = Field(min_length=20, max_length=200)

class SMSInvitationExchangeResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 1800

class SMSInboxMessage(BaseModel):
    sms_id: str
    sender_name: str
    message_body: str
    training_url: str | None
    status: str
    delivered_at: datetime | None
    viewed_at: datetime | None
    clicked_at: datetime | None
    reported_at: datetime | None
    created_at: datetime

class SMSInboxResponse(BaseModel):
    messages: list[SMSInboxMessage]

@router.post(
    "/session/exchange",
    response_model=SMSInvitationExchangeResponse,
)
def exchange_sms_invitation(
    payload: SMSInvitationExchangeRequest,
    db: Session = Depends(get_db),
):
    try:
        session_token = exchange_invitation_for_session(
            db=db,
            invitation_token=payload.invitation_token,
        )
        if session_token is None:
            db.rollback()
            raise HTTPException(
                status_code=401,
                detail="Invalid, expired, or already used invitation.",
            )
        db.commit()
        return SMSInvitationExchangeResponse(
            access_token=session_token,
        )
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not exchange SMS invitation.",
        )

def get_current_sms_session(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="SMS session authentication required.",
        )

    payload = decode_sms_session_token(credentials.credentials)
    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired SMS session.",
        )
    result = db.get(
        EmployeeSimulationResult,
        payload["result_id"],
    )
    if result is None:
        raise HTTPException(status_code=401, detail="Invalid SMS session.")
    execution = db.get(
        SimulationExecution,
        result.execution_id,
    )
    employee = db.get(
        RequestEmployee,
        result.employee_id,
    )
    if (
        execution is None
        or employee is None
        or employee.id != payload["sub"]
        or execution.execution_id != payload["execution_id"]
    ):
        raise HTTPException(status_code=401, detail="Invalid SMS session.")
    request = db.get(
        SimulationRequest,
        execution.request_id,
    )
    if (
        request is None
        or request.status != "APPROVED"
        or not request.authorization_confirmed
        or execution.execution_mode not in ("ASSESSMENT", "ADAPTIVE")
        or execution.status not in ("QUEUED", "RUNNING", "COMPLETED")
        or result.status not in ("QUEUED", "RUNNING", "COMPLETED")
    ):
        raise HTTPException(
            status_code=403,
            detail="SMS simulation is not available.",
        )
    sms = (
        db.query(SimulatedSMS)
        .filter(SimulatedSMS.result_id == result.result_id)
        .first()
    )
    if sms is None:
        raise HTTPException(
            status_code=404,
            detail="SMS message not found.",
        )
    return {
        "employee": employee,
        "result": result,
        "execution": execution,
        "sms": sms,
    }

@router.get(
    "/inbox",
    response_model=SMSInboxResponse,
)
def get_sms_inbox(
    session: dict = Depends(get_current_sms_session),
):
    sms = session["sms"]
    return SMSInboxResponse(
        messages=[
            SMSInboxMessage(
                sms_id=sms.sms_id,
                sender_name=sms.sender_name,
                message_body=sms.message_body,
                training_url=sms.training_url,
                status=sms.status,
                delivered_at=sms.delivered_at,
                viewed_at=sms.viewed_at,
                clicked_at=sms.clicked_at,
                reported_at=sms.reported_at,
                created_at=sms.created_at,
            )
        ]
    )

@router.post("/{sms_id}/view")
def view_sms(
    sms_id: str,
    session: dict = Depends(get_current_sms_session),
    db: Session = Depends(get_db),
):
    sms = session["sms"]
    if sms.sms_id != sms_id:
        raise HTTPException(
            status_code=404,
            detail="SMS message not found.",
        )
    try:
        sms = (
            db.query(SimulatedSMS)
            .filter(SimulatedSMS.sms_id == sms_id)
            .with_for_update()
            .first()
        )
        if sms is None:
            raise HTTPException(
                status_code=404,
                detail="SMS message not found.",
            )
        claimed = db.query(SimulatedSMS).filter(
            SimulatedSMS.sms_id == sms_id,
            SimulatedSMS.viewed_at.is_(None),
        ).update({"viewed_at": datetime.now(timezone.utc)}, synchronize_session="fetch")
        if claimed:
            if sms.status not in ("CLICKED", "REPORTED"):
                sms.status = "VIEWED"
            record_behavior_event(
                db=db,
                result_id=sms.result_id,
                event_type="SMS_VIEWED",
            )
        result = db.get(EmployeeSimulationResult, sms.result_id)
        update_employee_outcome(result, sms_viewed=True, sms_delivered=True)
        db.commit()
        return {
            "message": "SMS view recorded successfully.",
            "status": sms.status,
            "viewed_at": sms.viewed_at,
        }
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not record SMS view.",
        )

@router.post("/{sms_id}/click")
def click_sms(
    sms_id: str,
    session: dict = Depends(get_current_sms_session),
    db: Session = Depends(get_db),
):
    sms = session["sms"]
    if sms.sms_id != sms_id:
        raise HTTPException(
            status_code=404,
            detail="SMS message not found.",
        )
    if not sms.training_url:
        raise HTTPException(
            status_code=400,
            detail="No training link available for this SMS.",
        )
    try:
        sms = (
            db.query(SimulatedSMS)
            .filter(SimulatedSMS.sms_id == sms_id)
            .with_for_update()
            .first()
        )
        if sms is None:
            raise HTTPException(
                status_code=404,
                detail="SMS message not found.",
            )
        if not sms.training_url:
            raise HTTPException(
                status_code=400,
                detail="No training link available for this SMS.",
            )
        result = db.get(EmployeeSimulationResult, sms.result_id)
        if claim_behavior_once(db, sms.result_id, "link_clicked", "clicked_at"):
            sms.clicked_at = datetime.now(timezone.utc)
            sms.status = "CLICKED"
            record_behavior_event(
                db=db,
                result_id=sms.result_id,
                event_type="SMS_CLICKED",
            )
        update_employee_outcome(result, sms_delivered=True)
        db.commit()
        return {
            "message": "SMS click recorded successfully.",
            "status": sms.status,
            "clicked_at": sms.clicked_at,
            "training_url": sms.training_url,
        }
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not record SMS click.",
        )

@router.post("/{sms_id}/report")
def report_sms(
    sms_id: str,
    session: dict = Depends(get_current_sms_session),
    db: Session = Depends(get_db),
):
    sms = session["sms"]
    if sms.sms_id != sms_id:
        raise HTTPException(
            status_code=404,
            detail="SMS message not found.",
        )
    try:
        sms = (
            db.query(SimulatedSMS)
            .filter(SimulatedSMS.sms_id == sms_id)
            .with_for_update()
            .first()
        )
        if sms is None:
            raise HTTPException(
                status_code=404,
                detail="SMS message not found.",
            )
        result = db.get(EmployeeSimulationResult, sms.result_id)
        if claim_behavior_once(db, sms.result_id, "reported_phishing", "reported_at"):
            sms.reported_at = datetime.now(timezone.utc)
            sms.status = "REPORTED"
            record_behavior_event(
                db=db,
                result_id=sms.result_id,
                event_type="SMS_REPORTED",
            )
        update_employee_outcome(result, sms_delivered=True)
        db.commit()
        return {
            "message": "SMS report recorded successfully.",
            "status": sms.status,
            "reported_at": sms.reported_at,
        }
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not record SMS report.",
        )

@router.post(
    "/admin/executions/{execution_id}/employees/{result_id}/invitation"
)
def generate_sms_invitation(
    execution_id: str,
    result_id: str,
    admin=Depends(require_admin),
    db: Session = Depends(get_db),
):
    try:
        execution = db.get(SimulationExecution, execution_id)
        if execution is None or execution.channel != "SMS":
            raise HTTPException(
                status_code=404,
                detail="SMS execution not found.",
            )
        result = db.get(EmployeeSimulationResult, result_id)
        if result is None or result.execution_id != execution_id:
            raise HTTPException(
                status_code=404,
                detail="Employee execution result not found.",
            )
        request = db.get(SimulationRequest, execution.request_id)
        if (
            request is None
            or request.status != "APPROVED"
            or not request.authorization_confirmed
        ):
            raise HTTPException(
                status_code=403,
                detail="Simulation is not approved or authorized.",
            )
        if execution.execution_mode not in ("ASSESSMENT", "ADAPTIVE"):
            raise HTTPException(
                status_code=400,
                detail="SMS invitations require ASSESSMENT or ADAPTIVE mode.",
            )
        if result.status not in ("QUEUED", "RUNNING", "COMPLETED"):
            raise HTTPException(
                status_code=400,
                detail="Employee simulation is not eligible for an invitation.",
            )
        sms = (
            db.query(SimulatedSMS)
            .filter(SimulatedSMS.result_id == result_id)
            .first()
        )
        if sms is None:
            raise HTTPException(
                status_code=404,
                detail="SMS message not found for this employee.",
            )
        invitation_token = create_invitation(db, result_id)
        invitation = (
            db.query(SMSInvitation)
            .filter(SMSInvitation.result_id == result_id)
            .first()
        )
        if invitation is None:
            raise HTTPException(
                status_code=500,
                detail="Could not create SMS invitation.",
            )
        expires_at=invitation.expires_at
        db.commit()
        return {
            "invitation_token": invitation_token,
            "expires_at": expires_at,
        }
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not generate SMS invitation.",
        )
