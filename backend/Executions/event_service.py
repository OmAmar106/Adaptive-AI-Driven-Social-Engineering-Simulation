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