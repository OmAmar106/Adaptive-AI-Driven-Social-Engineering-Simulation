from collections import defaultdict
from datetime import datetime, timezone
from backend.auth.database import SessionLocal
from backend.Executions.models import (
    SimulationExecution,
    EmployeeSimulationResult,
    SimulationEmailTemplate,
)
from backend.Jobs.queue import email_queue
from backend.Jobs.email_tasks import run_email_simulation
from backend.Requests.models import RequestEmployee, SimulationRequest
from backend.Jobs.execution_status import refresh_execution_status
from backend.Email.Simulation.Email_Generator import EmailGenerator
from backend.Adaptive.scenario_selector import assign_assessment_scenarios
from backend.Adaptive.ml_scenario_selector import assign_adaptive_ml_scenarios
from backend.Employees.models import CompanyEmployee

def run_simulation_execution(
    execution_id: str,
    scenario: str,
    persuasion_technique: str,
    audience: str = "employees",
    dry_run: bool = True,
):
    """
    Parent RQ job.

    Uses balanced scenario coverage for assessment executions, the saved
    adaptive recommender for adaptive executions, and the saved campaign
    configuration for legacy executions,
    generates one shared email template per scenario group,
    and schedules one individual email job per employee.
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
        employee_records = [employee for employee, result in employees]
        if execution.execution_mode == "ASSESSMENT":
            assignments = assign_assessment_scenarios(employee_records)
        elif execution.execution_mode == "ADAPTIVE":
            for employee in employee_records:
                if not employee.company_employee_id:
                    raise ValueError(
                        f"Employee {employee.id} has no permanent employee identity."
                    )
                permanent_employee = db.get(
                    CompanyEmployee,
                    employee.company_employee_id,
                )
                if (
                    permanent_employee is None
                    or permanent_employee.company_user_id != request.requested_by
                ):
                    raise ValueError(
                        f"Employee identity is invalid for employee {employee.id}."
                    )
            assignments = assign_adaptive_ml_scenarios(
                db=db,
                employees=employee_records,
                current_execution_id=execution_id,
            )
        elif execution.execution_mode=="LEGACY":
            assignments={
                employee.id:{
                    "employee_id":employee.id,
                    "selected_scenario":execution.scenario,
                    "selected_persuasion_technique":execution.persuasion_technique,
                    "selection_reason":"Legacy execution using saved campaign configuration.",
                }
                for employee in employee_records
            }
        else:
            raise ValueError(f"Unsupported execution mode: {execution.execution_mode}")
        scenario_groups = defaultdict(list)

        for employee, result in employees:
            assignment = assignments[employee.id]
            result.selected_scenario = assignment["selected_scenario"]
            result.selected_persuasion_technique = assignment[
                "selected_persuasion_technique"
            ]
            result.selection_reason = assignment["selection_reason"]
            result.persuasion_technique = assignment[
                "selected_persuasion_technique"
            ]
            group_key = (
                assignment["selected_scenario"],
                assignment["selected_persuasion_technique"],
            )
            scenario_groups[group_key].append((employee, result, assignment))

        generator = EmailGenerator()

        for (selected_scenario, technique), group in scenario_groups.items():
            generated_email = generator.generate_email(
                scenario=selected_scenario,
                persuasion_technique=technique,
                audience=execution.audience or audience,
            )
            subject = generated_email["subject"]
            body = generated_email["body"]
            if not subject or not body:
                raise ValueError(
                    f"Generated email is incomplete for scenario: {selected_scenario}"
                )
            if body.count("[SIMULATION_LINK]") != 1:
                raise ValueError(
                    "Generated email must contain [SIMULATION_LINK] exactly once."
                )
            if body.count("{{employee_name}}") != 1:
                raise ValueError(
                    "Generated email must contain {{employee_name}} exactly once."
                )
            generated_technique = generated_email["persuasion_technique"]
            if generated_technique != technique:
                raise ValueError(
                    f"Generated persuasion technique mismatch. "
                    f"Expected {technique}, received {generated_technique}."
                )
            template = SimulationEmailTemplate(
                execution_id=execution_id,
                scenario=selected_scenario,
                persuasion_technique=technique,
                subject=subject,
                body=body,
            )
            db.add(template)
            db.flush()
            for employee, result, employee_assignment in group:
                result.email_template_id = template.template_id
        db.commit()
        for employee, result in employees:
            if not result.email_template_id:
                raise ValueError(
                    f"No email template assigned to result {result.result_id}."
                )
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
        "assessment_mode": execution.assessment_mode,
        "execution_mode": execution.execution_mode,
    }
