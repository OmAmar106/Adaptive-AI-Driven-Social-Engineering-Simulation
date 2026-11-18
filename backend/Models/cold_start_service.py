"""Inference service for cold-start employee security-training recommendations."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd


MODEL_INPUT_FEATURES = [
    "department", "job_role", "location", "preferred_language",
    "seniority_level", "employment_type", "work_mode", "handles_payments",
    "external_communication_level", "privileged_system_access", "age",
    "description",
]


class ModelUnavailableError(RuntimeError):
    pass


def _default_model_path() -> Path:
    return Path(__file__).resolve().parent / "artifacts" / "cold_start_training_model.joblib"


def configured_model_path() -> Path:
    configured = os.getenv("COLD_START_MODEL_PATH")
    return Path(configured).expanduser().resolve() if configured else _default_model_path()


@lru_cache(maxsize=1)
def load_model():
    path = configured_model_path()
    if not path.is_file():
        raise ModelUnavailableError(f"Cold-start model artifact not found at {path}")
    try:
        model = joblib.load(path)
    except Exception as exc:
        raise ModelUnavailableError("Cold-start model artifact could not be loaded") from exc
    if not hasattr(model, "predict_proba") or not hasattr(model, "classes_"):
        raise ModelUnavailableError("Cold-start model artifact has an incompatible interface")
    return model


def recommend_training(profile: dict) -> dict:
    missing = [feature for feature in MODEL_INPUT_FEATURES if feature not in profile]
    if missing:
        raise ValueError(f"Missing model inputs: {', '.join(missing)}")
    frame = pd.DataFrame([{feature: profile[feature] for feature in MODEL_INPUT_FEATURES}])
    model = load_model()
    probabilities = model.predict_proba(frame)[0]
    ranking = sorted(
        (
            {"scam_type": label, "probability": float(probability)}
            for label, probability in zip(model.classes_, probabilities)
        ),
        key=lambda item: item["probability"],
        reverse=True,
    )
    return {
        "recommended_initial_training_type": ranking[0]["scam_type"],
        "ranking": ranking,
    }
