from datetime import datetime, timezone
from sqlalchemy.orm import Session
from backend.Executions.models import (EmployeeBehaviorEvent,EmployeeSimulationResult,)

def record_behavior_event(
    db: Session,
    result_id: str,
    event_type: str,
    event_metadata: dict | None = None,
):
    result = db.get(EmployeeSimulationResult, result_id)
    if result is None:
        raise ValueError("Simulation result not found")
    event = EmployeeBehaviorEvent(
        result_id=result_id,
        event_type=event_type,
        occurred_at=datetime.now(timezone.utc),
        event_metadata=event_metadata,
    )
    db.add(event)
    return event


def claim_behavior_once(
    db: Session,
    result_id: str,
    flag: str,
    timestamp_field: str | None,
) -> bool:
    """Atomically claim a first interaction before adding its event.

    A conditional UPDATE serializes competing writers on SQLite and works on
    databases where SELECT FOR UPDATE is available. Callers commit the flag and
    event in the same transaction.
    """
    allowed = {
        ("email_opened", "opened_at"),
        ("link_clicked", "clicked_at"),
        ("reported_phishing", "reported_at"),
        ("simulated_data_submitted", None),
        ("email_replied", "replied_at"),
    }
    if (flag, timestamp_field) not in allowed:
        raise ValueError("Unsupported behavior claim")
    updated = (
        db.query(EmployeeSimulationResult)
        .filter(
            EmployeeSimulationResult.result_id == result_id,
            getattr(EmployeeSimulationResult, flag).is_(False),
        )
        .update(
            {flag: True, **({timestamp_field: datetime.now(timezone.utc)} if timestamp_field else {})},
            synchronize_session="fetch",
        )
    )
    return updated == 1
