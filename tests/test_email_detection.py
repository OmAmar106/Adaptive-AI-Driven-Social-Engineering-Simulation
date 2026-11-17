import csv
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from backend.Detection.service import EmailDetectionService
from backend.Detection.training.clean_dataset import clean_dataset


def test_email_detection_service_loads_bundle(tmp_path: Path):
    pipeline = Pipeline(
        [
            ("tfidf", TfidfVectorizer()),
            ("classifier", LogisticRegression(random_state=42)),
        ]
    )
    texts = [
        "team meeting agenda and project update",
        "urgent click here claim prize verify account",
        "please review the attached quarterly report",
        "winner act now click here free money",
    ]
    pipeline.fit(texts, [0, 1, 0, 1])
    model_path = tmp_path / "model.joblib"
    joblib.dump(
        {
            "pipeline": pipeline,
            "model_version": "test-v1",
            "threshold": 0.5,
            "metadata": {"trained_at": "2026-01-01T00:00:00Z"},
        },
        model_path,
    )

    service = EmailDetectionService(model_path)
    result = service.predict("Urgent", "Click here to verify your account password")

    assert result["label"] == "suspicious_spam"
    assert result["model_version"] == "test-v1"
    assert result["indicators"]


def test_indicator_rules_are_explanatory():
    indicators = EmailDetectionService._find_indicators(
        "Final warning",
        "Verify your account immediately and provide your OTP.",
    )

    assert "Requests authentication information" in indicators
    assert "Uses urgent or time-pressure language" in indicators
    assert "Prompts an account or link action" in indicators


def test_cleaner_removes_duplicates_conflicts_and_invalid_rows(tmp_path: Path):
    input_path = tmp_path / "input.csv"
    output_path = tmp_path / "output.csv"
    rows = [
        {"subject": "Normal", "body": "same legitimate body", "source": "a", "label": "0.0"},
        {"subject": "Duplicate", "body": "same legitimate body", "source": "a", "label": "0.0"},
        {"subject": "Conflict", "body": "conflicting body", "source": "a", "label": "0.0"},
        {"subject": "Conflict", "body": "conflicting body", "source": "b", "label": "1.0"},
        {"subject": "Spam", "body": "unique spam body", "source": "b", "label": "1.0"},
        {"subject": "Invalid", "body": "", "source": "b", "label": "1.0"},
    ]
    with input_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["subject", "body", "source", "label"])
        writer.writeheader()
        writer.writerows(rows)

    report = clean_dataset(input_path, output_path)

    with output_path.open("r", encoding="utf-8", newline="") as handle:
        cleaned = list(csv.DictReader(handle))
    assert len(cleaned) == 2
    assert {row["label"] for row in cleaned} == {"0", "1"}
    assert report["duplicate_rows_removed"] == 1
    assert report["conflicting_rows_removed"] == 2
    assert report["invalid_rows"] == 1
