from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Form, HTTPException, Query, Request
from sqlalchemy.orm import Session
from backend.auth.database import get_db
from backend.Executions.models import (EmailTracking, EmployeeSimulationResult, EmployeeBehaviorEvent)
from backend.Executions.event_service import claim_behavior_once, record_behavior_event
from backend.Executions.outcome_service import update_employee_outcome
from backend.Executions.training_page import get_exercise, training_page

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
        if claim_behavior_once(db, result.result_id, "reported_phishing", "reported_at"):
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
    answer: int | None = Query(default=None, ge=0, le=1),
    choice: int | None = Form(default=None, ge=0, le=1),
):
    if choice is not None:
        if answer is not None:
            raise HTTPException(400, "Submit one response.")
        answer = choice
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
            existing_event = record_behavior_event(
                db=db,
                result_id=result.result_id,
                event_type="TRAINING_VIEWED",
            )

        if answer is not None:
            if existing_event.event_metadata is None:
                existing_event.event_metadata = {"answer": answer}
            response = training_page(get_exercise(result), token, answer=answer)

        db.commit()

        if answer is not None:
            return response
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
async def record_simulated_submission(
    token: str,
    request: Request,
    db: Session = Depends(get_db),
):
    if await request.body():
        raise HTTPException(400, "Do not submit values. This endpoint records an event only.")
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
        if claim_behavior_once(db, result.result_id, "simulated_data_submitted", None):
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
