from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from adaptive_ml.constants import DEFAULT_ARTIFACT_ROOT, MINIMUM_HISTORY, SCENARIOS, TARGET_COLUMN
from adaptive_ml.registry import ModelRegistry
from adaptive_ml.train_compare import train_and_compare


def retrain_once(
    dataset_path: Path,
    artifact_root: Path = DEFAULT_ARTIFACT_ROOT,
    minimum_eligible_rows: int = 1_000,
    minimum_rows_per_class: int = 100,
    allowed_f1_regression: float = 0.005,
    maximum_overfit_gap: float = 0.12,
    approved_only: bool = True,
    synthetic_data: bool = False,
) -> dict:
    frame = pd.read_csv(dataset_path)
    if approved_only:
        if "approved_for_training" not in frame.columns:
            raise ValueError("Real retraining data requires an approved_for_training column.")
        approved = frame["approved_for_training"].map(
            lambda value: str(value).strip().lower() in {"1", "true", "yes", "approved"}
        )
        frame = frame.loc[approved].copy()
    eligible = frame.loc[frame["previous_simulations"] >= MINIMUM_HISTORY]
    counts = eligible[TARGET_COLUMN].value_counts()
    missing_classes = sorted(set(SCENARIOS) - set(counts.index))
    if len(eligible) < minimum_eligible_rows:
        return {"status": "SKIPPED", "reason": "minimum_eligible_rows_not_met", "eligible_rows": int(len(eligible))}
    if missing_classes or int(counts.min()) < minimum_rows_per_class:
        return {
            "status": "SKIPPED",
            "reason": "minimum_rows_per_class_not_met",
            "class_counts": counts.to_dict(),
            "missing_classes": missing_classes,
        }

    filtered_path = artifact_root / "staging" / "approved_training_data.csv"
    filtered_path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(filtered_path, index=False)
    version = datetime.now(timezone.utc).strftime("adaptive-%Y%m%dT%H%M%SZ")
    result = train_and_compare(
        filtered_path,
        artifact_root=artifact_root,
        version=version,
        activate=False,
        synthetic_data=synthetic_data,
    )
    candidate = result["selected_metrics"]
    registry = ModelRegistry(artifact_root)
    state = registry.read()
    active_version = state.get("active_version")
    active_f1 = None
    if active_version:
        active_metadata_path = registry.models_dir / active_version / "metadata.json"
        active_metadata = json.loads(active_metadata_path.read_text(encoding="utf-8"))
        active_f1 = float(active_metadata["selected_metrics"]["f1_macro"])

    checks = {
        "f1_not_regressed": active_f1 is None or candidate["f1_macro"] >= active_f1 - allowed_f1_regression,
        "minimum_macro_recall": candidate["recall_macro"] >= 0.50,
        "overfit_gap": candidate["overfit_gap"] <= maximum_overfit_gap,
    }
    accepted = all(checks.values())
    if accepted:
        registry.activate(version)
        registry.prune(keep=3)
    decision = {
        "status": "ACTIVATED" if accepted else "REJECTED",
        "candidate_version": version,
        "previous_active_version": active_version,
        "candidate_f1_macro": candidate["f1_macro"],
        "active_f1_macro": active_f1,
        "validation_checks": checks,
    }
    (artifact_root / "last_retraining_decision.json").write_text(
        json.dumps(decision, indent=2), encoding="utf-8"
    )
    return decision


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate, compare, and conditionally activate a model.")
    parser.add_argument("--dataset", required=True, type=Path)
    parser.add_argument("--artifact-root", type=Path, default=DEFAULT_ARTIFACT_ROOT)
    parser.add_argument("--minimum-eligible-rows", type=int, default=1_000)
    parser.add_argument("--minimum-rows-per-class", type=int, default=100)
    parser.add_argument("--allowed-f1-regression", type=float, default=0.005)
    parser.add_argument("--maximum-overfit-gap", type=float, default=0.12)
    parser.add_argument("--synthetic-data", action="store_true")
    parser.add_argument("--allow-unapproved", action="store_true")
    args = parser.parse_args()
    result = retrain_once(
        args.dataset,
        artifact_root=args.artifact_root,
        minimum_eligible_rows=args.minimum_eligible_rows,
        minimum_rows_per_class=args.minimum_rows_per_class,
        allowed_f1_regression=args.allowed_f1_regression,
        maximum_overfit_gap=args.maximum_overfit_gap,
        approved_only=not args.allow_unapproved,
        synthetic_data=args.synthetic_data,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
