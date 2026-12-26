# python -c "from backend.app import app; [print(f'{method.upper():8} {path}') for path, methods in app.openapi()['paths'].items() for method in methods]"
import secrets
import jwt
import uuid
from datetime import datetime,timezone,timedelta
from unittest.mock import patch, MagicMock
from backend.Employees.models import CompanyEmployee
from types import SimpleNamespace
from backend.Requests.models import SimulationRequest, RequestEmployee
from backend.Employees.service import (get_employee_report, get_company_analytics)
from fastapi.testclient import TestClient
from backend.app import app
from backend.auth.database import SessionLocal, get_db
from backend.Executions.models import (
    EmailTracking,
    EmployeeSimulationResult,
    EmployeeBehaviorEvent,
    SimulationExecution,
    SimulationEmailTemplate,
)
from backend.Executions.outcome_service import update_employee_outcome
from backend.auth.security import create_access_token,SECRET_KEY,ALGORITHM
from backend.auth.models import User
from backend.Employees.vulnerability_service import (
    get_employee_vulnerability_profile,
)
from backend.Adaptive.scenario_selector import select_adaptive_scenario
from unittest.mock import patch
from backend.Adaptive.scenario_selector import (
    assign_assessment_scenarios,
    ASSESSMENT_SCENARIOS,
)
from backend.Jobs.execution_tasks import run_simulation_execution
from backend.Jobs.email_tasks import run_email_simulation
from backend.Executions.router import retry_execution
from types import SimpleNamespace
from backend.SMS.models import SMSInvitation,SimulatedSMS
from backend.SMS.token_service import (create_invitation,consume_invitation,hash_invitation_token)
from backend.SMS.session_service import (
    exchange_invitation_for_session,
    decode_sms_session_token,
    SMS_SESSION_EXPIRE_MINUTES,
)
from sqlalchemy import select
import asyncio
import socketio

# --------------------------------------------------
# TEST 1: OUTCOME CALCULATION
# --------------------------------------------------

def test_outcome_calculation():
    print("\n[TEST 1] Outcome calculation")

    cases = [
        ({}, "PENDING"),
        ({"email_opened": True}, "OPENED"),
        ({"email_replied": True}, "REPLIED"),
        ({"link_clicked": True}, "CLICKED"),
        ({"reported_phishing": True}, "REPORTED"),
        ({"simulated_data_submitted": True}, "SUBMITTED"),

        # Priority checks
        (
            {"email_opened": True, "link_clicked": True},
            "CLICKED",
        ),
        (
            {"link_clicked": True, "reported_phishing": True},
            "CLICKED",
        ),
        (
            {
                "link_clicked": True,
                "reported_phishing": True,
                "simulated_data_submitted": True,
            },
            "SUBMITTED",
        ),
    ]

    for flags, expected in cases:
        values = {
            "email_opened": False,
            "email_replied": False,
            "link_clicked": False,
            "reported_phishing": False,
            "simulated_data_submitted": False,
            "outcome": "PENDING",
        }

        values.update(flags)

        result = SimpleNamespace(**values)

        actual = update_employee_outcome(result)

        assert actual == expected, (
            f"Expected {expected}, received {actual}"
        )

    print("PASS: All outcome priority checks passed.")


# --------------------------------------------------
# TEST 2: PREPARE A MOCK DELIVERED RESULT
# --------------------------------------------------


def prepare_test_result():
    print("\n[TEST 2] Preparing test result")

    db = SessionLocal()

    try:
        # 1. Create temporary request
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="Test Company",
            title="Tracking Flow Test",
            objective="Test email tracking and training interactions.",
            employee_count=1,
            original_filename="test_employee.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()

        # 2. Create temporary employee
        employee = RequestEmployee(
            request_id=request.request_id,
            employee_id="TEST2-EMP",
            name="Test Employee",
            email="test2_employee@example.com",
            department="Testing",
            job_role="Tester",
        )

        db.add(employee)
        db.flush()

        # 3. Create a completed execution for a mock delivery
        execution = SimulationExecution(
            request_id=request.request_id,
            status="COMPLETED",
            assessment_mode=False,
            total_employees=1,
            completed_count=1,
            failed_count=0,
            scenario="Tracking test scenario",
            persuasion_technique="urgency",
            audience="employees",
            dry_run=False,
        )

        db.add(execution)
        db.flush()

        # 4. Create fresh employee result
        result = EmployeeSimulationResult(
            execution_id=execution.execution_id,
            employee_id=employee.id,
            status="COMPLETED",
            outcome="PENDING",
            persuasion_technique="urgency",
            email_opened=False,
            link_clicked=False,
            reported_phishing=False,
            simulated_data_submitted=False,
            email_delivered=True,
        )

        db.add(result)
        db.flush()

        # 5. Create tracking token
        tracking = EmailTracking(
            result_id=result.result_id,
            token=secrets.token_urlsafe(32),
            count=0,
        )

        db.add(tracking)
        db.commit()

        print("PASS: Fresh temporary test result prepared.")
        print("Result ID:", result.result_id)

        return result.result_id, tracking.token

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# --------------------------------------------------
# TEST 3: EMAIL OPEN, CLICK AND REPORT
# --------------------------------------------------

def test_email_behavior_flow(result_id, token):
    print("\n[TEST 3] Email behavior endpoints")

    with TestClient(app) as client:

        # Image preloads and link previews must not record an open.
        response = client.get(f"/open/{token}")
        assert response.status_code == 200
        assert client.get(f"/open/{token}/confirm").status_code == 200
        with SessionLocal() as db:
            assert not db.get(EmployeeSimulationResult, result_id).email_opened

        response = client.post(f"/open/{token}/confirm")
        assert response.status_code == 200, (
            f"Email open failed: {response.text}"
        )
        assert client.post(f"/open/{token}/confirm").status_code == 200

        print("PASS: Email open recorded.")

        # Link click
        response = client.get(f"/track/{token}")

        assert response.status_code == 200, (
            f"Link click failed: {response.text}"
        )

        print("PASS: Link click recorded.")

        # Repeat click to check duplicate-event prevention
        response = client.get(f"/track/{token}")

        assert response.status_code == 200

        print("PASS: Repeated click handled.")

        # Phishing report
        response = client.post(
            f"/employee/report/{token}"
        )

        assert response.status_code == 200, (
            f"Phishing report failed: {response.text}"
        )

        assert response.json()["outcome"] == "CLICKED"

        print("PASS: Phishing report recorded.")

        # Repeat report to check duplicate-event prevention
        response = client.post(
            f"/employee/report/{token}"
        )

        assert response.status_code == 200

        print("PASS: Repeated report handled.")


# --------------------------------------------------
# TEST 4: TRAINING INTERACTION
# --------------------------------------------------

def test_training_interaction(result_id, token):
    print("\n[TEST 4] Training interaction")

    with TestClient(app) as client:

        # First training interaction
        response = client.post(
            f"/employee/training/{token}"
        )

        assert response.status_code == 200, (
            f"Training interaction failed: {response.text}"
        )

        assert response.json()["success"] is True

        print("PASS: Training interaction recorded.")

        # Repeated request should not create duplicate events
        response = client.post(
            f"/employee/training/{token}"
        )

        assert response.status_code == 200

        print("PASS: Repeated training interaction handled.")

        # Invalid token should return 404
        response = client.post(
            "/employee/training/invalid-token"
        )

        assert response.status_code == 404

        print("PASS: Invalid training token rejected.")

    # Verify training did not change employee outcome
    db = SessionLocal()

    try:
        result = db.get(
            EmployeeSimulationResult,
            result_id,
        )

        assert result is not None
        assert result.outcome == "CLICKED"

        print("PASS: Training did not change employee outcome.")

    finally:
        db.close()


# --------------------------------------------------
# TEST 5: DATABASE VERIFICATION
# --------------------------------------------------

def verify_database(result_id):
    print("\n[TEST 5] Database verification")

    db = SessionLocal()

    try:
        result = db.get(
            EmployeeSimulationResult,
            result_id,
        )

        assert result is not None

        assert result.email_opened is True
        assert result.link_clicked is True
        assert result.reported_phishing is True
        assert result.outcome == "CLICKED"

        expected_events = [
            "EMAIL_OPENED",
            "LINK_CLICKED",
            "PHISHING_REPORTED",
            "TRAINING_VIEWED",
        ]

        for event_type in expected_events:
            count = (
                db.query(EmployeeBehaviorEvent)
                .filter(
                    EmployeeBehaviorEvent.result_id == result_id,
                    EmployeeBehaviorEvent.event_type == event_type,
                )
                .count()
            )

            assert count == 1, (
                f"{event_type}: expected 1 event, found {count}"
            )

        tracking = (
            db.query(EmailTracking)
            .filter(EmailTracking.result_id == result_id)
            .first()
        )

        assert tracking is not None
        assert tracking.count == 2

        print("Email opened:", result.email_opened)
        print("Link clicked:", result.link_clicked)
        print("Reported phishing:", result.reported_phishing)
        print("Final outcome:", result.outcome)
        print("Tracking click count:", tracking.count)

        print("PASS: All database checks passed.")

    finally:
        db.close()

def cleanup_test_result(result_id):
    db = SessionLocal()

    try:
        result = db.get(
            EmployeeSimulationResult,
            result_id,
        )

        if result is None:
            return

        execution_id = result.execution_id
        execution = db.get(
            SimulationExecution,
            execution_id,
        )

        request_id = execution.request_id if execution else None

        db.query(EmployeeBehaviorEvent).filter(
            EmployeeBehaviorEvent.result_id == result_id
        ).delete(synchronize_session=False)

        db.query(EmailTracking).filter(
            EmailTracking.result_id == result_id
        ).delete(synchronize_session=False)

        db.delete(result)
        db.flush()

        if execution:
            db.delete(execution)
            db.flush()

        if request_id:
            db.query(RequestEmployee).filter(
                RequestEmployee.request_id == request_id
            ).delete(synchronize_session=False)

            db.flush()

            request = db.get(SimulationRequest, request_id)

            if request:
                db.delete(request)

        db.commit()
        print("PASS: Temporary tracking test records cleaned up.")

    finally:
        db.close()

# --------------------------------------------------
# TEST 6: EMPLOYEE LISTING API
# --------------------------------------------------

def test_employee_listing():
    print("\n[TEST 6] Employee listing API")

    db = SessionLocal()

    try:
        company_user_id = "TEMP-USER"

        user = db.get(User, company_user_id)

        assert user is not None, (
            f"Test company user {company_user_id} not found."
        )

        token = create_access_token(
            company_user_id,
            user.user_type,
        )

        headers = {
            "Authorization": f"Bearer {token}"
        }

    finally:
        db.close()

    with TestClient(app) as client:

        # Unauthenticated request
        response = client.get("/employees/")

        assert response.status_code == 401, (
            f"Expected 401, received {response.status_code}"
        )

        print("PASS: Unauthenticated request rejected.")

        # Authenticated request
        response = client.get(
            "/employees/",
            headers=headers,
        )

        assert response.status_code == 200, (
            f"Employee listing failed: {response.text}"
        )

        data = response.json()

        assert data["total"] == 11
        assert len(data["employees"]) == 11

        print("PASS: Authenticated employee listing.")

        # Verify response fields
        for employee in data["employees"]:
            assert "employee_id" in employee
            assert "name" in employee
            assert "email" in employee
            assert "total_simulations" in employee

        print("PASS: Employee response structure verified.")

        # Pagination: first 5 employees
        response = client.get(
            "/employees/?skip=0&limit=5",
            headers=headers,
        )

        assert response.status_code == 200
        assert len(response.json()["employees"]) == 5
        assert response.json()["total"] == 11

        print("PASS: First page pagination.")

        # Pagination: next 5 employees
        response = client.get(
            "/employees/?skip=5&limit=5",
            headers=headers,
        )

        assert response.status_code == 200
        assert len(response.json()["employees"]) == 5
        assert response.json()["total"] == 11

        print("PASS: Second page pagination.")

        # Invalid pagination
        response = client.get(
            "/employees/?skip=-1",
            headers=headers,
        )

        assert response.status_code == 422

        print("PASS: Invalid pagination rejected.")


# --------------------------------------------------
# TEST 7: INDIVIDUAL EMPLOYEE REPORT API
# --------------------------------------------------

def test_employee_report():
    print("\n[TEST 7] Individual employee report API")

    db = SessionLocal()

    try:
        # Company 1: owns the existing employees
        company_user = db.get(User, "TEMP-USER")
        assert company_user is not None

        employee = (
            db.query(CompanyEmployee)
            .filter(
                CompanyEmployee.company_user_id == company_user.user_id
            )
            .order_by(CompanyEmployee.name.asc())
            .first()
        )

        assert employee is not None

        employee_id = employee.employee_id

        company_token = create_access_token(
            company_user.user_id,
            company_user.user_type,
        )

        # Company 2: existing account used for isolation testing
        other_company = db.get(User, "USER2")
        assert other_company is not None

        other_company_has_employees = (
            db.query(CompanyEmployee)
            .filter(
                CompanyEmployee.company_user_id == other_company.user_id
            )
            .first()
        )

        assert other_company_has_employees is None, (
            "USER2 already has employees. Choose another test account."
        )

        other_token = create_access_token(
            other_company.user_id,
            other_company.user_type,
        )

    finally:
        db.close()

    company_headers = {
        "Authorization": f"Bearer {company_token}"
    }

    other_headers = {
        "Authorization": f"Bearer {other_token}"
    }

    with TestClient(app) as client:

        # 1. Unauthenticated request
        response = client.get(
            f"/employees/{employee_id}/report"
        )

        assert response.status_code == 401, (
            f"Expected 401, received {response.status_code}"
        )

        print("PASS: Unauthenticated report request rejected.")

        # 2. Valid employee report
        response = client.get(
            f"/employees/{employee_id}/report",
            headers=company_headers,
        )

        assert response.status_code == 200, (
            f"Employee report failed: {response.text}"
        )

        data = response.json()

        assert data["employee_id"] == employee_id
        assert data["name"]
        assert data["email"]

        print("PASS: Authenticated employee report retrieved.")

        # 3. Verify summary structure and consistency
        summary = data["summary"]

        assert summary["total_simulations"] >= 0
        assert summary["completed"] >= 0
        assert summary["failed"] >= 0
        assert summary["pending"] >= 0

        assert summary["total_simulations"] == (
            summary["completed"]
            + summary["failed"]
            + summary["pending"]
        )

        print("PASS: Simulation summary verified.")

        # 4. Verify behavior structure
        behavior = data["behavior"]

        expected_behavior_fields = [
            "email_opens",
            "link_clicks",
            "phishing_reports",
            "simulated_submissions",
            "training_interactions",
        ]

        for field in expected_behavior_fields:
            assert field in behavior
            assert behavior[field] >= 0

        print("PASS: Employee behavior summary verified.")

        # 5. Verify simulation history
        assert isinstance(data["history"], list)

        assert len(data["history"]) == summary["total_simulations"]

        for item in data["history"]:
            assert item["result_id"]
            assert item["execution_id"]
            assert item["status"]
            assert item["outcome"]
            assert item["created_at"]

        print("PASS: Simulation history verified.")

        # 6. Nonexistent employee
        response = client.get(
            "/employees/nonexistent-employee-id/report",
            headers=company_headers,
        )

        assert response.status_code == 404

        print("PASS: Nonexistent employee rejected.")

        # 7. Cross-company access
        response = client.get(
            f"/employees/{employee_id}/report",
            headers=other_headers,
        )

        assert response.status_code == 404

        print("PASS: Cross-company employee access rejected.")



# --------------------------------------------------
# TEST 8: EMPLOYEE REPORT CALCULATION
# --------------------------------------------------

