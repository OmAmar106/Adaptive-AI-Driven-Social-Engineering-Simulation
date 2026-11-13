from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from backend.auth.database import get_db
from backend.auth.router import require_admin
from backend.Requests.models import SimulationRequest, RequestEmployee
from backend.Executions.models import (
    SimulationExecution,
    EmployeeSimulationResult,
    EmployeeBehaviorEvent,
)
from backend.Executions.schemas import (
    ExecutionLaunchRequest,
    ExecutionResponse,
    ExecutionListResponse,
    EmployeeResultResponse,
)
from backend.Jobs.queue import simulation_queue,email_queue
from backend.Jobs.execution_tasks import run_simulation_execution
from backend.Jobs.email_tasks import run_email_simulation
from backend.Jobs.execution_status import refresh_execution_status
from backend.Executions.event_schemas import BehaviorEventResponse

router = APIRouter(prefix="/executions", tags=["Executions"])

@router.post(
    "/{request_id}/launch",
    response_model=ExecutionResponse,
    status_code=status.HTTP_201_CREATED,
)
def launch_simulation(
    request_id: str,
    payload: ExecutionLaunchRequest,
    admin=Depends(require_admin),
    db: Session = Depends(get_db),
):
    simulation_request = db.get(SimulationRequest, request_id)

    if simulation_request is None:
        raise HTTPException(
            status_code=404,
            detail="Simulation request not found.",
        )

    if simulation_request.status != "APPROVED":
        raise HTTPException(
            status_code=409,
            detail="Only approved simulation requests can be launched.",
        )

    if not simulation_request.authorization_confirmed:
        raise HTTPException(
            status_code=403,
            detail="Authorization confirmation is required.",
        )

    active_execution = db.scalar(
        select(SimulationExecution).where(
            SimulationExecution.request_id == request_id,
            SimulationExecution.status.in_(["QUEUED", "RUNNING"]),
        )
    )

    if active_execution:
        raise HTTPException(
            status_code=409,
            detail="An execution is already active for this request.",
        )

    employees = db.scalars(
        select(RequestEmployee).where(
            RequestEmployee.request_id == request_id
        )
    ).all()

    if not employees:
        raise HTTPException(
            status_code=400,
            detail="No employees found for this simulation request.",
        )

    if len(employees) != simulation_request.employee_count:
        raise HTTPException(
            status_code=409,
            detail="Employee count does not match the submitted request.",
        )

    try:
        execution = SimulationExecution(
            request_id=request_id,
            status="QUEUED",
            total_employees=len(employees),
            completed_count=0,
            failed_count=0,
            scenario=payload.scenario,
            persuasion_technique=payload.persuasion_technique,
            audience=payload.audience,
            dry_run=payload.dry_run,
        )

        db.add(execution)
        db.flush()

        results = [
            EmployeeSimulationResult(
                execution_id=execution.execution_id,
                employee_id=employee.id,
                status="QUEUED",
                outcome="PENDING",
                persuasion_technique=payload.persuasion_technique,
            )
            for employee in employees
        ]

        db.add_all(results)
        db.commit()
        db.refresh(execution)

    except Exception:
        db.rollback()
        # print(f"ERROR creating simulation execution records: {exc!r}")
        raise HTTPException(
            status_code=500,
            detail="Could not create simulation execution records.",
        )

    try:
        job = simulation_queue.enqueue(
            run_simulation_execution,
            execution.execution_id,
            payload.scenario,
            payload.persuasion_technique,
            payload.audience,
            payload.dry_run,
            job_timeout=300,
        )
        execution.rq_job_id = job.id
        db.commit()
        db.refresh(execution)

    except Exception:
        db.rollback()
        failed_execution = db.get(
            SimulationExecution,
            execution.execution_id,
        )

        if failed_execution:
            failed_execution.status = "FAILED"
            failed_execution.completed_at = datetime.now(timezone.utc)
            db.commit()

        raise HTTPException(
            status_code=503,
            detail=(
                "Execution records were created, but the background "
                "job could not be queued. Check the execution status."
            ),
        )
    return execution

@router.get(
    "/",
    response_model=ExecutionListResponse,
)
def get_all_executions(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    execution_status: str | None = Query(default=None, alias="status"),
    request_id: str | None = Query(default=None),
    admin=Depends(require_admin),
    db: Session = Depends(get_db),
):
    allowed_statuses = {"QUEUED", "RUNNING", "COMPLETED", "FAILED"}
    filters = []
    if execution_status:
        execution_status = execution_status.upper()
        if execution_status not in allowed_statuses:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid status. Allowed values: {sorted(allowed_statuses)}",
            )
        filters.append(
            SimulationExecution.status == execution_status
        )
    if request_id:
        filters.append(
            SimulationExecution.request_id == request_id
        )
    total = db.scalar(
        select(func.count(SimulationExecution.execution_id))
        .where(*filters)
    ) or 0
    executions = db.scalars(
        select(SimulationExecution)
        .where(*filters)
        .order_by(SimulationExecution.created_at.desc())
        .offset(skip)
        .limit(limit)
    ).all()
    return {
        "total": total,
        "executions": executions,
    }

