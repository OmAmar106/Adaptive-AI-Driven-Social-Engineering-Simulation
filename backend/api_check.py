"""Non-destructive integration audit for every AegisPhish HTTP API route.

This suite uses a temporary SQLite database and mocks external side effects
(Redis/RQ enqueue, IMAP lookup, and TextBee network delivery). It never writes
to backend/auth.db and never sends email or SMS.

Run from the repository root:
    .\\backend\\venv\\Scripts\\python.exe -m backend.api_check
"""

from __future__ import annotations

from datetime import datetime, timezone
import asyncio
import hashlib
import hmac
import json
import os
from pathlib import Path
import tempfile
import time
from types import SimpleNamespace
from unittest.mock import patch

os.environ["DOCS_ONLY"] = "1"
os.environ["TEXTBEE_WEBHOOK_SECRET"] = "api-audit-secret"

import httpx2
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app import app
from backend.auth.database import Base, get_db
from backend.auth.models import User
from backend.auth.router import login_rate_limit
from backend.auth.security import create_access_token, hash_password
from backend.Executions.models import (
    EmailTracking,
    EmployeeSimulationResult,
    SimulationExecution,
)
from backend.Requests.models import RequestEmployee, SimulationRequest
from backend.Models.test_cold_start_service import VALID_PROFILE
from backend.SMS.models import SimulatedSMS


class Audit:
    def __init__(self) -> None:
        self.passed = 0
        self.failures: list[str] = []
        self.covered: set[tuple[str, str]] = set()

    def check(self, name: str, response, expected: int | set[int], route: tuple[str, str] | None = None):
        allowed = {expected} if isinstance(expected, int) else expected
        if route:
            self.covered.add((route[0].upper(), route[1]))
        if response.status_code in allowed:
            self.passed += 1
            print(f"PASS {name}: HTTP {response.status_code}")
            return response
        body = response.text[:500]
        self.failures.append(f"{name}: expected {sorted(allowed)}, got {response.status_code}: {body}")
        print(f"FAIL {name}: HTTP {response.status_code} {body}")
        return response


class ASGITestClient:
    """Small synchronous facade over httpx2's non-blocking ASGI transport."""

    def __init__(self, application):
        self.application = application

    def request(self, method: str, path: str, **kwargs):
        async def execute():
            transport = httpx2.ASGITransport(app=self.application, raise_app_exceptions=False)
            async with httpx2.AsyncClient(transport=transport, base_url="http://testserver") as client:
                return await client.request(method, path, **kwargs)
        return asyncio.run(execute())

    def get(self, path: str, **kwargs):
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs):
        return self.request("POST", path, **kwargs)

    def patch(self, path: str, **kwargs):
        return self.request("PATCH", path, **kwargs)

    def close(self):
        return None