def test_employee_report_calculation():
    print("\n[TEST 8] Employee report calculation")

    db = SessionLocal()

    try:
        # Find an existing employee belonging to TEMP-USER
        employee = (
            db.query(CompanyEmployee)
            .filter(
                CompanyEmployee.company_user_id == "TEMP-USER"
            )
            .first()
        )

        assert employee is not None

        # Create a temporary request
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="Temporary Test Company",
            title="Employee Report Calculation Test",
            objective="Verify employee report calculations",
            employee_count=1,
            original_filename="report_test.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()

        # Link the existing permanent employee to this request
        request_employee = RequestEmployee(
            request_id=request.request_id,
            company_employee_id=employee.employee_id,
            employee_id="REPORT-TEST-001",
            name=employee.name,
            email=employee.normalized_email,
            department="Testing",
            job_role="Test Employee",
        )

        db.add(request_employee)
        db.flush()

        # Define three real simulations and one dry-run simulation
        scenarios = [
            {
                "status": "COMPLETED",
                "dry_run": False,
                "email_opened": True,
                "link_clicked": True,
                "reported_phishing": True,
                "simulated_data_submitted": True,
            },
            {
                "status": "COMPLETED",
                "dry_run": False,
                "email_opened": True,
                "link_clicked": False,
                "reported_phishing": True,
                "simulated_data_submitted": False,
            },
            {
                "status": "FAILED",
                "dry_run": False,
                "email_opened": False,
                "link_clicked": False,
                "reported_phishing": False,
                "simulated_data_submitted": False,
            },
            {
                "status": "COMPLETED",
                "dry_run": True,
                "email_opened": True,
                "link_clicked": True,
                "reported_phishing": True,
                "simulated_data_submitted": True,
            },
        ]

        results = []

        for index, scenario in enumerate(scenarios, start=1):

            execution = SimulationExecution(
                request_id=request.request_id,
                status=scenario["status"],
                assessment_mode=True,
                total_employees=1,
                completed_count=1 if scenario["status"] == "COMPLETED" else 0,
                failed_count=1 if scenario["status"] == "FAILED" else 0,
                scenario=f"Report calculation scenario {index}",
                persuasion_technique="TEST",
                dry_run=scenario["dry_run"],
            )

            db.add(execution)
            db.flush()

            result = EmployeeSimulationResult(
                execution_id=execution.execution_id,
                employee_id=request_employee.id,
                status=scenario["status"],
                email_delivered=True,
                email_opened=scenario["email_opened"],
                link_clicked=scenario["link_clicked"],
                reported_phishing=scenario["reported_phishing"],
                simulated_data_submitted=scenario[
                    "simulated_data_submitted"
                ],
                outcome="TEST",
            )

            db.add(result)
            db.flush()

            results.append(result)

        # Two training visits for simulation 1
        db.add_all([
            EmployeeBehaviorEvent(
                result_id=results[0].result_id,
                event_type="TRAINING_VIEWED",
            ),
            EmployeeBehaviorEvent(
                result_id=results[0].result_id,
                event_type="TRAINING_VIEWED",
            ),

            # One training visit for simulation 2
            EmployeeBehaviorEvent(
                result_id=results[1].result_id,
                event_type="TRAINING_VIEWED",
            ),

            # Dry-run training event must be excluded
            EmployeeBehaviorEvent(
                result_id=results[3].result_id,
                event_type="TRAINING_VIEWED",
            ),
        ])

        db.flush()

        # Call the actual report service using the same session
        report = get_employee_report(
            db=db,
            company_user_id="TEMP-USER",
            employee_id=employee.employee_id,
        )

        assert report is not None

        # Verify simulation summary
        summary = report["summary"]

        assert summary["total_simulations"] == 3
        assert summary["completed"] == 2
        assert summary["failed"] == 1
        assert summary["pending"] == 0

        print("PASS: Simulation summary calculated correctly.")

        # Verify behavior metrics
        behavior = report["behavior"]

        assert behavior["email_opens"] == 2
        assert behavior["link_clicks"] == 1
        assert behavior["phishing_reports"] == 2
        assert behavior["simulated_submissions"] == 1
        assert behavior["training_interactions"] == 2

        print("PASS: All behavior metrics calculated correctly.")

        # Verify history excludes dry-run execution
        assert len(report["history"]) == 3

        history_result_ids = {
            item["result_id"] for item in report["history"]
        }

        assert results[3].result_id not in history_result_ids

        print("PASS: Dry-run execution excluded from history.")

        # Verify dry-run behavior was not included
        assert behavior["link_clicks"] == 1
        assert behavior["simulated_submissions"] == 1

        print("PASS: Dry-run behavior excluded from metrics.")

        print("PASS: Employee report calculation verified.")

    finally:
        # Roll back all temporary records
        db.rollback()
        db.close()

    print("PASS: Temporary test records rolled back.")



# --------------------------------------------------
# TEST 9: COMPANY ANALYTICS API
# --------------------------------------------------

def test_company_analytics():
    print("\n[TEST 9] Company analytics API")

    db = SessionLocal()
    original_overrides = app.dependency_overrides.copy()

    try:
        # Find an existing employee belonging to TEMP-USER
        employee = (
            db.query(CompanyEmployee)
            .filter(
                CompanyEmployee.company_user_id == "TEMP-USER"
            )
            .first()
        )

        assert employee is not None

        # Capture baseline analytics before adding test records
        baseline = get_company_analytics(
            db=db,
            company_user_id="TEMP-USER",
        )

        baseline_summary = baseline["summary"]
        baseline_behavior = baseline["behavior"]

        # Create a temporary simulation request
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="Temporary Analytics Test",
            title="Company Analytics Test",
            objective="Verify company analytics calculations",
            employee_count=1,
            original_filename="analytics_test.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()

        request_employee = RequestEmployee(
            request_id=request.request_id,
            company_employee_id=employee.employee_id,
            employee_id="ANALYTICS-TEST-001",
            name=employee.name,
            email=employee.normalized_email,
            department="Testing",
            job_role="Test Employee",
        )

        db.add(request_employee)
        db.flush()

        # Three real simulations and one dry-run simulation
        scenarios = [
            {
                "status": "COMPLETED",
                "dry_run": False,
                "email_opened": True,
                "link_clicked": True,
                "reported_phishing": True,
                "simulated_data_submitted": True,
            },
            {
                "status": "COMPLETED",
                "dry_run": False,
                "email_opened": True,
                "link_clicked": False,
                "reported_phishing": True,
                "simulated_data_submitted": False,
            },
            {
                "status": "FAILED",
                "dry_run": False,
                "email_opened": False,
                "link_clicked": False,
                "reported_phishing": False,
                "simulated_data_submitted": False,
            },
            {
                "status": "COMPLETED",
                "dry_run": True,
                "email_opened": True,
                "link_clicked": True,
                "reported_phishing": True,
                "simulated_data_submitted": True,
            },
        ]

        results = []

        for index, scenario in enumerate(scenarios, start=1):
            execution = SimulationExecution(
                request_id=request.request_id,
                status=scenario["status"],
                total_employees=1,
                assessment_mode=True,
                completed_count=(
                    1 if scenario["status"] == "COMPLETED" else 0
                ),
                failed_count=(
                    1 if scenario["status"] == "FAILED" else 0
                ),
                scenario=f"Analytics test scenario {index}",
                persuasion_technique="TEST",
                dry_run=scenario["dry_run"],
            )

            db.add(execution)
            db.flush()

            result = EmployeeSimulationResult(
                execution_id=execution.execution_id,
                employee_id=request_employee.id,
                status=scenario["status"],
                email_delivered=True,
                email_opened=scenario["email_opened"],
                link_clicked=scenario["link_clicked"],
                reported_phishing=scenario["reported_phishing"],
                simulated_data_submitted=(
                    scenario["simulated_data_submitted"]
                ),
                outcome="TEST",
            )

            db.add(result)
            db.flush()

            results.append(result)

        # Add duplicate training events for the first result
        db.add_all([
            EmployeeBehaviorEvent(
                result_id=results[0].result_id,
                event_type="TRAINING_VIEWED",
            ),
            EmployeeBehaviorEvent(
                result_id=results[0].result_id,
                event_type="TRAINING_VIEWED",
            ),
            EmployeeBehaviorEvent(
                result_id=results[1].result_id,
                event_type="TRAINING_VIEWED",
            ),
            # Dry-run training event must be excluded
            EmployeeBehaviorEvent(
                result_id=results[3].result_id,
                event_type="TRAINING_VIEWED",
            ),
        ])

        db.flush()

        # Override DB dependency so API requests use this transaction.
        def override_get_db():
            yield db

        app.dependency_overrides[get_db] = override_get_db

        with TestClient(app) as client:

            # Test unauthenticated access
            response = client.get("/employees/analytics")

            assert response.status_code == 401

            print("PASS: Unauthenticated analytics request rejected.")

            # Generate authentication token
            user = (
                db.query(User)
                .filter(User.user_id == "TEMP-USER")
                .first()
            )

            assert user is not None

            token = create_access_token(
                user_id=user.user_id,
                user_type=user.user_type,
            )

            headers = {
                "Authorization": f"Bearer {token}"
            }

            # Test authenticated analytics request
            response = client.get(
                "/employees/analytics",
                headers=headers,
            )

            assert response.status_code == 200

            data = response.json()

            assert "summary" in data
            assert "behavior" in data

            print("PASS: Authenticated analytics endpoint.")

            summary = data["summary"]
            behavior = data["behavior"]

            # Employee count should remain unchanged
            assert (
                summary["total_employees"]
                == baseline_summary["total_employees"]
            )

            # Verify simulation summary deltas
            assert (
                summary["total_simulations"]
                == baseline_summary["total_simulations"] + 3
            )

            assert (
                summary["completed"]
                == baseline_summary["completed"] + 2
            )

            assert (
                summary["failed"]
                == baseline_summary["failed"] + 1
            )

            assert (
                summary["pending"]
                == baseline_summary["pending"]
            )

            print("PASS: Simulation summary calculated correctly.")

            # Verify behavior metric deltas
            assert (
                behavior["email_opens"]
                == baseline_behavior["email_opens"] + 2
            )

            assert (
                behavior["link_clicks"]
                == baseline_behavior["link_clicks"] + 1
            )

            assert (
                behavior["phishing_reports"]
                == baseline_behavior["phishing_reports"] + 2
            )

            assert (
                behavior["simulated_submissions"]
                == baseline_behavior["simulated_submissions"] + 1
            )

            assert (
                behavior["training_interactions"]
                == baseline_behavior["training_interactions"] + 2
            )

            print("PASS: All behavior metrics calculated correctly.")

            # Test company-level isolation using USER2
            other_user = (
                db.query(User)
                .filter(User.user_id == "USER2")
                .first()
            )

            assert other_user is not None

            other_token = create_access_token(
                user_id=other_user.user_id,
                user_type=other_user.user_type,
            )

            other_response = client.get(
                "/employees/analytics",
                headers={
                    "Authorization": f"Bearer {other_token}"
                },
            )

            assert other_response.status_code == 200

            other_data = other_response.json()

            assert other_data["summary"]["total_employees"] == 0
            assert other_data["summary"]["total_simulations"] == 0

            assert all(
                value == 0
                for value in other_data["behavior"].values()
            )

            print("PASS: Company-level analytics isolation.")

        # Test direct analytics for an empty company
        empty_analytics = get_company_analytics(
            db=db,
            company_user_id="USER2",
        )

        assert all(
            value == 0
            for value in empty_analytics["summary"].values()
        )

        assert all(
            value == 0
            for value in empty_analytics["behavior"].values()
        )

        print("PASS: Empty company returns zero metrics.")

        print("PASS: Company analytics calculation verified.")

    finally:
        # Restore original dependency overrides
        app.dependency_overrides.clear()
        app.dependency_overrides.update(original_overrides)

        # Remove all temporary records
        db.rollback()
        db.close()

    print("PASS: Temporary analytics test records rolled back.")


# --------------------------------------------------
# TEST 10: ADMIN EXECUTION LISTING API
# --------------------------------------------------

def test_execution_listing():
    print("\n[TEST 10] Admin execution listing API")

    db = SessionLocal()

    try:
        # Get admin and regular user for authentication tests
        admin_user = db.get(User, "ADMIN")
        regular_user = db.get(User, "TEMP-USER")

        assert admin_user is not None, "Admin user not found."
        assert regular_user is not None, "Regular user not found."

        assert admin_user.user_type.lower() == "admin", (
            "ADMIN account does not have admin privileges."
        )

        admin_token = create_access_token(
            user_id=admin_user.user_id,
            user_type=admin_user.user_type,
        )

        regular_token = create_access_token(
            user_id=regular_user.user_id,
            user_type=regular_user.user_type,
        )

        admin_headers = {
            "Authorization": f"Bearer {admin_token}"
        }

        regular_headers = {
            "Authorization": f"Bearer {regular_token}"
        }

        # Read existing executions to calculate expected results
        all_executions = (
            db.query(SimulationExecution)
            .order_by(SimulationExecution.created_at.desc())
            .all()
        )

        expected_total = len(all_executions)

    finally:
        db.close()

    with TestClient(app) as client:

        # ------------------------------------------
        # 1. Unauthenticated request
        # ------------------------------------------

        response = client.get("/executions/")

        assert response.status_code == 401, (
            f"Expected 401, received {response.status_code}"
        )

        print("PASS: Unauthenticated request rejected.")

        # ------------------------------------------
        # 2. Regular user access
        # ------------------------------------------

        response = client.get(
            "/executions/",
            headers=regular_headers,
        )

        assert response.status_code == 403, (
            f"Expected 403, received {response.status_code}: "
            f"{response.text}"
        )

        print("PASS: Regular user cannot access admin endpoint.")

        # ------------------------------------------
        # 3. Admin access and response structure
        # ------------------------------------------

        response = client.get(
            "/executions/",
            headers=admin_headers,
        )

        assert response.status_code == 200, (
            f"Execution listing failed: {response.text}"
        )

        data = response.json()

        assert data["total"] == expected_total
        assert len(data["executions"]) == expected_total

        assert "total" in data
        assert "executions" in data

        print("PASS: Admin execution listing.")
        print(f"Total executions: {data['total']}")

        # ------------------------------------------
        # 4. Verify response fields
        # ------------------------------------------

        required_fields = {
            "execution_id",
            "request_id",
            "status",
            "total_employees",
            "completed_count",
            "failed_count",
            "created_at",
        }

        for execution in data["executions"]:
            assert required_fields.issubset(execution.keys())

        print("PASS: Execution response structure verified.")

        # ------------------------------------------
        # 5. Status filtering
        # ------------------------------------------

        for execution_status in [
            "QUEUED",
            "RUNNING",
            "COMPLETED",
            "FAILED",
        ]:
            expected = [
                execution
                for execution in all_executions
                if execution.status == execution_status
            ]

            response = client.get(
                f"/executions/?status={execution_status}",
                headers=admin_headers,
            )

            assert response.status_code == 200, response.text

            filtered_data = response.json()

            assert filtered_data["total"] == len(expected)

            assert all(
                execution["status"] == execution_status
                for execution in filtered_data["executions"]
            )

            print(
                f"PASS: Status filter - {execution_status} "
                f"({filtered_data['total']} executions)."
            )

        # ------------------------------------------
        # 6. Case-insensitive status filtering
        # ------------------------------------------

        response = client.get(
            "/executions/?status=completed",
            headers=admin_headers,
        )

        assert response.status_code == 200
        assert all(
            execution["status"] == "COMPLETED"
            for execution in response.json()["executions"]
        )

        print("PASS: Case-insensitive status filtering.")

        # ------------------------------------------
        # 7. Invalid status
        # ------------------------------------------

        response = client.get(
            "/executions/?status=INVALID",
            headers=admin_headers,
        )

        assert response.status_code == 422

        print("PASS: Invalid status rejected.")

        # ------------------------------------------
        # 8. Request ID filtering
        # ------------------------------------------

        if all_executions:
            test_request_id = all_executions[0].request_id

            expected = [
                execution
                for execution in all_executions
                if execution.request_id == test_request_id
            ]

            response = client.get(
                f"/executions/?request_id={test_request_id}",
                headers=admin_headers,
            )

            assert response.status_code == 200, response.text

            filtered_data = response.json()

            assert filtered_data["total"] == len(expected)

            assert all(
                execution["request_id"] == test_request_id
                for execution in filtered_data["executions"]
            )

            print("PASS: Request ID filtering.")

        else:
            print("SKIP: Request ID filtering (no executions exist).")

        # ------------------------------------------
        # 9. Pagination
        # ------------------------------------------

        response = client.get(
            "/executions/?skip=0&limit=1",
            headers=admin_headers,
        )

        assert response.status_code == 200

        page_data = response.json()

        assert page_data["total"] == expected_total
        assert len(page_data["executions"]) == min(1, expected_total)

        print("PASS: Pagination with limit=1.")

        # ------------------------------------------
        # 10. Invalid pagination
        # ------------------------------------------

        response = client.get(
            "/executions/?skip=-1",
            headers=admin_headers,
        )

        assert response.status_code == 422

        response = client.get(
            "/executions/?limit=101",
            headers=admin_headers,
        )

        assert response.status_code == 422

        print("PASS: Invalid pagination rejected.")

    print("PASS: All execution listing checks completed.")



# --------------------------------------------------
# TEST 11: SIMULATED DATA SUBMISSION
# --------------------------------------------------

def test_simulated_submission(result_id, token):
    print("\n[TEST 11] Simulated data submission")

    with TestClient(app) as client:

        # 1. Submit simulated data
        response = client.post(
            f"/employee/submit/{token}"
        )

        assert response.status_code == 200, (
            f"Submission failed: {response.text}"
        )

        data = response.json()

        assert data["success"] is True
        assert data["outcome"] == "SUBMITTED"

        print("PASS: Simulated submission recorded.")

        # 2. Repeat submission to verify duplicate prevention
        response = client.post(
            f"/employee/submit/{token}"
        )

        assert response.status_code == 200, (
            f"Repeated submission failed: {response.text}"
        )

        assert response.json()["outcome"] == "SUBMITTED"

        print("PASS: Repeated submission handled.")

        # 3. Invalid token should return 404
        response = client.post(
            "/employee/submit/invalid-token"
        )

        assert response.status_code == 404

        print("PASS: Invalid submission token rejected.")

    # 4. Verify database state and event count
    db = SessionLocal()

    try:
        result = db.get(
            EmployeeSimulationResult,
            result_id,
        )

        assert result is not None
        assert result.simulated_data_submitted is True
        assert result.outcome == "SUBMITTED"

        event_count = (
            db.query(EmployeeBehaviorEvent)
            .filter(
                EmployeeBehaviorEvent.result_id == result_id,
                EmployeeBehaviorEvent.event_type
                == "SIMULATED_DATA_SUBMITTED",
            )
            .count()
        )

        assert event_count == 1, (
            f"Expected 1 submission event, found {event_count}"
        )

        print("PASS: Submission flag and outcome verified.")
        print("PASS: Duplicate submission event prevented.")

    finally:
        db.close()

    print("PASS: Simulated submission checks completed.")



# --------------------------------------------------
# TEST 12: EMPLOYEE VULNERABILITY PROFILING
# --------------------------------------------------

