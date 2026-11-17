import json

import pandas as pd

from adaptive_ml.constants import FEATURE_COLUMNS, SCENARIOS
from adaptive_ml.predictor import AdaptiveScenarioRecommender
from adaptive_ml.registry import ModelRegistry
from adaptive_ml.synthetic_data import generate_synthetic_dataset


def test_synthetic_generator_has_all_scenarios_and_low_history_rows():
    frame = generate_synthetic_dataset(rows=1_000, seed=7)
    assert set(SCENARIOS).issubset(set(frame["recommended_scenario"]))
    assert (frame["previous_simulations"] < 3).any()
    assert (frame["previous_simulations"] >= 3).any()
    assert set(FEATURE_COLUMNS).issubset(frame.columns)


def test_active_model_returns_ranked_result_and_fallback():
    frame = pd.read_csv("adaptive_ml/data/synthetic_employee_scenarios.csv")
    recommender = AdaptiveScenarioRecommender()

    sufficient = frame.loc[frame["previous_simulations"] >= 3].iloc[0]
    features = {column: sufficient[column] for column in FEATURE_COLUMNS}
    result = recommender.recommend(str(sufficient["employee_id"]), features)
    assert result["recommended_scenario"] in SCENARIOS
    assert abs(sum(result["probabilities"].values()) - 1.0) < 0.001
    assert result["adaptive"] is True

    insufficient = frame.loc[frame["previous_simulations"] < 3].iloc[0]
    features = {column: insufficient[column] for column in FEATURE_COLUMNS}
    fallback = recommender.recommend(str(insufficient["employee_id"]), features)
    assert fallback["confidence"] == "LOW"
    assert fallback["adaptive"] is False


def test_registry_can_activate_and_rollback(tmp_path):
    registry = ModelRegistry(tmp_path)
    for version in ("v1", "v2"):
        version_dir = registry.models_dir / version
        version_dir.mkdir(parents=True)
        (version_dir / "model.joblib").write_bytes(b"fixture")
        registry.register(
            version,
            {"created_at": "2026-01-01T00:00:00Z", "selected_model": "test", "selected_metrics": {"f1_macro": 0.5}},
            activate=True,
        )
    state = registry.rollback()
    assert state["active_version"] == "v1"
    assert state["previous_version"] == "v2"
    assert json.loads(registry.registry_path.read_text())["active_version"] == "v1"
