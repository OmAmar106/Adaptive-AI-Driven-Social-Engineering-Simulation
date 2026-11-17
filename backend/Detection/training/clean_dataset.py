import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path


REQUIRED_COLUMNS = {"subject", "body", "source", "label"}
OUTPUT_COLUMNS = ["subject", "body", "source", "label"]
LABEL_MAP = {"0": 0, "0.0": 0, "1": 1, "1.0": 1}


def _body_key(body: str) -> str:
    return hashlib.sha256(body.strip().encode("utf-8", errors="replace")).hexdigest()


def clean_dataset(input_path: Path, output_path: Path) -> dict:
    label_by_body: dict[str, int | None] = {}
    counts = Counter()

    with input_path.open("r", encoding="utf-8-sig", newline="") as source_file:
        reader = csv.DictReader(source_file)
        if not reader.fieldnames or not REQUIRED_COLUMNS.issubset(reader.fieldnames):
            missing = sorted(REQUIRED_COLUMNS.difference(reader.fieldnames or []))
            raise ValueError(f"Dataset is missing required columns: {missing}")
        for row in reader:
            counts["input_rows"] += 1
            raw_label = (row.get("label") or "").strip()
            body = (row.get("body") or "").strip()
            if raw_label not in LABEL_MAP or not body:
                counts["invalid_rows"] += 1
                continue
            label = LABEL_MAP[raw_label]
            key = _body_key(body)
            previous = label_by_body.get(key, "missing")
            if previous == "missing":
                label_by_body[key] = label
            elif previous is not None and previous != label:
                label_by_body[key] = None
                counts["conflicting_body_groups"] += 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    written_keys: set[str] = set()
    with (
        input_path.open("r", encoding="utf-8-sig", newline="") as source_file,
        output_path.open("w", encoding="utf-8", newline="") as output_file,
    ):
        reader = csv.DictReader(source_file)
        writer = csv.DictWriter(output_file, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        for row in reader:
            raw_label = (row.get("label") or "").strip()
            body = (row.get("body") or "").strip()
            if raw_label not in LABEL_MAP or not body:
                continue
            key = _body_key(body)
            expected_label = label_by_body.get(key)
            if expected_label is None:
                counts["conflicting_rows_removed"] += 1
                continue
            if key in written_keys:
                counts["duplicate_rows_removed"] += 1
                continue
            written_keys.add(key)
            writer.writerow(
                {
                    "subject": (row.get("subject") or "").strip(),
                    "body": body,
                    "source": (row.get("source") or "unknown").strip().lower(),
                    "label": expected_label,
                }
            )
            counts[f"label_{expected_label}"] += 1
            counts["output_rows"] += 1

    report = dict(counts)
    report["input_path"] = str(input_path.resolve())
    report["output_path"] = str(output_path.resolve())
    report_path = output_path.with_suffix(".cleaning-report.json")
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean the email classification dataset.")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    report = clean_dataset(args.input, args.output)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
