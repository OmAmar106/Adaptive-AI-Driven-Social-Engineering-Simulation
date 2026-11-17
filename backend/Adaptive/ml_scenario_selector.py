from __future__ import annotations

from functools import lru_cache

from adaptive_ml import AdaptiveScenarioRecommender
from backend.Adaptive.feature_service import build_employee_features
from backend.Adaptive.scenario_selector import SCENARIO_CATALOG


@lru_cache(maxsize=1)
def get_recommender() -> AdaptiveScenarioRecommender:
    """Load the active model once in each worker process."""
    return AdaptiveScenarioRecommender()


def _to_assignment(recommendation: dict) -> dict:
    category = recommendation["recommended_scenario"]
    catalog_key = "reporting" if category == "reporting_awareness" else category
    selected = SCENARIO_CATALOG[catalog_key]
    reason = (
        f"{recommendation['reason']} Confidence: {recommendation['confidence']}. "
        f"Model: {recommendation['model_version']}."
    )
    return {
        "selected_scenario": selected["scenario"],
        "selected_persuasion_technique": selected["persuasion_technique"],
        "selection_reason": reason,
    }


def assign_adaptive_ml_scenarios(
    db,
    employees,
    current_execution_id: str,
    recommender: AdaptiveScenarioRecommender | None = None,
) -> dict:
    """Create one ML or low-history fallback assignment per employee."""
    active_recommender = recommender or get_recommender()
    assignments = {}
    for employee in employees:
        features = build_employee_features(db, employee, current_execution_id)
        stable_employee_id = employee.company_employee_id or employee.id
        recommendation = active_recommender.recommend(stable_employee_id, features)
        assignments[employee.id] = _to_assignment(recommendation)
    return assignments
