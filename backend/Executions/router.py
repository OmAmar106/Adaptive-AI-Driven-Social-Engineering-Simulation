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
from backend.Jobs.sms_tasks import run_sms_simulation
from backend.Jobs.execution_status import refresh_execution_status
from backend.Executions.event_schemas import BehaviorEventResponse
from backend.Adaptive.scenario_selector import choose_assessment_channel
from backend.SMS.models import SimulatedSMS
from backend.TextBee.client import normalize_phone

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

    if payload.channel == "SMS":
        try:
            for employee in employees:
                normalize_phone(employee.phone or "")
        except ValueError as exc:
            raise HTTPException(
                status_code=400,
                detail="Every employee must have a valid phone number for an SMS execution.",
            ) from exc

    try:
        execution_mode = "ASSESSMENT"
        if payload.channel == "AUTO":
            channel, channel_reason = choose_assessment_channel(employees)
        else:
            channel = payload.channel
            channel_reason = f"Administrator selected {channel.lower()} delivery."
        scenario = "Model-selected employee assessment"
        persuasion_technique = "model_selected"
        execution = SimulationExecution(
            request_id=request_id,
            status="QUEUED",
            assessment_mode=True,
            channel=channel,
            channel_selection_reason=channel_reason,
            execution_mode=execution_mode,
            total_employees=len(employees),
            completed_count=0,
            failed_count=0,
            scenario=scenario,
            persuasion_technique=persuasion_technique,
            audience="employees",
            dry_run=False,
        )

        db.add(execution)
        db.flush()

        results = [
            EmployeeSimulationResult(
                execution_id=execution.execution_id,
                employee_id=employee.id,
                status="QUEUED",
                outcome="PENDING",
                persuasion_technique=persuasion_technique,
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
            scenario,
            persuasion_technique,
            "employees",
            False,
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
    rows = db.execute(
        select(EmployeeSimulationResult, RequestEmployee, SimulatedSMS)
        .join(
            RequestEmployee,
            RequestEmployee.id == EmployeeSimulationResult.employee_id,
        )
        .outerjoin(
            SimulatedSMS,
            SimulatedSMS.result_id == EmployeeSimulationResult.result_id,
        )
        .where(EmployeeSimulationResult.execution_id == execution_id)
    ).all()
    response = []
    for result, employee, sms in rows:
        if execution.channel == "SMS":
            delivery_status = sms.status if sms else (
                "FAILED" if result.status == "FAILED" else "PENDING"
            )
        elif result.email_delivered is True:
            delivery_status = "DELIVERED"
        elif result.email_delivered is False or result.status == "FAILED":
            delivery_status = "FAILED"
        elif execution.dry_run and result.status == "COMPLETED":
            delivery_status = "GENERATED"
        else:
            delivery_status = "PENDING"
        response.append({
            "result_id": result.result_id,
            "employee_id": employee.employee_id,
            "employee_name": employee.name,
            "employee_email": employee.email,
            "employee_phone": employee.phone,
            "dry_run": bool(execution.dry_run),
            "status": result.status,
            "delivery_status": delivery_status,
            "email_delivered": result.email_delivered,
            "email_image_loaded_at": result.email_image_loaded_at,
            "email_opened": result.email_opened,
            "email_replied": result.email_replied,
            "link_clicked": result.link_clicked,
            "simulated_data_submitted": result.simulated_data_submitted,
            "reported_phishing": result.reported_phishing,
            "outcome": result.outcome,
            "persuasion_technique": result.persuasion_technique,
            "selected_scenario": result.selected_scenario,
            "selected_persuasion_technique": result.selected_persuasion_technique,
            "selection_reason": result.selection_reason,
            "error_message": result.error_message,
            "clicked_at": result.clicked_at,
            "reported_at": result.reported_at,
            "completed_at": result.completed_at,
            "replied_at": result.replied_at,
        })
    return response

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
        select(EmployeeSimulationResult, RequestEmployee)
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
    is_assessment = execution.assessment_mode and execution.channel == "EMAIL"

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
            (result, employee)
            for result, employee in rows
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
            (result, employee)
            for result, employee in rows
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
        for result, employee in retry_rows:
            if execution.channel == "SMS":
                if not employee.phone:
                    raise ValueError(
                        f"Employee {employee.employee_id} has no phone number."
                    )
                task = run_sms_simulation
                recipient = employee.phone
            else:
                task = run_email_simulation
                recipient = employee.email
            email_queue.enqueue(
                task,
                result.result_id,
                recipient,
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
