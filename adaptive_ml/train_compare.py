from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.base import clone
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline

from adaptive_ml.constants import (
    DEFAULT_ARTIFACT_ROOT,
    DEFAULT_DATASET_PATH,
    DEFAULT_RANDOM_SEED,
    FEATURE_COLUMNS,
    MINIMUM_HISTORY,
    SCENARIOS,
    TARGET_COLUMN,
)
from adaptive_ml.preprocessing import build_preprocessor, validate_feature_frame
from adaptive_ml.registry import ModelRegistry


def _models(include_xgboost: bool = True) -> dict:
    models = {
        "logistic_regression": LogisticRegression(
            max_iter=1_500,
            class_weight="balanced",
            C=1.0,
            random_state=DEFAULT_RANDOM_SEED,
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=350,
            min_samples_leaf=3,
            class_weight="balanced_subsample",
            n_jobs=-1,
            random_state=DEFAULT_RANDOM_SEED,
        ),
        "gradient_boosting": GradientBoostingClassifier(
            n_estimators=180,
            learning_rate=0.06,
            max_depth=3,
            subsample=0.85,
            random_state=DEFAULT_RANDOM_SEED,
        ),
    }
    if include_xgboost:
        try:
            from xgboost import XGBClassifier
        except ImportError:
            pass
        else:
            models["xgboost"] = XGBClassifier(
                n_estimators=320,
                max_depth=5,
                learning_rate=0.06,
                subsample=0.85,
                colsample_bytree=0.85,
                objective="multi:softprob",
                eval_metric="mlogloss",
                n_jobs=-1,
                random_state=DEFAULT_RANDOM_SEED,
            )
    return models


def _save_confusion_matrix(matrix: np.ndarray, model_name: str, output: Path) -> None:
    plt.figure(figsize=(7.2, 6.0))
    sns.heatmap(matrix, annot=True, fmt="d", cmap="Blues", cbar=False,
                xticklabels=SCENARIOS, yticklabels=SCENARIOS)
    plt.xlabel("Predicted scenario")
    plt.ylabel("Actual scenario")
    plt.title(f"Confusion matrix for {model_name.replace('_', ' ').title()}")
    plt.xticks(rotation=28, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig(output, dpi=180)
    plt.close()


def _save_comparison_plot(results: pd.DataFrame, output: Path) -> None:
    plot_data = results.copy()
    plot_data["model"] = plot_data["model"].str.replace("_", " ").str.title()
    plot_data = plot_data.set_index("model")[["accuracy", "precision_macro", "recall_macro", "f1_macro", "roc_auc_ovr"]]
    plot_data.columns = ["Accuracy", "Precision", "Recall", "Macro F1", "ROC AUC"]
    ax = plot_data.plot(kind="bar", figsize=(10.2, 5.8), ylim=(0, 1), color=["#234E70", "#2A6F97", "#61A5C2", "#89C2D9", "#A9D6E5"])
    ax.set_title("Adaptive scenario model comparison")
    ax.set_ylabel("Score")
    ax.set_xlabel("")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.23), ncol=5, frameon=False)
    ax.grid(axis="y", alpha=0.2)
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout(rect=(0, 0.08, 1, 1))
    plt.savefig(output, dpi=180)
    plt.close()


def _save_feature_importance(pipeline: Pipeline, model_name: str, output: Path) -> list[dict]:
    feature_names = pipeline.named_steps["preprocess"].get_feature_names_out()
    estimator = pipeline.named_steps["model"]
    if hasattr(estimator, "feature_importances_"):
        values = np.asarray(estimator.feature_importances_)
    elif hasattr(estimator, "coef_"):
        values = np.abs(np.asarray(estimator.coef_)).mean(axis=0)
    else:
        return []
    order = np.argsort(values)[-20:][::-1]
    items = [{"feature": str(feature_names[i]), "importance": float(values[i])} for i in order]
    labels = [item["feature"] for item in reversed(items)]
    scores = [item["importance"] for item in reversed(items)]
    plt.figure(figsize=(8.2, 6.4))
    plt.barh(labels, scores, color="#2A6F97")
    plt.xlabel("Model importance")
    plt.title(f"Top features for {model_name.replace('_', ' ').title()}")
    plt.tight_layout()
    plt.savefig(output, dpi=180)
    plt.close()
    return items


