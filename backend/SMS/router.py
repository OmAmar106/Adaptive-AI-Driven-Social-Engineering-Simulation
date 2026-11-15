from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from backend.auth.database import get_db
from backend.SMS.session_service import exchange_invitation_for_session

router = APIRouter(prefix="/sms", tags=["SMS"])

class SMSInvitationExchangeRequest(BaseModel):
    invitation_token: str = Field(min_length=20, max_length=200)

class SMSInvitationExchangeResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 1800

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