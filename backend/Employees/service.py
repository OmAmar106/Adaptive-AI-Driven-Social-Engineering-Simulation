from sqlalchemy import func
from sqlalchemy.orm import Session
from backend.Employees.models import CompanyEmployee
from backend.Requests.models import RequestEmployee
from backend.Executions.models import (EmployeeSimulationResult, SimulationExecution, EmployeeBehaviorEvent,)

def list_company_employees(
    db: Session,
    company_user_id: str,
    skip: int = 0,
    limit: int = 20,
):
    query = (
        db.query(
            CompanyEmployee.employee_id,
            CompanyEmployee.name,
            CompanyEmployee.normalized_email.label("email"),
            func.count(
                EmployeeSimulationResult.result_id
            ).label("total_simulations"),
        )
        .outerjoin(
            RequestEmployee,
            RequestEmployee.company_employee_id
            == CompanyEmployee.employee_id,
        )
        .outerjoin(
            SimulationExecution,
            SimulationExecution.request_id
            == RequestEmployee.request_id,
        )
        .outerjoin(
             EmployeeSimulationResult,
            (
                (EmployeeSimulationResult.execution_id
                == SimulationExecution.execution_id)
                &
                (EmployeeSimulationResult.employee_id
                == RequestEmployee.id)
                &
                (SimulationExecution.dry_run.is_(False))
            ),
        )
        .filter(
            CompanyEmployee.company_user_id == company_user_id
        )
        .group_by(
            CompanyEmployee.employee_id,
            CompanyEmployee.name,
            CompanyEmployee.normalized_email,
        )
    )
    total = (
        db.query(func.count(CompanyEmployee.employee_id))
        .filter(
            CompanyEmployee.company_user_id == company_user_id
        )
        .scalar()
    )
    employees = (
        query
        .order_by(CompanyEmployee.name.asc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return total, employees

def get_employee_report(
    db: Session,
    company_user_id: str,
    employee_id: str,
):
    employee = (
        db.query(CompanyEmployee)
        .filter(
            CompanyEmployee.employee_id == employee_id,
            CompanyEmployee.company_user_id == company_user_id,
        )
        .first()
    )

    if employee is None:
        return None

    results = (
        db.query(
            EmployeeSimulationResult,
            SimulationExecution,
        )
        .join(
            SimulationExecution,
            EmployeeSimulationResult.execution_id
            == SimulationExecution.execution_id,
        )
        .join(
            RequestEmployee,
            EmployeeSimulationResult.employee_id
            == RequestEmployee.id,
        )
        .filter(
            RequestEmployee.company_employee_id == employee.employee_id,
            RequestEmployee.request_id == SimulationExecution.request_id,
            SimulationExecution.dry_run.is_(False),
        )
        .order_by(SimulationExecution.created_at.desc())
        .all()
    )

    total = len(results)
    completed = sum(
        result.status == "COMPLETED"
        for result, execution in results
    )
    failed = sum(
        result.status == "FAILED"
        for result, execution in results
    )
    pending = total - completed - failed
    result_ids = [result.result_id for result, execution in results]
    email_opens = sum(
        result.email_opened
        for result, execution in results
    )
    link_clicks = sum(
        result.link_clicked
        for result, execution in results
    )
    phishing_reports = sum(
        result.reported_phishing
        for result, execution in results
    )
    simulated_submissions = sum(
        result.simulated_data_submitted
        for result, execution in results
    )
    training_interactions = 0
    if result_ids:
        training_interactions = (
            db.query(
                func.count(func.distinct(EmployeeBehaviorEvent.result_id))
            )
            .filter(
                EmployeeBehaviorEvent.result_id.in_(result_ids),
                EmployeeBehaviorEvent.event_type == "TRAINING_VIEWED",
            )
            .scalar()
            or 0
        )
    history = []
    for result, execution in results:
        history.append(
            {
                "result_id": result.result_id,
                "execution_id": execution.execution_id,
                "scenario": execution.scenario,
                "persuasion_technique": (
                    result.persuasion_technique
                    or execution.persuasion_technique
                ),
                "status": result.status,
                "outcome": result.outcome,
                "email_delivered": result.email_delivered,
                "email_opened": result.email_opened,
                "link_clicked": result.link_clicked,
                "reported_phishing": result.reported_phishing,
                "simulated_data_submitted": (
                    result.simulated_data_submitted
                ),
                "created_at": execution.created_at,
                "completed_at": result.completed_at,
            }
        )

    return {
        "employee_id": employee.employee_id,
        "name": employee.name,
        "email": employee.normalized_email,
        "summary": {
            "total_simulations": total,
            "completed": completed,
            "failed": failed,
            "pending": pending,
        },
        "behavior": {
            "email_opens": email_opens,
            "link_clicks": link_clicks,
            "phishing_reports": phishing_reports,
            "simulated_submissions": simulated_submissions,
            "training_interactions": training_interactions,
        },
        "history": history,
    }