import base64
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Response, HTTPException
from sqlalchemy.orm import Session
from backend.auth.database import get_db
from backend.Executions.outcome_service import update_employee_outcome
from backend.Executions.models import (
    EmailTracking,
    EmployeeSimulationResult,
)
from backend.Executions.event_service import record_behavior_event

router = APIRouter(tags=["Email Tracking"])
PIXEL = base64.b64decode("R0lGODlhAQABAAD/ACwAAAAAAQABAAACADs=")

@router.get("/open/{token}", include_in_schema=False)
def track_email_open(
    token: str,
    db: Session = Depends(get_db),
):
    tracking = db.query(EmailTracking).filter(
        EmailTracking.token == token
    ).first()

    if tracking is None:
        raise HTTPException(
            status_code=404,
            detail="Tracking token not found",
        )

    result = db.get(
        EmployeeSimulationResult,
        tracking.result_id,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Simulation result not found",
        )

    try:
        if not result.email_opened:
            result.email_opened = True
            result.opened_at = datetime.now(timezone.utc)
            record_behavior_event(
                db=db,
                result_id=result.result_id,
                event_type="EMAIL_OPENED",
            )
        update_employee_outcome(result)
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not record email open",
        )

    return Response(
        content=PIXEL,
        media_type="image/gif",
        headers={
            "Cache-Control": "no-store, no-cache, must-revalidate",
            "Pragma": "no-cache",
        },
    )