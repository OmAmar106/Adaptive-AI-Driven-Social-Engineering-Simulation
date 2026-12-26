from sqlalchemy import func, case
from sqlalchemy.orm import Session
from backend.Employees.models import CompanyEmployee
from backend.Requests.models import RequestEmployee
from backend.Executions.models import (EmployeeSimulationResult, SimulationExecution, EmployeeBehaviorEvent,)
from backend.SMS.models import SimulatedSMS
from backend.TextBee.models import TextBeeMessage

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
    sms_by_result = {}
    sms_messages_by_result = {}
    if result_ids:
        sms_by_result = {
            sms.result_id: sms
            for sms in db.query(SimulatedSMS)
            .filter(SimulatedSMS.result_id.in_(result_ids))
            .all()
        }
        for message in (
            db.query(TextBeeMessage)
            .filter(TextBeeMessage.result_id.in_(result_ids))
            .order_by(TextBeeMessage.created_at.asc())
            .all()
        ):
            sms_messages_by_result.setdefault(message.result_id, []).append(
                {
                    "id": message.id,
                    "direction": message.direction,
                    "body": message.body,
                    "status": message.status,
                    "created_at": message.created_at,
                }
            )
    email_opens = sum(
        result.email_opened
        for result, execution in results
    )
    email_replies = sum(
        result.email_replied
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
        sms = sms_by_result.get(result.result_id)
        if execution.channel == "SMS":
            delivery_status = sms.status if sms else (
                "FAILED" if result.status == "FAILED" else "PENDING"
            )
        elif result.email_delivered is True:
            delivery_status = "DELIVERED"
        elif result.email_delivered is False or result.status == "FAILED":
            delivery_status = "FAILED"
        else:
            delivery_status = "PENDING"
        history.append(
            {
                "result_id": result.result_id,
                "execution_id": execution.execution_id,
                "channel": execution.channel,
                "delivery_status": delivery_status,
                "scenario": (
                    result.selected_scenario
                    or execution.scenario
                ),
                "persuasion_technique": (
                    result.persuasion_technique
                    or execution.persuasion_technique
                ),
                "status": result.status,
                "outcome": result.outcome,
                "email_delivered": result.email_delivered,
                "email_image_loaded_at": result.email_image_loaded_at,
                "email_opened": result.email_opened,
                "email_replied": result.email_replied,
                "link_clicked": result.link_clicked,
                "reported_phishing": result.reported_phishing,
                "simulated_data_submitted": (
                    result.simulated_data_submitted
                ),
                "selection_reason": result.selection_reason,
                "created_at": execution.created_at,
                "opened_at": result.opened_at,
                "replied_at": result.replied_at,
                "clicked_at": result.clicked_at,
                "reported_at": result.reported_at,
                "completed_at": result.completed_at,
                "sms_messages": sms_messages_by_result.get(
                    result.result_id,
                    [],
                ),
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
            "email_replies": email_replies,
            "link_clicks": link_clicks,
            "phishing_reports": phishing_reports,
            "simulated_submissions": simulated_submissions,
            "training_interactions": training_interactions,
        },
        "history": history,
    }

def get_company_analytics(
    db: Session,
    company_user_id: str,
):
    total_employees = (
        db.query(func.count(CompanyEmployee.employee_id))
        .filter(
            CompanyEmployee.company_user_id == company_user_id
        )
        .scalar()
        or 0
    )

    analytics = (
        db.query(
            func.count(
                EmployeeSimulationResult.result_id
            ).label("total_simulations"),

            func.sum(
                case(
                    (EmployeeSimulationResult.status == "COMPLETED", 1),
                    else_=0,
                )
            ).label("completed"),

            func.sum(
                case(
                    (EmployeeSimulationResult.status == "FAILED", 1),
                    else_=0,
                )
            ).label("failed"),

            func.sum(
                case(
                    (EmployeeSimulationResult.email_opened.is_(True), 1),
                    else_=0,
                )
            ).label("email_opens"),

            func.sum(
                case(
                    (EmployeeSimulationResult.email_replied.is_(True), 1),
                    else_=0,
                )
            ).label("email_replies"),

            func.sum(
                case(
                    (EmployeeSimulationResult.link_clicked.is_(True), 1),
                    else_=0,
                )
            ).label("link_clicks"),

            func.sum(
                case(
                    (EmployeeSimulationResult.reported_phishing.is_(True), 1),
                    else_=0,
                )
            ).label("phishing_reports"),

            func.sum(
                case(
                    (
                        EmployeeSimulationResult.simulated_data_submitted.is_(True),
                        1,
                    ),
                    else_=0,
                )
            ).label("simulated_submissions"),
        )
        .select_from(CompanyEmployee)
        .join(
            RequestEmployee,
            RequestEmployee.company_employee_id
            == CompanyEmployee.employee_id,
        )
        .join(
            SimulationExecution,
            (
                SimulationExecution.request_id
                == RequestEmployee.request_id
            )
            & (SimulationExecution.dry_run.is_(False)),
        )
        .join(
            EmployeeSimulationResult,
            (
                EmployeeSimulationResult.execution_id
                == SimulationExecution.execution_id
            )
            & (
                EmployeeSimulationResult.employee_id
                == RequestEmployee.id
            ),
        )
        .filter(
            CompanyEmployee.company_user_id == company_user_id
        )
        .one()
    )

    total_simulations = analytics.total_simulations or 0
    completed = analytics.completed or 0
    failed = analytics.failed or 0

    pending = total_simulations - completed - failed

    # Count unique simulation results that had a training interaction.
    eligible_results = (
        db.query(
            EmployeeSimulationResult.result_id.label("result_id")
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
        .join(
            CompanyEmployee,
            RequestEmployee.company_employee_id
            == CompanyEmployee.employee_id,
        )
        .filter(
            CompanyEmployee.company_user_id == company_user_id,
            RequestEmployee.request_id == SimulationExecution.request_id,
            SimulationExecution.dry_run.is_(False),
        )
        .subquery()
    )

    training_interactions = (
        db.query(
            func.count(
                func.distinct(EmployeeBehaviorEvent.result_id)
            )
        )
        .join(
            eligible_results,
            EmployeeBehaviorEvent.result_id
            == eligible_results.c.result_id,
        )
        .filter(
            EmployeeBehaviorEvent.event_type == "TRAINING_VIEWED"
        )
        .scalar()
        or 0
    )

    return {
        "summary": {
            "total_employees": total_employees,
            "total_simulations": total_simulations,
            "completed": completed,
            "failed": failed,
            "pending": pending,
        },
        "behavior": {
            "email_opens": analytics.email_opens or 0,
            "email_replies": analytics.email_replies or 0,
            "link_clicks": analytics.link_clicks or 0,
            "phishing_reports": analytics.phishing_reports or 0,
            "simulated_submissions": analytics.simulated_submissions or 0,
            "training_interactions": training_interactions,
        },
    }
