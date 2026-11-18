"""Inference service for cold-start employee security-training recommendations."""

from __future__ import annotations

import os
import hashlib
import random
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


def build_synthetic_profile(employee) -> dict:
    """Fill model-only fields deterministically from a submitted CSV employee."""
    seed = int(hashlib.sha256(employee.employee_id.encode()).hexdigest()[:8], 16)
    rng = random.Random(seed)
    role = employee.job_role
    role_lower = role.lower()
    department = employee.department
    department_lower = department.lower()
    seniority = (
        "Executive" if any(word in role_lower for word in ("executive", "director", "chief"))
        else "Manager" if any(word in role_lower for word in ("manager", "lead", "head"))
        else "Individual Contributor"
    )
    age_ranges = {
        "Executive": (36, 60),
        "Manager": (29, 55),
        "Individual Contributor": (21, 50),
    }
    payment_role = any(word in role_lower for word in ("account", "finance", "payment", "procurement"))
    privileged_role = any(word in role_lower for word in ("administrator", "security", "infrastructure", "devops"))
    external_department = department_lower in {"sales", "human resources", "customer support"}
    return {
        "department": department,
        "job_role": role,
        "location": employee.location or "Not provided",
        "preferred_language": employee.preferred_language or "en",
        "seniority_level": seniority,
        "employment_type": "Contractor" if rng.random() < 0.12 else "Permanent",
        "work_mode": rng.choices(["Office", "Hybrid", "Remote"], weights=[35, 45, 20], k=1)[0],
        "handles_payments": department_lower == "finance" or payment_role,
        "external_communication_level": "High" if external_department else rng.choices(["Low", "Medium", "High"], weights=[35, 50, 15], k=1)[0],
        "privileged_system_access": privileged_role or department_lower in {"it", "information technology"},
        "age": rng.randint(*age_ranges[seniority]),
        "description": getattr(employee, "description", None) or f"{role} in {department}, based in {employee.location or 'an unspecified location'}.",
    }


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
