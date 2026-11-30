#!/usr/bin/env python3
"""Validate the editorial legal-explanation register before it is published."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "explanations.json"
ALLOWED_HOSTS = {"isap.sejm.gov.pl", "eli.gov.pl", "dziennikustaw.gov.pl", "gov.pl", "www.gov.pl", "sejm.gov.pl", "www.sejm.gov.pl"}
STATUSES = {"verified", "draft", "needs-review", "needs-editorial-review"}


def main() -> None:
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    if data.get("schemaVersion") != 1 or not isinstance(data.get("explanations"), dict):
        raise SystemExit("Invalid data/explanations.json schema.")

    errors: list[str] = []
    counts = {status: 0 for status in STATUSES}
    for question_id, entry in data["explanations"].items():
        if not isinstance(entry, dict):
            errors.append(f"{question_id}: entry must be an object")
            continue
        status = entry.get("status", "needs-review")
        if status not in STATUSES:
            errors.append(f"{question_id}: unsupported status {status!r}")
            continue
        counts[status] += 1
        if status != "verified":
            continue

        for field in ("explanation", "legalBasis", "sourceUrl", "verifiedAt"):
            if not isinstance(entry.get(field), str) or not entry[field].strip():
                errors.append(f"{question_id}: verified entry missing {field}")

        url = entry.get("sourceUrl", "")
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
            errors.append(f"{question_id}: verified sourceUrl must use an official HTTPS legal/government domain")

        try:
            date.fromisoformat(entry.get("verifiedAt", ""))
        except (TypeError, ValueError):
            errors.append(f"{question_id}: verifiedAt must be YYYY-MM-DD")

        if len(entry.get("explanation", "")) < 30:
            errors.append(f"{question_id}: verified explanation is too short to be useful")

    if errors:
        raise SystemExit("\n".join(errors))
    print(
        "Legal explanation register OK: "
        f"{len(data['explanations'])} entries; "
        f"{counts['verified']} verified, "
        f"{counts['draft']} drafts, "
        f"{counts['needs-review'] + counts['needs-editorial-review']} awaiting review."
    )


if __name__ == "__main__":
    main()
