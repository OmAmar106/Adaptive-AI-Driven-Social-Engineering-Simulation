"""Generate synthetic, non-sensitive training data for initial experimentation.

Labels are generated from unobserved scenario susceptibilities, historical
coverage gaps, a recent-scenario repetition penalty, and random noise. The
latent susceptibilities are never written to the dataset, preventing a direct
target leak. Synthetic evaluation measures only recovery of this simulation
process and must not be interpreted as real-world predictive accuracy.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from adaptive_ml.constants import (
    DEFAULT_DATASET_PATH,
    DEFAULT_RANDOM_SEED,
    DEPARTMENTS,
    JOB_ROLES,
    SCENARIOS,
)


DEPARTMENT_EFFECTS = {
    "IT": {"authority": 0.05, "suspicious_link": -0.06},
    "Engineering": {"suspicious_link": -0.04, "urgency": 0.03},
    "Finance": {"authority": 0.08, "data_request": 0.07},
    "Human Resources": {"data_request": 0.09, "authority": 0.04},
    "Sales": {"urgency": 0.08, "suspicious_link": 0.05},
    "Marketing": {"suspicious_link": 0.07, "urgency": 0.04},
    "Operations": {"urgency": 0.06},
    "Legal": {"authority": 0.05, "reporting_awareness": -0.04},
    "Customer Support": {"authority": 0.04, "data_request": 0.06},
}


def _clip(value: float) -> float:
    return float(np.clip(value, 0.01, 0.99))


def _observed_rate(rng: np.random.Generator, susceptibility: float, tested: int) -> float:
    if tested == 0:
        return np.nan
    failures = rng.binomial(tested, susceptibility)
    return round(float(failures / tested), 4)


def generate_synthetic_dataset(
    rows: int = 20_000,
    seed: int = DEFAULT_RANDOM_SEED,
) -> pd.DataFrame:
    if rows < 1_000:
        raise ValueError("Generate at least 1,000 rows for meaningful model comparison.")

    rng = np.random.default_rng(seed)
    records: list[dict] = []
    department_probabilities = np.array([0.14, 0.18, 0.11, 0.10, 0.13, 0.10, 0.10, 0.06, 0.08])

    for index in range(rows):
        department = str(rng.choice(DEPARTMENTS, p=department_probabilities))
        job_role = str(rng.choice(JOB_ROLES[department]))
        employee_category = str(rng.choice(("individual_contributor", "team_lead", "manager"), p=(0.70, 0.18, 0.12)))
        years_experience = int(np.clip(rng.gamma(2.2, 3.2), 0, 35))

        history_group = rng.choice(("insufficient", "developing", "established"), p=(0.14, 0.36, 0.50))
        if history_group == "insufficient":
            previous_simulations = int(rng.integers(0, 3))
        elif history_group == "developing":
            previous_simulations = int(rng.integers(3, 9))
        else:
            previous_simulations = int(rng.integers(9, 26))

        general_risk = float(rng.beta(2.2, 3.1))
        if rng.random() < 0.10:
            general_risk = float(rng.beta(1.2, 7.0))
        latent = {
            scenario: _clip(0.52 * general_risk + 0.48 * rng.beta(2.0, 3.0))
            for scenario in SCENARIOS
        }
        for scenario, effect in DEPARTMENT_EFFECTS.get(department, {}).items():
            latent[scenario] = _clip(latent[scenario] + effect)
        if employee_category == "manager":
            latent["authority"] = _clip(latent["authority"] - 0.04)
            latent["urgency"] = _clip(latent["urgency"] + 0.03)
        experience_effect = min(years_experience, 20) * 0.004
        latent["reporting_awareness"] = _clip(latent["reporting_awareness"] - experience_effect)

        if previous_simulations:
            coverage_weights = rng.dirichlet(np.full(len(SCENARIOS), 1.5))
            tested_counts = rng.multinomial(previous_simulations, coverage_weights)
            last_scenario = str(rng.choice(SCENARIOS, p=(tested_counts + 1) / (previous_simulations + len(SCENARIOS))))
        else:
            tested_counts = np.zeros(len(SCENARIOS), dtype=int)
            last_scenario = "none"

        rates = {
            scenario: _observed_rate(rng, latent[scenario], int(tested_counts[position]))
            for position, scenario in enumerate(SCENARIOS)
        }
        total_failures = sum(
            int(round((0 if np.isnan(rates[s]) else rates[s]) * tested_counts[i]))
            for i, s in enumerate(SCENARIOS)
        )

        email_open_rate = _clip(0.58 + 0.22 * general_risk + rng.normal(0, 0.10))
        link_click_rate = _clip(0.65 * latent["suspicious_link"] + 0.20 * latent["urgency"] + rng.normal(0, 0.08))
        data_submission_rate = _clip(0.72 * latent["data_request"] + rng.normal(0, 0.08))
        reporting_rate = _clip(1.0 - 0.72 * latent["reporting_awareness"] + rng.normal(0, 0.09))
        median_response_minutes = float(np.clip(rng.lognormal(4.0 - 0.8 * latent["urgency"], 0.65), 2, 720))
        improvement = float(np.clip(0.03 * previous_simulations + rng.normal(0.04, 0.13), -0.35, 0.75))

        max_tested = max(1, int(tested_counts.max()))
        priorities = {}
        for position, scenario in enumerate(SCENARIOS):
            coverage_gap = 1.0 - (tested_counts[position] / max_tested)
            repetition_penalty = 0.20 if scenario == last_scenario else 0.0
            priorities[scenario] = (
                0.68 * latent[scenario]
                + 0.20 * coverage_gap
                - repetition_penalty
                + rng.normal(0, 0.11)
            )
        recommended_scenario = max(priorities, key=priorities.get)

        record = {
            "employee_id": f"SYN{index + 1:06d}",
            "department": department,
            "job_role": job_role,
            "years_experience": years_experience,
            "employee_category": employee_category,
            "previous_simulations": previous_simulations,
            "email_open_rate": round(email_open_rate, 4),
            "link_click_rate": round(link_click_rate, 4),
            "data_submission_rate": round(data_submission_rate, 4),
            "phishing_reporting_rate": round(reporting_rate, 4),
            "median_response_minutes": round(median_response_minutes, 2),
            "failed_simulations": total_failures,
            "performance_improvement": round(improvement, 4),
            "last_scenario": last_scenario,
            "history_sufficient": previous_simulations >= 3,
            "recommended_scenario": recommended_scenario,
        }
        for position, scenario in enumerate(SCENARIOS):
            record[f"{scenario}_failure_rate"] = rates[scenario]
            record[f"{scenario}_times_tested"] = int(tested_counts[position])
        records.append(record)

    return pd.DataFrame.from_records(records)


def dataset_summary(frame: pd.DataFrame) -> dict:
    return {
        "rows": int(len(frame)),
        "seed": DEFAULT_RANDOM_SEED,
        "history_sufficient_rows": int(frame["history_sufficient"].sum()),
        "insufficient_history_rows": int((~frame["history_sufficient"]).sum()),
        "class_distribution": frame["recommended_scenario"].value_counts().sort_index().to_dict(),
        "department_distribution": frame["department"].value_counts().sort_index().to_dict(),
        "label_generation": (
            "Noisy argmax of unobserved scenario susceptibility (68%), historical coverage gap "
            "(20%), a recent-scenario repetition penalty, and Gaussian noise. Latent values are "
            "not included as model features."
        ),
        "limitation": "Synthetic results measure recovery of the generator, not real-world predictive accuracy.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic adaptive-scenario data.")
    parser.add_argument("--rows", type=int, default=20_000)
    parser.add_argument("--seed", type=int, default=DEFAULT_RANDOM_SEED)
    parser.add_argument("--output", type=Path, default=DEFAULT_DATASET_PATH)
    args = parser.parse_args()

    frame = generate_synthetic_dataset(args.rows, args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(args.output, index=False)
    summary = dataset_summary(frame)
    args.output.with_suffix(".summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