def test_vulnerability_profiling():
    print("\n[TEST 12] Employee vulnerability profiling")

    db = SessionLocal()

    try:
        employee = (
            db.query(CompanyEmployee)
            .filter(
                CompanyEmployee.company_user_id == "TEMP-USER"
            )
            .first()
        )

        assert employee is not None

        # Create a temporary request.
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="Vulnerability Test Company",
            title="Vulnerability Profiling Test",
            objective="Test vulnerability scoring",
            employee_count=1,
            original_filename="vulnerability_test.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()

        request_employee = RequestEmployee(
            request_id=request.request_id,
            company_employee_id=employee.employee_id,
            employee_id="VULN-TEST-001",
            name=employee.name,
            email=employee.normalized_email,
            department="Testing",
            job_role="Test Employee",
        )

        db.add(request_employee)
        db.flush()

        scenarios = [
            {
                "technique": "URGENCY",
                "clicked": True,
                "submitted": False,
                "reported": False,
                "delivered": True,
                "dry_run": False,
            },
            {
                "technique": "URGENCY",
                "clicked": False,
                "submitted": False,
                "reported": True,
                "delivered": True,
                "dry_run": False,
            },
            {
                "technique": "AUTHORITY",
                "clicked": False,
                "submitted": True,
                "reported": False,
                "delivered": True,
                "dry_run": False,
            },
            {
                "technique": "AUTHORITY",
                "clicked": False,
                "submitted": False,
                "reported": True,
                "delivered": True,
                "dry_run": False,
            },
            {
                "technique": "TRUST",
                "clicked": True,
                "submitted": False,
                "reported": False,
                "delivered": True,
                "dry_run": False,
            },
            # Undelivered simulation must be excluded.
            {
                "technique": "URGENCY",
                "clicked": True,
                "submitted": True,
                "reported": False,
                "delivered": False,
                "dry_run": False,
            },
            # Dry-run simulation must be excluded.
            {
                "technique": "TRUST",
                "clicked": True,
                "submitted": True,
                "reported": False,
                "delivered": True,
                "dry_run": True,
            },
        ]

        for index, scenario in enumerate(scenarios, start=1):
            execution = SimulationExecution(
                request_id=request.request_id,
                status="COMPLETED",
                assessment_mode=True,
                total_employees=1,
                completed_count=1,
                failed_count=0,
                scenario=f"Vulnerability scenario {index}",
                persuasion_technique=scenario["technique"],
                dry_run=scenario["dry_run"],
            )

            db.add(execution)
            db.flush()

            result = EmployeeSimulationResult(
                execution_id=execution.execution_id,
                employee_id=request_employee.id,
                status="COMPLETED",
                email_delivered=scenario["delivered"],
                link_clicked=scenario["clicked"],
                simulated_data_submitted=scenario["submitted"],
                reported_phishing=scenario["reported"],
                outcome="TEST",
            )

            db.add(result)

        db.flush()

        # Calculate profile.
        profile = get_employee_vulnerability_profile(
            db=db,
            company_user_id="TEMP-USER",
            employee_id=employee.employee_id,
        )

        assert profile is not None
        assert profile["total_simulations"] == 5
        assert profile["insufficient_data"] is False
        assert profile["confidence"] == "MEDIUM"

        vulnerabilities = profile["vulnerabilities"]

        assert vulnerabilities["urgency_susceptibility"] == 50.0
        assert vulnerabilities["authority_susceptibility"] == 50.0
        assert vulnerabilities["link_click_susceptibility"] == 40.0
        assert vulnerabilities["data_submission_susceptibility"] == 20.0
        assert vulnerabilities["reporting_weakness"] == 60.0

        print("PASS: All vulnerability scores calculated correctly.")
        print("PASS: Dry-run and undelivered simulations excluded.")
        print("PASS: Confidence level calculated correctly.")

        # Test company isolation.
        other_company_profile = get_employee_vulnerability_profile(
            db=db,
            company_user_id="USER2",
            employee_id=employee.employee_id,
        )

        assert other_company_profile is None

        print("PASS: Cross-company profile access rejected.")

        # Test employee with no eligible simulations.
        empty_employee = (
            db.query(CompanyEmployee)
            .filter(
                CompanyEmployee.company_user_id == "USER2"
            )
            .first()
        )

        if empty_employee is None:
            print(
                "SKIP: Insufficient-data test "
                "(USER2 has no employee record)."
            )
        else:
            empty_profile = get_employee_vulnerability_profile(
                db=db,
                company_user_id="USER2",
                employee_id=empty_employee.employee_id,
            )

            assert empty_profile is not None
            assert empty_profile["total_simulations"] == 0
            assert empty_profile["insufficient_data"] is True
            assert empty_profile["confidence"] == "LOW"

            assert all(
                score is None
                for score in empty_profile["vulnerabilities"].values()
            )

            print("PASS: Insufficient-data handling.")

    finally:
        db.rollback()
        db.close()

    print("PASS: Temporary vulnerability test records rolled back.")


# ============================================================
# TEST 13: EMPLOYEE VULNERABILITY PROFILE API
# ============================================================

def test_employee_vulnerability_profile_api():
    print("\nTEST 13: Employee Vulnerability Profile API")

    db = SessionLocal()

    try:
        client = TestClient(app)

        # ----------------------------------------------------
        # 1. Get an existing company employee
        # ----------------------------------------------------

        employee = (
            db.query(CompanyEmployee)
            .filter(CompanyEmployee.company_user_id == "TEMP-USER")
            .first()
        )

        assert employee is not None, "No test employee found"

        employee_id = employee.employee_id

        # ----------------------------------------------------
        # 2. Generate company user token
        # ----------------------------------------------------

        company_user = db.get(User, "TEMP-USER")

        assert company_user is not None

        company_token = create_access_token(
            user_id=company_user.user_id,
            user_type=company_user.user_type,
        )

        company_headers = {
            "Authorization": f"Bearer {company_token}"
        }

        # ----------------------------------------------------
        # 3. Test employee vulnerability profile endpoint
        # ----------------------------------------------------

        response = client.get(
            f"/employees/{employee_id}/vulnerability-profile",
            headers=company_headers,
        )

        assert response.status_code == 200, response.text

        data = response.json()

        assert data["employee_id"] == employee_id
        assert data["name"] == employee.name

        assert "total_simulations" in data
        assert "insufficient_data" in data
        assert "confidence" in data
        assert "vulnerabilities" in data

        expected_keys = {
            "urgency_susceptibility",
            "authority_susceptibility",
            "link_click_susceptibility",
            "data_submission_susceptibility",
            "reporting_weakness",
        }

        assert set(data["vulnerabilities"].keys()) == expected_keys

        print("PASS: Vulnerability profile endpoint returns HTTP 200")
        print("PASS: Response structure is correct")

        # ----------------------------------------------------
        # 4. Verify insufficient data response
        # ----------------------------------------------------

        if data["total_simulations"] == 0:
            assert data["insufficient_data"] is True
            assert data["confidence"] == "LOW"

            assert all(
                score is None
                for score in data["vulnerabilities"].values()
            )

            print("PASS: Zero-simulation profile handled correctly")

        # ----------------------------------------------------
        # 5. Test unauthenticated access
        # ----------------------------------------------------

        response = client.get(
            f"/employees/{employee_id}/vulnerability-profile"
        )

        assert response.status_code == 401

        print("PASS: Unauthenticated access rejected")

        # ----------------------------------------------------
        # 6. Test company isolation
        # ----------------------------------------------------

        other_user = db.get(User, "USER2")

        assert other_user is not None

        other_token = create_access_token(
            user_id=other_user.user_id,
            user_type=other_user.user_type,
        )

        other_headers = {
            "Authorization": f"Bearer {other_token}"
        }

        response = client.get(
            f"/employees/{employee_id}/vulnerability-profile",
            headers=other_headers,
        )

        assert response.status_code == 404

        print("PASS: Cross-company employee profile access rejected")

        # ----------------------------------------------------
        # 7. Test invalid employee ID
        # ----------------------------------------------------

        response = client.get(
            "/employees/INVALID-EMPLOYEE-ID/vulnerability-profile",
            headers=company_headers,
        )

        assert response.status_code == 404

        print("PASS: Invalid employee ID returns HTTP 404")

        print("SUCCESS: TEST 13 PASSED")

    except Exception as e:
        print("FAILED: TEST 13:", str(e))
        raise

    finally:
        db.close()



def test_adaptive_scenario_selection():
    print("\n[TEST 14] Adaptive scenario selection")

    db = SessionLocal()

    default_scenario = "General security awareness simulation"
    default_technique = "general"

    try:
        employee_id = "TEST-EMPLOYEE"

        base_profile = {
            "employee_id": employee_id,
            "name": "Test Employee",
            "total_simulations": 10,
            "insufficient_data": False,
            "confidence": "HIGH",
            "vulnerabilities": {
                "urgency_susceptibility": 20.0,
                "authority_susceptibility": 10.0,
                "link_click_susceptibility": 10.0,
                "data_submission_susceptibility": 10.0,
                "reporting_weakness": 10.0,
            },
        }

        # 1. LOW confidence should use admin defaults.
        low_profile = {
            **base_profile,
            "confidence": "LOW",
            "insufficient_data": True,
        }

        with patch(
            "backend.Adaptive.scenario_selector.get_employee_vulnerability_profile",
            return_value=low_profile,
        ):
            result = select_adaptive_scenario(
                db,
                "TEMP-USER",
                employee_id,
                default_scenario,
                default_technique,
            )

        assert result["adaptive"] is False
        assert result["selected_scenario"] == default_scenario
        assert result["persuasion_technique"] == default_technique

        print("PASS: LOW confidence uses administrator defaults")

        # MEDIUM confidence should allow adaptive selection.
        medium_profile = {
            **base_profile,
            "confidence": "MEDIUM",
            "insufficient_data": False,
        }

        with patch(
            "backend.Adaptive.scenario_selector.get_employee_vulnerability_profile",
            return_value=medium_profile,
        ):
            result = select_adaptive_scenario(
                db,
                "TEMP-USER",
                employee_id,
                default_scenario,
                default_technique,
            )

        assert result["adaptive"] is True
        assert result["persuasion_technique"] == "urgency"

        print("PASS: MEDIUM confidence allows adaptive selection")

        # 2. Verify each vulnerability selects its corresponding scenario.
        test_cases = [
            ("urgency_susceptibility", "urgency"),
            ("authority_susceptibility", "authority"),
            ("link_click_susceptibility", "suspicious_link"),
            ("data_submission_susceptibility", "data_request"),
            ("reporting_weakness", "reporting_awareness"),
        ]

        for metric, expected_technique in test_cases:
            profile = {
                **base_profile,
                "vulnerabilities": {
                    key: (90.0 if key == metric else 10.0)
                    for key in base_profile["vulnerabilities"]
                },
            }

            with patch(
                "backend.Adaptive.scenario_selector.get_employee_vulnerability_profile",
                return_value=profile,
            ):
                result = select_adaptive_scenario(
                    db,
                    "TEMP-USER",
                    employee_id,
                    default_scenario,
                    default_technique,
                )

            assert result["adaptive"] is True
            print("DEBUG metric:", metric)
            print("DEBUG expected:", expected_technique)
            print("DEBUG actual:", result["persuasion_technique"])
            print("DEBUG result:", result)
            assert result["persuasion_technique"] == expected_technique
            assert result["selected_scenario"]
            assert result["reason"]

            print(f"PASS: {metric} selects {expected_technique}")

        # 3. Unknown employee must be rejected.
        with patch(
            "backend.Adaptive.scenario_selector.get_employee_vulnerability_profile",
            return_value=None,
        ):
            try:
                select_adaptive_scenario(
                    db,
                    "TEMP-USER",
                    "UNKNOWN-EMPLOYEE",
                    default_scenario,
                    default_technique,
                )
                raise AssertionError("Unknown employee was accepted")
            except ValueError:
                pass

        print("PASS: Unknown employee rejected")
        print("SUCCESS: TEST 14 PASSED")

    finally:
        db.close()


def test_assessment_scenario_assignment():
    print("\n[TEST 15] Assessment scenario assignment")

    employees = [
        SimpleNamespace(id=f"EMP-{i}")
        for i in range(1, 103)
    ]

    assignments = assign_assessment_scenarios(employees)

    # Every employee must receive exactly one assignment.
    assert len(assignments) == len(employees)
    assert set(assignments.keys()) == {
        employee.id for employee in employees
    }
    print("PASS: Every employee received exactly one assignment")

    # Every assigned technique must belong to the catalog.
    valid_techniques = {
        scenario["persuasion_technique"]
        for scenario in ASSESSMENT_SCENARIOS.values()
    }

    for assignment in assignments.values():
        assert assignment["selected_persuasion_technique"] in valid_techniques
        assert assignment["selected_scenario"]
        assert assignment["selection_reason"]

    print("PASS: All assignments match the five-scenario catalog")

    # Verify balanced distribution.
    counts = {}

    for assignment in assignments.values():
        technique = assignment["selected_persuasion_technique"]
        counts[technique] = counts.get(technique, 0) + 1

    assert len(counts) == 5
    assert max(counts.values()) - min(counts.values()) <= 1

    print("PASS: All five scenarios used with balanced distribution")
    print("Scenario distribution:", counts)

    # Verify empty input.
    try:
        assign_assessment_scenarios([])
        raise AssertionError("Empty employee list was accepted")
    except ValueError:
        pass

    print("PASS: Empty employee list rejected")

    print("SUCCESS: TEST 15 PASSED")



def test_assessment_execution_worker():
    print("\n[TEST 16] Assessment execution worker")

    db = SessionLocal()

    execution_id = None
    request_id = None
    queued_jobs = []

    try:
        # --------------------------------------------------
        # 1. Create temporary approved simulation request
        # --------------------------------------------------
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="Test Company",
            title="Assessment Worker Test",
            objective="Test five-scenario assessment assignment.",
            employee_count=10,
            original_filename="test_employees.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()

        request_id = request.request_id

        # --------------------------------------------------
        # 2. Create ten temporary employees
        # --------------------------------------------------
        employees = []

        for i in range(1, 11):
            employee = RequestEmployee(
                request_id=request_id,
                employee_id=f"TEST16-EMP-{i}",
                name=f"Test Employee {i}",
                email=f"test16_employee_{i}@example.com",
                department="Testing",
                job_role="Tester",
            )

            employees.append(employee)
            db.add(employee)

        db.flush()

        # --------------------------------------------------
        # 3. Create execution and employee result records
        # --------------------------------------------------
        execution = SimulationExecution(
            request_id=request_id,
            status="QUEUED",
            assessment_mode=True,
            execution_mode="ASSESSMENT",
            total_employees=10,
            completed_count=0,
            failed_count=0,
            scenario="Default scenario",
            persuasion_technique="urgency",
            audience="employees",
            dry_run=True,
        )

        db.add(execution)
        db.flush()

        execution_id = execution.execution_id

        results = []

        for employee in employees:
            result = EmployeeSimulationResult(
                execution_id=execution_id,
                employee_id=employee.id,
                status="QUEUED",
                outcome="PENDING",
                persuasion_technique="urgency",
            )

            results.append(result)
            db.add(result)

        db.commit()

        # --------------------------------------------------
        # 4. Mock email generator
        # --------------------------------------------------
        def mock_generate_email(
            scenario,
            persuasion_technique,
            audience="employees",
        ):
            return {
                "subject": f"Test: {scenario}",
                "body": (
                    "Hello {{employee_name}},\n\n"
                    "This is an authorized security awareness "
                    "simulation.\n"
                    "Review the information here: [SIMULATION_LINK]"
                ),
                "persuasion_technique": persuasion_technique,
            }

        # --------------------------------------------------
        # 5. Mock Redis queue
        # --------------------------------------------------
        def mock_enqueue(*args, **kwargs):
            queued_jobs.append({
                "function": args[0],
                "result_id": args[1],
                "recipient": args[2],
                "dry_run": args[3],
            })

            return MagicMock(id=f"TEST16-JOB-{len(queued_jobs)}")

        # --------------------------------------------------
        # 6. Run actual parent worker
        # --------------------------------------------------
        with patch(
            "backend.Jobs.execution_tasks.EmailGenerator"
        ) as mock_generator_class:

            mock_generator = mock_generator_class.return_value
            mock_generator.generate_email.side_effect = mock_generate_email

            with patch(
                "backend.Jobs.execution_tasks.email_queue.enqueue",
                side_effect=mock_enqueue,
            ):
                response = run_simulation_execution(
                    execution_id=execution_id,
                    scenario="Default scenario",
                    persuasion_technique="urgency",
                    audience="employees",
                    dry_run=True,
                )

        # --------------------------------------------------
        # 7. Verify worker response
        # --------------------------------------------------
        assert response["success"] is True
        assert response["scheduled_employees"] == 10
        assert response["dry_run"] is True

        assert len(queued_jobs) == 10

        print("PASS: Ten individual email jobs queued.")

        # --------------------------------------------------
        # 8. Verify template generation
        # --------------------------------------------------
        templates = (
            db.query(SimulationEmailTemplate)
            .filter(
                SimulationEmailTemplate.execution_id == execution_id
            )
            .all()
        )

        assert len(templates) == 5

        print("PASS: Five scenario templates generated.")

        # --------------------------------------------------
        # 9. Verify employee assignments
        # --------------------------------------------------
        saved_results = (
            db.query(EmployeeSimulationResult)
            .filter(
                EmployeeSimulationResult.execution_id == execution_id
            )
            .all()
        )

        assert len(saved_results) == 10

        for result in saved_results:
            assert result.selected_scenario
            assert result.selected_persuasion_technique
            assert result.selection_reason
            assert result.email_template_id

            template = db.get(
                SimulationEmailTemplate,
                result.email_template_id,
            )

            assert template is not None
            assert template.execution_id == execution_id

            assert (
                template.persuasion_technique
                == result.selected_persuasion_technique
            )

            assert (
                template.scenario
                == result.selected_scenario
            )

        print("PASS: Every employee has a valid assigned template.")

        # --------------------------------------------------
        # 10. Verify balanced scenario distribution
        # --------------------------------------------------
        distribution = {}

        for result in saved_results:
            technique = result.selected_persuasion_technique

            distribution[technique] = (
                distribution.get(technique, 0) + 1
            )

        assert len(distribution) == 5
        assert sum(distribution.values()) == 10
        assert max(distribution.values()) - min(distribution.values()) <= 1

        print("PASS: Employees distributed evenly across five scenarios.")
        print("Scenario distribution:", distribution)

        # --------------------------------------------------
        # 11. Verify template placeholders
        # --------------------------------------------------
        for template in templates:
            assert template.body.count("{{employee_name}}") == 1
            assert template.body.count("[SIMULATION_LINK]") == 1

        print("PASS: All templates contain required placeholders.")

        # --------------------------------------------------
        # 12. Verify one template per technique
        # --------------------------------------------------
        techniques = [
            template.persuasion_technique
            for template in templates
        ]

        assert len(techniques) == len(set(techniques))

        print("PASS: Exactly one shared template per scenario technique.")

        # --------------------------------------------------
        # 13. Verify queue mapping
        # --------------------------------------------------
        queued_result_ids = {
            job["result_id"]
            for job in queued_jobs
        }

        expected_result_ids = {
            result.result_id
            for result in saved_results
        }

        assert queued_result_ids == expected_result_ids

        for job in queued_jobs:
            assert job["dry_run"] is True
            assert job["function"] == run_email_simulation

        print("PASS: Every employee received exactly one dry-run job.")

        # --------------------------------------------------
        # 14. Verify generator invocation count
        # --------------------------------------------------
        assert mock_generator.generate_email.call_count == 5

        print("PASS: Email generator called exactly five times.")

        print("SUCCESS: TEST 16 PASSED")

    finally:
        # --------------------------------------------------
        # 15. Clean up temporary database records
        # --------------------------------------------------
        db.rollback()

        if execution_id:
            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.execution_id == execution_id
            ).delete(synchronize_session=False)

            db.query(SimulationEmailTemplate).filter(
                SimulationEmailTemplate.execution_id == execution_id
            ).delete(synchronize_session=False)

            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id == execution_id
            ).delete(synchronize_session=False)

        if request_id:
            db.query(RequestEmployee).filter(
                RequestEmployee.request_id == request_id
            ).delete(synchronize_session=False)

            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()


