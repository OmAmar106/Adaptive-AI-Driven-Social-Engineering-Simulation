import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


def build_pipeline(max_features: int) -> Pipeline:
    return Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(
                    lowercase=True,
                    strip_accents="unicode",
                    ngram_range=(1, 2),
                    min_df=2,
                    max_df=0.995,
                    max_features=max_features,
                    sublinear_tf=True,
                    dtype=np.float32,
                ),
            ),
            (
                "classifier",
                LogisticRegression(
                    max_iter=1_000,
                    class_weight="balanced",
                    solver="liblinear",
                    random_state=42,
                ),
            ),
        ]
    )


def _combine_text(frame: pd.DataFrame) -> pd.Series:
    return frame["subject"].fillna("").astype(str) + "\n\n" + frame["body"].fillna("").astype(str)


def train(
    dataset_path: Path,
    model_path: Path,
    holdout_source: str,
    max_features: int,
    refit_all: bool,
) -> dict:
    frame = pd.read_csv(
        dataset_path,
        usecols=["subject", "body", "source", "label"],
        dtype={"subject": "string", "body": "string", "source": "string", "label": "int8"},
    )
    frame = frame.dropna(subset=["body", "label"])
    frame["source"] = frame["source"].fillna("unknown").str.lower()

    holdout_mask = frame["source"].eq(holdout_source.lower())
    if holdout_mask.sum() >= 100 and (~holdout_mask).sum() >= 100:
        train_frame = frame.loc[~holdout_mask]
        test_frame = frame.loc[holdout_mask]
        split_method = f"source_holdout:{holdout_source.lower()}"
    else:
        train_frame, test_frame = train_test_split(
            frame,
            test_size=0.2,
            random_state=42,
            stratify=frame["label"],
        )
        split_method = "stratified_random_80_20"

    pipeline = build_pipeline(max_features)
    pipeline.fit(_combine_text(train_frame), train_frame["label"])
    probabilities = pipeline.predict_proba(_combine_text(test_frame))[:, 1]
    predictions = (probabilities >= 0.5).astype("int8")

    metrics = {
        "accuracy": float(accuracy_score(test_frame["label"], predictions)),
        "precision": float(precision_score(test_frame["label"], predictions, zero_division=0)),
        "recall": float(recall_score(test_frame["label"], predictions, zero_division=0)),
        "f1": float(f1_score(test_frame["label"], predictions, zero_division=0)),
        "roc_auc": float(roc_auc_score(test_frame["label"], probabilities)),
        "average_precision": float(average_precision_score(test_frame["label"], probabilities)),
    }
    trained_at = datetime.now(timezone.utc).isoformat()
    report = {
        "trained_at": trained_at,
        "dataset_path": str(dataset_path.resolve()),
        "split_method": split_method,
        "training_rows": int(len(train_frame)),
        "evaluation_rows": int(len(test_frame)),
        "refit_rows": int(len(frame)) if refit_all else int(len(train_frame)),
        "metrics": metrics,
        "confusion_matrix": confusion_matrix(test_frame["label"], predictions).tolist(),
        "classification_report": classification_report(
            test_frame["label"], predictions, output_dict=True, zero_division=0
        ),
    }

    if refit_all:
        pipeline = build_pipeline(max_features)
        pipeline.fit(_combine_text(frame), frame["label"])

    model_version = f"email-spam-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    bundle = {
        "pipeline": pipeline,
        "model_version": model_version,
        "threshold": 0.5,
        "metadata": report,
    }
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, model_path, compress=3)
    report["model_version"] = model_version
    report["model_path"] = str(model_path.resolve())
    model_path.with_suffix(".metrics.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the email spam classifier.")
    parser.add_argument("--dataset", required=True, type=Path)
    parser.add_argument("--model-output", required=True, type=Path)
    parser.add_argument("--holdout-source", default="trec7")
    parser.add_argument("--max-features", type=int, default=100_000)
    parser.add_argument("--no-refit-all", action="store_true")
    args = parser.parse_args()
    report = train(
        dataset_path=args.dataset,
        model_path=args.model_output,
        holdout_source=args.holdout_source,
        max_features=args.max_features,
        refit_all=not args.no_refit_all,
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
