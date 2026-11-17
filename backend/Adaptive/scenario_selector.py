from backend.Employees.vulnerability_service import (get_employee_vulnerability_profile,)
from backend.Employees.models import CompanyEmployee
from backend.Executions.models import (SimulationExecution, EmployeeSimulationResult)
from backend.Requests.models import RequestEmployee
import random
MINIMUM_CONFIDENCE = "MEDIUM"
SCENARIO_CATALOG = {
    "urgency": {
        "scenario": "Urgent account security notification",
        "persuasion_technique": "urgency",
        "description": "A simulated security notification that creates time pressure.",
    },
    "authority": {
        "scenario": "IT administrator security verification",
        "persuasion_technique": "authority",
        "description": "A simulated communication involving an IT authority figure.",
    },
    "suspicious_link": {
        "scenario": "Unexpected document sharing notification",
        "persuasion_technique": "suspicious_link",
        "description": "A simulated document notification containing a safe training link.",
    },
    "data_request": {
        "scenario": "Employee information verification request",
        "persuasion_technique": "data_request",
        "description": "A simulated request for non-sensitive test information.",
    },
    "reporting": {
        "scenario": "Unusual internal communication",
        "persuasion_technique": "reporting_awareness",
        "description": "A simulation designed to assess phishing identification and reporting.",
    },
}

ASSESSMENT_SCENARIOS = {
    key:{
        "scenario":value["scenario"],
        "persuasion_technique":value["persuasion_technique"],
    }
    for key,value in SCENARIO_CATALOG.items()
}

def get_latest_baseline_technique(
        db,
        company_user_id:str,
        employee_id:str,
):
    """Retrieve the persuasion technique assigned to an employee in their latest completed assessment execution."""
    baseline = (
        db.query(EmployeeSimulationResult.selected_persuasion_technique)
        .join(
            SimulationExecution,
            SimulationExecution.execution_id == EmployeeSimulationResult.execution_id,
        )
        .join(
            RequestEmployee,
            RequestEmployee.id == EmployeeSimulationResult.employee_id,
        )
        .join(
            CompanyEmployee,
            CompanyEmployee.employee_id == RequestEmployee.company_employee_id,
        )
        .filter(
            CompanyEmployee.employee_id == employee_id,
            CompanyEmployee.company_user_id == company_user_id,
            SimulationExecution.assessment_mode.is_(True),
            SimulationExecution.status == "COMPLETED",
            EmployeeSimulationResult.status == "COMPLETED",
            EmployeeSimulationResult.selected_persuasion_technique.isnot(None),
        )
        .order_by(EmployeeSimulationResult.completed_at.desc())
        .first()
    )
    return baseline[0] if baseline else None

def _build_assignment(
    employee_id:str,
    scenario:str,
    technique:str,
    reason:str,
    confidence:str,
    adaptive:bool,
):
    """Return a consistent assignment structure."""
    return {
        "employee_id":employee_id,
        "selected_scenario":scenario,
        "selected_persuasion_technique":technique,
        "selection_reason":reason,
        "confidence":confidence,
        "adaptive":adaptive,
        "persuasion_technique":technique,
        "reason":reason,
    }

def select_adaptive_scenario(
    db,
    company_user_id: str,
    employee_id: str,
    default_scenario: str,
    default_persuasion_technique: str,
) -> dict:
    """
    Select an employee-specific simulation scenario using their historical vulnerability profile.
    Falls back to the administrator's configuration when there is insufficient behavioral evidence.
    """
    profile = get_employee_vulnerability_profile(
        db=db,
        company_user_id=company_user_id,
        employee_id=employee_id,
    )
    if profile is None:
        raise ValueError("Employee not found or access denied.")

    baseline_technique=get_latest_baseline_technique(
        db=db,
        company_user_id=company_user_id,
        employee_id=employee_id,
    )

    available_scenarios={
        key:value
        for key,value in SCENARIO_CATALOG.items()
        if value["persuasion_technique"]!=baseline_technique
    }

    if (
        profile["insufficient_data"]
        or profile["confidence"] == "LOW"
    ):
        if default_persuasion_technique!=baseline_technique:
            fallback_scenario = default_scenario
            fallback_technique = default_persuasion_technique
        else:
            fallback = next(iter(available_scenarios.values()))
            fallback_scenario = fallback["scenario"]
            fallback_technique = fallback["persuasion_technique"]

        return _build_assignment(
            employee_id=employee_id,
            scenario=fallback_scenario,
            technique=fallback_technique,
            reason=(
                "Insufficient behavioral history. Selected a fallback "
                "scenario different from the baseline scenario."
            ),
            confidence=profile["confidence"],
            adaptive=False,
        )

    vulnerabilities = profile["vulnerabilities"]
    candidates = {
        "urgency": vulnerabilities["urgency_susceptibility"],
        "authority": vulnerabilities["authority_susceptibility"],
        "suspicious_link": vulnerabilities["link_click_susceptibility"],
        "data_request": vulnerabilities["data_submission_susceptibility"],
        "reporting": vulnerabilities["reporting_weakness"],
    }
    candidates = {
        key: score
        for key, score in candidates.items()
        if key in available_scenarios and score is not None
    }
    if not candidates:
        fallback = next(iter(available_scenarios.values()))
        return _build_assignment(
            employee_id=employee_id,
            scenario=fallback["scenario"],
            technique=fallback["persuasion_technique"],
            reason=(
                "No measurable alternative vulnerability indicators. "
                "Selected a different scenario from the baseline."
            ),
            confidence=profile["confidence"],
            adaptive=False,
        )
    selected_key = max(
        candidates,
        key=candidates.get,
    )
    selected = SCENARIO_CATALOG[selected_key]
    return _build_assignment(
        employee_id=employee_id,
        scenario=selected["scenario"],
        technique=selected["persuasion_technique"],
        reason=(
            f"Selected because {selected_key} had the highest measurable "
            f"alternative vulnerability score ({candidates[selected_key]}%). "
            "The baseline scenario was excluded."
        ),
        confidence=profile["confidence"],
        adaptive=True,
    )

def assign_assessment_scenarios(employees):
    """
    Assign employees randomly and as evenly as possible across the five assessment scenarios.
    Each employee receives exactly one scenario.
    """
    if not employees:
        raise ValueError("No employees available for assessment.")
    employee_list = list(employees)
    random.shuffle(employee_list)
    scenario_keys = list(ASSESSMENT_SCENARIOS.keys())
    assignments = {}
    for index, employee in enumerate(employee_list):
        scenario_key = scenario_keys[index % len(scenario_keys)]
        scenario = ASSESSMENT_SCENARIOS[scenario_key]
        employee_id = employee.id
        assignments[employee_id] = {
            "selected_scenario": scenario["scenario"],
            "selected_persuasion_technique": (
                scenario["persuasion_technique"]
            ),
            "selection_reason": (
                "Assigned as part of the initial five-scenario "
                "organizational assessment."
            ),
        }
    return assignments