"""Train a cold-start security-training recommender from company-known fields.

No simulation outcomes, message text, vulnerability scores, or behavior telemetry are
used. The training target is synthetic and rule-generated, so this artifact is a
workflow prototype rather than evidence of real employee susceptibility.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


INPUT_FEATURES = [
    "department", "job_role", "location", "preferred_language",
    "seniority_level", "employment_type", "work_mode", "handles_payments",
    "external_communication_level", "privileged_system_access", "age",
    "description",
]
CATEGORICAL_FEATURES = [
    "department", "job_role", "location", "preferred_language",
    "seniority_level", "employment_type", "work_mode",
    "external_communication_level",
]
BOOLEAN_FEATURES = ["handles_payments", "privileged_system_access"]
NUMERIC_FEATURES = ["age"]


def stable_seed(employee_id: str) -> int:
    return int(hashlib.sha256(employee_id.encode()).hexdigest()[:8], 16)


def recommend_training(row: pd.Series) -> str:
    """Create a synthetic role-exposure label from company-known attributes."""
    scores = {
        "credential_phishing": 1.0,
        "business_impersonation": 0.6,
        "invoice_payment": 0.4,
        "delivery_shipping": 0.3,
        "tech_support": 0.3,
        "job_recruitment": 0.3,
    }
    if row["handles_payments"]:
        scores["invoice_payment"] += 3.2
    if row["department"] in {"Finance", "Operations"}:
        scores["invoice_payment"] += 1.5
    if row["seniority_level"] in {"Manager", "Executive"}:
        scores["business_impersonation"] += 2.7
    if row["department"] in {"Human Resources", "Legal"}:
        scores["business_impersonation"] += 1.0
    if row["department"] == "Human Resources":
        scores["job_recruitment"] += 2.6
    if row["department"] == "IT" or row["privileged_system_access"]:
        scores["tech_support"] += 2.8
        scores["credential_phishing"] += 1.2
    if row["department"] in {"Operations", "Sales"}:
        scores["delivery_shipping"] += 1.8
    if row["external_communication_level"] == "High":
        scores["credential_phishing"] += 1.7
    if row["work_mode"] in {"Remote", "Hybrid"}:
        scores["credential_phishing"] += 0.8
    return max(scores, key=scores.get)


def enrich_employee(row: pd.Series) -> dict:
    rng = np.random.default_rng(stable_seed(row["employee_id"]))
    role = row["job_role"]
    seniority = "Executive" if role == "Director" else "Manager" if role == "Manager" else "Individual Contributor"
    department = row["department"]
    if seniority == "Executive":
        age = int(rng.integers(36, 61))
    elif seniority == "Manager":
        age = int(rng.integers(29, 56))
    else:
        age = int(rng.integers(21, 51))
    description = (
        f"{role} in {department}. Works from {row['location']} and primarily uses "
        f"{row['preferred_language']} for workplace communication."
    )
    result = {
        "employee_id": row["employee_id"],
        "name": row["name"],
        "email": row["email"],
        "department": department,
        "job_role": role,
        "location": row["location"],
        "preferred_language": row["preferred_language"],
        "seniority_level": seniority,
        "employment_type": rng.choice(["Permanent", "Contractor"], p=[0.88, 0.12]),
        "work_mode": rng.choice(["Office", "Hybrid", "Remote"], p=[0.35, 0.45, 0.20]),
        "handles_payments": bool(department == "Finance" or (department == "Operations" and rng.random() < 0.45)),
        "external_communication_level": (
            "High" if department in {"Sales", "Human Resources"} else rng.choice(["Low", "Medium", "High"], p=[0.35, 0.50, 0.15])
        ),
        "privileged_system_access": bool(department == "IT" and rng.random() < 0.70),
        "age": age,
        "description": description,
        "synthetic_profile": True,
    }
    result["recommended_training_scam_type"] = recommend_training(pd.Series(result))
    return result


def build_dataset(source: Path) -> pd.DataFrame:
    columns = ["employee_id", "name", "email", "department", "job_role", "location", "preferred_language"]
    frames = [chunk for chunk in pd.read_csv(source, usecols=columns, chunksize=25_000)]
    employees = pd.concat(frames, ignore_index=True).drop_duplicates("employee_id")
    return pd.DataFrame([enrich_employee(row) for _, row in employees.iterrows()])


def train(data: pd.DataFrame, model_path: Path, report_path: Path) -> dict:
    x = data[INPUT_FEATURES]
    y = data["recommended_training_scam_type"]
    train_x, test_x, train_y, test_y = train_test_split(x, y, test_size=0.2, random_state=42, stratify=y)
    transformer = ColumnTransformer([
        ("categories", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL_FEATURES),
        ("booleans", "passthrough", BOOLEAN_FEATURES),
        ("age", StandardScaler(), NUMERIC_FEATURES),
        ("description", TfidfVectorizer(max_features=1_000, ngram_range=(1, 2), min_df=2), "description"),
    ])
    model = Pipeline([
        ("features", transformer),
        ("classifier", HistGradientBoostingClassifier(max_iter=200, random_state=42)),
    ])
    model.fit(train_x, train_y)
    predicted = model.predict(test_x)
    report = {
        "warning": "The target is synthetic and represents role-based training coverage, not measured susceptibility.",
        "employee_rows": len(data),
        "training_rows": len(train_x),
        "test_rows": len(test_x),
        "accuracy": accuracy_score(test_y, predicted),
        "macro_f1": f1_score(test_y, predicted, average="macro"),
        "classes": list(model.classes_),
        "input_features": INPUT_FEATURES,
        "explicitly_excluded": [
            "text", "subject", "body", "sender", "urls", "label",
            "total_simulations", "completed", "failed", "email_opens",
            "link_clicks", "phishing_reports", "simulated_submissions",
            "training_interactions", "urgency_susceptibility",
            "authority_susceptibility", "link_click_susceptibility",
            "data_submission_susceptibility", "reporting_weakness",
        ],
        "classification_report": classification_report(test_y, predicted, output_dict=True, zero_division=0),
    }
    joblib.dump(model, model_path)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/cold_start_training"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    data = build_dataset(args.input)
    data.to_csv(args.output_dir / "company_employee_training_profiles.csv", index=False)
    report = train(data, args.output_dir / "cold_start_training_model.joblib", args.output_dir / "model_report.json")
    print(json.dumps({key: report[key] for key in ["employee_rows", "accuracy", "macro_f1"]}, indent=2))


if __name__ == "__main__":
    main()
