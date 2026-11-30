#!/usr/bin/env python3
"""Import the current official candidate-question catalogue after strict validation.

Only the approved "katalog" worksheet is imported. The separate "W trakcie
weryfikacji" worksheet is intentionally excluded. Media files are referenced by
filename but not copied into the repository.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import date, datetime
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urljoin

from openpyxl import load_workbook

SOURCE_PAGE = "https://www.gov.pl/web/infrastruktura/prawo-jazdy"
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PUBLIC_DATA = ROOT / "public" / "data"
MANIFEST = DATA / "source-manifest.json"
INSPECTION = DATA / "workbook-inspection.json"
QUESTIONS = PUBLIC_DATA / "questions.json"
EXPLANATIONS = DATA / "explanations.json"
PUBLIC_EXPLANATIONS = PUBLIC_DATA / "explanations.json"
UA = "PrawoDrive educational catalogue importer"


class CatalogueLinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_anchor = False
        self.href = ""
        self.parts: list[str] = []
        self.matches: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "a":
            self.in_anchor = True
            self.href = dict(attrs).get("href") or ""
            self.parts = []

    def handle_data(self, data: str) -> None:
        if self.in_anchor:
            self.parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "a" and self.in_anchor:
            label = " ".join(self.parts)
            if "KATALOG" in label.upper() and ".XLSX" in label.upper():
                self.matches.append((self.href, label))
            self.in_anchor = False


def fetch(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": UA})
    with urlopen(request, timeout=90) as response:
        return response.read()


def cell(row, index: int | None):
    if index is None or index >= len(row):
        return None
    return row[index]


def clean(value) -> str:
    if value is None:
        return ""
    return str(value).strip()


def json_value(value):
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


page = fetch(SOURCE_PAGE).decode("utf-8", errors="replace")
parser = CatalogueLinkParser()
parser.feed(page)
source_url = os.environ.get("PRAWO_SOURCE_URL")
label = ""
if not source_url:
    if not parser.matches:
        raise SystemExit("Could not locate current XLSX catalogue link on Ministry page; refusing stale source.")
    href, label = parser.matches[-1]
    source_url = urljoin(SOURCE_PAGE, href)
else:
    label = os.environ.get("PRAWO_SOURCE_VERSION", "")

version_match = re.search(r"(\d{6})", label)
version = os.environ.get("PRAWO_SOURCE_VERSION") or (
    f"{version_match.group(1)[:2]}/{version_match.group(1)[2:]}" if version_match else "unknown"
)

payload = fetch(source_url)
if len(payload) < 1000:
    raise SystemExit("Downloaded catalogue is unexpectedly small; refusing import.")
checksum = hashlib.sha256(payload).hexdigest()
workbook = load_workbook(BytesIO(payload), read_only=True, data_only=True)

if "katalog" not in workbook.sheetnames:
    raise SystemExit("Expected 'katalog' worksheet was not found; refusing import.")
sheet = workbook["katalog"]
iterator = sheet.iter_rows(values_only=True)
headers = [clean(value) for value in next(iterator)]
header_index = {name: index for index, name in enumerate(headers) if name}
required = ["Numer pytania", "Pytanie", "Poprawna odp", "Zakres struktury", "Liczba punktów", "Kategorie"]
missing = [name for name in required if name not in header_index]
if missing:
    raise SystemExit("Workbook layout changed; missing required columns: " + ", ".join(missing))

editorial_data = json.loads(EXPLANATIONS.read_text(encoding="utf-8")) if EXPLANATIONS.exists() else {"explanations": {}}
editorial = editorial_data.get("explanations", {})
if not isinstance(editorial, dict):
    raise SystemExit("data/explanations.json must contain an object named explanations.")

questions = []
seen_ids = set()
invalid = []
def reject(row_number, reason, row):
    values = {headers[index]: json_value(value) for index, value in enumerate(row) if index < len(headers) and value is not None}
    invalid.append({"row": row_number, "reason": reason, "values": values})

for row_number, row in enumerate(iterator, start=2):
    number = clean(cell(row, header_index.get("Numer pytania")))
    prompt = clean(cell(row, header_index.get("Pytanie")))
    if not number and not prompt:
        continue
    if not number or not prompt:
        reject(row_number, "missing question number or text", row)
        continue
    if number in seen_ids:
        reject(row_number, "duplicate question number " + number, row)
        continue
    group_raw = clean(cell(row, header_index.get("Zakres struktury"))).upper()
    if group_raw == "PODSTAWOWY":
        group = "basic"
    elif group_raw.startswith("SPEC"):
        group = "specialist"
    else:
        reject(row_number, "unknown question group " + group_raw, row)
        continue
    correct_code = clean(cell(row, header_index.get("Poprawna odp"))).upper()
    answer_values = [
        ("A", clean(cell(row, header_index.get("Odpowiedź A")))),
        ("B", clean(cell(row, header_index.get("Odpowiedź B")))),
        ("C", clean(cell(row, header_index.get("Odpowiedź C")))),
    ]
    if correct_code in {"T", "N"}:
        answer_labels, answers = ["TAK", "NIE"], ["Tak", "Nie"]
        correct_index = 0 if correct_code == "T" else 1
    else:
        answer_labels = [label for label, value in answer_values if value]
        answers = [value for label, value in answer_values if value]
        if correct_code not in answer_labels:
            reject(row_number, "correct answer missing from answer options", row)
            continue
        correct_index = answer_labels.index(correct_code)
        if len(answers) < 2:
            reject(row_number, "too few answer options", row)
            continue
    try:
        points = int(float(clean(cell(row, header_index.get("Liczba punktów")))))
    except (TypeError, ValueError):
        reject(row_number, "invalid points value", row)
        continue
    if points not in {1, 2, 3}:
        reject(row_number, "points outside 1..3", row)
        continue

    categories = [part.strip() for part in clean(cell(row, header_index.get("Kategorie"))).split(",") if part.strip()]
    translations = {}
    for language, suffix in (("en", "[EN]"), ("de", "[D]"), ("uk", "[UA]")):
        translated_prompt = clean(cell(row, header_index.get("Pytanie " + suffix)))
        translated_answers = [
            clean(cell(row, header_index.get("Odpowiedź " + letter + " " + suffix)))
            for letter in ("A", "B", "C")
        ]
        if translated_prompt or any(translated_answers):
            translations[language] = {
                "prompt": translated_prompt or None,
                "answers": translated_answers if any(translated_answers) else None
            }

    editorial_entry = editorial.get(number, {})
    if editorial_entry.get("status") == "verified" and not all(editorial_entry.get(key) for key in ("explanation", "legalBasis", "sourceUrl", "verifiedAt")):
        reject(row_number, "verified explanation is missing explanation/legalBasis/sourceUrl/verifiedAt", row)
        continue

    questions.append({
        "id": number,
        "group": group,
        "category": ("Kategoria B" if "B" in categories else ", ".join(categories) or "Pytania ogólne"),
        "categoryCodes": categories,
        "points": points,
        "prompt": prompt,
        "answers": answers,
        "answerLabels": answer_labels,
        "correct": correct_index,
        "correctLabel": correct_code,
        "media": clean(cell(row, header_index.get("Media"))) or None,
        "translations": translations,
        "explanation": editorial_entry.get("explanation"),
        "legalBasis": editorial_entry.get("legalBasis"),
        "explanationStatus": editorial_entry.get("status", "needs-editorial-review"),
        "explanationSourceUrl": editorial_entry.get("sourceUrl"),
        "explanationVerifiedAt": editorial_entry.get("verifiedAt"),
        "sourceRow": row_number
    })
    seen_ids.add(number)

workbook.close()
if len(questions) < 1000:
    raise SystemExit(f"Only {len(questions)} questions passed validation; refusing to publish an incomplete catalogue.")
if invalid:
    DATA.mkdir(parents=True, exist_ok=True)
    INSPECTION.write_text(json.dumps({"sourceUrl": source_url, "version": version, "invalidRows": invalid}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    raise SystemExit(f"{len(invalid)} invalid catalogue rows found; refusing to publish. Details saved to data/workbook-inspection.json.")

DATA.mkdir(parents=True, exist_ok=True)
PUBLIC_DATA.mkdir(parents=True, exist_ok=True)
previous = {}
if MANIFEST.exists():
    try:
        previous = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        previous = {}

published_at = previous.get("publishedAt") if previous.get("checksum") == checksum else datetime.now().astimezone().isoformat()
metadata = {
    "source": "Ministerstwo Infrastruktury",
    "sourcePage": SOURCE_PAGE,
    "sourceUrl": source_url,
    "version": version,
    "checksum": checksum,
    "license": "CC BY-SA 4.0 (text catalogue; verify individual assets)",
    "attribution": "Ministerstwo Infrastruktury — Baza pytań na prawo jazdy",
    "publishedAt": published_at,
    "questionCount": len(questions),
    "basicCount": sum(1 for question in questions if question["group"] == "basic"),
    "specialistCount": sum(1 for question in questions if question["group"] == "specialist"),
    "categoryBCount": sum(1 for question in questions if "B" in question["categoryCodes"]),
    "verifiedExplanationCount": sum(1 for question in questions if question["explanationStatus"] == "verified"),
    "mediaPolicy": "Media filenames are references only; audiovisual files are not redistributed by this importer."
}
dataset = {"metadata": metadata, "questions": questions}
QUESTIONS.write_text(json.dumps(dataset, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
PUBLIC_EXPLANATIONS.write_text(json.dumps({"schemaVersion": 1, "lastReviewed": editorial_data.get("lastReviewed"), "explanations": editorial}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")

manifest = {
    **metadata,
    "bytes": len(payload),
    "checkedAt": previous.get("checkedAt") if previous.get("checksum") == checksum else datetime.now().astimezone().isoformat(),
    "status": "validated-and-published",
    "excludedWorksheet": "W trakcie weryfikacji",
    "invalidRows": 0
}
MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
INSPECTION.write_text(json.dumps({
    "sourceUrl": source_url,
    "version": version,
    "checksum": checksum,
    "sheets": workbook.sheetnames if hasattr(workbook, "sheetnames") else ["katalog"],
    "questionCount": len(questions),
    "categoryBCount": metadata["categoryBCount"],
    "basicCount": metadata["basicCount"],
    "specialistCount": metadata["specialistCount"],
    "invalidRows": invalid
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print(f"Published {len(questions)} validated questions ({metadata['categoryBCount']} for category B), catalogue {version}.")
print("Official explanations are not present in the source workbook; explanation fields are marked for editorial review.")
