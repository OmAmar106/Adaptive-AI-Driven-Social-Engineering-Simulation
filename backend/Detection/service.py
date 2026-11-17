import os
import re
import threading
from pathlib import Path
from typing import Any

import joblib


DEFAULT_MODEL_PATH = (
    Path(__file__).resolve().parent / "artifacts" / "email_spam_model.joblib"
)


class ModelUnavailableError(RuntimeError):
    pass


class EmailDetectionService:
    """Loads the local, versioned classifier and evaluates email text."""

    def __init__(self, model_path: str | Path | None = None):
        configured_path = model_path or os.getenv("EMAIL_DETECTION_MODEL_PATH")
        self.model_path = Path(configured_path) if configured_path else DEFAULT_MODEL_PATH
        if not self.model_path.is_absolute():
            self.model_path = Path.cwd() / self.model_path
        self._bundle: dict[str, Any] | None = None
        self._model_mtime: float | None = None
        self._lock = threading.Lock()

    def _load_bundle(self) -> dict[str, Any]:
        if not self.model_path.is_file():
            raise ModelUnavailableError(
                "Email detection model is not available. Run the training command first."
            )

        mtime = self.model_path.stat().st_mtime
        if self._bundle is not None and self._model_mtime == mtime:
            return self._bundle

        with self._lock:
            if self._bundle is not None and self._model_mtime == mtime:
                return self._bundle
            bundle = joblib.load(self.model_path)
            if not isinstance(bundle, dict) or "pipeline" not in bundle:
                raise ModelUnavailableError("Email detection model artifact is invalid.")
            self._bundle = bundle
            self._model_mtime = mtime
            return bundle

    @staticmethod
    def _find_indicators(subject: str, body: str) -> list[str]:
        text = f"{subject}\n{body}".lower()
        rules = (
            (r"\b(password|passcode|otp|one[- ]time password|verification code)\b", "Requests authentication information"),
            (r"\b(urgent|immediately|act now|final warning|within \d+ (minutes|hours))\b", "Uses urgent or time-pressure language"),
            (r"\b(bank account|wire transfer|gift card|crypto|bitcoin|payment overdue)\b", "Contains a financial request"),
            (r"\b(click here|verify (your )?account|login now|sign in now)\b", "Prompts an account or link action"),
            (r"https?://(?:\d{1,3}\.){3}\d{1,3}", "Contains a numeric-IP URL"),
            (r"https?://[^\s/]*\b(?:bit\.ly|tinyurl\.com|t\.co)\b", "Contains a shortened URL"),
        )
        return [message for pattern, message in rules if re.search(pattern, text)]

    def predict(self, subject: str, body: str) -> dict[str, Any]:
        bundle = self._load_bundle()
        pipeline = bundle["pipeline"]
        combined_text = f"{subject.strip()}\n\n{body.strip()}"
        probability = float(pipeline.predict_proba([combined_text])[0][1])
        threshold = float(
            os.getenv(
                "EMAIL_DETECTION_THRESHOLD",
                str(bundle.get("threshold", 0.5)),
            )
        )
        indicators = self._find_indicators(subject, body)
        label = "suspicious_spam" if probability >= threshold else "legitimate"
        confidence = probability if label == "suspicious_spam" else 1.0 - probability
        return {
            "label": label,
            "confidence": round(confidence, 4),
            "spam_probability": round(probability, 4),
            "risk_score": round(probability * 100),
            "indicators": indicators,
            "model_version": str(bundle.get("model_version", "unknown")),
            "threshold": threshold,
        }

    def model_info(self) -> dict[str, Any]:
        try:
            bundle = self._load_bundle()
        except ModelUnavailableError:
            return {"available": False}
        metadata = bundle.get("metadata", {})
        return {
            "available": True,
            "model_version": bundle.get("model_version"),
            "trained_at": metadata.get("trained_at"),
            "training_rows": metadata.get("training_rows"),
            "evaluation_rows": metadata.get("evaluation_rows"),
            "metrics": metadata.get("metrics"),
        }


email_detection_service = EmailDetectionService()
