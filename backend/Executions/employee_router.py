from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.auth.database import get_db
from backend.Executions.models import (EmailTracking, EmployeeSimulationResult, EmployeeBehaviorEvent)
from backend.Executions.event_service import record_behavior_event
from backend.Executions.outcome_service import update_employee_outcome

router = APIRouter(prefix="/employee", tags=["Employee"])

@router.post("/report/{token}")
def report_phishing(
    token: str,
    db: Session = Depends(get_db),
):
    tracking = (
        db.query(EmailTracking)
        .filter(EmailTracking.token == token)
        .with_for_update()
        .first()
    )
    if tracking is None:
        raise HTTPException(
            status_code=404,
            detail="Invalid or expired reporting link.",
        )
    result = db.get(
        EmployeeSimulationResult,
        tracking.result_id,
    )
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Simulation result not found.",
        )
    try:
        if not result.reported_phishing:
            result.reported_phishing = True
            result.reported_at = datetime.now(timezone.utc)
            record_behavior_event(
                db=db,
                result_id=result.result_id,
                event_type="PHISHING_REPORTED",
            )
        update_employee_outcome(result)
        db.commit()
        return {
            "success": True,
            "message": "Phishing report recorded successfully.",
            "outcome": result.outcome,
        }
    
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not record phishing report.",
        )


@router.post("/training/{token}")
def record_training_view(
    token: str,
    db: Session = Depends(get_db),
):
    tracking = (
        db.query(EmailTracking)
        .filter(EmailTracking.token == token)
        .with_for_update()
        .first()
    )

    if tracking is None:
        raise HTTPException(
            status_code=404,
            detail="Invalid or expired training link.",
        )

    result = db.get(
        EmployeeSimulationResult,
        tracking.result_id,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Simulation result not found.",
        )

    try:
        existing_event = (
            db.query(EmployeeBehaviorEvent)
            .filter(
                EmployeeBehaviorEvent.result_id == result.result_id,
                EmployeeBehaviorEvent.event_type == "TRAINING_VIEWED",
            )
            .first()
        )

        if existing_event is None:
            record_behavior_event(
                db=db,
                result_id=result.result_id,
                event_type="TRAINING_VIEWED",
            )

        db.commit()

        return {
            "success": True,
            "message": "Training interaction recorded successfully.",
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not record training interaction.",
        )

@router.post("/submit/{token}")
def record_simulated_submission(
    token: str,
    db: Session = Depends(get_db),
):
    tracking = (
        db.query(EmailTracking)
        .filter(EmailTracking.token == token)
        .with_for_update()
        .first()
    )

    if tracking is None:
        raise HTTPException(
            status_code=404,
            detail="Invalid or expired submission link.",
        )

    result = db.get(
        EmployeeSimulationResult,
        tracking.result_id,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Simulation result not found.",
        )

    try:
        if not result.simulated_data_submitted:
            result.simulated_data_submitted = True

            record_behavior_event(
                db=db,
                result_id=result.result_id,
                event_type="SIMULATED_DATA_SUBMITTED",
            )

        update_employee_outcome(result)
        db.commit()

        return {
            "success": True,
            "message": "Simulated submission recorded successfully.",
            "outcome": result.outcome,
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not record simulated submission.",
        )
