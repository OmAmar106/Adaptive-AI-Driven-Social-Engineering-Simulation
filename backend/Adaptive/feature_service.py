from __future__ import annotations

from collections import defaultdict
from statistics import median

from sqlalchemy.orm import Session, aliased

from adaptive_ml.constants import SCENARIOS
from backend.Executions.models import EmployeeSimulationResult, SimulationExecution
from backend.Requests.models import RequestEmployee


def _normalize_scenario(value: str | None) -> str | None:
    normalized = (value or "").strip().lower().replace("-", "_").replace(" ", "_")
    if "urgency" in normalized or "time_pressure" in normalized:
        return "urgency"
    if "authority" in normalized or "impersonation" in normalized:
        return "authority"
    if "report" in normalized:
        return "reporting_awareness"
    if "data" in normalized or "information" in normalized:
        return "data_request"
    if "link" in normalized or "document" in normalized:
        return "suspicious_link"
    return normalized if normalized in SCENARIOS else None


def _employee_category(job_role: str | None) -> str:
    normalized = (job_role or "").lower()
    if any(token in normalized for token in ("manager", "director", "head")):
        return "manager"
    if any(token in normalized for token in ("lead", "supervisor")):
        return "team_lead"
    return "individual_contributor"


def _unsafe_outcome(result: EmployeeSimulationResult, scenario: str | None) -> bool:
    if scenario == "reporting_awareness":
        return not result.reported_phishing
    if scenario == "data_request":
        return bool(result.simulated_data_submitted)
    if scenario == "suspicious_link":
        return bool(result.link_clicked)
    return bool(result.link_clicked or result.simulated_data_submitted)


def build_employee_features(
    db: Session,
    employee: RequestEmployee,
    current_execution_id: str,
) -> dict:
    """Aggregate only completed history that predates the current recommendation."""
    historical_employee = aliased(RequestEmployee)
    if employee.company_employee_id:
        rows = (
            db.query(EmployeeSimulationResult, SimulationExecution)
            .join(
                SimulationExecution,
                SimulationExecution.execution_id == EmployeeSimulationResult.execution_id,
            )
            .join(
                historical_employee,
                historical_employee.id == EmployeeSimulationResult.employee_id,
            )
            .filter(
                SimulationExecution.execution_id != current_execution_id,
                SimulationExecution.dry_run.is_(False),
                EmployeeSimulationResult.status == "COMPLETED",
                EmployeeSimulationResult.email_delivered.is_(True),
                historical_employee.company_employee_id == employee.company_employee_id,
            )
            .order_by(SimulationExecution.created_at.asc())
            .all()
        )
    else:
        # Without the organization-scoped identity link, matching on email alone could
        # mix records belonging to different companies. Treat the employee as new.
        rows = []
    previous_simulations = len(rows)
    scenario_tested = defaultdict(int)
    scenario_failed = defaultdict(int)
    opens = clicks = submissions = reports = failures = 0
    response_minutes = []
    chronological_failures = []
    last_scenario = "none"

    for result, execution in rows:
        scenario = _normalize_scenario(
            result.selected_persuasion_technique
            or result.persuasion_technique
            or execution.generated_persuasion_technique
            or execution.persuasion_technique
        )
        unsafe = _unsafe_outcome(result, scenario)
        opens += int(bool(result.email_opened))
        clicks += int(bool(result.link_clicked))
        submissions += int(bool(result.simulated_data_submitted))
        reports += int(bool(result.reported_phishing))
        failures += int(unsafe)
        chronological_failures.append(int(unsafe))

        if scenario:
            scenario_tested[scenario] += 1
            scenario_failed[scenario] += int(unsafe)
            last_scenario = scenario

        if result.opened_at and execution.started_at:
            try:
                elapsed_delta = result.opened_at - execution.started_at
            except TypeError:
                elapsed_delta = (
                    result.opened_at.replace(tzinfo=None)
                    - execution.started_at.replace(tzinfo=None)
                )
            elapsed = elapsed_delta.total_seconds() / 60
            if elapsed >= 0:
                response_minutes.append(elapsed)

    performance_improvement = 0.0
    if previous_simulations >= 4:
        midpoint = previous_simulations // 2
        older_rate = sum(chronological_failures[:midpoint]) / midpoint
        newer_count = previous_simulations - midpoint
        newer_rate = sum(chronological_failures[midpoint:]) / newer_count
        performance_improvement = older_rate - newer_rate

    denominator = max(previous_simulations, 1)
    features = {
        "department": employee.department,
        "job_role": employee.job_role,
        "employee_category": _employee_category(employee.job_role),
        "last_scenario": last_scenario,
        "years_experience": None,
        "previous_simulations": previous_simulations,
        "email_open_rate": opens / denominator if previous_simulations else 0.0,
        "link_click_rate": clicks / denominator if previous_simulations else 0.0,
        "data_submission_rate": submissions / denominator if previous_simulations else 0.0,
        "phishing_reporting_rate": reports / denominator if previous_simulations else 0.0,
        "median_response_minutes": median(response_minutes) if response_minutes else None,
        "failed_simulations": failures,
        "performance_improvement": performance_improvement,
    }
    for scenario in SCENARIOS:
        tested = scenario_tested[scenario]
        features[f"{scenario}_times_tested"] = tested
        features[f"{scenario}_failure_rate"] = (
            scenario_failed[scenario] / tested if tested else None
        )
    return features
