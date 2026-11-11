from datetime import datetime, timezone
from backend.auth.database import SessionLocal
from backend.Executions.models import (
    SimulationExecution,
    EmployeeSimulationResult,
)
from backend.Jobs.queue import email_queue
from backend.Jobs.email_tasks import run_email_simulation
from backend.Requests.models import RequestEmployee, SimulationRequest
from backend.Jobs.execution_status import refresh_execution_status
from backend.Email.Simulation.Email_Generator import EmailGenerator

def run_simulation_execution(
    execution_id: str,
    scenario: str,
    persuasion_technique: str,
    audience: str = "employees",
    dry_run: bool = True,
):
    """
    Parent RQ job.

    Generates one email per execution, persists it,
    and schedules one individual job per employee.
    """

    db = SessionLocal()
    queued_count = 0
    execution_started = False
    enqueued_results_ids = set()

    try:
        execution = db.get(SimulationExecution, execution_id)
        if execution is None:
            raise ValueError(f"Execution {execution_id} not found")
        if execution.status != "QUEUED":
            raise ValueError(f"Execution {execution_id} is not QUEUED")
        request = db.get(SimulationRequest, execution.request_id)
        if (
            request is None
            or request.status != "APPROVED"
            or not request.authorization_confirmed
        ):
            raise ValueError(
                "Simulation request is not approved or not authorized."
            )

        employees = (
            db.query(RequestEmployee, EmployeeSimulationResult)
            .join(
                EmployeeSimulationResult,
                EmployeeSimulationResult.employee_id == RequestEmployee.id,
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
        execution_started = True

        if not (
            execution.generated_subject
            and execution.generated_body
            and execution.generated_persuasion_technique
        ):
            generator = EmailGenerator()

            generated_email = generator.generate_email(
                scenario=execution.scenario or scenario,
                persuasion_technique=(
                    execution.persuasion_technique or persuasion_technique
                ),
                audience=execution.audience or audience,
            )
            subject = generated_email["subject"]
            body = generated_email["body"]
            generated_technique = generated_email["persuasion_technique"]
            if body.count("[SIMULATION_LINK]") != 1:
                raise ValueError(
                    "Generated email must contain [SIMULATION_LINK] exactly once."
                )
            execution.generated_subject = subject
            execution.generated_body = body
            execution.generated_persuasion_technique = generated_technique
            db.commit()
        if (
            not execution.generated_subject
            or not execution.generated_body
            or not execution.generated_persuasion_technique
        ):
            raise ValueError("Generated campaign email is incomplete.")
        if execution.generated_body.count("[SIMULATION_LINK]") != 1:
            raise ValueError(
                "Stored email must contain [SIMULATION_LINK] exactly once."
            )
        for employee, result in employees:
            email_queue.enqueue(
                run_email_simulation,
                result.result_id,
                employee.email,
                execution.dry_run,
                job_timeout=300,
            )
            enqueued_results_ids.add(result.result_id)
            queued_count += 1

    except Exception as ex:
        db.rollback()

        execution = db.get(SimulationExecution, execution_id)

        if execution is not None:
            if execution_started or execution.status == "QUEUED":
                results = (
                    db.query(EmployeeSimulationResult)
                    .filter(
                        EmployeeSimulationResult.execution_id == execution_id,
                        EmployeeSimulationResult.status == "QUEUED",
                    )
                    .all()
                )

                for result in results:
                    if result.result_id in enqueued_results_ids:
                        continue
                    result.status = "FAILED"
                    result.error_message = (
                        f"Email Job could not be queued: {ex}"
                    )
                    result.completed_at = datetime.now(timezone.utc)

                if execution.status == "QUEUED":
                    execution.status = "FAILED"
                    execution.completed_at = datetime.now(timezone.utc)

                db.commit()

                if execution_started:
                    refresh_execution_status(db, execution_id)

        raise

    finally:
        db.close()

    return {
        "success": True,
        "execution_id": execution_id,
        "scheduled_employees": queued_count,
        "dry_run": execution.dry_run,
    }