def test_assessment_generator_failure():
    print("\n[TEST 17] Assessment generator failure")

    db = SessionLocal()
    execution_id = None
    request_id = None
    queued_jobs = []

    try:
        # 1. Create an approved request.
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="Test Company",
            title="Generator Failure Test",
            objective="Test assessment generator failure handling.",
            employee_count=10,
            original_filename="test_employees.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()
        request_id = request.request_id

        # 2. Create ten employees.
        employees = []

        for i in range(1, 11):
            employee = RequestEmployee(
                request_id=request_id,
                employee_id=f"TEST17-EMP-{i}",
                name=f"Test Employee {i}",
                email=f"test17_employee_{i}@example.com",
                department="Testing",
                job_role="Tester",
            )
            employees.append(employee)
            db.add(employee)

        db.flush()

        # 3. Create execution and results.
        execution = SimulationExecution(
            request_id=request_id,
            status="QUEUED",
            assessment_mode=True,
            execution_mode="ASSESSMENT",
            total_employees=10,
            completed_count=0,
            failed_count=0,
            scenario="Default scenario",
            persuasion_technique="urgency",
            audience="employees",
            dry_run=True,
        )

        db.add(execution)
        db.flush()
        execution_id = execution.execution_id

        for employee in employees:
            db.add(
                EmployeeSimulationResult(
                    execution_id=execution_id,
                    employee_id=employee.id,
                    status="QUEUED",
                    outcome="PENDING",
                    persuasion_technique="urgency",
                )
            )

        db.commit()

        # 4. Mock generator: fail on third template.
        def mock_generate_email(
            scenario,
            persuasion_technique,
            audience="employees",
        ):
            if mock_generator.generate_email.call_count == 3:
                raise RuntimeError("Simulated generator failure")

            return {
                "subject": f"Test: {scenario}",
                "body": (
                    "Hello {{employee_name}},\n"
                    "This is an authorized security awareness "
                    "simulation: [SIMULATION_LINK]"
                ),
                "persuasion_technique": persuasion_technique,
            }

        # 5. Mock queue.
        def mock_enqueue(*args, **kwargs):
            queued_jobs.append(args)
            return MagicMock(id=f"TEST17-JOB-{len(queued_jobs)}")

        # 6. Run worker and expect failure.
        with patch(
            "backend.Jobs.execution_tasks.EmailGenerator"
        ) as mock_generator_class:

            mock_generator = mock_generator_class.return_value
            mock_generator.generate_email.side_effect = (
                mock_generate_email
            )

            with patch(
                "backend.Jobs.execution_tasks.email_queue.enqueue",
                side_effect=mock_enqueue,
            ):
                try:
                    run_simulation_execution(
                        execution_id=execution_id,
                        scenario="Default scenario",
                        persuasion_technique="urgency",
                        audience="employees",
                        dry_run=True,
                    )
                    raise AssertionError(
                        "Expected generator failure was not raised."
                    )
                except RuntimeError as error:
                    assert str(error) == "Simulated generator failure"

        print("PASS: Generator failure correctly propagated.")

        # 7. Verify generator failed on third invocation.
        assert mock_generator.generate_email.call_count == 3

        print("PASS: Generator failed on the third template.")

        # 8. No email jobs should have been queued.
        assert len(queued_jobs) == 0

        print("PASS: No employee email jobs were queued.")

        # 9. Verify execution failure status.
        db.expire_all()

        saved_execution = db.get(
            SimulationExecution,
            execution_id,
        )

        assert saved_execution.status == "FAILED"
        assert saved_execution.completed_at is not None

        print("PASS: Execution marked as FAILED.")

        # 10. Verify employee results.
        saved_results = (
            db.query(EmployeeSimulationResult)
            .filter(
                EmployeeSimulationResult.execution_id == execution_id
            )
            .all()
        )

        assert len(saved_results) == 10

        for result in saved_results:
            assert result.status == "FAILED"
            assert result.error_message is not None
            assert result.completed_at is not None

        print("PASS: All ten employee results marked as FAILED.")

        # 11. Verify no templates were committed.
        templates = (
            db.query(SimulationEmailTemplate)
            .filter(
                SimulationEmailTemplate.execution_id == execution_id
            )
            .all()
        )

        assert len(templates) == 0

        print("PASS: No partial templates persisted.")

        print("SUCCESS: TEST 17 PASSED")

    finally:
        # 12. Clean up temporary records.
        db.rollback()

        if execution_id:
            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.execution_id == execution_id
            ).delete(synchronize_session=False)

            db.query(SimulationEmailTemplate).filter(
                SimulationEmailTemplate.execution_id == execution_id
            ).delete(synchronize_session=False)

            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id == execution_id
            ).delete(synchronize_session=False)

        if request_id:
            db.query(RequestEmployee).filter(
                RequestEmployee.request_id == request_id
            ).delete(synchronize_session=False)

            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()


def test_assessment_queue_failure():
    print("\n[TEST 18] Assessment queue failure")

    db = SessionLocal()
    execution_id = None
    request_id = None
    queued_jobs = []

    try:
        # 1. Create temporary approved request.
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="Test Company",
            title="Queue Failure Test",
            objective="Test partial email queue failure.",
            employee_count=10,
            original_filename="test_employees.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()
        request_id = request.request_id

        # 2. Create ten employees.
        employees = []

        for i in range(1, 11):
            employee = RequestEmployee(
                request_id=request_id,
                employee_id=f"TEST18-EMP-{i}",
                name=f"Test Employee {i}",
                email=f"test18_employee_{i}@example.com",
                department="Testing",
                job_role="Tester",
            )

            employees.append(employee)
            db.add(employee)

        db.flush()

        # 3. Create execution and employee results.
        execution = SimulationExecution(
            request_id=request_id,
            status="QUEUED",
            assessment_mode=True,
            execution_mode="ASSESSMENT",
            total_employees=10,
            completed_count=0,
            failed_count=0,
            scenario="Default scenario",
            persuasion_technique="urgency",
            audience="employees",
            dry_run=True,
        )

        db.add(execution)
        db.flush()
        execution_id = execution.execution_id

        for employee in employees:
            db.add(
                EmployeeSimulationResult(
                    execution_id=execution_id,
                    employee_id=employee.id,
                    status="QUEUED",
                    outcome="PENDING",
                    persuasion_technique="urgency",
                )
            )

        db.commit()

        # 4. Mock email generator.
        def mock_generate_email(
            scenario,
            persuasion_technique,
            audience="employees",
        ):
            return {
                "subject": f"Test: {scenario}",
                "body": (
                    "Hello {{employee_name}},\n"
                    "This is an authorized simulation: "
                    "[SIMULATION_LINK]"
                ),
                "persuasion_technique": persuasion_technique,
            }

        # 5. Mock Redis: accept three jobs, fail on fourth.
        def mock_enqueue(*args, **kwargs):
            if len(queued_jobs) == 3:
                raise RuntimeError("Simulated Redis queue failure")

            queued_jobs.append({
                "function": args[0],
                "result_id": args[1],
                "recipient": args[2],
                "dry_run": args[3],
            })

            return MagicMock(
                id=f"TEST18-JOB-{len(queued_jobs)}"
            )

        # 6. Execute worker.
        with patch(
            "backend.Jobs.execution_tasks.EmailGenerator"
        ) as mock_generator_class:

            mock_generator = mock_generator_class.return_value
            mock_generator.generate_email.side_effect = (
                mock_generate_email
            )

            with patch(
                "backend.Jobs.execution_tasks.email_queue.enqueue",
                side_effect=mock_enqueue,
            ):
                try:
                    run_simulation_execution(
                        execution_id=execution_id,
                        scenario="Default scenario",
                        persuasion_technique="urgency",
                        audience="employees",
                        dry_run=True,
                    )

                    raise AssertionError(
                        "Expected queue failure was not raised."
                    )

                except RuntimeError as error:
                    assert str(error) == "Simulated Redis queue failure"

        print("PASS: Queue failure correctly propagated.")

        # 7. Verify exactly three jobs were accepted.
        assert len(queued_jobs) == 3

        queued_ids = {
            job["result_id"] for job in queued_jobs
        }

        assert len(queued_ids) == 3

        print("PASS: Exactly three email jobs were queued.")

        # 8. Refresh database records.
        db.expire_all()

        saved_results = (
            db.query(EmployeeSimulationResult)
            .filter(
                EmployeeSimulationResult.execution_id == execution_id
            )
            .all()
        )

        assert len(saved_results) == 10

        queued_results = [
            result for result in saved_results
            if result.status == "QUEUED"
        ]

        failed_results = [
            result for result in saved_results
            if result.status == "FAILED"
        ]

        assert len(queued_results) == 3
        assert len(failed_results) == 7

        assert {
            result.result_id for result in queued_results
        } == queued_ids

        print("PASS: Three queued and seven failed results verified.")

        # 9. Verify all employee assignments were preserved.
        for result in saved_results:
            assert result.selected_scenario
            assert result.selected_persuasion_technique
            assert result.selection_reason
            assert result.email_template_id

        print("PASS: All employee scenario assignments preserved.")

        # 10. Verify all five templates remain persisted.
        templates = (
            db.query(SimulationEmailTemplate)
            .filter(
                SimulationEmailTemplate.execution_id == execution_id
            )
            .all()
        )

        assert len(templates) == 5

        print("PASS: All five generated templates persisted.")

        # 11. Verify execution status and counters.
        saved_execution = db.get(
            SimulationExecution,
            execution_id,
        )

        assert saved_execution.status == "RUNNING"
        assert saved_execution.failed_count == 7
        assert saved_execution.completed_count == 0
        assert saved_execution.completed_at is None

        print("PASS: Execution remains RUNNING with correct counters.")

        print("SUCCESS: TEST 18 PASSED")

    finally:
        # 12. Clean up temporary records.
        db.rollback()

        if execution_id:
            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.execution_id == execution_id
            ).delete(synchronize_session=False)

            db.query(SimulationEmailTemplate).filter(
                SimulationEmailTemplate.execution_id == execution_id
            ).delete(synchronize_session=False)

            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id == execution_id
            ).delete(synchronize_session=False)

        if request_id:
            db.query(RequestEmployee).filter(
                RequestEmployee.request_id == request_id
            ).delete(synchronize_session=False)

            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()


def test_assessment_generator_failure_retry():
    print("\n[TEST 19] Assessment generator failure retry")

    db = SessionLocal()
    execution_id = None
    request_id = None

    try:
        # 1. Create an approved request.
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="Test Company",
            title="Assessment Retry Test",
            objective="Test retry after assessment generator failure.",
            employee_count=10,
            original_filename="retry_test.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()
        request_id = request.request_id

        # 2. Create ten employees.
        employees = []

        for i in range(1, 11):
            employee = RequestEmployee(
                request_id=request_id,
                employee_id=f"TEST19-EMP-{i}",
                name=f"Test Employee {i}",
                email=f"test19_employee_{i}@example.com",
                department="Testing",
                job_role="Tester",
            )
            employees.append(employee)
            db.add(employee)

        db.flush()

        # 3. Create a failed assessment execution.
        execution = SimulationExecution(
            request_id=request_id,
            status="FAILED",
            assessment_mode=True,
            total_employees=10,
            execution_mode="ASSESSMENT",
            completed_count=0,
            failed_count=10,
            scenario="Default scenario",
            persuasion_technique="urgency",
            audience="employees",
            dry_run=True,
        )

        db.add(execution)
        db.flush()
        execution_id = execution.execution_id

        # 4. Simulate generator failure:
        # All results failed and no templates were committed.
        for employee in employees:
            db.add(
                EmployeeSimulationResult(
                    execution_id=execution_id,
                    employee_id=employee.id,
                    status="FAILED",
                    outcome="PENDING",
                    persuasion_technique="urgency",
                    error_message="Simulated generator failure",
                    completed_at=datetime.now(timezone.utc),
                )
            )

        db.commit()

        # 5. Verify the initial state.
        assert (
            db.query(SimulationEmailTemplate)
            .filter(
                SimulationEmailTemplate.execution_id == execution_id
            )
            .count()
            == 0
        )

        # 6. Mock the parent execution queue.
        mock_job = MagicMock(id="TEST19-RETRY-JOB")

        with patch(
            "backend.Executions.router.simulation_queue.enqueue",
            return_value=mock_job,
        ) as mock_enqueue:

            response = retry_execution(
                execution_id=execution_id,
                admin=SimpleNamespace(user_id="ADMIN"),
                db=db,
            )

        # 7. Verify the parent worker was queued exactly once.
        mock_enqueue.assert_called_once()

        args = mock_enqueue.call_args.args

        assert args[0] == run_simulation_execution
        assert args[1] == execution_id
        assert args[2] == execution.scenario
        assert args[3] == execution.persuasion_technique
        assert args[4] == execution.audience
        assert args[5] is True

        print("PASS: Parent assessment worker requeued.")
        print("PASS: Correct execution configuration passed.")

        # 8. Individual email jobs must not be queued here.
        assert response["scheduled_employees"] == 10
        assert response["success"] is True

        print("PASS: All ten employees included in retry.")

        # 9. Verify execution status.
        db.expire_all()

        saved_execution = db.get(
            SimulationExecution,
            execution_id,
        )

        assert saved_execution.status == "QUEUED"
        assert saved_execution.assessment_mode is True
        assert saved_execution.completed_count == 0
        assert saved_execution.failed_count == 0
        assert saved_execution.rq_job_id == "TEST19-RETRY-JOB"

        print("PASS: Execution reset to QUEUED.")

        # 10. Verify all employee results were reset.
        saved_results = (
            db.query(EmployeeSimulationResult)
            .filter(
                EmployeeSimulationResult.execution_id == execution_id
            )
            .all()
        )

        assert len(saved_results) == 10

        for result in saved_results:
            assert result.status == "QUEUED"
            assert result.error_message is None
            assert result.completed_at is None
            assert result.email_template_id is None

        print("PASS: All ten employee results reset correctly.")

        print("SUCCESS: TEST 19 PASSED")

    finally:
        db.rollback()

        if execution_id:
            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.execution_id == execution_id
            ).delete(synchronize_session=False)

            db.query(SimulationEmailTemplate).filter(
                SimulationEmailTemplate.execution_id == execution_id
            ).delete(synchronize_session=False)

            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id == execution_id
            ).delete(synchronize_session=False)

        if request_id:
            db.query(RequestEmployee).filter(
                RequestEmployee.request_id == request_id
            ).delete(synchronize_session=False)

            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()



