from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from backend.Adaptive.feature_service import build_employee_features
from backend.Adaptive.ml_scenario_selector import assign_adaptive_ml_scenarios
from backend.Executions.schemas import ExecutionLaunchRequest


class _FakeQuery:
    def __init__(self, rows):
        self.rows = rows

    def join(self, *args, **kwargs):
        return self

    def filter(self, *args, **kwargs):
        return self

    def order_by(self, *args, **kwargs):
        return self

    def all(self):
        return self.rows


class _FakeDb:
    def __init__(self, rows):
        self.rows = rows

    def query(self, *args, **kwargs):
        return _FakeQuery(self.rows)


def _history_result(**overrides):
    values = {
        "selected_persuasion_technique": "suspicious_link",
        "persuasion_technique": None,
        "email_opened": True,
        "link_clicked": False,
        "simulated_data_submitted": False,
        "reported_phishing": True,
        "opened_at": datetime(2026, 1, 1, 10, 5, tzinfo=timezone.utc),
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_execution_launch_preserves_assessment_mode_by_default():
    payload = ExecutionLaunchRequest(
        scenario="Baseline scenario",
        persuasion_technique="urgency",
    )
    assert payload.execution_mode == "ASSESSMENT"
    assert payload.model_copy(update={"execution_mode": "ADAPTIVE"}).execution_mode == "ADAPTIVE"


def test_feature_builder_uses_completed_history_shape():
    started = datetime(2026, 1, 1, 10, 0, tzinfo=timezone.utc)
    rows = [
        (_history_result(link_clicked=True), SimpleNamespace(
            started_at=started,
            generated_persuasion_technique=None,
            persuasion_technique=None,
            created_at=started,
        )),
        (_history_result(
            selected_persuasion_technique="reporting_awareness",
            reported_phishing=False,
            opened_at=started + timedelta(minutes=15),
        ), SimpleNamespace(
            started_at=started,
            generated_persuasion_technique=None,
            persuasion_technique=None,
            created_at=started + timedelta(days=1),
        )),
    ]
    employee = SimpleNamespace(
        id="request-employee-1",
        company_employee_id="company-employee-1",
        email="employee@example.com",
        department="IT",
        job_role="IT Manager",
    )

    features = build_employee_features(_FakeDb(rows), employee, "current-execution")

    assert features["previous_simulations"] == 2
    assert features["employee_category"] == "manager"
    assert features["link_click_rate"] == 0.5
    assert features["suspicious_link_failure_rate"] == 1.0
    assert features["reporting_awareness_failure_rate"] == 1.0
    assert features["last_scenario"] == "reporting_awareness"
    assert features["median_response_minutes"] == 10.0


def test_ml_assignment_maps_reporting_category(monkeypatch):
    employee = SimpleNamespace(
        id="request-employee-1",
        company_employee_id="company-employee-1",
    )
    monkeypatch.setattr(
        "backend.Adaptive.ml_scenario_selector.build_employee_features",
        lambda db, employee, current_execution_id: {"previous_simulations": 4},
    )

    class _StubRecommender:
        def recommend(self, employee_id, features):
            assert employee_id == "company-employee-1"
            return {
                "recommended_scenario": "reporting_awareness",
                "reason": "Reporting practice is the strongest next training need.",
                "confidence": "MEDIUM",
                "model_version": "test-version",
            }

    assignments = assign_adaptive_ml_scenarios(
        db=object(),
        employees=[employee],
        current_execution_id="current-execution",
        recommender=_StubRecommender(),
    )

    assignment = assignments[employee.id]
    assert assignment["selected_persuasion_technique"] == "reporting_awareness"
    assert assignment["selected_scenario"] == "Unusual internal communication"
    assert "test-version" in assignment["selection_reason"]
