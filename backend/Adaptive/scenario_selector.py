from backend.Employees.vulnerability_service import (get_employee_vulnerability_profile,)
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
    if (
        profile["insufficient_data"]
        or profile["confidence"] == "LOW"
    ):
        return {
            "employee_id": employee_id,
            "selected_scenario": default_scenario,
            "persuasion_technique": default_persuasion_technique,
            "reason": "Insufficient behavioral history. Using administrator's default scenario.",
            "confidence": profile["confidence"],
            "adaptive": False,
        }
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
        if score is not None
    }
    if not candidates:
        return {
            "employee_id": employee_id,
            "selected_scenario": default_scenario,
            "persuasion_technique": default_persuasion_technique,
            "reason": "No measurable vulnerability indicators. Using administrator's default scenario.",
            "confidence": profile["confidence"],
            "adaptive": False,
        }
    selected_key = max(
        candidates,
        key=candidates.get,
    )
    selected = SCENARIO_CATALOG[selected_key]
    return {
        "employee_id": employee_id,
        "selected_scenario": selected["scenario"],
        "persuasion_technique": selected["persuasion_technique"],
        "reason": (
            f"Selected because {selected_key} had the "
            f"highest measured vulnerability score "
            f"({candidates[selected_key]}%)."
        ),
        "confidence": profile["confidence"],
        "adaptive": True,
    }

ASSESSMENT_SCENARIOS = {
    "urgency": {
        "scenario": "Urgent account security notification",
        "persuasion_technique": "urgency",
    },
    "authority": {
        "scenario": "IT administrator security verification",
        "persuasion_technique": "authority",
    },
    "suspicious_link": {
        "scenario": "Unexpected document sharing notification",
        "persuasion_technique": "suspicious_link",
    },
    "data_request": {
        "scenario": "Employee information verification request",
        "persuasion_technique": "data_request",
    },
    "reporting": {
        "scenario": "Unusual internal communication",
        "persuasion_technique": "reporting_awareness",
    },
}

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