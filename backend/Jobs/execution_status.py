from datetime import datetime, timezone
from sqlalchemy import func
from backend.Executions.models import (
    SimulationExecution,
    EmployeeSimulationResult,
)

def refresh_execution_status(db, execution_id: str):
    """
    Recalculates execution counters using employee result records.
    An execution is complete when every employee job
    has reached COMPLETED or FAILED.
    """
    execution = db.get(SimulationExecution, execution_id)
    if execution is None:
        return

    if execution.status in ("COMPLETED","FAILED"):
        return

    counts = (
        db.query(
            EmployeeSimulationResult.status,
            func.count(EmployeeSimulationResult.result_id),
        )
        .filter(
            EmployeeSimulationResult.execution_id == execution_id
        )
        .group_by(EmployeeSimulationResult.status)
        .all()
    )

    status_counts = dict(counts)
    completed = status_counts.get("COMPLETED", 0)
    failed = status_counts.get("FAILED", 0)
    execution.completed_count = completed
    execution.failed_count = failed
    terminal_count = completed + failed

    if terminal_count == execution.total_employees:
        if failed == 0:
            execution.status = "COMPLETED"
        else:
            execution.status = "FAILED"
        execution.completed_at = datetime.now(timezone.utc)

    db.commit()
