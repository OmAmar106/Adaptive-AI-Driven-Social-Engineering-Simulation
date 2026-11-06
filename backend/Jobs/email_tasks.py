from backend.Email.Simulation.Email_Generator import EmailGenerator
from backend.Email.Simulation.Email_Sender import send_email
from datetime import datetime, timezone
from backend.auth.database import SessionLocal
from backend.Executions.models import (EmployeeSimulationResult, SimulationExecution)
from backend.Jobs.execution_status import refresh_execution_status
from backend.auth.models import User
from backend.Requests.models import SimulationRequest,RequestEmployee

def run_email_simulation(
    result_id: str,
    recipient: str,
    scenario: str,
    persuasion_technique: str,
    audience: str = "employees",
    dry_run: bool = True,
):
    """
    Executes one employee's authorized email simulation.
    Each RQ job handles exactly one employee.
    dry_run=True:
        Generates the email but does not send it.
    dry_run=False:
        Sends the email through the configured SMTP service.
    """
    db=SessionLocal()
    execution_id=None

    try:
        result=db.get(EmployeeSimulationResult,result_id)
        if result is None:
            raise ValueError(f"EmployeeSimulationResult with id {result_id} not found.")
        if result.status!="QUEUED":
            raise ValueError(f"EmployeeSimulationResult with id {result_id} is not in QUEUED status. Current status: {result.status}")

        execution_id=result.execution_id
        result.status="RUNNING"
        db.commit()
        generator = EmailGenerator()

        generated_email = generator.generate_email(
            scenario=scenario,
            persuasion_technique=persuasion_technique,
            audience=audience,
        )

        subject = generated_email["subject"]
        body = generated_email["body"]

        result.persuasion_technique = (
            generated_email["persuasion_technique"]
        )

        if dry_run:
            print(f"[Dry-Run] Generated Email for {recipient}."
                  "Email was not sent."
            )
            result.status="COMPLETED"
            result.email_delivered=None
            message = "Email generated successfully. Email was not sent."
        else:
            email_result = send_email(
                recipient=recipient,
                subject=subject,
                body=body,
            )
            result.email_delivered=email_result['success']
            if email_result["success"]:
                result.status="COMPLETED"
                message=email_result["message"]
            else:
                result.status="FAILED"
                result.error_message=email_result["message"]
                message=email_result["message"]

        result.outcome="PENDING"
        result.completed_at=datetime.now(timezone.utc)
        result_status=result.status
        db.commit()
    except Exception as e:
        db.rollback()
        result=db.get(EmployeeSimulationResult,result_id)
        if result is not None:
            execution_id=result.execution_id
            result.status="FAILED"
            result.error_message=str(e)
            result.completed_at=datetime.now(timezone.utc)
            db.commit()
        raise
    finally:
        db.close()

    try:
        refresh_db=SessionLocal()
        try:
            refresh_execution_status(refresh_db,execution_id)
        finally:
            refresh_db.close()
    except Exception as error:
        print(f"Could not referesh execution status for "f"{execution_id}:{error}")
    return {
        "success":result_status=="COMPLETED",
        "dry_run":dry_run,
        "result_id":result_id,
        "recipient":recipient,
        "subject":subject,
        "message":message,
    }