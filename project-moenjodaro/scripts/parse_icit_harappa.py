#!/usr/bin/env python
"""parse_icit_harappa.py — acquisition-assessment 'parser' for the icit-harappa source.

Outcome of the 2026-07-08 assessment (see data/raw/ACCESS_BLOCKED_icit.md and
data/raw/harappa_com_notes.md):

  * ICIT (https://www.indus.epigraphica.de/) is entirely behind HTTP Basic Auth
    (401 on every path; realm "Enter the general ICIT user connection details").
    No export/download/API is publicly reachable. Access must be requested from
    Andreas Fuls (fuls@epigraphica.de). NO ROWS may be produced without that access.
  * harappa.com hosts reference PDFs and image galleries but NO structured
    sign/corpus database, so it too yields no canonical records.

Per CANONICAL_SCHEMA.md, this script therefore emits a header-only
source_icit-harappa.csv (0 data rows — never invent data) plus the standard
report JSON. Re-runnable; stdlib only.
"""

import csv
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED = PROJECT_ROOT / "data" / "processed"

CANONICAL_COLUMNS = [
    "Artifact_ID",
    "Corpus_Source",
    "Find_Spot",
    "Site_Region",
    "Object_Type",
    "Material",
    "Image_URL",
    "Image_License",
    "Sign_Sequence_Original",
    "Sign_Sequence_Normalized",
    "Canonical_Sign_Sequence",
    "Sign_System",
    "Reading_Direction",
    "Motif_Class",
    "Stroke_Mark_Count",
    "Date_BCE_Start",
    "Date_BCE_End",
    "Damage_Level",
    "Inscription_Length",
    "Duplicate_Of",
    "Record_Confidence",
]

REPORT = {
    "source": "icit-harappa",
    "records": 0,
    "records_with_text": 0,
    "unique_signs": 0,
    "fields_populated": {},
    "anomalies": [
        "harappa.com blocks non-browser user agents (Cloudflare 403); "
        "old.harappa.com is behind a Cloudflare JS challenge.",
        "harappa.com PDF 'The-Indus-Script.pdf' is the Walking with the Unicorn "
        "felicitation volume (Archaeopress 2018), not a sign list.",
        "No downloadable sign database exists on harappa.com; sign lists appear "
        "only inside hosted PDFs and essay figure images.",
    ],
    "access_blocked": [
        "https://www.indus.epigraphica.de/ — entire ICIT site behind HTTP Basic "
        "Auth (401); request credentials from fuls@epigraphica.de "
        "(Wells & Fuls, ICIT: 4537 objects, 5509 texts, 19616 sign occurrences). "
        "See data/raw/ACCESS_BLOCKED_icit.md.",
    ],
}


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)

    csv_path = PROCESSED / "source_icit-harappa.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(CANONICAL_COLUMNS)
        # No data rows: ICIT is auth-walled and harappa.com has no structured
        # corpus. Never invent data.

    report_path = PROCESSED / "report_icit-harappa.json"
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(REPORT, fh, indent=2)
        fh.write("\n")

    print(f"wrote {csv_path} (0 data rows, {len(CANONICAL_COLUMNS)} columns)")
    print(f"wrote {report_path}")


if __name__ == "__main__":
    main()
