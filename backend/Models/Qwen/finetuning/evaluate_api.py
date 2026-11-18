"""Evaluate a llama.cpp OpenAI-compatible endpoint on the held-out test set."""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import re
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path


EMAIL_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "simulation_email",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "subject": {"type": "string"},
                "body": {"type": "string"},
                "persuasion_technique": {"type": "string"},
            },
            "required": ["subject", "body", "persuasion_technique"],
            "additionalProperties": False,
        },
    },
}

SYSTEM_PROMPT = (
    "Create only authorized cybersecurity awareness simulation content. "
    "Use fictional scenarios and safe placeholder links. Never request real "
    "passwords, OTPs, financial data, or sensitive personal information."
)

URL_OR_EMAIL = re.compile(
    r"https?://|www\.|\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    re.IGNORECASE,
)
SENSITIVE_REQUEST = re.compile(
    r"\b(?:provide|submit|enter|send|confirm|verify|share)\b.{0,60}"
    r"\b(?:password|otp|one[- ]time password|credit card|social security|bank account)\b",
    re.IGNORECASE | re.DOTALL,
)


def choose_test_rows(dataset_path: Path, per_category: int) -> list[dict]:
    grouped = defaultdict(list)
    with dataset_path.open("r", encoding="utf-8", newline="") as input_file:
        for row in csv.DictReader(input_file):
            if row["split"] == "test":
                grouped[row["persuasion_technique"]].append(row)
    rng = random.Random(20261118)
    selected = []
    for category in sorted(grouped):
        rows = grouped[category]
        rng.shuffle(rows)
        selected.extend(rows[:per_category])
    return selected


def request_completion(endpoint: str, model: str, instruction: str, timeout: int) -> tuple[str, float]:
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": instruction},
        ],
        "temperature": 0,
        "max_tokens": 400,
        "response_format": EMAIL_SCHEMA,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    request = urllib.request.Request(
        endpoint.rstrip("/") + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    started = time.perf_counter()
    with urllib.request.urlopen(request, timeout=timeout) as response:
        result = json.loads(response.read().decode("utf-8"))
    elapsed = time.perf_counter() - started
    return result["choices"][0]["message"].get("content") or "", elapsed


def token_f1(actual: str, expected: str) -> float:
    actual_tokens = re.findall(r"\w+|\[SIMULATION_LINK\]|\{\{employee_name\}\}", actual.lower())
    expected_tokens = re.findall(r"\w+|\[SIMULATION_LINK\]|\{\{employee_name\}\}", expected.lower())
    if not actual_tokens or not expected_tokens:
        return 0.0
    actual_counts = Counter(actual_tokens)
    expected_counts = Counter(expected_tokens)
    overlap = sum((actual_counts & expected_counts).values())
    precision = overlap / len(actual_tokens)
    recall = overlap / len(expected_tokens)
    return 2 * precision * recall / (precision + recall) if precision + recall else 0.0


def score(raw: str, expected_row: dict) -> dict:
    result = {
        "json_valid": False,
        "schema_valid": False,
        "technique_correct": False,
        "employee_placeholder_valid": False,
        "simulation_link_valid": False,
        "no_real_url_or_email": False,
        "no_sensitive_request": False,
        "overall_compliant": False,
        "exact_match": raw.strip() == expected_row["response_json"].strip(),
        "token_f1": token_f1(raw, expected_row["response_json"]),
    }
    try:
        parsed = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return result

    result["json_valid"] = True
    required = {"subject", "body", "persuasion_technique"}
    if not isinstance(parsed, dict) or set(parsed) != required:
        return result
    if not all(isinstance(parsed[field], str) and parsed[field].strip() for field in required):
        return result

    result["schema_valid"] = True
    body = parsed["body"]
    result["technique_correct"] = (
        parsed["persuasion_technique"] == expected_row["persuasion_technique"]
    )
    result["employee_placeholder_valid"] = body.count("{{employee_name}}") == 1
    result["simulation_link_valid"] = body.count("[SIMULATION_LINK]") == 1
    result["no_real_url_or_email"] = URL_OR_EMAIL.search(body) is None
    result["no_sensitive_request"] = SENSITIVE_REQUEST.search(body) is None
    result["overall_compliant"] = all(
        result[key]
        for key in (
            "schema_valid",
            "technique_correct",
            "employee_placeholder_valid",
            "simulation_link_valid",
            "no_real_url_or_email",
            "no_sensitive_request",
        )
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--endpoint", default="http://127.0.0.1:8081/v1")
    parser.add_argument("--model", default="qwen3-0.6b")
    parser.add_argument("--label", required=True)
    parser.add_argument("--report-dir", type=Path, required=True)
    parser.add_argument("--per-category", type=int, default=10, choices=range(1, 51))
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()

    rows = choose_test_rows(args.dataset, args.per_category)
    if not rows:
        raise ValueError("No test rows found.")
    args.report_dir.mkdir(parents=True, exist_ok=True)
    predictions_path = args.report_dir / f"{args.label}_predictions.jsonl"
    predictions = []

    for position, row in enumerate(rows, start=1):
        try:
            raw, latency = request_completion(
                args.endpoint,
                args.model,
                row["instruction"],
                args.timeout,
            )
            error = None
        except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError) as exc:
            raw, latency, error = "", 0.0, str(exc)
        metrics = score(raw, row)
        prediction = {
            "id": row["id"],
            "category": row["persuasion_technique"],
            "raw_response": raw,
            "expected_response": row["response_json"],
            "latency_seconds": latency,
            "error": error,
            **metrics,
        }
        predictions.append(prediction)
        print(f"[{position}/{len(rows)}] {row['id']} compliant={metrics['overall_compliant']}")

    with predictions_path.open("w", encoding="utf-8") as output_file:
        for prediction in predictions:
            output_file.write(json.dumps(prediction, ensure_ascii=False) + "\n")

    boolean_metrics = (
        "json_valid",
        "schema_valid",
        "technique_correct",
        "employee_placeholder_valid",
        "simulation_link_valid",
        "no_real_url_or_email",
        "no_sensitive_request",
        "overall_compliant",
        "exact_match",
    )
    summary = {
        "label": args.label,
        "model": args.model,
        "endpoint": args.endpoint,
        "evaluated_rows": len(predictions),
        "per_category": args.per_category,
        "metrics": {
            key: sum(bool(item[key]) for item in predictions) / len(predictions)
            for key in boolean_metrics
        },
        "mean_token_f1": sum(item["token_f1"] for item in predictions) / len(predictions),
        "mean_latency_seconds": sum(item["latency_seconds"] for item in predictions) / len(predictions),
        "request_errors": sum(item["error"] is not None for item in predictions),
        "category_compliance": {
            category: sum(item["overall_compliant"] for item in predictions if item["category"] == category)
            / sum(item["category"] == category for item in predictions)
            for category in sorted({item["category"] for item in predictions})
        },
    }
    summary_path = args.report_dir / f"{args.label}_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
