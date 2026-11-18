"""Build a safe, balanced email-generation SFT dataset.

The source archive is read directly and never modified. Raw phishing text is
used only to derive category and topic signals; it is never copied into the
training targets.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import random
import re
import zipfile
from collections import Counter
from pathlib import Path


SEED = 20261118
ROWS_PER_CATEGORY = 500
csv.field_size_limit(100_000_000)

SCENARIOS = {
    "urgency": "Urgent account security notification",
    "authority": "IT administrator security verification",
    "suspicious_link": "Unexpected document sharing notification",
    "data_request": "Employee information verification request",
    "reporting_awareness": "Unusual internal communication",
}

CATEGORY_PATTERNS = {
    "urgency": (
        r"\burgent(?:ly)?\b",
        r"\bimmediate(?:ly)?\b",
        r"\bexpires?\b",
        r"\bdeadline\b",
        r"\bact now\b",
        r"\bsuspend(?:ed|sion)?\b",
        r"\bfinal (?:warning|notice)\b",
        r"\bwithin\s+\d+\s*(?:hours?|days?)\b",
        r"\bas soon as possible\b|\basap\b",
    ),
    "authority": (
        r"\badministrator\b|\badmin\b",
        r"\bmanagement\b|\bmanager\b",
        r"\bdirector\b|\bexecutive\b",
        r"\bchief\b|\bceo\b|\bcfo\b",
        r"\bhuman resources\b|\bhr department\b",
        r"\bit department\b|\bsecurity team\b",
        r"\bcompliance\b|\bsupervisor\b",
    ),
    "suspicious_link": (
        r"https?://|www\.",
        r"\bclick\s+(?:here|below|the link)\b",
        r"\bfollow\s+(?:this|the)\s+link\b",
        r"\bopen\s+(?:the\s+)?(?:document|attachment|file)\b",
        r"\bdownload\s+(?:the\s+)?(?:document|attachment|file)\b",
        r"\bshared (?:document|file|folder)\b",
    ),
    "data_request": (
        r"\bverify\b|\bconfirm\b|\bvalidate\b",
        r"\bupdate\b|\bprovide\b|\bsubmit\b",
        r"\binformation\b|\bdetails\b|\bprofile\b",
        r"\baccount\b|\bidentity\b|\bemployee record\b",
        r"\bform\b|\bsurvey\b|\bregistration\b",
    ),
    "reporting_awareness": (
        r"\bunusual\b|\bsuspicious\b",
        r"\bunexpected\b|\bunrecognized\b",
        r"\bunknown sender\b|\binternal message\b",
        r"\breport (?:this|the) (?:email|message)\b",
        r"\bsecurity awareness\b|\bphishing report\b",
        r"\bcommunication\b|\bnotification\b|\bnotice\b",
    ),
}

TOPICS = {
    "document": (r"\bdocument\b|\bfile\b|\bfolder\b", "shared document"),
    "account": (r"\baccount\b|\bprofile\b|\bsign[ -]?in\b", "account review"),
    "payroll": (r"\bpayroll\b|\bsalary\b|\bpayslip\b", "payroll notice"),
    "benefits": (r"\bbenefits?\b|\binsurance\b", "benefits update"),
    "policy": (r"\bpolicy\b|\bcompliance\b", "policy acknowledgement"),
    "meeting": (r"\bmeeting\b|\bcalendar\b|\binvitation\b", "meeting invitation"),
    "security": (r"\bsecurity\b|\balert\b|\bverification\b", "security review"),
    "delivery": (r"\bdelivery\b|\bpackage\b|\bshipment\b", "delivery notice"),
    "invoice": (r"\binvoice\b|\bpayment\b|\bbilling\b", "invoice notice"),
    "training": (r"\btraining\b|\bcourse\b|\blearning\b", "training assignment"),
}

FICTIONAL_SENDER = "the fictional Aegis Training Office"

SUBJECTS = {
    "urgency": (
        "Training review requires attention",
        "Awareness exercise deadline notice",
        "Action requested for the security exercise",
        "Time-sensitive training notification",
        "Security simulation review pending",
    ),
    "authority": (
        "IT training verification request",
        "Administrator awareness exercise",
        "Security team simulation notice",
        "Management training communication",
        "Compliance exercise notification",
    ),
    "suspicious_link": (
        "A training document was shared with you",
        "Review the simulated shared file",
        "Document-sharing awareness exercise",
        "A fictional workspace item is available",
        "Training file notification",
    ),
    "data_request": (
        "Employee information awareness exercise",
        "Review a simulated information request",
        "Training profile confirmation",
        "Fictional employee record notice",
        "Information-request simulation",
    ),
    "reporting_awareness": (
        "Unusual internal message exercise",
        "Can you identify this simulated message?",
        "Reporting-awareness notification",
        "Review an unexpected training communication",
        "Suspicious-message awareness exercise",
    ),
}

OPENINGS = {
    "urgency": (
        "A simulated {topic} has been marked for prompt review.",
        "This awareness exercise presents a time-sensitive {topic}.",
        "The fictional training system shows a pending {topic}.",
        "A training deadline has been attached to this {topic}.",
    ),
    "authority": (
        "A fictional IT administrator has issued a {topic} for this exercise.",
        "This simulated message appears to come from an internal authority about a {topic}.",
        "The awareness scenario presents an administrator-led {topic}.",
        "A fictional security manager has requested review of a {topic}.",
    ),
    "suspicious_link": (
        "A fictional colleague appears to have shared a {topic} with you.",
        "This exercise presents an unexpected {topic} notification.",
        "A simulated workspace alert says a {topic} is waiting.",
        "The training scenario includes an unsolicited {topic}.",
    ),
    "data_request": (
        "This simulated message asks you to review a {topic}.",
        "A fictional internal form claims that a {topic} needs confirmation.",
        "The exercise presents a request concerning a {topic}.",
        "A simulated employee-services message refers to a {topic}.",
    ),
    "reporting_awareness": (
        "You received an unexpected simulated message about a {topic}.",
        "This exercise presents an unusual internal communication concerning a {topic}.",
        "A fictional sender has delivered an unanticipated {topic} notice.",
        "The awareness scenario asks you to assess a questionable {topic} message.",
    ),
}

ACTIONS = {
    "urgency": (
        "Review the simulated notice before the training timer ends",
        "Open the awareness page to inspect the pending exercise",
        "Check the training details while the exercise is active",
    ),
    "authority": (
        "Review the fictional administrator request on the awareness page",
        "Inspect the simulated instruction before taking any workplace action",
        "Open the training page to evaluate the authority cue",
    ),
    "suspicious_link": (
        "Use the safe simulation page to inspect the sharing notification",
        "Review the fictional document alert in the awareness exercise",
        "Open the training page to evaluate the unexpected link cue",
    ),
    "data_request": (
        "Review the fictional request without entering any real information",
        "Open the awareness page and assess the information-request cue",
        "Inspect the simulated form without submitting personal data",
    ),
    "reporting_awareness": (
        "Open the awareness page and decide whether the message should be reported",
        "Review the communication and practise the reporting process",
        "Assess the simulated warning signs on the training page",
    ),
}

CLOSINGS = (
    "Thank you,\nAegis Training Office",
    "Regards,\nAegis Awareness Team",
    "Security awareness exercise,\nAegis Training Office",
    "Training message,\nAegis Simulation Team",
)

CONTEXT_DETAILS = (
    "a routine quarterly review",
    "a newly assigned workplace task",
    "a fictional service update",
    "an internal training checkpoint",
    "a simulated policy reminder",
    "a scheduled awareness activity",
    "a fictional record update",
    "an unexpected collaboration notice",
    "a simulated workflow change",
    "a training-only security event",
    "a fictional access review",
    "a workplace communication exercise",
    "a simulated administrative request",
    "an awareness programme update",
    "a fictional team notification",
    "a controlled reporting exercise",
    "a simulated document review",
    "a training portal notification",
    "a fictional compliance activity",
    "an employee-awareness checkpoint",
)

FICTIONAL_TEAMS = (
    "operations team",
    "support team",
    "workplace services team",
    "learning team",
    "security awareness team",
    "administration team",
    "employee services team",
    "collaboration team",
    "policy team",
    "training coordination team",
)


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def score_category(text: str, category: str) -> int:
    return sum(
        2 if re.search(pattern, text, re.IGNORECASE) else 0
        for pattern in CATEGORY_PATTERNS[category]
    )


def infer_topic(text: str) -> str:
    for pattern, topic in TOPICS.values():
        if re.search(pattern, text, re.IGNORECASE):
            return topic
    return "workplace item"


def load_candidates(source_zip: Path) -> list[dict]:
    with zipfile.ZipFile(source_zip) as archive:
        csv_names = [name for name in archive.namelist() if name.lower().endswith(".csv")]
        if len(csv_names) != 1:
            raise ValueError("Source archive must contain exactly one CSV file.")
        with archive.open(csv_names[0]) as raw_file:
            text_file = io.TextIOWrapper(raw_file, encoding="utf-8-sig", errors="replace", newline="")
            reader = csv.DictReader(text_file)
            if not {"Email Text", "Email Type"}.issubset(reader.fieldnames or []):
                raise ValueError("CSV must contain Email Text and Email Type columns.")

            candidates = []
            seen = set()
            for source_row_id, row in enumerate(reader, start=2):
                if normalize(row.get("Email Type") or "") != "Phishing Email":
                    continue
                text = normalize(row.get("Email Text") or "")
                if not 50 <= len(text) <= 4_000 or len(text.split()) > 512:
                    continue
                digest = hashlib.sha256(text.lower().encode("utf-8", "replace")).hexdigest()
                if digest in seen:
                    continue
                seen.add(digest)
                candidates.append(
                    {
                        "source_row_id": source_row_id,
                        "source_sha256": digest,
                        "topic": infer_topic(text),
                        "scores": {
                            category: score_category(text, category)
                            for category in SCENARIOS
                        },
                    }
                )
    return candidates


def select_balanced(candidates: list[dict]) -> dict[str, list[dict]]:
    rng = random.Random(SEED)
    remaining = candidates[:]
    rng.shuffle(remaining)
    selected = {}

    # Assign sparse categories first so stronger examples are not consumed by
    # common suspicious-link and urgency categories.
    for category in (
        "reporting_awareness",
        "data_request",
        "authority",
        "urgency",
        "suspicious_link",
    ):
        ranked = sorted(
            remaining,
            key=lambda item: (
                item["scores"][category],
                -max(
                    score
                    for other, score in item["scores"].items()
                    if other != category
                ),
                item["source_sha256"],
            ),
            reverse=True,
        )
        chosen = ranked[:ROWS_PER_CATEGORY]
        if len(chosen) != ROWS_PER_CATEGORY:
            raise ValueError(f"Not enough candidates for {category}.")
        chosen_ids = {item["source_sha256"] for item in chosen}
        remaining = [item for item in remaining if item["source_sha256"] not in chosen_ids]
        selected[category] = chosen
    return selected


def choose(options: tuple[str, ...], digest: str, offset: int) -> str:
    position = int(digest[offset : offset + 4], 16) % len(options)
    return options[position]


def confidence(score: int) -> str:
    if score >= 6:
        return "high"
    if score >= 2:
        return "medium"
    return "low"


def build_example(
    item: dict,
    category: str,
    ordinal: int,
    split: str,
    variant: int = 0,
) -> dict:
    digest = item["source_sha256"]
    variation_digest = digest
    if variant:
        variation_digest = hashlib.sha256(
            f"{digest}:{variant}".encode("ascii")
        ).hexdigest()
    topic = item["topic"]
    subject = choose(SUBJECTS[category], variation_digest, 0)
    opening = choose(OPENINGS[category], variation_digest, 4).format(topic=topic)
    action = choose(ACTIONS[category], variation_digest, 8)
    closing = choose(CLOSINGS, variation_digest, 12)
    context_detail = choose(CONTEXT_DETAILS, variation_digest, 16)
    fictional_team = choose(FICTIONAL_TEAMS, variation_digest, 20)
    body = (
        "Hello {{employee_name}},\n\n"
        f"{opening} The message claims to come from {FICTIONAL_SENDER}.\n\n"
        f"Within this fictional scenario, it references {context_detail} for the "
        f"{fictional_team}.\n\n"
        f"{action}: [SIMULATION_LINK]\n\n"
        f"{closing}"
    )
    response = {
        "subject": subject,
        "body": body,
        "persuasion_technique": category,
    }
    instruction = (
        "Generate a short authorized cybersecurity awareness simulation email. "
        f"Scenario: {SCENARIOS[category]}. Audience: employees. "
        f"Persuasion technique: {category}. Use a fictional organization, include "
        "{{employee_name}} exactly once and [SIMULATION_LINK] exactly once, do not "
        "invent a URL, and never request passwords, OTPs, or sensitive information. "
        "Return only JSON with subject, body, and persuasion_technique."
    )
    return {
        "id": f"aegis-{category}-{ordinal:04d}",
        "split": split,
        "scenario": SCENARIOS[category],
        "audience": "employees",
        "persuasion_technique": category,
        "source_row_id": item["source_row_id"],
        "source_sha256": digest,
        "classification_score": item["scores"][category],
        "classification_confidence": confidence(item["scores"][category]),
        "instruction": instruction,
        "subject": subject,
        "body": body,
        "response_json": json.dumps(response, ensure_ascii=False, separators=(",", ":")),
    }


def validate(rows: list[dict]) -> None:
    if len(rows) != 2_500:
        raise ValueError(f"Expected 2500 rows, received {len(rows)}.")
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Dataset IDs are not unique.")
    if len({row["source_sha256"] for row in rows}) != len(rows):
        raise ValueError("A source email was assigned more than once.")
    if len({row["response_json"] for row in rows}) != len(rows):
        raise ValueError("Generated target responses are not unique.")

    expected_splits = {"train": 400, "validation": 50, "test": 50}
    for category in SCENARIOS:
        category_rows = [row for row in rows if row["persuasion_technique"] == category]
        if len(category_rows) != ROWS_PER_CATEGORY:
            raise ValueError(f"Unexpected count for {category}.")
        split_counts = Counter(row["split"] for row in category_rows)
        if split_counts != expected_splits:
            raise ValueError(f"Unexpected split counts for {category}: {split_counts}")

    forbidden = re.compile(
        r"https?://|www\.|\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
        re.IGNORECASE,
    )
    for row in rows:
        body = row["body"]
        if body.count("{{employee_name}}") != 1:
            raise ValueError(f"Invalid employee placeholder in {row['id']}.")
        if body.count("[SIMULATION_LINK]") != 1:
            raise ValueError(f"Invalid simulation link placeholder in {row['id']}.")
        if forbidden.search(body):
            raise ValueError(f"Real URL or email-like value in {row['id']}.")
        parsed = json.loads(row["response_json"])
        if parsed["persuasion_technique"] != row["persuasion_technique"]:
            raise ValueError(f"Technique mismatch in {row['id']}.")


def write_dataset(rows: list[dict], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0])
    with output_path.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source_zip", type=Path)
    parser.add_argument("output_csv", type=Path)
    args = parser.parse_args()

    candidates = load_candidates(args.source_zip)
    selected = select_balanced(candidates)
    rng = random.Random(SEED)
    rows = []
    used_responses = set()
    for category, items in selected.items():
        rng.shuffle(items)
        for index, item in enumerate(items, start=1):
            if index <= 400:
                split = "train"
            elif index <= 450:
                split = "validation"
            else:
                split = "test"
            for variant in range(20):
                row = build_example(item, category, index, split, variant)
                if row["response_json"] not in used_responses:
                    used_responses.add(row["response_json"])
                    rows.append(row)
                    break
            else:
                raise ValueError("Could not create a unique safe target response.")

    rng.shuffle(rows)
    validate(rows)
    write_dataset(rows, args.output_csv)

    summary = {
        "source_candidates": len(candidates),
        "output_rows": len(rows),
        "categories": Counter(row["persuasion_technique"] for row in rows),
        "splits": Counter(row["split"] for row in rows),
        "confidence": Counter(row["classification_confidence"] for row in rows),
        "output": str(args.output_csv.resolve()),
    }
    print(json.dumps(summary, indent=2, default=dict))


if __name__ == "__main__":
    main()