def main() -> int:
    audit = Audit()
    print("Preparing isolated API audit database...", flush=True)
    with tempfile.TemporaryDirectory(prefix="aegis-api-audit-") as directory:
        database_path = Path(directory) / "audit.db"
        engine = create_engine(f"sqlite:///{database_path}", connect_args={"check_same_thread": False})
        TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
        Base.metadata.create_all(bind=engine)
        print("Temporary database ready; starting HTTP checks...", flush=True)

        def override_db():
            db = TestingSession()
            try:
                yield db
            finally:
                db.close()

        def no_rate_limit():
            return None

        app.dependency_overrides[get_db] = override_db
        app.dependency_overrides[login_rate_limit] = no_rate_limit

        with TestingSession() as db:
            db.add(User(user_id="admin-audit", user_type="admin", password_hash=hash_password("AdminPass123")))
            db.commit()

        client = ASGITestClient(app)
        admin_headers = {"Authorization": f"Bearer {create_access_token('admin-audit', 'admin')}"}

        # Application contract and authentication.
        audit.check("OpenAPI contract", client.get("/openapi.json"), 200)
        response = audit.check(
            "Register company user",
            client.post("/auth/register", json={"user_id": "company-audit", "password": "CompanyPass123"}),
            201,
            ("POST", "/auth/register"),
        )
        audit.check(
            "Login company user",
            client.post("/auth/login", json={"user_id": "company-audit", "password": "CompanyPass123"}),
            200,
            ("POST", "/auth/login"),
        )
        user_headers = {"Authorization": f"Bearer {create_access_token('company-audit', 'user')}"}
        audit.check("Current user", client.get("/auth/me", headers=user_headers), 200, ("GET", "/auth/me"))

        csv_data = (
            "employee_id,name,email,phone,department,job_role,location,preferred_language\n"
            "EMP-001,Audit Employee,audit.employee@example.com,+919876543210,Engineering,Engineer,Pune,en\n"
        )
        response = audit.check(
            "Create simulation request",
            client.post(
                "/requests/",
                headers=user_headers,
                data={
                    "company_name": "Audit Company",
                    "title": "Security awareness audit",
                    "objective": "Validate the complete authorized simulation API workflow.",
                    "authorization_confirmed": "true",
                },
                files={"file": ("employees.csv", csv_data, "text/csv")},
            ),
            201,
            ("POST", "/requests/"),
        )
        request_id = response.json().get("request_id", "missing")
        audit.check("List own requests", client.get("/requests/my", headers=user_headers), 200, ("GET", "/requests/my"))
        audit.check("Admin list requests", client.get("/admin/requests", headers=admin_headers), 200, ("GET", "/admin/requests"))
        audit.check(
            "Admin request detail",
            client.get(f"/admin/requests/{request_id}", headers=admin_headers),
            200,
            ("GET", "/admin/requests/{request_id}"),
        )
        audit.check(
            "Approve request",
            client.patch(f"/admin/requests/{request_id}/approve", headers=admin_headers),
            200,
            ("PATCH", "/admin/requests/{request_id}/approve"),
        )

        # Separate pending requests exercise reject and revision without changing the main flow.
        with TestingSession() as db:
            common = dict(
                requested_by="company-audit", company_name="Audit Company", objective="Authorized audit request.",
                employee_count=0, original_filename="audit.csv", authorization_confirmed=True,
            )
            reject_request = SimulationRequest(title="Reject audit", **common)
            revision_request = SimulationRequest(title="Revision audit", **common)
            db.add_all([reject_request, revision_request])
            db.commit()
            db.refresh(reject_request)
            db.refresh(revision_request)
            reject_id, revision_id = reject_request.request_id, revision_request.request_id
        audit.check(
            "Reject request",
            client.patch(f"/admin/requests/{reject_id}/reject", headers=admin_headers, json={"reason": "Audit rejection reason"}),
            200,
            ("PATCH", "/admin/requests/{request_id}/reject"),
        )
        audit.check(
            "Request revision",
            client.patch(f"/admin/requests/{revision_id}/revision", headers=admin_headers, json={"reason": "Audit revision reason"}),
            200,
            ("PATCH", "/admin/requests/{request_id}/revision"),
        )

        launch_payload = {
            "scenario": "Security awareness notification",
            "persuasion_technique": "urgency",
            "audience": "employees",
            "execution_mode": "ASSESSMENT",
            "channel": "EMAIL",
            "dry_run": True,
        }
        with patch("backend.Executions.router.simulation_queue.enqueue", return_value=SimpleNamespace(id="audit-job")):
            response = audit.check(
                "Launch dry-run execution",
                client.post(f"/executions/{request_id}/launch", headers=admin_headers, json=launch_payload),
                201,
                ("POST", "/executions/{request_id}/launch"),
            )
        execution_id = response.json().get("execution_id", "missing")
        with TestingSession() as db:
            result = db.query(EmployeeSimulationResult).filter_by(execution_id=execution_id).first()
            result_id = result.result_id
            employee_row_id = result.employee_id
            tracking = EmailTracking(result_id=result_id)
            db.add(tracking)
            db.commit()
            db.refresh(tracking)
            tracking_token = tracking.token

        audit.check("List executions", client.get("/executions/", headers=admin_headers), 200, ("GET", "/executions/"))
        audit.check("Execution detail", client.get(f"/executions/{execution_id}", headers=admin_headers), 200, ("GET", "/executions/{execution_id}"))
        audit.check("Execution employees", client.get(f"/executions/{execution_id}/employees", headers=admin_headers), 200, ("GET", "/executions/{execution_id}/employees"))
        audit.check("Execution events", client.get(f"/executions/{execution_id}/events", headers=admin_headers), 200, ("GET", "/executions/{execution_id}/events"))
        audit.check(
            "Employee events",
            client.get(f"/executions/{execution_id}/employees/{result_id}/events", headers=admin_headers),
            200,
            ("GET", "/executions/{execution_id}/employees/{result_id}/events"),
        )

        # Hidden and employee-facing email behavior routes.
        audit.check("Email click tracking", client.get(f"/track/{tracking_token}"), 200, ("GET", "/track/{token}"))
        audit.check("Legacy email image", client.get(f"/open/{tracking_token}"), 200, ("GET", "/open/{token}"))
        image_path = f"/open/{tracking_token}/image.png"
        audit.check("Dry-run footer", client.get(image_path), 200, ("GET", "/open/{token}/image.png"))
        confirmation_path = f"/open/{tracking_token}/confirm"
        audit.check("Dry run cannot confirm an open", client.post(confirmation_path), 404, ("POST", "/open/{token}/confirm"))
        audit.check(
            "Email reply eligibility guard",
            client.get(f"/email-replies/{result_id}", headers=user_headers),
            409,
            ("GET", "/email-replies/{result_id}"),
        )
        with TestingSession() as db:
            db.get(SimulationExecution, execution_id).dry_run = False
            db.get(EmployeeSimulationResult, result_id).email_delivered = True
            db.commit()
        audit.check("Confirmation page", client.get(confirmation_path), 200, ("GET", "/open/{token}/confirm"))
        audit.check("Image prefetch", client.get(image_path, headers={"Sec-Purpose": "prefetch"}), 200)
        with TestingSession() as db:
            assert db.get(EmployeeSimulationResult, result_id).email_image_loaded_at is None
        audit.check("Email footer image", client.get(image_path), 200)
        audit.check("Repeat footer request", client.get(image_path), 200)
        with TestingSession() as db:
            assert db.get(EmployeeSimulationResult, result_id).email_image_loaded_at is not None
            assert not db.get(EmployeeSimulationResult, result_id).email_opened
        audit.check("Confirm email open", client.post(confirmation_path), 200, ("POST", "/open/{token}/confirm"))
        with TestingSession() as db:
            assert db.get(EmployeeSimulationResult, result_id).email_opened
        audit.check("Report phishing", client.post(f"/employee/report/{tracking_token}"), 200, ("POST", "/employee/report/{token}"))
        audit.check("Training view", client.post(f"/employee/training/{tracking_token}"), 200, ("POST", "/employee/training/{token}"))
        audit.check("Simulated submission", client.post(f"/employee/submit/{tracking_token}"), 200, ("POST", "/employee/submit/{token}"))
        # Company employee reporting APIs.
        audit.check(
            "Training recommendation",
            client.post("/employees/training-recommendation", headers=user_headers, json=VALID_PROFILE),
            200,
            ("POST", "/employees/training-recommendation"),
        )
        audit.check("Company employees", client.get("/employees/", headers=user_headers), 200, ("GET", "/employees/"))
        audit.check("Company analytics", client.get("/employees/analytics", headers=user_headers), 200, ("GET", "/employees/analytics"))
        with TestingSession() as db:
            request_employee = db.get(RequestEmployee, employee_row_id)
            company_employee_id = request_employee.company_employee_id
        audit.check(
            "Employee report",
            client.get(f"/employees/{company_employee_id}/report", headers=user_headers),
            200,
            ("GET", "/employees/{employee_id}/report"),
        )
        audit.check(
            "Employee vulnerability profile",
            client.get(f"/employees/{company_employee_id}/vulnerability-profile", headers=user_headers),
            200,
            ("GET", "/employees/{employee_id}/vulnerability-profile"),
        )

        # Retry API with a separate failed legacy execution.
        with TestingSession() as db:
            failed = SimulationExecution(
                request_id=request_id, status="FAILED", channel="EMAIL", execution_mode="ADAPTIVE",
                assessment_mode=False, total_employees=1, completed_count=0, failed_count=1,
                scenario="Audit retry", persuasion_technique="urgency", audience="employees", dry_run=True,
            )
            db.add(failed)
            db.flush()
            db.add(EmployeeSimulationResult(
                execution_id=failed.execution_id, employee_id=employee_row_id, status="FAILED", outcome="PENDING"
            ))
            db.commit()
            failed_id = failed.execution_id
        with patch("backend.Executions.router.simulation_queue.enqueue", return_value=SimpleNamespace(id="retry-job")):
            audit.check(
                "Retry failed execution",
                client.post(f"/executions/{failed_id}/retry", headers=admin_headers),
                200,
                ("POST", "/executions/{execution_id}/retry"),
            )

        # Complete in-app SMS session workflow.
        with TestingSession() as db:
            sms_execution = SimulationExecution(
                request_id=request_id, status="COMPLETED", channel="SMS", execution_mode="ASSESSMENT",
                assessment_mode=True, total_employees=1, completed_count=1, failed_count=0,
                scenario="SMS awareness", persuasion_technique="urgency", audience="employees", dry_run=False,
            )
            db.add(sms_execution)
            db.flush()
            sms_result = EmployeeSimulationResult(
                execution_id=sms_execution.execution_id, employee_id=employee_row_id, status="COMPLETED", outcome="PENDING"
            )
            db.add(sms_result)
            db.flush()
            sms = SimulatedSMS(
                result_id=sms_result.result_id, sender_name="Security Team", message_body="Audit message",
                training_url="https://example.invalid/training", status="DELIVERED", delivered_at=datetime.now(timezone.utc),
            )
            db.add(sms)
            db.commit()
            sms_execution_id, sms_result_id, sms_id = sms_execution.execution_id, sms_result.result_id, sms.sms_id
        response = audit.check(
            "Generate SMS invitation",
            client.post(f"/sms/admin/executions/{sms_execution_id}/employees/{sms_result_id}/invitation", headers=admin_headers),
            200,
            ("POST", "/sms/admin/executions/{execution_id}/employees/{result_id}/invitation"),
        )
        invitation_token = response.json().get("invitation_token", "missing-token")
        response = audit.check(
            "Exchange SMS invitation",
            client.post("/sms/session/exchange", json={"invitation_token": invitation_token}),
            200,
            ("POST", "/sms/session/exchange"),
        )
        sms_headers = {"Authorization": f"Bearer {response.json().get('access_token', 'missing')}"}
        audit.check("SMS inbox", client.get("/sms/inbox", headers=sms_headers), 200, ("GET", "/sms/inbox"))
        audit.check("SMS view", client.post(f"/sms/{sms_id}/view", headers=sms_headers), 200, ("POST", "/sms/{sms_id}/view"))
        audit.check("SMS click", client.post(f"/sms/{sms_id}/click", headers=sms_headers), 200, ("POST", "/sms/{sms_id}/click"))
        audit.check("SMS report", client.post(f"/sms/{sms_id}/report", headers=sms_headers), 200, ("POST", "/sms/{sms_id}/report"))

        # TextBee send/list/webhook APIs: network delivery is intentionally mocked.
        with TestingSession() as db:
            textbee_execution = SimulationExecution(
                request_id=request_id, status="RUNNING", channel="SMS", execution_mode="ASSESSMENT",
                assessment_mode=True, total_employees=1, completed_count=0, failed_count=0,
                scenario="TextBee audit", persuasion_technique="urgency", audience="employees", dry_run=False,
            )
            db.add(textbee_execution)
            db.flush()
            textbee_result = EmployeeSimulationResult(
                execution_id=textbee_execution.execution_id, employee_id=employee_row_id, status="RUNNING", outcome="PENDING"
            )
            db.add(textbee_result)
            db.commit()
            textbee_result_id = textbee_result.result_id
        with patch("backend.TextBee.router.send_sms", return_value="audit-batch"):
            audit.check(
                "TextBee send",
                client.post(
                    f"/textbee/simulations/{textbee_result_id}/send",
                    headers=admin_headers,
                    json={"message": "Authorized audit SMS", "auto_reply": False},
                ),
                200,
                ("POST", "/textbee/simulations/{result_id}/send"),
            )
        audit.check(
            "TextBee message history",
            client.get(f"/textbee/simulations/{textbee_result_id}/messages", headers=admin_headers),
            200,
            ("GET", "/textbee/simulations/{result_id}/messages"),
        )
        event = {"idempotencyKey": "audit-delivery-1", "webhookEvent": "MESSAGE_DELIVERED", "smsBatchId": "audit-batch", "smsId": "sms-1"}
        raw = json.dumps(event, separators=(",", ":")).encode()
        timestamp = int(time.time())
        digest = hmac.new(b"api-audit-secret", str(timestamp).encode() + b"." + raw, hashlib.sha256).hexdigest()
        audit.check(
            "TextBee signed webhook",
            client.post("/textbee/webhook", content=raw, headers={"Content-Type": "application/json", "X-Textbee-Signature": f"t={timestamp},v1={digest}"}),
            200,
            ("POST", "/textbee/webhook"),
        )

        # Compare tested paths with the live application route table.
        schema = app.openapi()
        declared = {
            (method.upper(), path)
            for path, operations in schema["paths"].items()
            for method in operations
            if method in {"get", "post", "put", "patch", "delete"}
        }
        # These tracking endpoints intentionally use include_in_schema=False.
        declared.update({
            ("GET", "/track/{token}"), ("GET", "/open/{token}"),
            ("GET", "/open/{token}/image.png"),
            ("GET", "/open/{token}/confirm"), ("POST", "/open/{token}/confirm"),
        })
        missing = sorted(declared - audit.covered)
        extra = sorted(audit.covered - declared)
        if missing:
            audit.failures.append(f"Routes not exercised: {missing}")
        if extra:
            audit.failures.append(f"Audit references undeclared routes: {extra}")

        app.dependency_overrides.clear()
        client.close()
        engine.dispose()

    print("\n" + "=" * 72)
    print(f"API checks passed: {audit.passed}")
    print(f"HTTP routes covered: {len(audit.covered)} / {len(declared)}")
    if audit.failures:
        print(f"Failures: {len(audit.failures)}")
        for failure in audit.failures:
            print(f"- {failure}")
        return 1
    print("SUCCESS: all declared HTTP API routes passed the non-destructive audit")
    print("External Redis workers, SMTP/IMAP, Groq, and live TextBee delivery were mocked or guarded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