def test_partial_assessment_retry():
    print("\n[TEST 20] Partial assessment retry")

    db = SessionLocal()
    execution_id = None
    request_id = None
    queued_jobs = []

    try:
        # 1. Create an approved request.
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="Test Company",
            title="Partial Retry Test",
            objective="Test retrying only failed assessment employees.",
            employee_count=10,
            original_filename="test_employees.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()
        request_id = request.request_id

        # 2. Create ten employees.
        employees = []

        for i in range(1, 11):
            employee = RequestEmployee(
                request_id=request_id,
                employee_id=f"TEST20-EMP-{i}",
                name=f"Test Employee {i}",
                email=f"test20_employee_{i}@example.com",
                department="Testing",
                job_role="Tester",
            )
            employees.append(employee)
            db.add(employee)

        db.flush()

        # 3. Create a failed assessment execution.
        execution = SimulationExecution(
            request_id=request_id,
            status="FAILED",
            assessment_mode=True,
            execution_mode="ASSESSMENT",
            total_employees=10,
            completed_count=3,
            failed_count=7,
            scenario="Partial retry assessment",
            persuasion_technique="urgency",
            audience="employees",
            dry_run=True,
        )

        db.add(execution)
        db.flush()
        execution_id = execution.execution_id

        # 4. Create five existing scenario templates.
        techniques = [
            "urgency",
            "authority",
            "suspicious_link",
            "data_request",
            "reporting_awareness",
        ]

        templates = {}

        for technique in techniques:
            template = SimulationEmailTemplate(
                execution_id=execution_id,
                scenario=f"Test scenario: {technique}",
                persuasion_technique=technique,
                subject=f"Test: {technique}",
                body=(
                    "Hello {{employee_name}},\n"
                    "Authorized simulation: [SIMULATION_LINK]"
                ),
            )
            db.add(template)
            db.flush()
            templates[technique] = template

        # 5. Create three completed and seven failed results.
        original_template_ids = {}
        completed_ids = set()
        failed_ids = set()

        for index, employee in enumerate(employees):
            technique = techniques[index % len(techniques)]
            template = templates[technique]

            is_completed = index < 3

            result = EmployeeSimulationResult(
                execution_id=execution_id,
                employee_id=employee.id,
                status="COMPLETED" if is_completed else "FAILED",
                outcome="CLICKED" if is_completed else "PENDING",
                persuasion_technique=technique,
                selected_scenario=f"Test scenario: {technique}",
                selected_persuasion_technique=technique,
                selection_reason="Partial retry test assignment.",
                email_template_id=template.template_id,
                email_delivered=True if is_completed else False,
                error_message=None if is_completed else "Simulated failure",
                completed_at=(
                    datetime.now(timezone.utc)
                    if is_completed else datetime.now(timezone.utc)
                ),
            )

            db.add(result)
            db.flush()

            original_template_ids[result.result_id] = template.template_id

            if is_completed:
                completed_ids.add(result.result_id)
            else:
                failed_ids.add(result.result_id)

        db.commit()

        assert len(completed_ids) == 3
        assert len(failed_ids) == 7

        print("PASS: Three completed and seven failed results created.")
        print("PASS: Five existing templates created.")

        # 6. Mock the individual email queue.
        def mock_enqueue(*args, **kwargs):
            queued_jobs.append({
                "function": args[0],
                "result_id": args[1],
                "recipient": args[2],
                "dry_run": args[3],
            })

            return MagicMock(
                id=f"TEST20-JOB-{len(queued_jobs)}"
            )

        # 7. Call retry endpoint directly.
        with patch(
            "backend.Executions.router.email_queue.enqueue",
            side_effect=mock_enqueue,
        ) as mock_email_queue:

            with patch(
                "backend.Executions.router.simulation_queue.enqueue"
            ) as mock_simulation_queue:

                response = retry_execution(
                    execution_id=execution_id,
                    admin=SimpleNamespace(user_id="ADMIN"),
                    db=db,
                )

                mock_simulation_queue.assert_not_called()

        # 8. Verify exactly seven jobs were queued.
        assert response["success"] is True
        assert response["scheduled_employees"] == 7
        assert len(queued_jobs) == 7
        assert mock_email_queue.call_count == 7

        queued_ids = {
            job["result_id"] for job in queued_jobs
        }

        assert queued_ids == failed_ids

        assert all(
            job["function"] == run_email_simulation
            for job in queued_jobs
        )

        assert all(
            job["dry_run"] is True
            for job in queued_jobs
        )

        print("PASS: Exactly seven failed employees were queued.")
        print("PASS: Completed employees were not queued.")
        print("PASS: Parent assessment worker was not requeued.")

        # 9. Verify database state.
        db.expire_all()

        saved_results = (
            db.query(EmployeeSimulationResult)
            .filter(
                EmployeeSimulationResult.execution_id == execution_id
            )
            .all()
        )

        assert len(saved_results) == 10

        for result in saved_results:
            assert (
                result.email_template_id
                == original_template_ids[result.result_id]
            )

            if result.result_id in completed_ids:
                assert result.status == "COMPLETED"
            else:
                assert result.status == "ENQUEUED"
                assert result.error_message is None
                assert result.completed_at is None

        print("PASS: Completed results remain untouched.")
        print("PASS: Failed results transitioned to ENQUEUED.")
        print("PASS: Existing scenario templates were reused.")

        # 10. Verify execution state.
        saved_execution = db.get(
            SimulationExecution,
            execution_id,
        )

        assert saved_execution.status == "RUNNING"
        assert saved_execution.completed_count == 3
        assert saved_execution.failed_count == 7
        assert saved_execution.completed_at is None

        print("PASS: Execution returned to RUNNING.")
        print("PASS: Existing counters were preserved.")

        print("SUCCESS: TEST 20 PASSED")

    finally:
        db.rollback()

        if execution_id:
            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.execution_id == execution_id
            ).delete(synchronize_session=False)

            db.query(SimulationEmailTemplate).filter(
                SimulationEmailTemplate.execution_id == execution_id
            ).delete(synchronize_session=False)

            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id == execution_id
            ).delete(synchronize_session=False)

        if request_id:
            db.query(RequestEmployee).filter(
                RequestEmployee.request_id == request_id
            ).delete(synchronize_session=False)

            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()


def test_sms_invitation_service():
    print("\n[TEST 21] SMS invitation service")

    db = SessionLocal()
    request_id = None
    execution_id = None
    result_id = None

    try:
        # 1. Create temporary request.
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="SMS Test Company",
            title="SMS Invitation Test",
            objective="Test invitation token lifecycle.",
            employee_count=1,
            original_filename="sms_test.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )
        db.add(request)
        db.flush()
        request_id = request.request_id

        # 2. Create temporary employee.
        employee = RequestEmployee(
            request_id=request_id,
            employee_id="SMS-TEST-EMP",
            name="SMS Test Employee",
            email="sms_test@example.com",
            department="Testing",
            job_role="Tester",
        )
        db.add(employee)
        db.flush()

        # 3. Create execution.
        execution = SimulationExecution(
            request_id=request_id,
            status="COMPLETED",
            total_employees=1,
            completed_count=1,
            failed_count=0,
            dry_run=True,
        )
        db.add(execution)
        db.flush()
        execution_id = execution.execution_id

        # 4. Create employee result.
        result = EmployeeSimulationResult(
            execution_id=execution_id,
            employee_id=employee.id,
            status="COMPLETED",
            outcome="PENDING",
        )
        db.add(result)
        db.flush()
        result_id = result.result_id

        # 5. Generate invitation.
        raw_token = create_invitation(db, result_id)
        db.commit()

        invitation = db.scalar(
            select(SMSInvitation).where(
                SMSInvitation.result_id == result_id
            )
        )

        assert invitation is not None
        assert invitation.token_hash == hash_invitation_token(raw_token)
        assert invitation.token_hash != raw_token

        print("PASS: Invitation generated and only hash stored.")

        # 6. Consume valid invitation.
        consumed_result_id = consume_invitation(db, raw_token)

        assert consumed_result_id == result_id

        db.commit()

        print("PASS: Valid invitation consumed.")

        # 7. Repeated consumption must fail.
        duplicate = consume_invitation(db, raw_token)

        assert duplicate is None

        print("PASS: Duplicate consumption rejected.")

        # 8. Invalid token must fail.
        invalid = consume_invitation(db, "invalid-token")

        assert invalid is None

        print("PASS: Invalid token rejected.")

        # 9. Expired invitation must fail.
        expired_token = create_invitation(db, result_id)

        invitation = db.scalar(
            select(SMSInvitation).where(
                SMSInvitation.result_id == result_id
            )
        )

        invitation.expires_at = (
            datetime.now(timezone.utc) - timedelta(minutes=1)
        )
        db.commit()

        assert consume_invitation(db, expired_token) is None

        print("PASS: Expired invitation rejected.")

        # 10. Revoked invitation must fail.
        revoked_token = create_invitation(db, result_id)

        invitation = db.scalar(
            select(SMSInvitation).where(
                SMSInvitation.result_id == result_id
            )
        )

        invitation.revoked_at = datetime.now(timezone.utc)
        db.commit()

        assert consume_invitation(db, revoked_token) is None

        print("PASS: Revoked invitation rejected.")

        # 11. Rotation invalidates previous token.
        old_token = create_invitation(db, result_id)
        new_token = create_invitation(db, result_id)
        db.commit()

        assert consume_invitation(db, old_token) is None
        assert consume_invitation(db, new_token) == result_id

        db.commit()

        print("PASS: Token rotation invalidates old invitation.")
        print("SUCCESS: TEST 21 PASSED")

    finally:
        db.rollback()

        if result_id:
            db.query(SMSInvitation).filter(
                SMSInvitation.result_id == result_id
            ).delete(synchronize_session=False)

            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.result_id == result_id
            ).delete(synchronize_session=False)

        if execution_id:
            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id == execution_id
            ).delete(synchronize_session=False)

        if request_id:
            db.query(RequestEmployee).filter(
                RequestEmployee.request_id == request_id
            ).delete(synchronize_session=False)

            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()



def test_sms_session_exchange():
    print("\n[TEST 22] SMS session exchange")

    db = SessionLocal()
    request_id = None
    execution_id = None
    result_id = None

    try:
        # 1. Create an approved request.
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="SMS Session Test Company",
            title="SMS Session Exchange Test",
            objective="Test employee session authentication.",
            employee_count=1,
            original_filename="sms_session_test.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()
        request_id = request.request_id

        # 2. Create employee.
        employee = RequestEmployee(
            request_id=request_id,
            employee_id="SMS-SESSION-TEST-EMP",
            name="SMS Session Test Employee",
            email="sms_session_test@example.com",
            department="Testing",
            job_role="Tester",
        )

        db.add(employee)
        db.flush()

        # 3. Create assessment execution.
        execution = SimulationExecution(
            request_id=request_id,
            status="COMPLETED",
            execution_mode="ASSESSMENT",
            assessment_mode=True,
            total_employees=1,
            completed_count=1,
            failed_count=0,
            dry_run=True,
        )

        db.add(execution)
        db.flush()
        execution_id = execution.execution_id

        # 4. Create employee result.
        result = EmployeeSimulationResult(
            execution_id=execution_id,
            employee_id=employee.id,
            status="COMPLETED",
            outcome="PENDING",
        )

        db.add(result)
        db.flush()
        result_id = result.result_id
        sms = SimulatedSMS(
            result_id=result_id,
            sender_name="Security Team",
            message_body="This is a test simulated SMS.",
            status="DELIVERED",
        )

        db.add(sms)
        db.flush()

        # 5. Create invitation.
        invitation_token = create_invitation(db, result_id)
        db.commit()

        # 6. Exchange valid invitation.
        session_token = exchange_invitation_for_session(
            db,
            invitation_token,
        )

        assert session_token is not None

        payload = decode_sms_session_token(session_token)

        assert payload is not None
        assert payload["sub"] == employee.id
        assert payload["result_id"] == result_id
        assert payload["execution_id"] == execution_id
        assert payload["purpose"] == "sms_session"

        issued_at = datetime.fromtimestamp(
            payload["iat"],
            timezone.utc,
        )
        expires_at = datetime.fromtimestamp(
            payload["exp"],
            timezone.utc,
        )

        assert (
            expires_at - issued_at
        ).total_seconds() == SMS_SESSION_EXPIRE_MINUTES * 60

        db.commit()

        print("PASS: Valid invitation exchanged successfully.")
        print("PASS: Session token contains correct employee identity.")
        print("PASS: Session token is scoped to the correct result and execution.")
        print("PASS: Session token purpose and expiration verified.")

        # 7. Reuse of invitation must fail.
        duplicate = exchange_invitation_for_session(
            db,
            invitation_token,
        )

        assert duplicate is None

        print("PASS: Reused invitation rejected.")

        # 8. Invalid invitation must fail.
        invalid = exchange_invitation_for_session(
            db,
            "invalid-sms-invitation-token",
        )

        assert invalid is None

        print("PASS: Invalid invitation rejected.")

        # 9. Expired invitation must fail.
        expired_token = create_invitation(db, result_id)

        invitation = db.scalar(
            select(SMSInvitation).where(
                SMSInvitation.result_id == result_id
            )
        )

        invitation.expires_at = (
            datetime.now(timezone.utc) - timedelta(minutes=1)
        )

        db.commit()

        assert (
            exchange_invitation_for_session(db, expired_token)
            is None
        )

        print("PASS: Expired invitation rejected.")

        # 10. Revoked invitation must fail.
        revoked_token = create_invitation(db, result_id)

        invitation = db.scalar(
            select(SMSInvitation).where(
                SMSInvitation.result_id == result_id
            )
        )

        invitation.revoked_at = datetime.now(timezone.utc)
        db.commit()

        assert (
            exchange_invitation_for_session(db, revoked_token)
            is None
        )

        print("PASS: Revoked invitation rejected.")

        # 11. Company JWT must not be accepted as SMS session token.
        company_token = create_access_token(
            user_id="TEMP-USER",
            user_type="admin",
        )

        assert decode_sms_session_token(company_token) is None

        print("PASS: Company JWT rejected as SMS session token.")

        # 12. Invalid and expired session tokens.
        assert decode_sms_session_token("invalid-session-token") is None

        expired_session = jwt.encode(
            {
                "sub": employee.id,
                "result_id": result_id,
                "execution_id": execution_id,
                "purpose": "sms_session",
                "iat": datetime.now(timezone.utc) - timedelta(hours=2),
                "exp": datetime.now(timezone.utc) - timedelta(hours=1),
            },
            SECRET_KEY,
            algorithm=ALGORITHM,
        )

        assert decode_sms_session_token(expired_session) is None

        print("PASS: Invalid and expired session tokens rejected.")

        # 13. Missing SMS record must reject invitation.
        db.query(SimulatedSMS).filter(
            SimulatedSMS.result_id == result_id
        ).delete(synchronize_session=False)

        missing_sms_token = create_invitation(db, result_id)
        db.commit()

        assert (
            exchange_invitation_for_session(db, missing_sms_token)
            is None
        )

        print("PASS: Invitation rejected when SMS record is missing.")

        # Restore SMS record for subsequent tests.
        db.add(
            SimulatedSMS(
                result_id=result_id,
                sender_name="Security Team",
                message_body="Test simulated SMS.",
                status="DELIVERED",
            )
        )
        db.commit()

        # 14. Unapproved request must reject invitation.
        request.status = "PENDING"
        db.commit()

        unapproved_token = create_invitation(db, result_id)

        assert (
            exchange_invitation_for_session(db, unapproved_token)
            is None
        )

        print("PASS: Invitation rejected for unapproved request.")

        # Restore approval.
        request.status = "APPROVED"
        db.commit()

        # 15. Unconfirmed authorization must reject invitation.
        request.authorization_confirmed = False
        db.commit()

        unauthorized_token = create_invitation(db, result_id)

        assert (
            exchange_invitation_for_session(db, unauthorized_token)
            is None
        )

        print("PASS: Invitation rejected when authorization is unconfirmed.")


        print("SUCCESS: TEST 22 PASSED")

    finally:
        db.rollback()

        if result_id:
            db.query(SimulatedSMS).filter(
                SimulatedSMS.result_id == result_id
            ).delete(synchronize_session=False)

            db.query(SMSInvitation).filter(
                SMSInvitation.result_id == result_id
            ).delete(synchronize_session=False)

            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.result_id == result_id
            ).delete(synchronize_session=False)

        if execution_id:
            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id == execution_id
            ).delete(synchronize_session=False)

        if request_id:
            db.query(RequestEmployee).filter(
                RequestEmployee.request_id == request_id
            ).delete(synchronize_session=False)

            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()


# --------------------------------------------------
# TEST 23: SMS INVITATION EXCHANGE API
# --------------------------------------------------

