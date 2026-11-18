"""Create a Markdown before/after comparison from two evaluation summaries."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def percent(value: float) -> str:
    return f"{value * 100:.1f}%"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    before = json.loads(args.before.read_text(encoding="utf-8"))
    after = json.loads(args.after.read_text(encoding="utf-8"))
    metric_names = list(before["metrics"]) + ["mean_token_f1"]
    lines = [
        "# Qwen email-generation evaluation",
        "",
        f"Held-out rows: {before['evaluated_rows']}",
        "",
        "| Metric | Before | After | Change |",
        "| --- | ---: | ---: | ---: |",
    ]
    for metric in metric_names:
        before_value = before.get(metric, before["metrics"].get(metric))
        after_value = after.get(metric, after["metrics"].get(metric))
        lines.append(
            f"| `{metric}` | {percent(before_value)} | {percent(after_value)} | "
            f"{(after_value - before_value) * 100:+.1f} pp |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "`overall_compliant` is the primary deployment metric. It requires valid JSON, "
            "the correct technique, both exact placeholders, no real URL/email address, and "
            "no sensitive-information request.",
            "",
            "Training loss and validation loss are recorded separately in `training_metrics.json`.",
        ]
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
