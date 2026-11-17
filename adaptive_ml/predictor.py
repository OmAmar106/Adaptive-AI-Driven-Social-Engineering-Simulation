from __future__ import annotations

import hashlib
import math
from pathlib import Path
from typing import Any, Mapping, Sequence

import joblib
import numpy as np
import pandas as pd

from adaptive_ml.constants import (
    DEFAULT_ARTIFACT_ROOT,
    FEATURE_COLUMNS,
    MINIMUM_HISTORY,
    SCENARIOS,
)
from adaptive_ml.registry import ModelRegistry


class AdaptiveScenarioRecommender:
    """Clean Python interface for ranked next-training recommendations."""

    def __init__(
        self,
        artifact_root: Path | str = DEFAULT_ARTIFACT_ROOT,
        model_path: Path | str | None = None,
    ):
        self.registry = ModelRegistry(artifact_root)
        self.model_path = Path(model_path) if model_path else self.registry.active_model_path()
        bundle = joblib.load(self.model_path)
        if not isinstance(bundle, dict) or "pipeline" not in bundle or "metadata" not in bundle:
            raise ValueError("Invalid adaptive-scenario model artifact.")
        self.pipeline = bundle["pipeline"]
        self.metadata = bundle["metadata"]
        self.scenarios = tuple(self.metadata.get("scenario_order", SCENARIOS))
        if self.scenarios != SCENARIOS:
            raise ValueError("Model scenario order is incompatible with the current project.")

    @staticmethod
    def _stable_tie_break(employee_id: str, options: Sequence[str]) -> str:
        digest = int(hashlib.sha256(employee_id.encode("utf-8")).hexdigest(), 16)
        return sorted(options)[digest % len(options)]

    @staticmethod
    def _priority(features: Mapping[str, Any]) -> str:
        risky_rates = [
            float(features.get("link_click_rate") or 0),
            float(features.get("data_submission_rate") or 0),
            1.0 - float(features.get("phishing_reporting_rate") or 0),
        ]
        highest = max(risky_rates)
        if highest >= 0.65:
            return "HIGH"
        if highest >= 0.35:
            return "MEDIUM"
        return "STANDARD"

    def _fallback(self, employee_id: str, features: Mapping[str, Any]) -> dict[str, Any]:
        tested = {
            scenario: max(0, int(features.get(f"{scenario}_times_tested") or 0))
            for scenario in self.scenarios
        }
        last_scenario = str(features.get("last_scenario") or "none")
        weights = {
            scenario: 1.0 / (1.0 + count) * (0.65 if scenario == last_scenario else 1.0)
            for scenario, count in tested.items()
        }
        total = sum(weights.values())
        probabilities = {scenario: weights[scenario] / total for scenario in self.scenarios}
        best_score = max(probabilities.values())
        candidates = [scenario for scenario, score in probabilities.items() if score == best_score]
        recommended = self._stable_tie_break(employee_id, candidates)
        return {
            "employee_id": employee_id,
            "recommended_scenario": recommended,
            "probabilities": {key: round(value, 4) for key, value in probabilities.items()},
            "confidence": "LOW",
            "training_priority": "BASELINE_ASSESSMENT",
            "model_version": self.metadata["version"],
            "reason": (
                f"Only {int(features.get('previous_simulations') or 0)} prior simulations are available. "
                f"The fallback selects {recommended} to improve scenario coverage rather than infer a stable pattern."
            ),
            "adaptive": False,
        }

    @staticmethod
    def _reason(recommended: str, features: Mapping[str, Any]) -> str:
        rate_key = f"{recommended}_failure_rate"
        tested_key = f"{recommended}_times_tested"
        raw_rate = features.get(rate_key)
        tested = int(features.get(tested_key) or 0)
        if raw_rate is not None and not (isinstance(raw_rate, float) and math.isnan(raw_rate)) and tested > 0:
            return (
                f"{recommended} has the strongest adjusted training need. Historical outcomes show a "
                f"{float(raw_rate):.0%} unsuccessful-response rate across {tested} tested simulation(s), "
                "after accounting for coverage and recent scenario repetition."
            )
        return (
            f"{recommended} has the strongest adjusted training need after combining the model ranking, "
            "historical scenario coverage, and recent-scenario repetition control."
        )

    def recommend(self, employee_id: str, features: Mapping[str, Any]) -> dict[str, Any]:
        if not employee_id or not employee_id.strip():
            raise ValueError("employee_id is required.")
        missing = sorted(set(FEATURE_COLUMNS).difference(features.keys()))
        if missing:
            raise ValueError(f"Missing required features: {missing}")
        previous_simulations = int(features.get("previous_simulations") or 0)
        if previous_simulations < int(self.metadata.get("minimum_history", MINIMUM_HISTORY)):
            return self._fallback(employee_id, features)

        frame = pd.DataFrame([{column: features.get(column) for column in FEATURE_COLUMNS}])
        raw = self.pipeline.predict_proba(frame)[0]
        class_ids = [int(value) for value in self.pipeline.classes_]
        probabilities = {self.scenarios[class_id]: float(raw[position]) for position, class_id in enumerate(class_ids)}

        last_scenario = str(features.get("last_scenario") or "none")
        tested_counts = {
            scenario: max(0, int(features.get(f"{scenario}_times_tested") or 0))
            for scenario in self.scenarios
        }
        max_tested = max(1, max(tested_counts.values()))
        adjusted = {}
        for scenario in self.scenarios:
            coverage_bonus = 1.0 + 0.18 * (1.0 - tested_counts[scenario] / max_tested)
            repetition_factor = 0.72 if scenario == last_scenario else 1.0
            adjusted[scenario] = probabilities[scenario] * coverage_bonus * repetition_factor
        total = sum(adjusted.values())
        adjusted = {key: value / total for key, value in adjusted.items()}
        ranked = sorted(adjusted.items(), key=lambda item: item[1], reverse=True)
        recommended = ranked[0][0]
        top_probability = ranked[0][1]
        margin = ranked[0][1] - ranked[1][1]
        confidence = "HIGH" if top_probability >= 0.45 and margin >= 0.12 else "MEDIUM" if margin >= 0.04 else "LOW"

        return {
            "employee_id": employee_id,
            "recommended_scenario": recommended,
            "probabilities": {key: round(adjusted[key], 4) for key in self.scenarios},
            "confidence": confidence,
            "training_priority": self._priority(features),
            "model_version": self.metadata["version"],
            "reason": self._reason(recommended, features),
            "adaptive": True,
        }
