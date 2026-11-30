#!/usr/bin/env python3
"""Extract original Ministry question media from downloaded ZIP archives.

The script copies only filenames referenced by the current official question
catalogue. It does not transcode, resize, edit, or re-encode any audiovisual
asset. Check the asset licence before publishing the extracted files online.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = ROOT / "public" / "data" / "questions.json"
OUTPUT = ROOT / "public" / "media"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", action="append", required=True, help="Path to an official Ministry ZIP archive; may be supplied more than once")
    args = parser.parse_args()

    data = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    wanted = {Path(q["media"]).name.lower(): Path(q["media"]).name for q in data["questions"] if q.get("media")}
    OUTPUT.mkdir(parents=True, exist_ok=True)
    found: set[str] = set()

    for archive_name in args.archive:
        archive_path = Path(archive_name)
        with ZipFile(archive_path) as archive:
            for info in archive.infolist():
                if info.is_dir():
                    continue
                # ZIP entry paths are untrusted: use only the final filename.
                basename = PurePosixPath(info.filename.replace("\\", "/")).name
                target_name = wanted.get(basename.lower())
                if not target_name or target_name.lower() in found:
                    continue
                target = OUTPUT / target_name
                target.write_bytes(archive.read(info))
                found.add(target_name.lower())

    missing = sorted(name for key, name in wanted.items() if key not in found)
    attribution = """PrawoDrive — attribution for official question media\n\nSource: Ministerstwo Infrastruktury, https://www.gov.pl/web/infrastruktura/prawo-jazdy\nThe audiovisual materials published on Gov.pl are generally offered under Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0), unless a different licence is stated for an individual asset.\nLicence: https://creativecommons.org/licenses/by-nc-nd/4.0/\nFiles are redistributed as unmodified originals. No conversion, editing or other adaptations are made.\nThis app is an independent educational project and is not endorsed by the Ministry.\n\nBefore redistributing any individual file, check whether its page or metadata states a different rights holder or licence.\n"""
    (OUTPUT / "ATTRIBUTION.txt").write_text(attribution, encoding="utf-8")
    print(f"Extracted {len(found)} of {len(wanted)} referenced media files to {OUTPUT}")
    if missing:
        print(f"Missing files: {len(missing)} (the Ministry may split files across additional archive versions)")


if __name__ == "__main__":
    main()