def test_sms_invitation_exchange_api():
    print("\n[TEST 23] SMS invitation exchange API")

    db = SessionLocal()
    original_overrides = app.dependency_overrides.copy()

    request_id = None
    execution_id = None
    result_id = None

    try:
        # 1. Create approved simulation request.
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="SMS API Test Company",
            title="SMS API Exchange Test",
            objective="Test SMS invitation exchange endpoint.",
            employee_count=1,
            original_filename="sms_api_test.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()
        request_id = request.request_id

        # 2. Create employee.
        employee = RequestEmployee(
            request_id=request_id,
            employee_id="SMS-API-TEST-EMP",
            name="SMS API Test Employee",
            email="sms_api_test@example.com",
            department="Testing",
            job_role="Tester",
        )

        db.add(employee)
        db.flush()

        # 3. Create assessment execution.
        execution = SimulationExecution(
            request_id=request_id,
            status="COMPLETED",
            execution_mode="ASSESSMENT",
            assessment_mode=True,
            total_employees=1,
            completed_count=1,
            failed_count=0,
            dry_run=True,
        )

        db.add(execution)
        db.flush()
        execution_id = execution.execution_id

        # 4. Create employee result.
        result = EmployeeSimulationResult(
            execution_id=execution_id,
            employee_id=employee.id,
            status="COMPLETED",
            outcome="PENDING",
        )

        db.add(result)
        db.flush()
        result_id = result.result_id

        # 5. Create simulated SMS.
        sms = SimulatedSMS(
            result_id=result_id,
            sender_name="Security Team",
            message_body="Test simulated SMS.",
            status="DELIVERED",
        )

        db.add(sms)

        # 6. Generate invitation.
        invitation_token = create_invitation(db, result_id)

        db.commit()

        # 7. Override database dependency.
        def override_get_db():
            yield db

        app.dependency_overrides[get_db] = override_get_db

        with TestClient(app) as client:

            # --------------------------------------
            # Valid invitation exchange
            # --------------------------------------

            response = client.post(
                "/sms/session/exchange",
                json={
                    "invitation_token": invitation_token
                },
            )

            assert response.status_code == 200, (
                f"Expected 200, received "
                f"{response.status_code}: {response.text}"
            )

            data = response.json()

            assert data["access_token"]
            assert data["token_type"] == "bearer"
            assert data["expires_in"] == 1800

            payload = decode_sms_session_token(
                data["access_token"]
            )

            assert payload is not None
            assert payload["sub"] == employee.id
            assert payload["result_id"] == result_id
            assert payload["execution_id"] == execution_id

            print("PASS: Valid invitation exchanged through API.")
            print("PASS: API returned correct session response.")
            print("PASS: Returned token has correct employee scope.")

            # --------------------------------------
            # Reused invitation
            # --------------------------------------

            response = client.post(
                "/sms/session/exchange",
                json={
                    "invitation_token": invitation_token
                },
            )

            assert response.status_code == 401

            print("PASS: Reused invitation rejected by API.")

            # --------------------------------------
            # Invalid invitation
            # --------------------------------------

            response = client.post(
                "/sms/session/exchange",
                json={
                    "invitation_token": "invalid-invitation-token"
                },
            )

            assert response.status_code == 401

            print("PASS: Invalid invitation rejected by API.")

            # --------------------------------------
            # Expired invitation
            # --------------------------------------

            expired_token = create_invitation(db, result_id)

            invitation = db.scalar(
                select(SMSInvitation).where(
                    SMSInvitation.result_id == result_id
                )
            )

            invitation.expires_at = (
                datetime.now(timezone.utc)
                - timedelta(minutes=1)
            )

            db.commit()

            response = client.post(
                "/sms/session/exchange",
                json={
                    "invitation_token": expired_token
                },
            )

            assert response.status_code == 401

            print("PASS: Expired invitation rejected by API.")

            # --------------------------------------
            # Invalid request body
            # --------------------------------------

            response = client.post(
                "/sms/session/exchange",
                json={
                    "invitation_token": "short"
                },
            )

            assert response.status_code == 422

            print("PASS: Invalid request body rejected.")

        print("SUCCESS: TEST 23 PASSED")

    finally:
        # Restore original dependency overrides.
        app.dependency_overrides.clear()
        app.dependency_overrides.update(original_overrides)

        db.rollback()

        # Clean up temporary records.
        if result_id:
            db.query(SMSInvitation).filter(
                SMSInvitation.result_id == result_id
            ).delete(synchronize_session=False)

            db.query(SimulatedSMS).filter(
                SimulatedSMS.result_id == result_id
            ).delete(synchronize_session=False)

            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.result_id == result_id
            ).delete(synchronize_session=False)

        if execution_id:
            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id == execution_id
            ).delete(synchronize_session=False)

        if request_id:
            db.query(RequestEmployee).filter(
                RequestEmployee.request_id == request_id
            ).delete(synchronize_session=False)

            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()



def test_24_sms_inbox_api():
    print("\n[TEST 24] SMS inbox API")

    db = SessionLocal()
    original_overrides = app.dependency_overrides.copy()

    request_id = None
    execution_id = None
    result_id = None

    try:
        # 1. Create approved simulation request.
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="SMS Inbox Test Company",
            title="SMS Inbox Test",
            objective="Test SMS inbox endpoint.",
            employee_count=1,
            original_filename="sms_inbox_test.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()
        request_id = request.request_id

        # 2. Create employee.
        employee = RequestEmployee(
            request_id=request_id,
            employee_id="SMS-INBOX-TEST-EMP",
            name="SMS Inbox Test Employee",
            email="sms_inbox_test@example.com",
            department="Testing",
            job_role="Tester",
        )

        db.add(employee)
        db.flush()

        # 3. Create assessment execution.
        execution = SimulationExecution(
            request_id=request_id,
            status="COMPLETED",
            execution_mode="ASSESSMENT",
            assessment_mode=True,
            total_employees=1,
            completed_count=1,
            failed_count=0,
            dry_run=True,
        )

        db.add(execution)
        db.flush()
        execution_id = execution.execution_id

        # 4. Create employee result.
        result = EmployeeSimulationResult(
            execution_id=execution_id,
            employee_id=employee.id,
            status="COMPLETED",
            outcome="PENDING",
        )

        db.add(result)
        db.flush()
        result_id = result.result_id

        # 5. Create simulated SMS.
        sms = SimulatedSMS(
            result_id=result_id,
            sender_name="Security Team",
            message_body="Test simulated SMS inbox message.",
            training_url="https://example.com/training",
            status="DELIVERED",
        )

        db.add(sms)
        db.commit()

        # 6. Generate a valid SMS session token.
        invitation_token = create_invitation(db, result_id)
        db.commit()

        session_token = exchange_invitation_for_session(
            db=db,
            invitation_token=invitation_token,
        )

        assert session_token is not None
        db.commit()

        # 7. Override database dependency.
        def override_get_db():
            yield db

        app.dependency_overrides[get_db] = override_get_db

        with TestClient(app) as client:

            # --------------------------------------
            # Valid inbox request
            # --------------------------------------

            response = client.get(
                "/sms/inbox",
                headers={
                    "Authorization": f"Bearer {session_token}"
                },
            )

            assert response.status_code == 200, (
                f"Expected 200, received "
                f"{response.status_code}: {response.text}"
            )

            data = response.json()

            assert len(data["messages"]) == 1

            message = data["messages"][0]

            assert message["sms_id"] == sms.sms_id
            assert message["sender_name"] == "Security Team"
            assert message["message_body"] == (
                "Test simulated SMS inbox message."
            )
            assert message["training_url"] == (
                "https://example.com/training"
            )
            assert message["status"] == "DELIVERED"

            print("PASS: Authenticated employee retrieved SMS inbox.")
            print("PASS: Correct SMS message returned.")
            print("PASS: Response structure verified.")

            # --------------------------------------
            # Missing authentication
            # --------------------------------------

            response = client.get("/sms/inbox")

            assert response.status_code == 401

            print("PASS: Missing authentication rejected.")

            # --------------------------------------
            # Invalid token
            # --------------------------------------

            response = client.get(
                "/sms/inbox",
                headers={
                    "Authorization": "Bearer invalid-token"
                },
            )

            assert response.status_code == 401

            print("PASS: Invalid session token rejected.")

            # --------------------------------------
            # Company JWT rejected
            # --------------------------------------

            company_token = create_access_token(
                user_id="TEMP-USER",
                user_type="user",
            )

            response = client.get(
                "/sms/inbox",
                headers={
                    "Authorization": f"Bearer {company_token}"
                },
            )

            assert response.status_code == 401

            print("PASS: Company JWT rejected as SMS session.")

        print("SUCCESS: TEST 24 PASSED")

    finally:
        app.dependency_overrides = original_overrides

        if result_id:
            db.query(SMSInvitation).filter(
                SMSInvitation.result_id == result_id
            ).delete(synchronize_session=False)

            db.query(SimulatedSMS).filter(
                SimulatedSMS.result_id == result_id
            ).delete(synchronize_session=False)

            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.result_id == result_id
            ).delete(synchronize_session=False)

        if execution_id:
            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id == execution_id
            ).delete(synchronize_session=False)

        if request_id:
            db.query(RequestEmployee).filter(
                RequestEmployee.request_id == request_id
            ).delete(synchronize_session=False)

            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()



def test_25_sms_view_api():
    print("\n[TEST 25] SMS view API")

    db = SessionLocal()
    original_overrides = app.dependency_overrides.copy()

    request_id = None
    execution_id = None
    result_id = None
    sms_id = None

    try:
        # 1. Create approved request.
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="SMS View Test Company",
            title="SMS View Test",
            objective="Test SMS view tracking.",
            employee_count=1,
            original_filename="sms_view_test.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()
        request_id = request.request_id

        # 2. Create employee.
        employee = RequestEmployee(
            request_id=request_id,
            employee_id="SMS-VIEW-TEST-EMP",
            name="SMS View Test Employee",
            email="sms_view_test@example.com",
            department="Testing",
            job_role="Tester",
        )

        db.add(employee)
        db.flush()

        # 3. Create execution.
        execution = SimulationExecution(
            request_id=request_id,
            status="COMPLETED",
            execution_mode="ASSESSMENT",
            assessment_mode=True,
            total_employees=1,
            completed_count=1,
            failed_count=0,
            dry_run=True,
        )

        db.add(execution)
        db.flush()
        execution_id = execution.execution_id

        # 4. Create result.
        result = EmployeeSimulationResult(
            execution_id=execution_id,
            employee_id=employee.id,
            status="COMPLETED",
            outcome="PENDING",
        )

        db.add(result)
        db.flush()
        result_id = result.result_id

        # 5. Create SMS.
        sms = SimulatedSMS(
            result_id=result_id,
            sender_name="Security Team",
            message_body="Test SMS view tracking.",
            status="DELIVERED",
        )

        db.add(sms)
        db.commit()
        sms_id = sms.sms_id

        # 6. Generate SMS session token.
        invitation_token = create_invitation(db, result_id)
        db.commit()

        session_token = exchange_invitation_for_session(
            db=db,
            invitation_token=invitation_token,
        )

        assert session_token is not None
        db.commit()

        # 7. Override database dependency.
        def override_get_db():
            yield db

        app.dependency_overrides[get_db] = override_get_db

        with TestClient(app) as client:

            headers = {
                "Authorization": f"Bearer {session_token}"
            }

            # --------------------------------------
            # First view
            # --------------------------------------

            response = client.post(
                f"/sms/{sms_id}/view",
                headers=headers,
            )

            assert response.status_code == 200, (
                f"Expected 200, received "
                f"{response.status_code}: {response.text}"
            )

            data = response.json()

            assert data["status"] == "VIEWED"
            assert data["viewed_at"] is not None

            db.refresh(sms)

            assert sms.status == "VIEWED"
            assert sms.viewed_at is not None

            print("PASS: Authenticated employee viewed SMS.")
            print("PASS: SMS status updated to VIEWED.")
            print("PASS: viewed_at timestamp recorded.")

            # --------------------------------------
            # Verify behavior event
            # --------------------------------------

            events = db.query(EmployeeBehaviorEvent).filter(
                EmployeeBehaviorEvent.result_id == result_id,
                EmployeeBehaviorEvent.event_type == "SMS_VIEWED",
            ).all()

            assert len(events) == 1

            print("PASS: SMS_VIEWED event recorded.")

            original_viewed_at = sms.viewed_at

            # --------------------------------------
            # Repeated view
            # --------------------------------------

            response = client.post(
                f"/sms/{sms_id}/view",
                headers=headers,
            )

            assert response.status_code == 200

            db.refresh(sms)

            assert sms.viewed_at == original_viewed_at

            events = db.query(EmployeeBehaviorEvent).filter(
                EmployeeBehaviorEvent.result_id == result_id,
                EmployeeBehaviorEvent.event_type == "SMS_VIEWED",
            ).all()

            assert len(events) == 1

            print("PASS: Repeated view did not create duplicate event.")

            # --------------------------------------
            # Invalid SMS ID
            # --------------------------------------

            response = client.post(
                "/sms/invalid-sms-id/view",
                headers=headers,
            )

            assert response.status_code == 404

            print("PASS: Invalid SMS ID rejected.")

            # --------------------------------------
            # Missing authentication
            # --------------------------------------

            response = client.post(
                f"/sms/{sms_id}/view",
            )

            assert response.status_code == 401

            print("PASS: Missing authentication rejected.")

        print("SUCCESS: TEST 25 PASSED")

    finally:
        app.dependency_overrides = original_overrides

        if result_id:
            db.query(EmployeeBehaviorEvent).filter(
                EmployeeBehaviorEvent.result_id == result_id
            ).delete(synchronize_session=False)

            db.query(SMSInvitation).filter(
                SMSInvitation.result_id == result_id
            ).delete(synchronize_session=False)

            db.query(SimulatedSMS).filter(
                SimulatedSMS.result_id == result_id
            ).delete(synchronize_session=False)

            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.result_id == result_id
            ).delete(synchronize_session=False)

        if execution_id:
            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id == execution_id
            ).delete(synchronize_session=False)

        if request_id:
            db.query(RequestEmployee).filter(
                RequestEmployee.request_id == request_id
            ).delete(synchronize_session=False)

            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()



def test_26_sms_click_api():
    print("\n[TEST 26] SMS click API")

    db = SessionLocal()
    original_overrides = app.dependency_overrides.copy()

    request_id = None
    execution_id = None
    result_id = None
    sms_id = None

    try:
        # 1. Create approved request.
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="SMS Click Test Company",
            title="SMS Click Test",
            objective="Test SMS click tracking.",
            employee_count=1,
            original_filename="sms_click_test.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()
        request_id = request.request_id

        # 2. Create employee.
        employee = RequestEmployee(
            request_id=request_id,
            employee_id="SMS-CLICK-TEST-EMP",
            name="SMS Click Test Employee",
            email="sms_click_test@example.com",
            department="Testing",
            job_role="Tester",
        )

        db.add(employee)
        db.flush()

        # 3. Create execution.
        execution = SimulationExecution(
            request_id=request_id,
            status="COMPLETED",
            execution_mode="ASSESSMENT",
            assessment_mode=True,
            total_employees=1,
            completed_count=1,
            failed_count=0,
            dry_run=True,
        )

        db.add(execution)
        db.flush()
        execution_id = execution.execution_id

        # 4. Create result.
        result = EmployeeSimulationResult(
            execution_id=execution_id,
            employee_id=employee.id,
            status="COMPLETED",
            outcome="PENDING",
        )

        db.add(result)
        db.flush()
        result_id = result.result_id

        # 5. Create SMS with training URL.
        sms = SimulatedSMS(
            result_id=result_id,
            sender_name="Security Team",
            message_body="Test SMS click tracking.",
            training_url="https://example.com/training",
            status="DELIVERED",
        )

        db.add(sms)
        db.commit()
        sms_id = sms.sms_id

        # 6. Generate session token.
        invitation_token = create_invitation(db, result_id)
        db.commit()

        session_token = exchange_invitation_for_session(
            db=db,
            invitation_token=invitation_token,
        )

        assert session_token is not None
        db.commit()

        # 7. Override database dependency.
        def override_get_db():
            yield db

        app.dependency_overrides[get_db] = override_get_db

        with TestClient(app) as client:

            headers = {
                "Authorization": f"Bearer {session_token}"
            }

            # --------------------------------------
            # First click
            # --------------------------------------

            response = client.post(
                f"/sms/{sms_id}/click",
                headers=headers,
            )

            assert response.status_code == 200, (
                f"Expected 200, received "
                f"{response.status_code}: {response.text}"
            )

            data = response.json()

            assert data["status"] == "CLICKED"
            assert data["clicked_at"] is not None
            assert data["training_url"] == (
                "https://example.com/training"
            )

            db.refresh(sms)

            assert sms.status == "CLICKED"
            assert sms.clicked_at is not None

            print("PASS: Authenticated employee clicked SMS.")
            print("PASS: SMS status updated to CLICKED.")
            print("PASS: Click timestamp recorded.")
            print("PASS: Stored training URL returned.")

            # --------------------------------------
            # Verify click behavior event
            # --------------------------------------

            events = db.query(EmployeeBehaviorEvent).filter(
                EmployeeBehaviorEvent.result_id == result_id,
                EmployeeBehaviorEvent.event_type == "SMS_CLICKED",
            ).all()

            assert len(events) == 1

            print("PASS: SMS_CLICKED event recorded.")

            original_clicked_at = sms.clicked_at

            # --------------------------------------
            # Repeated click
            # --------------------------------------

            response = client.post(
                f"/sms/{sms_id}/click",
                headers=headers,
            )

            assert response.status_code == 200

            db.refresh(sms)

            assert sms.clicked_at == original_clicked_at

            events = db.query(EmployeeBehaviorEvent).filter(
                EmployeeBehaviorEvent.result_id == result_id,
                EmployeeBehaviorEvent.event_type == "SMS_CLICKED",
            ).all()

            assert len(events) == 1

            print("PASS: Repeated click did not create duplicate event.")

            # --------------------------------------
            # Missing training URL
            # --------------------------------------

            sms.training_url = None
            db.commit()

            response = client.post(
                f"/sms/{sms_id}/click",
                headers=headers,
            )

            assert response.status_code == 400

            print("PASS: Missing training URL rejected.")

            # --------------------------------------
            # Invalid SMS ID
            # --------------------------------------

            response = client.post(
                "/sms/invalid-sms-id/click",
                headers=headers,
            )

            assert response.status_code == 404

            print("PASS: Invalid SMS ID rejected.")

            # --------------------------------------
            # Missing authentication
            # --------------------------------------

            response = client.post(
                f"/sms/{sms_id}/click",
            )

            assert response.status_code == 401

            print("PASS: Missing authentication rejected.")

        # --------------------------------------
        # Verify existing view event is preserved
        # --------------------------------------

        events = db.query(EmployeeBehaviorEvent).filter(
            EmployeeBehaviorEvent.result_id == result_id,
        ).all()

        event_types = [event.event_type for event in events]

        assert event_types.count("SMS_CLICKED") == 1

        print("PASS: Click tracking preserved existing event history.")

        print("SUCCESS: TEST 26 PASSED")

    finally:
        app.dependency_overrides = original_overrides

        if result_id:
            db.query(EmployeeBehaviorEvent).filter(
                EmployeeBehaviorEvent.result_id == result_id
            ).delete(synchronize_session=False)

            db.query(SMSInvitation).filter(
                SMSInvitation.result_id == result_id
            ).delete(synchronize_session=False)

            db.query(SimulatedSMS).filter(
                SimulatedSMS.result_id == result_id
            ).delete(synchronize_session=False)

            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.result_id == result_id
            ).delete(synchronize_session=False)

        if execution_id:
            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id == execution_id
            ).delete(synchronize_session=False)

        if request_id:
            db.query(RequestEmployee).filter(
                RequestEmployee.request_id == request_id
            ).delete(synchronize_session=False)

            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()


