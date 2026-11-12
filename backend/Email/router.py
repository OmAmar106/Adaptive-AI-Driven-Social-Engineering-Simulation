from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from backend.auth.database import get_db
from backend.Executions.models import EmailTracking,EmployeeSimulationResult
from backend.Executions.event_service import record_behavior_event
from backend.Executions.outcome_service import update_employee_outcome
from datetime import datetime,timezone

router = APIRouter(tags=["Tracking"])


@router.get("/track/{token}", include_in_schema=False)
def track_email(token: str, db: Session = Depends(get_db)):
    tracking = (
        db.query(EmailTracking)
        .filter(EmailTracking.token == token)
        .with_for_update()
        .first()
    )
    if tracking is None:
        raise HTTPException(
            status_code=404,
            detail="Tracking link not found"
        )
    result = db.get(EmployeeSimulationResult, tracking.result_id)
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Simulation result not found"
        )
    try:
        tracking.count += 1
        if not result.link_clicked:
            result.link_clicked = True
            result.clicked_at = datetime.now(timezone.utc)
            record_behavior_event(
                db=db,
                result_id=result.result_id,
                event_type="LINK_CLICKED",
            )
        update_employee_outcome(result)
        db.commit()
        return {"message": "Tracking recorded successfully"}
    
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not record the click"
        )