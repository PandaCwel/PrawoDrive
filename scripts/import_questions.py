#!/usr/bin/env python3
"""Check the current official candidate-question workbook and inspect its sheets.

This intentionally does not publish parsed questions until a reviewed schema mapping
and question-level validation exist. It fails closed if the source cannot be found.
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

SOURCE_PAGE = "https://www.gov.pl/web/infrastruktura/prawo-jazdy"
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
MANIFEST = DATA / "source-manifest.json"
INSPECTION = DATA / "workbook-inspection.json"
UA = "PrawoDrive educational catalogue checker"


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
    with urlopen(request, timeout=60) as response:
        return response.read()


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

try:
    from openpyxl import load_workbook
except ImportError as exc:
    raise SystemExit("Missing openpyxl. Install requirements-import.txt first.") from exc

workbook = load_workbook(BytesIO(payload), read_only=True, data_only=True)
sheets = []
for sheet in workbook.worksheets:
    sample = []
    for row in sheet.iter_rows(min_row=1, max_row=5, values_only=True):
        sample.append([json_value(cell) for cell in row])
    sheets.append({"name": sheet.title, "rows": sheet.max_row, "columns": sheet.max_column, "sample": sample})
workbook.close()

DATA.mkdir(parents=True, exist_ok=True)
previous = {}
if MANIFEST.exists():
    try:
        previous = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        previous = {}

manifest = {
    "source": "Ministerstwo Infrastruktury",
    "sourcePage": SOURCE_PAGE,
    "sourceUrl": source_url,
    "version": version,
    "checksum": checksum,
    "bytes": len(payload),
    "checkedAt": previous.get("checkedAt") if previous.get("checksum") == checksum else datetime.now().astimezone().isoformat(),
    "status": "downloaded-needs-schema-validation",
    "sheets": [{"name": sheet["name"], "rows": sheet["rows"], "columns": sheet["columns"]} for sheet in sheets],
    "note": "Workbook structure inspection only. A reviewed field mapping and question-level validation are required before publishing imported questions."
}
MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
INSPECTION.write_text(json.dumps({
    "sourceUrl": source_url,
    "version": version,
    "checksum": checksum,
    "inspectedAt": datetime.now().astimezone().isoformat(),
    "sheets": sheets
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print(f"Catalogue checked: {version}; {len(payload)} bytes; sha256={checksum}")
print("Review data/workbook-inspection.json and implement a verified mapping before publishing questions.")