def test_27_sms_report_api():
    print("\n[TEST 27] SMS report API")

    from datetime import datetime, timezone
    from fastapi.testclient import TestClient
    from backend.SMS.models import SimulatedSMS, SMSInvitation
    from backend.Executions.models import (
        EmployeeBehaviorEvent,
        EmployeeSimulationResult,
        SimulationExecution,
        EmailTracking,
    )
    from backend.Employees.models import CompanyEmployee
    from backend.Requests.models import RequestEmployee, SimulationRequest
    from backend.Executions.event_service import record_behavior_event
    from backend.SMS.token_service import create_invitation
    from backend.SMS.session_service import exchange_invitation_for_session
    from backend.auth.database import get_db
    from backend.app import app

    db = SessionLocal()

    request = None
    employee = None
    execution = None
    result = None
    sms = None
    invitation = None

    try:
        # Create test request
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="SMS Report Test Company",
            title="SMS Report Test",
            objective="Test SMS reporting.",
            employee_count=1,
            original_filename="sms_report_test.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )
        db.add(request)
        db.flush()

        # Create employee
        employee = RequestEmployee(
            request_id=request.request_id,
            employee_id="report-test-employee",
            name="Report Test Employee",
            email=f"report-{uuid.uuid4().hex[:8]}@example.com",
            department="Engineering",
            job_role="Software Engineer",
        )
        db.add(employee)
        db.flush()

        # Create execution
        execution = SimulationExecution(
            execution_id=str(uuid.uuid4()),
            request_id=request.request_id,
            status="COMPLETED",
            execution_mode="ASSESSMENT",
            total_employees=1,
            completed_count=1,
            failed_count=0,
        )
        db.add(execution)
        db.flush()

        # Create result
        result = EmployeeSimulationResult(
            result_id=str(uuid.uuid4()),
            execution_id=execution.execution_id,
            employee_id=employee.id,
            status="COMPLETED",
        )
        db.add(result)
        db.flush()

        # Create simulated SMS
        sms = SimulatedSMS(
            result_id=result.result_id,
            sender_name="Test Sender",
            message_body="This is a safe simulated training message.",
            training_url="https://example.com/training",
            status="QUEUED",
        )
        db.add(sms)
        db.flush()

        # Generate invitation and exchange for session token
        raw_token = create_invitation(db, result.result_id)
        db.flush()

        session_token = exchange_invitation_for_session(
            db=db,
            invitation_token=raw_token,
        )
        assert session_token is not None
        db.commit()

        # Create previous behavior history
        record_behavior_event(
            db=db,
            result_id=result.result_id,
            event_type="SMS_VIEWED",
        )
        record_behavior_event(
            db=db,
            result_id=result.result_id,
            event_type="SMS_CLICKED",
        )
        db.commit()

        # Set up API client
        def override_get_db():
            try:
                yield db
            finally:
                pass

        app.dependency_overrides[get_db] = override_get_db

        client = TestClient(app)
        headers = {"Authorization": f"Bearer {session_token}"}

        # First report
        response = client.post(
            f"/sms/{sms.sms_id}/report",
            headers=headers,
        )

        assert response.status_code == 200, response.text
        data = response.json()

        print("PASS: Authenticated employee reported SMS.")

        assert data["status"] == "REPORTED"
        print("PASS: SMS status updated to REPORTED.")

        assert data["reported_at"] is not None
        print("PASS: Report timestamp recorded.")

        # Verify report event
        report_events = (
            db.query(EmployeeBehaviorEvent)
            .filter(
                EmployeeBehaviorEvent.result_id == result.result_id,
                EmployeeBehaviorEvent.event_type == "SMS_REPORTED",
            )
            .all()
        )
        assert len(report_events) == 1
        print("PASS: SMS_REPORTED event recorded.")

        # Repeated report
        response = client.post(
            f"/sms/{sms.sms_id}/report",
            headers=headers,
        )

        assert response.status_code == 200, response.text

        report_events = (
            db.query(EmployeeBehaviorEvent)
            .filter(
                EmployeeBehaviorEvent.result_id == result.result_id,
                EmployeeBehaviorEvent.event_type == "SMS_REPORTED",
            )
            .all()
        )
        assert len(report_events) == 1
        print("PASS: Repeated report did not create duplicate event.")

        # Verify previous event history is preserved
        event_types = {
            event.event_type
            for event in db.query(EmployeeBehaviorEvent)
            .filter(
                EmployeeBehaviorEvent.result_id == result.result_id
            )
            .all()
        }

        assert {
            "SMS_VIEWED",
            "SMS_CLICKED",
            "SMS_REPORTED",
        }.issubset(event_types)

        print("PASS: Previous SMS event history preserved.")

        # Invalid SMS ID
        response = client.post(
            f"/sms/{uuid.uuid4()}/report",
            headers=headers,
        )
        assert response.status_code == 404
        print("PASS: Invalid SMS ID rejected.")

        # Missing authentication
        response = client.post(
            f"/sms/{sms.sms_id}/report",
        )
        assert response.status_code == 401
        print("PASS: Missing authentication rejected.")

        print("SUCCESS: TEST 27 PASSED")

    except Exception:
        db.rollback()
        raise

    finally:
        app.dependency_overrides.pop(get_db, None)

        if result is not None:
            db.query(EmployeeBehaviorEvent).filter(
                EmployeeBehaviorEvent.result_id == result.result_id
            ).delete(synchronize_session=False)
            db.query(EmailTracking).filter(
                EmailTracking.result_id == result.result_id
            ).delete(synchronize_session=False)
            db.query(SMSInvitation).filter(
                SMSInvitation.result_id == result.result_id
            ).delete(synchronize_session=False)

        if sms is not None:
            db.query(SimulatedSMS).filter(
                SimulatedSMS.sms_id == sms.sms_id
            ).delete(synchronize_session=False)

        if result is not None:
            persisted_result = db.get(
                EmployeeSimulationResult, result.result_id
            )
            if persisted_result is not None:
                db.delete(persisted_result)

        if execution is not None:
            persisted_execution = db.get(
                SimulationExecution, execution.execution_id
            )
            if persisted_execution is not None:
                db.delete(persisted_execution)

        if employee is not None and employee.id is not None:
            persisted_employee = db.get(
                RequestEmployee, employee.id
            )
            if persisted_employee is not None:
                db.delete(persisted_employee)

        if request is not None and request.request_id is not None:
            persisted_request = db.get(
                SimulationRequest, request.request_id
            )
            if persisted_request is not None:
                db.delete(persisted_request)

        db.commit()
        db.close()


def test_28_socket_io_authentication():
    print("\n[TEST 28] Socket.IO authentication")

    db = SessionLocal()

    request = None
    employee = None
    execution = None
    result = None
    sms = None

    try:
        # 1. Create an approved simulation request.
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="Socket Test Company",
            title="Socket Authentication Test",
            objective="Test employee Socket.IO authentication.",
            employee_count=1,
            original_filename="socket_test.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()

        # 2. Create employee.
        employee = RequestEmployee(
            request_id=request.request_id,
            employee_id="SOCKET-TEST-EMP",
            name="Socket Test Employee",
            email="socket_test@example.com",
            department="Testing",
            job_role="Tester",
        )

        db.add(employee)
        db.flush()

        # 3. Create assessment execution.
        execution = SimulationExecution(
            request_id=request.request_id,
            status="COMPLETED",
            execution_mode="ASSESSMENT",
            assessment_mode=True,
            total_employees=1,
            completed_count=1,
            failed_count=0,
            dry_run=True,
        )

        db.add(execution)
        db.flush()

        # 4. Create employee simulation result.
        result = EmployeeSimulationResult(
            execution_id=execution.execution_id,
            employee_id=employee.id,
            status="COMPLETED",
            outcome="PENDING",
        )

        db.add(result)
        db.flush()

        # 5. Create simulated SMS.
        sms = SimulatedSMS(
            result_id=result.result_id,
            sender_name="Security Team",
            message_body="Socket authentication test message.",
            status="DELIVERED",
        )

        db.add(sms)

        # 6. Generate and exchange invitation.
        invitation_token = create_invitation(
            db,
            result.result_id,
        )

        db.commit()

        session_token = exchange_invitation_for_session(
            db,
            invitation_token,
        )

        assert session_token is not None
        db.commit()

        # 7. Create a company-user JWT.
        company_token = create_access_token(
            user_id="SOCKET-FAKE-COMPANY",
            user_type="user",
        )

        async def run_socket_tests():

            server_url = "http://localhost:8000"

            async def assert_rejected(auth, label):
                client = socketio.AsyncClient(
                    reconnection=False,
                )
                received_events = asyncio.Queue()

                @client.on("sms_update")
                async def on_sms_update(data):
                    await received_events.put(data)
                try:
                    await client.connect(
                        server_url,
                        auth=auth,
                        transports=["websocket"],
                        wait_timeout=5,
                    )

                except socketio.exceptions.ConnectionError:
                    print(f"PASS: {label} rejected.")
                    return

                finally:
                    if client.connected:
                        await client.disconnect()

                raise AssertionError(
                    f"{label} should have been rejected."
                )

            # Missing authentication.
            await assert_rejected(
                None,
                "Missing authentication",
            )

            # Invalid JWT.
            await assert_rejected(
                {"token": "invalid.jwt.token"},
                "Invalid JWT",
            )

            # Company account JWT.
            await assert_rejected(
                {"token": company_token},
                "Company-user JWT",
            )

            # Valid employee SMS session.
            client = socketio.AsyncClient(
                reconnection=False,
            )

            try:
                await client.connect(
                    server_url,
                    auth={"token": session_token},
                    transports=["websocket"],
                    wait_timeout=5,
                )

                assert client.connected

                print(
                    "PASS: Valid employee SMS session connected."
                )

            finally:
                if client.connected:
                    await client.disconnect()

        asyncio.run(run_socket_tests())

        print("SUCCESS: TEST 28 PASSED")

    finally:
        # Restore database state.
        if result is not None:
            db.query(EmployeeBehaviorEvent).filter(
                EmployeeBehaviorEvent.result_id == result.result_id
            ).delete(synchronize_session=False)

            db.query(EmailTracking).filter(
                EmailTracking.result_id == result.result_id
            ).delete(synchronize_session=False)

            db.query(SMSInvitation).filter(
                SMSInvitation.result_id == result.result_id
            ).delete(synchronize_session=False)

        if sms is not None:
            db.query(SimulatedSMS).filter(
                SimulatedSMS.sms_id == sms.sms_id
            ).delete(synchronize_session=False)

        if result is not None:
            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.result_id == result.result_id
            ).delete(synchronize_session=False)

        if execution is not None:
            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id == execution.execution_id
            ).delete(synchronize_session=False)

        if employee is not None:
            db.query(RequestEmployee).filter(
                RequestEmployee.id == employee.id
            ).delete(synchronize_session=False)

        if request is not None:
            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request.request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()



def test_29_socket_io_event_delivery_and_isolation():
    print("\n[TEST 29] Socket.IO event delivery and room isolation")

    from backend.API.socket_publisher import publish_employee_event

    db = SessionLocal()

    request = None
    employees = []
    results = []
    executions = []
    sms_records = []

    try:
        # 1. Create one approved request for two employees.
        request = SimulationRequest(
            requested_by="TEMP-USER",
            company_name="Socket Delivery Test Company",
            title="Socket Delivery Test",
            objective="Test private Socket.IO event delivery.",
            employee_count=2,
            original_filename="socket_delivery_test.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()

        session_tokens = []

        # 2. Create separate employee sessions.
        for index in range(2):
            employee = RequestEmployee(
                request_id=request.request_id,
                employee_id=f"SOCKET-DELIVERY-EMP-{index}",
                name=f"Socket Delivery Employee {index}",
                email=f"socket_delivery_{index}@example.com",
                department="Testing",
                job_role="Tester",
            )

            db.add(employee)
            db.flush()
            employees.append(employee)

            execution = SimulationExecution(
                request_id=request.request_id,
                status="COMPLETED",
                execution_mode="ASSESSMENT",
                assessment_mode=True,
                total_employees=1,
                completed_count=1,
                failed_count=0,
                dry_run=True,
            )

            db.add(execution)
            db.flush()
            executions.append(execution)

            result = EmployeeSimulationResult(
                execution_id=execution.execution_id,
                employee_id=employee.id,
                status="COMPLETED",
                outcome="PENDING",
            )

            db.add(result)
            db.flush()
            results.append(result)

            sms = SimulatedSMS(
                result_id=result.result_id,
                sender_name="Security Team",
                message_body="Socket delivery isolation test.",
                status="DELIVERED",
            )

            db.add(sms)
            db.flush()
            sms_records.append(sms)

            invitation_token = create_invitation(
                db,
                result.result_id,
            )

            db.commit()

            session_token = exchange_invitation_for_session(
                db,
                invitation_token,
            )

            assert session_token is not None
            db.commit()

            session_tokens.append(session_token)

        # 3. Connect both employees simultaneously.
        async def run_delivery_test():
            server_url = "http://localhost:8000"

            employee_a = socketio.AsyncClient(reconnection=False)
            employee_b = socketio.AsyncClient(reconnection=False)

            events_a = asyncio.Queue()
            events_b = asyncio.Queue()

            @employee_a.on("sms_update")
            async def on_employee_a_event(data):
                await events_a.put(data)

            @employee_b.on("sms_update")
            async def on_employee_b_event(data):
                await events_b.put(data)

            try:
                await employee_a.connect(
                    server_url,
                    auth={"token": session_tokens[0]},
                    transports=["websocket"],
                    wait_timeout=5,
                )

                await employee_b.connect(
                    server_url,
                    auth={"token": session_tokens[1]},
                    transports=["websocket"],
                    wait_timeout=5,
                )

                assert employee_a.connected
                assert employee_b.connected

                print("PASS: Both employee sessions connected.")

                # 4. Publish an event only to Employee A's room.
                event_payload = {
                    "message": "Private delivery test",
                    "result_id": results[0].result_id,
                }

                await publish_employee_event(
                    result_id=results[0].result_id,
                    event="sms_update",
                    data=event_payload,
                )

                # 5. Employee A must receive the event.
                received_a = await asyncio.wait_for(
                    events_a.get(),
                    timeout=5,
                )

                assert received_a == event_payload

                print("PASS: Target employee received the event.")

                # 6. Employee B must not receive Employee A's event.
                try:
                    await asyncio.wait_for(
                        events_b.get(),
                        timeout=1,
                    )

                    raise AssertionError(
                        "Employee B received another employee's event."
                    )

                except asyncio.TimeoutError:
                    print(
                        "PASS: Other employee did not receive the event."
                    )

            finally:
                if employee_a.connected:
                    await employee_a.disconnect()

                if employee_b.connected:
                    await employee_b.disconnect()

        asyncio.run(run_delivery_test())

        print("SUCCESS: TEST 29 PASSED")

    finally:
        # 7. Clean up test records.
        result_ids = [result.result_id for result in results]
        execution_ids = [
            execution.execution_id for execution in executions
        ]
        employee_ids = [employee.id for employee in employees]

        if result_ids:
            db.query(EmployeeBehaviorEvent).filter(
                EmployeeBehaviorEvent.result_id.in_(result_ids)
            ).delete(synchronize_session=False)

            db.query(EmailTracking).filter(
                EmailTracking.result_id.in_(result_ids)
            ).delete(synchronize_session=False)

            db.query(SMSInvitation).filter(
                SMSInvitation.result_id.in_(result_ids)
            ).delete(synchronize_session=False)

            db.query(SimulatedSMS).filter(
                SimulatedSMS.result_id.in_(result_ids)
            ).delete(synchronize_session=False)

            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.result_id.in_(result_ids)
            ).delete(synchronize_session=False)

        if execution_ids:
            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id.in_(execution_ids)
            ).delete(synchronize_session=False)

        if employee_ids:
            db.query(RequestEmployee).filter(
                RequestEmployee.id.in_(employee_ids)
            ).delete(synchronize_session=False)

        if request is not None:
            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request.request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()


