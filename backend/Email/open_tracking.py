import base64
from datetime import datetime, timezone
from pathlib import Path
from fastapi import APIRouter, Depends, Response, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from backend.auth.database import get_db
from backend.Executions.outcome_service import update_employee_outcome
from backend.Executions.models import (
    EmailTracking,
    EmployeeSimulationResult,
    SimulationExecution,
)
from backend.Executions.event_service import claim_behavior_once, record_behavior_event
from backend.Executions.training_page import exercise_html

router = APIRouter(tags=["Email Tracking"])
PIXEL = base64.b64decode("R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7")
FOOTER_IMAGE = Path(__file__).with_name("training_footer.png").read_bytes()


@router.get("/open/{token}/image.png", include_in_schema=False)
def email_footer_image(token: str, request: Request, db: Session = Depends(get_db)):
    """Record a first image fetch separately from any confirmed email open."""
    response = Response(
        content=FOOTER_IMAGE,
        media_type="image/png",
        headers={"Cache-Control": "private, no-store"},
    )
    purpose = request.headers.get("sec-purpose", "") + " " + request.headers.get("purpose", "")
    if "prefetch" in purpose.lower():
        return response

    result = delivered_email(token, db)
    if result is None:
        return response

    claimed = (
        db.query(EmployeeSimulationResult)
        .filter(
            EmployeeSimulationResult.result_id == result.result_id,
            EmployeeSimulationResult.email_image_loaded_at.is_(None),
        )
        .update({"email_image_loaded_at": datetime.now(timezone.utc)})
    )
    if claimed:
        record_behavior_event(db, result.result_id, "EMAIL_IMAGE_LOADED")
        db.commit()
    return response


@router.get("/open/{token}", include_in_schema=False)
def legacy_open_image(token: str, db: Session = Depends(get_db)):
    """Serve images in previously sent emails without counting automatic fetches."""
    if db.get(EmailTracking, token) is None:
        raise HTTPException(404, "Tracking token not found")
    return Response(
        content=PIXEL,
        media_type="image/gif",
        headers={"Cache-Control": "no-store"},
    )


def delivered_email(token: str, db: Session) -> EmployeeSimulationResult | None:
    return (
        db.query(EmployeeSimulationResult)
        .join(EmailTracking, EmailTracking.result_id == EmployeeSimulationResult.result_id)
        .join(SimulationExecution, SimulationExecution.execution_id == EmployeeSimulationResult.execution_id)
        .filter(
            EmailTracking.token == token,
            SimulationExecution.channel == "EMAIL",
            SimulationExecution.dry_run.is_(False),
            EmployeeSimulationResult.email_delivered.is_(True),
        )
        .first()
    )


def confirmation_result(token: str, db: Session) -> EmployeeSimulationResult:
    result = delivered_email(token, db)
    if result is None:
        raise HTTPException(404, "Email confirmation unavailable")
    return result


@router.get("/open/{token}/confirm", include_in_schema=False)
def show_confirmation(token: str, db: Session = Depends(get_db)) -> HTMLResponse:
    confirmation_result(token, db)
    return exercise_html(
        "Confirm email open",
        '<p>Press the button to record that you opened this training email.</p>'
        '<form method="post"><button type="submit">Confirm email open</button></form>',
    )


@router.post("/open/{token}/confirm", include_in_schema=False)
def confirm_email_open(token: str, db: Session = Depends(get_db)) -> HTMLResponse:
    result = confirmation_result(token, db)

    try:
        if claim_behavior_once(db, result.result_id, "email_opened", "opened_at"):
            record_behavior_event(
                db=db,
                result_id=result.result_id,
                event_type="EMAIL_OPENED",
                event_metadata={"detection": "explicit_confirmation"},
            )
        update_employee_outcome(result)
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not record email open",
        )

    return exercise_html("Email open confirmed", "<p>Thank you. You can close this page.</p>")
