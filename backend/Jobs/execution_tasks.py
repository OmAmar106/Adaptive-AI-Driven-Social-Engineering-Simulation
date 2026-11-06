from datetime import datetime, timezone
from backend.auth.database import SessionLocal
from backend.Executions.models import (
    SimulationExecution,
    EmployeeSimulationResult,
)
from backend.Jobs.queue import email_queue
from backend.Jobs.email_tasks import run_email_simulation
from backend.Requests.models import RequestEmployee, SimulationRequest

def run_simulation_execution(
    execution_id: str,
    scenario: str,
    persuasion_technique: str,
    audience: str = "employees",
    dry_run: bool = True,
):
    """
    Parent RQ job.
    Schedules one individual email job for each employee.
    It does not send emails itself.
    """
    db = SessionLocal()
    queued_count=0
    execution_started=False

    try:
        execution = db.get(SimulationExecution, execution_id)
        if execution is None:
            raise ValueError(
                f"Execution {execution_id} not found"
            )
        if execution.status != "QUEUED":
            raise ValueError(
                f"Execution {execution_id} is not QUEUED"
            )
        request=db.get(SimulationRequest,execution.request_id)
        if(request is None or request.status!="APPROVED" or not request.authorization_confirmed):
            raise ValueError("Simulation request is not approved or not authorized.")
        employees = (
            db.query(
                RequestEmployee,
                EmployeeSimulationResult,
            )
            .join(
                EmployeeSimulationResult,
                EmployeeSimulationResult.employee_id
                == RequestEmployee.id,
            )
            .filter(
                RequestEmployee.request_id == execution.request_id,
                EmployeeSimulationResult.execution_id == execution_id,
                EmployeeSimulationResult.status == "QUEUED",
            )
            .all()
        )

        if len(employees) != execution.total_employees:
            raise ValueError(
                "Employee result records do not match the execution's "
                "expected employee count."
            )

        execution.status = "RUNNING"
        execution.started_at = datetime.now(timezone.utc)
        db.commit()
        execution_started=True  

        for employee, result in employees:
            email_queue.enqueue(
                run_email_simulation,
                result.result_id,
                employee.email,
                scenario,
                persuasion_technique,
                audience,
                dry_run,
                job_timeout=300,
            )

            queued_count += 1

        return {
            "success": True,
            "execution_id": execution_id,
            "scheduled_employees": queued_count,
            "dry_run":dry_run,
        }

    except Exception:
        db.rollback()
        execution = db.get(SimulationExecution, execution_id)
        if execution is not None and queued_count==0:
            if execution.status=="QUEUED" or (execution_started and execution.status=="RUNNING"):
                execution.status="FAILED"
                execution.completed_at=datetime.now(timezone.utc)
                db.commit()
        raise

    finally:
        db.close()