def test_execution_channel_selection():
    print("\n[TEST 30] Execution channel selection")

    db = SessionLocal()
    request_ids = []
    execution_ids = []

    try:
        admin_user = db.get(User, "ADMIN")
        assert admin_user is not None

        admin_token = create_access_token(
            user_id=admin_user.user_id,
            user_type=admin_user.user_type,
        )

        admin_headers = {
            "Authorization": f"Bearer {admin_token}"
        }

        # Create two independent approved requests.
        requests = []

        for index in range(2):
            request = SimulationRequest(
                requested_by="ADMIN",
                company_name="Channel Test Company",
                title=f"Channel Test {index}",
                objective="Test execution channel selection.",
                employee_count=1,
                original_filename=f"channel_test_{index}.csv",
                authorization_confirmed=True,
                status="APPROVED",
            )

            db.add(request)
            db.flush()

            employee = RequestEmployee(
                request_id=request.request_id,
                employee_id=f"CHANNEL-EMP-{uuid.uuid4().hex[:8]}",
                name="Channel Test Employee",
                email=f"channel_{uuid.uuid4().hex[:8]}@example.com",
                department="Testing",
                job_role="Tester",
            )

            db.add(employee)
            requests.append(request)
            request_ids.append(request.request_id)

        db.commit()

        with TestClient(app) as client:
            # Mock the queue so no background execution starts.
            with patch(
                "backend.Executions.router.simulation_queue.enqueue"
            ) as mock_enqueue:

                mock_enqueue.side_effect = [
                    SimpleNamespace(id="test-email-job"),
                    SimpleNamespace(id="test-sms-job"),
                ]

                payloads = [
                    {
                        "scenario": "Test email channel selection",
                        "persuasion_technique": "Urgency",
                    },
                    {
                        "scenario": "Test SMS channel selection",
                        "persuasion_technique": "Authority",
                        "channel": "SMS",
                    },
                ]

                expected_channels = ["EMAIL", "SMS"]

                for request, payload, expected_channel in zip(
                    requests,
                    payloads,
                    expected_channels,
                ):
                    response = client.post(
                        f"/executions/{request.request_id}/launch",
                        json=payload,
                        headers=admin_headers,
                    )

                    assert response.status_code == 201, (
                        f"Launch failed: {response.status_code} "
                        f"{response.text}"
                    )

                    data = response.json()

                    assert data["channel"] == expected_channel
                    assert data["status"] == "QUEUED"
                    assert data["total_employees"] == 1
                    assert data["rq_job_id"] is not None

                    execution_ids.append(data["execution_id"])

                    print(
                        f"PASS: {expected_channel} execution created."
                    )

                assert mock_enqueue.call_count == 2

                # Verify invalid channel is rejected by Pydantic.
                response = client.post(
                    f"/executions/{requests[0].request_id}/launch",
                    json={
                        "scenario": "Invalid channel test",
                        "persuasion_technique": "Urgency",
                        "channel": "BOTH",
                    },
                    headers=admin_headers,
                )

                assert response.status_code == 422

                print("PASS: Invalid channel rejected.")

        # Verify the persisted execution records.
        db.expire_all()

        for execution_id, expected_channel in zip(
            execution_ids,
            ["EMAIL", "SMS"],
        ):
            execution = db.get(
                SimulationExecution,
                execution_id,
            )

            assert execution is not None
            assert execution.channel == expected_channel

        print("PASS: Channel values persisted correctly.")

        print("SUCCESS: TEST 30 PASSED")

    finally:
        # Remove dependent records before their parent records.
        for execution_id in execution_ids:
            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.execution_id == execution_id
            ).delete(synchronize_session=False)

        for execution_id in execution_ids:
            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id == execution_id
            ).delete(synchronize_session=False)

        for request_id in request_ids:
            db.query(RequestEmployee).filter(
                RequestEmployee.request_id == request_id
            ).delete(synchronize_session=False)

            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()


# --------------------------------------------------
# TEST 31: ADMIN SMS INVITATION GENERATION API
# --------------------------------------------------

def test_31_admin_sms_invitation_generation_api():
    print("\n[TEST 31] Admin SMS invitation generation API")

    db = SessionLocal()
    original_overrides = app.dependency_overrides.copy()

    request_id = None
    execution_id = None
    result_id = None

    try:
        # 1. Retrieve existing admin and regular user.
        admin_user = db.get(User, "ADMIN")
        regular_user = db.get(User, "TEMP-USER")

        assert admin_user is not None
        assert regular_user is not None
        assert admin_user.user_type.lower() == "admin"

        admin_token = create_access_token(
            user_id=admin_user.user_id,
            user_type=admin_user.user_type,
        )

        regular_token = create_access_token(
            user_id=regular_user.user_id,
            user_type=regular_user.user_type,
        )

        admin_headers = {
            "Authorization": f"Bearer {admin_token}"
        }

        regular_headers = {
            "Authorization": f"Bearer {regular_token}"
        }

        # 2. Create an approved and authorized request.
        request = SimulationRequest(
            requested_by=admin_user.user_id,
            company_name="SMS Invitation Admin Test",
            title="Admin Invitation Test",
            objective="Test admin SMS invitation generation.",
            employee_count=1,
            original_filename="admin_sms_test.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()
        request_id = request.request_id

        # 3. Create employee.
        employee = RequestEmployee(
            request_id=request_id,
            employee_id="ADMIN-SMS-TEST-EMP",
            name="Admin SMS Test Employee",
            email="admin_sms_test@example.com",
            department="Testing",
            job_role="Tester",
        )

        db.add(employee)
        db.flush()

        # 4. Create SMS execution.
        execution = SimulationExecution(
            request_id=request_id,
            status="COMPLETED",
            channel="SMS",
            execution_mode="ASSESSMENT",
            assessment_mode=True,
            total_employees=1,
            completed_count=1,
            failed_count=0,
            dry_run=True,
        )

        db.add(execution)
        db.flush()
        execution_id = execution.execution_id

        # 5. Create employee result.
        result = EmployeeSimulationResult(
            execution_id=execution_id,
            employee_id=employee.id,
            status="COMPLETED",
            outcome="PENDING",
        )

        db.add(result)
        db.flush()
        result_id = result.result_id

        # 6. Create simulated SMS.
        sms = SimulatedSMS(
            result_id=result_id,
            sender_name="Security Team",
            message_body="Admin invitation test message.",
            status="DELIVERED",
        )

        db.add(sms)
        db.commit()

        # 7. Override database dependency.
        def override_get_db():
            yield db

        app.dependency_overrides[get_db] = override_get_db

        endpoint = (
            f"/sms/admin/executions/{execution_id}"
            f"/employees/{result_id}/invitation"
        )

        with TestClient(app) as client:

            # --------------------------------------
            # Valid admin request
            # --------------------------------------

            response = client.post(
                endpoint,
                headers=admin_headers,
            )

            assert response.status_code == 200, (
                f"Expected 200, received "
                f"{response.status_code}: {response.text}"
            )

            data = response.json()

            first_token = data["invitation_token"]
            assert first_token

            invitation = db.scalar(
                select(SMSInvitation).where(
                    SMSInvitation.result_id == result_id
                )
            )

            assert invitation is not None
            assert invitation.expires_at.isoformat() == data["expires_at"]

            assert (
                hash_invitation_token(first_token)
                == invitation.token_hash
            )

            print("PASS: Admin successfully generated invitation.")
            print("PASS: Returned token matches stored token hash.")
            print("PASS: Invitation expiry matches database.")

            # --------------------------------------
            # Missing authentication
            # --------------------------------------

            response = client.post(endpoint)

            assert response.status_code == 401

            print("PASS: Missing authentication rejected.")

            # --------------------------------------
            # Non-admin authentication
            # --------------------------------------

            response = client.post(
                endpoint,
                headers=regular_headers,
            )

            assert response.status_code == 403

            print("PASS: Non-admin user rejected.")

            # --------------------------------------
            # Invalid result association
            # --------------------------------------

            response = client.post(
                f"/sms/admin/executions/{execution_id}"
                f"/employees/INVALID-RESULT/invitation",
                headers=admin_headers,
            )

            assert response.status_code == 404

            print("PASS: Invalid employee result rejected.")

            # --------------------------------------
            # Non-SMS execution
            # --------------------------------------

            original_channel = execution.channel
            execution.channel = "EMAIL"
            db.commit()

            response = client.post(
                endpoint,
                headers=admin_headers,
            )

            assert response.status_code == 404

            execution.channel = original_channel
            db.commit()

            print("PASS: Non-SMS execution rejected.")

            # --------------------------------------
            # Unapproved request
            # --------------------------------------

            request.status = "PENDING"
            db.commit()

            response = client.post(
                endpoint,
                headers=admin_headers,
            )

            assert response.status_code == 403

            request.status = "APPROVED"
            db.commit()

            print("PASS: Unapproved simulation rejected.")

            # --------------------------------------
            # Unconfirmed authorization
            # --------------------------------------

            request.authorization_confirmed = False
            db.commit()

            response = client.post(
                endpoint,
                headers=admin_headers,
            )

            assert response.status_code == 403

            request.authorization_confirmed = True
            db.commit()

            print("PASS: Unconfirmed authorization rejected.")

            # --------------------------------------
            # Invitation rotation
            # --------------------------------------

            response = client.post(
                endpoint,
                headers=admin_headers,
            )

            assert response.status_code == 200

            second_token = response.json()["invitation_token"]

            assert second_token != first_token

            assert (
                hash_invitation_token(second_token)
                != hash_invitation_token(first_token)
            )

            assert (
                consume_invitation(db, first_token)
                is None
            )

            assert (
                consume_invitation(db, second_token)
                == result_id
            )

            db.commit()

            print("PASS: New invitation invalidates previous token.")
            print("PASS: New invitation can be consumed successfully.")

        print("SUCCESS: TEST 31 PASSED")

    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(original_overrides)

        db.rollback()

        if result_id:
            db.query(SMSInvitation).filter(
                SMSInvitation.result_id == result_id
            ).delete(synchronize_session=False)

            db.query(SimulatedSMS).filter(
                SimulatedSMS.result_id == result_id
            ).delete(synchronize_session=False)

            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.result_id == result_id
            ).delete(synchronize_session=False)

        if execution_id:
            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id == execution_id
            ).delete(synchronize_session=False)

        if request_id:
            db.query(RequestEmployee).filter(
                RequestEmployee.request_id == request_id
            ).delete(synchronize_session=False)

            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()


# --------------------------------------------------
# TEST 32: EMAIL REPLY TRACKING API
# --------------------------------------------------

def test_32_email_reply_tracking_api():
    print("\n[TEST 32] Email reply tracking API")

    db = SessionLocal()
    original_overrides = app.dependency_overrides.copy()

    request_id = None
    execution_id = None
    result_id = None

    try:
        # 1. Get admin and regular user.
        admin = db.get(User, "ADMIN")
        regular_user = db.get(User, "TEMP-USER")

        assert admin is not None
        assert regular_user is not None

        admin_headers = {
            "Authorization": f"Bearer {create_access_token(admin.user_id, admin.user_type)}"
        }

        regular_headers = {
            "Authorization": f"Bearer {create_access_token(regular_user.user_id, regular_user.user_type)}"
        }

        # 2. Create an approved request.
        request = SimulationRequest(
            requested_by=admin.user_id,
            company_name="Email Reply Test Company",
            title="Email Reply Tracking Test",
            objective="Test email reply tracking.",
            employee_count=1,
            original_filename="reply_test.csv",
            authorization_confirmed=True,
            status="APPROVED",
        )

        db.add(request)
        db.flush()
        request_id = request.request_id

        # 3. Create employee.
        employee = RequestEmployee(
            request_id=request_id,
            employee_id="REPLY-TEST-EMP",
            name="Reply Test Employee",
            email="reply_test@example.com",
            department="Testing",
            job_role="Tester",
        )

        db.add(employee)
        db.flush()

        # 4. Create a real EMAIL execution.
        execution = SimulationExecution(
            request_id=request_id,
            status="COMPLETED",
            channel="EMAIL",
            total_employees=1,
            completed_count=1,
            failed_count=0,
            dry_run=False,
        )

        db.add(execution)
        db.flush()
        execution_id = execution.execution_id

        # 5. Create a delivered result.
        result = EmployeeSimulationResult(
            execution_id=execution_id,
            employee_id=employee.id,
            status="COMPLETED",
            email_delivered=True,
            outcome="PENDING",
        )

        db.add(result)
        db.commit()
        result_id = result.result_id

        # 6. Override database dependency.
        def override_get_db():
            yield db

        app.dependency_overrides[get_db] = override_get_db

        endpoint = f"/email-replies/{result_id}"

        # 7. Prepare a fake IMAP mailbox.
        message_id = f"<simulation.{result_id}@aegisphish.local>"

        headers = (
            f"From: {employee.email}\r\n"
            f"In-Reply-To: {message_id}\r\n"
            "\r\n"
        ).encode()

        mailbox = MagicMock()
        mailbox.__enter__.return_value = mailbox
        mailbox.login.return_value = ("OK", [])
        mailbox.select.return_value = ("OK", [b""])

        with TestClient(app) as client:

            # --------------------------------------
            # Unauthenticated request
            # --------------------------------------

            response = client.get(endpoint)

            assert response.status_code == 401
            print("PASS: Unauthenticated request rejected.")

            # --------------------------------------
            # Unauthorized company
            # --------------------------------------

            response = client.get(
                endpoint,
                headers=regular_headers,
            )

            assert response.status_code == 404
            print("PASS: Unauthorized company access rejected.")

            # --------------------------------------
            # Matching employee reply
            # --------------------------------------

            mailbox.uid.side_effect = [
                ("OK", [b"1"]),
                ("OK", [(b"1 FETCH", headers)]),
            ]

            with patch.dict("os.environ", {
                "IMAP_HOST": "localhost",
                "IMAP_USERNAME": "test",
                "IMAP_PASSWORD": "test",
            }):
                with patch(
                    "imaplib.IMAP4_SSL",
                    return_value=mailbox,
                ):
                    response = client.get(
                        endpoint,
                        headers=admin_headers,
                    )

            assert response.status_code == 200, response.text

            data = response.json()

            assert data["result_id"] == result_id
            assert data["replied"] is True
            assert data["source"] == "current_mailbox"

            db.refresh(result)
            assert result.email_replied is True
            assert result.replied_at is not None
            assert result.outcome == "REPLIED"
            assert db.query(EmployeeBehaviorEvent).filter(
                EmployeeBehaviorEvent.result_id == result_id,
                EmployeeBehaviorEvent.event_type == "EMAIL_REPLIED",
            ).count() == 1

            print("PASS: Matching employee reply detected and persisted.")

            # Reset the persisted signal to exercise the no-match branch.
            db.query(EmployeeBehaviorEvent).filter(
                EmployeeBehaviorEvent.result_id == result_id,
                EmployeeBehaviorEvent.event_type == "EMAIL_REPLIED",
            ).delete(synchronize_session=False)
            result.email_replied = False
            result.replied_at = None
            result.outcome = "PENDING"
            db.commit()

            # --------------------------------------
            # No matching reply
            # --------------------------------------

            mailbox.uid.reset_mock()
            mailbox.uid.side_effect = [
                ("OK", [b""]),
            ]

            with patch.dict("os.environ", {
                "IMAP_HOST": "localhost",
                "IMAP_USERNAME": "test",
                "IMAP_PASSWORD": "test",
            }):
                with patch(
                    "imaplib.IMAP4_SSL",
                    return_value=mailbox,
                ):
                    response = client.get(
                        endpoint,
                        headers=admin_headers,
                    )

            assert response.status_code == 200
            assert response.json()["replied"] is False

            print("PASS: No reply correctly reported.")

            # --------------------------------------
            # Dry-run execution rejected
            # --------------------------------------

            execution.dry_run = True
            db.commit()

            response = client.get(
                endpoint,
                headers=admin_headers,
            )

            assert response.status_code == 409

            execution.dry_run = False
            db.commit()

            print("PASS: Dry-run execution rejected.")

            # --------------------------------------
            # Non-email execution rejected
            # --------------------------------------

            execution.channel = "SMS"
            db.commit()

            response = client.get(
                endpoint,
                headers=admin_headers,
            )

            assert response.status_code == 409

            execution.channel = "EMAIL"
            db.commit()

            print("PASS: Non-email execution rejected.")

            # --------------------------------------
            # Undelivered email rejected
            # --------------------------------------

            result.email_delivered = False
            db.commit()

            response = client.get(
                endpoint,
                headers=admin_headers,
            )

            assert response.status_code == 409

            result.email_delivered = True
            db.commit()

            print("PASS: Undelivered email rejected.")

            # --------------------------------------
            # Invalid result
            # --------------------------------------

            response = client.get(
                "/email-replies/INVALID-RESULT",
                headers=admin_headers,
            )

            assert response.status_code == 404

            print("PASS: Invalid result ID rejected.")

        print("SUCCESS: TEST 32 PASSED")

    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(original_overrides)

        db.rollback()

        if result_id:
            db.query(EmployeeSimulationResult).filter(
                EmployeeSimulationResult.result_id == result_id
            ).delete(synchronize_session=False)

        if execution_id:
            db.query(SimulationExecution).filter(
                SimulationExecution.execution_id == execution_id
            ).delete(synchronize_session=False)

        if request_id:
            db.query(RequestEmployee).filter(
                RequestEmployee.request_id == request_id
            ).delete(synchronize_session=False)

            db.query(SimulationRequest).filter(
                SimulationRequest.request_id == request_id
            ).delete(synchronize_session=False)

        db.commit()
        db.close()

# --------------------------------------------------
# MAIN TEST RUNNER
# --------------------------------------------------

def run_all_tests():
    print("=" * 55)
    print("ADAPTIVE SOCIAL ENGINEERING BACKEND TESTS")
    print("=" * 55)

    test_outcome_calculation()

    result_id, token = prepare_test_result()

    test_email_behavior_flow(result_id, token)

    test_training_interaction(result_id, token)

    verify_database(result_id)

    test_employee_listing()

    test_employee_report()

    test_employee_report_calculation()

    test_company_analytics()

    test_execution_listing()

    test_simulated_submission(result_id, token)

    cleanup_test_result(result_id)

    test_vulnerability_profiling()

    test_employee_vulnerability_profile_api()

    test_adaptive_scenario_selection()

    test_assessment_scenario_assignment()

    test_assessment_execution_worker()

    test_assessment_generator_failure()

    test_assessment_queue_failure()

    test_assessment_generator_failure_retry()

    test_partial_assessment_retry()

    test_sms_invitation_service()

    test_sms_session_exchange()

    test_sms_invitation_exchange_api()

    test_24_sms_inbox_api()

    test_25_sms_view_api()

    test_26_sms_click_api()

    test_27_sms_report_api()

    test_28_socket_io_authentication()

    test_29_socket_io_event_delivery_and_isolation()

    test_execution_channel_selection()

    test_31_admin_sms_invitation_generation_api()

    test_32_email_reply_tracking_api()

    print("\n" + "=" * 55)
    print("SUCCESS: ALL TESTS PASSED")
    print("=" * 55)


if __name__ == "__main__":
    run_all_tests()

