from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score

from adaptive_ml.constants import FEATURE_COLUMNS, MINIMUM_HISTORY, SCENARIOS, TARGET_COLUMN
from adaptive_ml.preprocessing import validate_feature_frame


def evaluate_model(model_path: Path, dataset_path: Path) -> dict:
    bundle = joblib.load(model_path)
    pipeline = bundle["pipeline"]
    metadata = bundle["metadata"]
    frame = pd.read_csv(dataset_path)
    validate_feature_frame(frame)
    frame = frame.loc[frame["previous_simulations"] >= MINIMUM_HISTORY].copy()
    mapping = {scenario: index for index, scenario in enumerate(SCENARIOS)}
    y = frame[TARGET_COLUMN].map(mapping)
    if y.isna().any():
        raise ValueError("Evaluation dataset contains unsupported scenario labels.")
    prediction = pipeline.predict(frame[list(FEATURE_COLUMNS)])
    return {
        "model_version": metadata["version"],
        "rows": int(len(frame)),
        "accuracy": float(accuracy_score(y, prediction)),
        "f1_macro": float(f1_score(y, prediction, average="macro")),
        "confusion_matrix": confusion_matrix(y, prediction, labels=range(len(SCENARIOS))).tolist(),
        "classification_report": classification_report(
            y, prediction, target_names=SCENARIOS, output_dict=True, zero_division=0
        ),
        "warning": "Use an independent approved dataset. Evaluating on training data is not a generalization estimate.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate a saved adaptive-scenario model.")
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--dataset", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = evaluate_model(args.model, args.dataset)
    payload = json.dumps(report, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
    print(payload)


if __name__ == "__main__":
    main()
