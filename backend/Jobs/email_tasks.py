import os
from urllib.parse import urlparse
from dotenv import load_dotenv
from backend.Email.Simulation.Email_Sender import send_email
from datetime import datetime, timezone
from backend.auth.database import SessionLocal
from backend.Executions.models import (EmployeeSimulationResult, EmailTracking, SimulationExecution, SimulationEmailTemplate)
from backend.Jobs.execution_status import refresh_execution_status
from backend.Executions.outcome_service import update_employee_outcome
from backend.Requests.models import RequestEmployee, SimulationRequest
import html

load_dotenv()

def run_email_simulation(
    result_id: str,
    recipient: str,
    dry_run: bool = False,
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
        execution=db.get(SimulationExecution,execution_id)
        if execution is None:
            raise ValueError(
                f"SimulationExecution with id {execution_id} not found."
            )
        employee = db.get(RequestEmployee, result.employee_id)
        if employee is None:
            raise ValueError("Employee record not found.")
        request = db.get(SimulationRequest, execution.request_id)
        if (
            request is None
            or request.status != "APPROVED"
            or not request.authorization_confirmed
            or employee.request_id != request.request_id
            or employee.email.casefold() != recipient.casefold()
        ):
            raise PermissionError(
                "Recipient is not authorized by the approved simulation request."
            )
        if result.email_template_id:
            template = db.get(
                SimulationEmailTemplate,
                result.email_template_id,
            )
            if template is None:
                raise ValueError("Assigned email template not found.")
            if template.execution_id != execution_id:
                raise ValueError("Email template does not belong to this execution.")
            subject = template.subject
            original_body = template.body
            generated_technique = template.persuasion_technique
        else:
            subject = execution.generated_subject
            original_body = execution.generated_body
            generated_technique = execution.generated_persuasion_technique
        if not subject or not original_body or not generated_technique:
            raise ValueError("Assigned email template is incomplete.")
        if (
            result.selected_persuasion_technique
            and generated_technique != result.selected_persuasion_technique
        ):
            raise ValueError("Email technique differs from the assigned technique.")
        if original_body.count("[SIMULATION_LINK]") != 1:
            raise ValueError(
                "Stored email must contain [SIMULATION_LINK] exactly once."
            )

        if original_body.count("{{employee_name}}") != 1:
            raise ValueError(
                "Stored email must contain {{employee_name}} exactly once."
            )

        original_body = original_body.replace(
            "{{employee_name}}",
            employee.name,
        )
        if original_body.count("[SIMULATION_LINK]")!=1:
            raise ValueError(
                "Stored email must contain [SIMULATION_LINK] exactly once."
            )
        result.status="RUNNING"
        db.commit()
        base_url=os.getenv("BACKEND_BASE_URL","").rstrip("/")
        parsed_url=urlparse(base_url)

        if(
            parsed_url.scheme not in ("http","https") or not parsed_url.netloc
        ):
            raise ValueError("Invalid BACKEND_BASE_URL configuration")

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
        image_url = html.escape(f"{base_url}/open/{tracking.token}/image.png", quote=True)
        html_body = html.escape(original_body).replace("\n","<br>\n")

        safe_url = html.escape(tracking_url, quote=True)
        body = html_body.replace("[SIMULATION_LINK]", f'<a href="{safe_url}">{safe_url}</a>')

        body += f"""
        <p style="font-size:12px;color:#50616a">
            Security awareness exercise. Link visits and footer image loads are recorded.
        </p>
        <img src="{image_url}" width="300" height="46" alt="Security awareness exercise"
             style="display:block;max-width:100%;height:auto;">
        """
        result.persuasion_technique = (
            result.selected_persuasion_technique or generated_technique
        )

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
                message_id=f"<simulation.{result_id}@aegisphish.local>",
                authorization_verified=True,
            )
            result.email_delivered=email_result['success']
            if email_result["success"]:
                result.status="COMPLETED"
                message=email_result["message"]
            else:
                result.status="FAILED"
                result.error_message=email_result["message"]
                message=email_result["message"]

        if result.status == "COMPLETED" and result.email_delivered:
            update_employee_outcome(result)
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