@router.get(
    "/{execution_id}",
    response_model=ExecutionResponse,
)
def get_execution(
    execution_id: str,
    admin=Depends(require_admin),
    db: Session = Depends(get_db),
):
    execution = db.get(SimulationExecution, execution_id)
    if execution is None:
        raise HTTPException(
            status_code=404,
            detail="Execution not found.",
        )
    return execution

@router.get(
    "/{execution_id}/employees",
    response_model=list[EmployeeResultResponse],
)
def get_employee_results(
    execution_id: str,
    admin=Depends(require_admin),
    db: Session = Depends(get_db),
):
    execution = db.get(SimulationExecution, execution_id)
    if execution is None:
        raise HTTPException(
            status_code=404,
            detail="Execution not found.",
        )
    results = db.scalars(
        select(EmployeeSimulationResult).where(
            EmployeeSimulationResult.execution_id == execution_id
        )
    ).all()
    return results

@router.get(
    "/{execution_id}/events",
    response_model=list[BehaviorEventResponse],
)
def get_execution_events(
    execution_id: str,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    admin=Depends(require_admin),
    db: Session = Depends(get_db),
):
    execution = db.get(SimulationExecution, execution_id)

    if execution is None:
        raise HTTPException(
            status_code=404,
            detail="Execution not found.",
        )

    events = db.scalars(
        select(EmployeeBehaviorEvent)
        .join(
            EmployeeSimulationResult,
            EmployeeSimulationResult.result_id
            == EmployeeBehaviorEvent.result_id,
        )
        .where(
            EmployeeSimulationResult.execution_id == execution_id
        )
        .order_by(EmployeeBehaviorEvent.occurred_at.desc())
        .offset(skip)
        .limit(limit)
    ).all()

    return events

@router.get(
    "/{execution_id}/employees/{result_id}/events",
    response_model=list[BehaviorEventResponse],
)
def get_employee_events(
    execution_id: str,
    result_id: str,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    admin=Depends(require_admin),
    db: Session = Depends(get_db),
):
    result = db.scalar(
        select(EmployeeSimulationResult).where(
            EmployeeSimulationResult.result_id == result_id,
            EmployeeSimulationResult.execution_id == execution_id,
        )
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Employee simulation result not found.",
        )

    events = db.scalars(
        select(EmployeeBehaviorEvent)
        .where(EmployeeBehaviorEvent.result_id == result_id)
        .order_by(EmployeeBehaviorEvent.occurred_at.desc())
        .offset(skip)
        .limit(limit)
    ).all()

    return events

@router.post("/{execution_id}/retry")
def retry_execution(
    execution_id: str,
    admin=Depends(require_admin),
    db: Session = Depends(get_db),
):
    execution = db.get(SimulationExecution, execution_id)

    if execution is None:
        raise HTTPException(
            status_code=404,
            detail="Execution not found.",
        )

    if execution.status == "COMPLETED":
        raise HTTPException(
            status_code=409,
            detail="This execution is already finished.",
        )

    simulation_request = db.get(
        SimulationRequest,
        execution.request_id,
    )

    if (
        simulation_request is None
        or simulation_request.status != "APPROVED"
        or not simulation_request.authorization_confirmed
    ):
        raise HTTPException(
            status_code=403,
            detail="Request is not approved or authorized.",
        )

    if (
        not execution.scenario
        or not execution.persuasion_technique
        or not execution.audience
        or execution.dry_run is None
    ):
        raise HTTPException(
            status_code=409,
            detail="Saved execution configuration is incomplete.",
        )

    # Select existing employee results and their email addresses.
    rows = db.execute(
        select(
            EmployeeSimulationResult,
            RequestEmployee.email,
        )
        .join(
            RequestEmployee,
            RequestEmployee.id
            == EmployeeSimulationResult.employee_id,
        )
        .where(
            EmployeeSimulationResult.execution_id == execution_id,
            EmployeeSimulationResult.status.in_(["QUEUED", "FAILED"]),
        )
    ).all()

    if not rows:
        raise HTTPException(
            status_code=409,
            detail="No eligible employee results found for retry.",
        )

    for result, email in rows:
        result.status = "ENQUEUED"
        result.error_message = None
        result.completed_at = None
        result.email_delivered = None

    execution.status = "RUNNING"
    execution.completed_at = None
    db.commit()

    scheduled = 0

    try:
        for result, email in rows:
            email_queue.enqueue(
                run_email_simulation,
                result.result_id,
                email,
                execution.dry_run,
                job_timeout=300,
            )
            scheduled += 1

    except Exception as exc:
        # Restore jobs that were not successfully queued.
        db.rollback()

        for result, email in rows[scheduled:]:
            current = db.get(
                EmployeeSimulationResult,
                result.result_id,
            )
            if current and current.status == "ENQUEUED":
                current.status = "QUEUED"

        db.commit()

        raise HTTPException(
            status_code=503,
            detail=(
                f"Could not enqueue all jobs. "
                f"Successfully scheduled: {scheduled}. "
                f"Error: {str(exc)}"
            ),
        )

    return {
        "success": True,
        "execution_id": execution_id,
        "scheduled_employees": scheduled,
        "dry_run": execution.dry_run,
        "message": "Existing employee jobs have been re-enqueued.",
    }
