#!/usr/bin/env python3
"""Export every official catalogue question to an editorial review CSV."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = ROOT / "public" / "data" / "questions.json"
DEFAULT_OUTPUT = ROOT / "data" / "explanation-review.csv"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    args = parser.parse_args()
    dataset = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    fields = ["id", "group", "category", "points", "prompt", "correctAnswer", "media", "explanation", "legalBasis", "sourceUrl", "status"]
    with output.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for question in dataset["questions"]:
            correct = question["answers"][question["correct"]]
            writer.writerow({
                "id": question["id"],
                "group": question["group"],
                "category": question["category"],
                "points": question["points"],
                "prompt": question["prompt"],
                "correctAnswer": correct,
                "media": question.get("media") or "",
                "explanation": question.get("explanation") or "",
                "legalBasis": question.get("legalBasis") or "",
                "sourceUrl": question.get("explanationSourceUrl") or "",
                "status": question.get("explanationStatus") or "needs-editorial-review",
            })
    print(f"Exported {len(dataset['questions'])} questions to {output}")


if __name__ == "__main__":
    main()
