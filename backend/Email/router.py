from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from backend.auth.database import get_db
from backend.Executions.models import EmailTracking,EmployeeSimulationResult
from backend.Executions.event_service import claim_behavior_once, record_behavior_event
from backend.Executions.outcome_service import update_employee_outcome
from backend.Executions.training_page import get_exercise, training_page
from backend.Requests.models import RequestEmployee

router = APIRouter(tags=["Tracking"])


@router.get("/track/{token}", include_in_schema=False)
def track_email(token: str, request: Request, db: Session = Depends(get_db)):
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
        accept = request.headers.get("accept", "")
        if "application/json" in accept and "text/html" not in accept:
            response = {"message": "Tracking recorded successfully"}
        else:
            employee = db.get(RequestEmployee, result.employee_id)
            response = training_page(get_exercise(result), token, employee.name if employee else "")
        tracking.count += 1
        if claim_behavior_once(db, result.result_id, "link_clicked", "clicked_at"):
            record_behavior_event(
                db=db,
                result_id=result.result_id,
                event_type="LINK_CLICKED",
            )
        update_employee_outcome(result)
        db.commit()
        return response
    
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not record the click"
        )