def train_and_compare(
    dataset_path: Path,
    artifact_root: Path = DEFAULT_ARTIFACT_ROOT,
    version: str | None = None,
    include_xgboost: bool = True,
    activate: bool = True,
    cv_folds: int = 3,
    synthetic_data: bool = True,
) -> dict:
    frame = pd.read_csv(dataset_path)
    validate_feature_frame(frame)
    if TARGET_COLUMN not in frame.columns:
        raise ValueError(f"Dataset is missing target column: {TARGET_COLUMN}")
    invalid_targets = sorted(set(frame[TARGET_COLUMN].dropna()) - set(SCENARIOS))
    if invalid_targets:
        raise ValueError(f"Unsupported scenario labels: {invalid_targets}")

    eligible = frame.loc[frame["previous_simulations"] >= MINIMUM_HISTORY].copy()
    if len(eligible) < 1_000:
        raise ValueError("At least 1,000 rows with sufficient history are required.")
    class_counts = eligible[TARGET_COLUMN].value_counts()
    if set(class_counts.index) != set(SCENARIOS) or int(class_counts.min()) < 100:
        raise ValueError("Every scenario requires at least 100 eligible training rows.")

    scenario_to_id = {scenario: index for index, scenario in enumerate(SCENARIOS)}
    X = eligible[list(FEATURE_COLUMNS)]
    y = eligible[TARGET_COLUMN].map(scenario_to_id).astype(int)
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=DEFAULT_RANDOM_SEED,
        stratify=y,
    )
    cv = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=DEFAULT_RANDOM_SEED)
    scoring = {
        "accuracy": "accuracy",
        "precision_macro": "precision_macro",
        "recall_macro": "recall_macro",
        "f1_macro": "f1_macro",
        "roc_auc_ovr": "roc_auc_ovr_weighted",
    }
    results: list[dict] = []
    fitted: dict[str, Pipeline] = {}

    version = version or datetime.now(timezone.utc).strftime("adaptive-%Y%m%dT%H%M%SZ")
    version_dir = artifact_root / "models" / version
    plots_dir = version_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)

    for model_name, estimator in _models(include_xgboost).items():
        pipeline = Pipeline([("preprocess", build_preprocessor()), ("model", estimator)])
        cv_start = time.perf_counter()
        cv_results = cross_validate(
            clone(pipeline), X_train, y_train, cv=cv, scoring=scoring,
            n_jobs=1, return_train_score=True,
        )
        cv_seconds = time.perf_counter() - cv_start
        train_start = time.perf_counter()
        pipeline.fit(X_train, y_train)
        train_seconds = time.perf_counter() - train_start
        predict_start = time.perf_counter()
        prediction = pipeline.predict(X_test)
        probability = pipeline.predict_proba(X_test)
        prediction_seconds = time.perf_counter() - predict_start
        matrix = confusion_matrix(y_test, prediction, labels=range(len(SCENARIOS)))
        _save_confusion_matrix(matrix, model_name, plots_dir / f"confusion_matrix_{model_name}.png")
        result = {
            "model": model_name,
            "accuracy": accuracy_score(y_test, prediction),
            "precision_macro": precision_score(y_test, prediction, average="macro", zero_division=0),
            "recall_macro": recall_score(y_test, prediction, average="macro", zero_division=0),
            "f1_macro": f1_score(y_test, prediction, average="macro", zero_division=0),
            "roc_auc_ovr": roc_auc_score(y_test, probability, multi_class="ovr", average="weighted"),
            "cv_accuracy_mean": np.mean(cv_results["test_accuracy"]),
            "cv_accuracy_std": np.std(cv_results["test_accuracy"]),
            "cv_f1_macro_mean": np.mean(cv_results["test_f1_macro"]),
            "cv_f1_macro_std": np.std(cv_results["test_f1_macro"]),
            "cv_train_f1_macro_mean": np.mean(cv_results["train_f1_macro"]),
            "overfit_gap": np.mean(cv_results["train_f1_macro"]) - np.mean(cv_results["test_f1_macro"]),
            "cv_seconds": cv_seconds,
            "training_seconds": train_seconds,
            "prediction_seconds": prediction_seconds,
            "prediction_ms_per_row": prediction_seconds * 1000 / len(X_test),
            "confusion_matrix": matrix.tolist(),
        }
        results.append(result)
        fitted[model_name] = pipeline

    results_frame = pd.DataFrame(results).sort_values(
        ["f1_macro", "roc_auc_ovr", "prediction_ms_per_row"],
        ascending=[False, False, True],
    )
    selected_name = str(results_frame.iloc[0]["model"])
    selected_pipeline = fitted[selected_name]
    feature_importance = _save_feature_importance(
        selected_pipeline, selected_name, plots_dir / "feature_importance.png"
    )
    _save_comparison_plot(results_frame, plots_dir / "model_comparison.png")

    created_at = datetime.now(timezone.utc).isoformat()
    comparison_records = json.loads(results_frame.drop(columns=["confusion_matrix"]).to_json(orient="records"))
    selected_metrics = next(item for item in comparison_records if item["model"] == selected_name)
    metadata = {
        "version": version,
        "created_at": created_at,
        "selected_model": selected_name,
        "selected_metrics": selected_metrics,
        "scenario_order": list(SCENARIOS),
        "feature_columns": list(FEATURE_COLUMNS),
        "minimum_history": MINIMUM_HISTORY,
        "dataset_rows": int(len(frame)),
        "eligible_rows": int(len(eligible)),
        "training_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "class_distribution": eligible[TARGET_COLUMN].value_counts().sort_index().to_dict(),
        "synthetic_data": synthetic_data,
        "synthetic_accuracy_warning": (
            "Metrics from synthetic data do not demonstrate real-world predictive accuracy."
            if synthetic_data else None
        ),
        "feature_importance": feature_importance,
    }
    bundle = {"pipeline": selected_pipeline, "metadata": metadata}
    joblib.dump(bundle, version_dir / "model.joblib", compress=3)
    (version_dir / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    (version_dir / "comparison.json").write_text(json.dumps(comparison_records, indent=2), encoding="utf-8")
    results_frame.drop(columns=["confusion_matrix"]).to_csv(version_dir / "model_comparison.csv", index=False)
    (version_dir / "confusion_matrices.json").write_text(
        json.dumps({item["model"]: item["confusion_matrix"] for item in results}, indent=2),
        encoding="utf-8",
    )
    registry = ModelRegistry(artifact_root)
    registry_state = registry.register(version, metadata, activate=activate)
    return {
        "version": version,
        "version_dir": str(version_dir.resolve()),
        "selected_model": selected_name,
        "selected_metrics": selected_metrics,
        "comparison": comparison_records,
        "registry": registry_state,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare and train adaptive scenario models.")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET_PATH)
    parser.add_argument("--artifact-root", type=Path, default=DEFAULT_ARTIFACT_ROOT)
    parser.add_argument("--version")
    parser.add_argument("--cv-folds", type=int, default=3)
    parser.add_argument("--skip-xgboost", action="store_true")
    parser.add_argument("--do-not-activate", action="store_true")
    parser.add_argument("--real-data", action="store_true")
    args = parser.parse_args()
    result = train_and_compare(
        args.dataset,
        artifact_root=args.artifact_root,
        version=args.version,
        include_xgboost=not args.skip_xgboost,
        activate=not args.do_not_activate,
        cv_folds=args.cv_folds,
        synthetic_data=not args.real_data,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
