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
            assessment_mode=(payload.execution_mode == "ASSESSMENT"),
            channel=payload.channel,
            execution_mode=payload.execution_mode,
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

    if execution.status != "FAILED":
        raise HTTPException(
            status_code=409,
            detail="Only failed executions can be retried.",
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
        )
    ).all()

    if not rows:
        raise HTTPException(
            status_code=409,
            detail="No employee results found for retry.",
        )
    is_assessment = execution.assessment_mode

    if is_assessment:
        from backend.Executions.models import SimulationEmailTemplate

        templates = (
            db.query(SimulationEmailTemplate)
            .filter(
                SimulationEmailTemplate.execution_id == execution_id
            )
            .all()
        )

        failed_rows = [
            (result, email)
            for result, email in rows
            if result.status == "FAILED"
        ]

        if not failed_rows:
            raise HTTPException(
                status_code=409,
                detail="No failed employee results found for retry.",
            )
        if not templates:
            if any(
                result.email_template_id
                for result, _ in rows
            ):
                raise HTTPException(
                    status_code=409,
                    detail="Assessment template assignments are inconsistent.",
                )
            if any(result.status != "FAILED" for result, _ in rows):
                raise HTTPException(
                    status_code=409,
                    detail=(
                        "Assessment templates cannot be regenerated because "
                        "not all employee results have failed."
                    ),
                )

            for result, _ in rows:
                if result.status == "FAILED":
                    result.status = "QUEUED"
                    result.error_message = None
                    result.completed_at = None
                    result.email_delivered = None

            execution.status = "QUEUED"
            execution.completed_at = None
            execution.completed_count = 0
            execution.failed_count = 0

            db.commit()

            try:
                job = simulation_queue.enqueue(
                    run_simulation_execution,
                    execution.execution_id,
                    execution.scenario,
                    execution.persuasion_technique,
                    execution.audience,
                    execution.dry_run,
                    job_timeout=300,
                )
                execution.rq_job_id = job.id
                db.commit()

            except Exception as exc:
                db.rollback()
                current_execution = db.get(
                    SimulationExecution,
                    execution_id,
                )
                if current_execution:
                    current_execution.status = "FAILED"
                    current_execution.completed_at = datetime.now(
                        timezone.utc
                    )
                    for result, _ in rows:
                        current_result = db.get(
                            EmployeeSimulationResult,
                            result.result_id,
                        )
                        if current_result and current_result.status == "QUEUED":
                            current_result.status = "FAILED"
                            current_result.error_message = (
                                f"Could not requeue assessment: {exc}"
                            )
                            current_result.completed_at = datetime.now(
                                timezone.utc
                            )
                    db.commit()

                raise HTTPException(
                    status_code=503,
                    detail="Could not requeue assessment execution.",
                )
            return {
                "success": True,
                "execution_id": execution_id,
                "scheduled_employees": len(rows),
                "dry_run": execution.dry_run,
                "message": "Assessment generation has been requeued.",
            }

        template_ids = {
            template.template_id for template in templates
        }
        for result, _ in failed_rows:
            if (
                not result.email_template_id
                or result.email_template_id not in template_ids
            ):
                raise HTTPException(
                    status_code=409,
                    detail="A failed employee has no valid assessment template.",
                )
        retry_rows = failed_rows
    else:
        retry_rows = [
            (result, email)
            for result, email in rows
            if result.status == "FAILED"
        ]

        if not retry_rows:
            raise HTTPException(
                status_code=409,
                detail="No failed employee results found for retry.",
            )
    for result, _ in retry_rows:
        result.status = "ENQUEUED"
        result.error_message = None
        result.completed_at = None
        result.email_delivered = None

    execution.status = "RUNNING"
    execution.completed_at = None
    db.commit()

    scheduled = 0

    try:
        for result, email in retry_rows:
            email_queue.enqueue(
                run_email_simulation,
                result.result_id,
                email,
                execution.dry_run,
                job_timeout=300,
            )
            scheduled += 1

    except Exception as exc:
        db.rollback()

        for result, _ in retry_rows[scheduled:]:
            current = db.get(
                EmployeeSimulationResult,
                result.result_id,
            )
            if current and current.status == "ENQUEUED":
                current.status = "FAILED"
                current.error_message = (
                    f"Could not enqueue retry job: {exc}"
                )
                current.completed_at = datetime.now(timezone.utc)

        db.commit()
        refresh_execution_status(db, execution_id)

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
        "message": "Failed employee jobs have been re-enqueued.",
    }
