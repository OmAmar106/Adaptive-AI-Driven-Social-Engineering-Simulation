import os
from urllib.parse import urlparse
from dotenv import load_dotenv
from backend.Email.Simulation.Email_Generator import EmailGenerator
from backend.Email.Simulation.Email_Sender import send_email
from datetime import datetime, timezone
from backend.auth.database import SessionLocal
from backend.Executions.models import (EmployeeSimulationResult, EmailTracking)
from backend.Jobs.execution_status import refresh_execution_status
import html

load_dotenv()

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
        if result.status not in ("QUEUED","ENQUEUED"):
            raise ValueError(f"EmployeeSimulationResult with id {result_id} is not eligible for processing status. Current status: {result.status}")

        execution_id=result.execution_id
        result.status="RUNNING"
        db.commit()
        base_url=os.getenv("BACKEND_BASE_URL","").rstrip("/")

        parsed_url=urlparse(base_url)

        if(
            parsed_url.scheme not in ("http","https") or not parsed_url.netloc
        ):
            raise ValueError("Invalid BACKEND_BASE_URL configuration")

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

        tracking = (
            db.query(EmailTracking)
            .filter(EmailTracking.result_id==result_id)
            .first()
        )

        if tracking is None:
            tracking = EmailTracking(result_id=result_id)
            db.add(tracking)
            db.flush()

        tracking_url=f"{base_url}/track/{tracking.token}"
        open_tracking_url=f"{base_url}/open/{tracking.token}"

        if body.count("[SIMULATION_LINK]")!=1:
            raise ValueError("Generated email must contain [SIMULATION_LINK] exactly once.")
        html_body = html.escape(body).replace("\n","<br>\n")

        body = html_body.replace(
            "[SIMULATION_LINK]",
            tracking_url,
        )

        body += f"""
        <img src="{open_tracking_url}"
            width="1"
            height="1"
            alt=""
            style="display:none;">
        """

        db.commit()

        if dry_run:
            print(f"[Dry-Run] Generated Email for {recipient}.\n"
                  f"Subject: {subject}\n",
                  f"Body: {body}\n"
                  "Email was not sent.\n"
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

        if result.status == "COMPLETED":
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

        if execution_id is not None:
            refresh_db = SessionLocal()
            try:
                refresh_execution_status(refresh_db,execution_id)
            except Exception as error:
                print(f"Could not refresh execution status "f"for {execution_id}: {error}")
            finally:
                refresh_db.close()
    return {
        "success":result_status=="COMPLETED",
        "dry_run":dry_run,
        "result_id":result_id,
        "recipient":recipient,
        "subject":subject,
        "message":message,
    }