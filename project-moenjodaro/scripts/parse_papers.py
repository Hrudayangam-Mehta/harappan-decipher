"""Acquisition verifier + report writer for the 'papers' source.

The 'papers' source is a documents/auxiliary-datasets acquisition task, not an
inscription corpus: it contributes ZERO canonical records. Per CANONICAL_SCHEMA.md
it still emits data/processed/source_papers.csv (header only, no rows — nothing is
invented) and data/processed/report_papers.json.

Verifies (re-runnable, read-only except for the two outputs):
  1. Seven arXiv PDFs under docs/papers/ (magic bytes + size).
  2. Notes files: docs/arxiv_2604_17828_notes.md, docs/papers/README.md.
  3. Kaggle IM-417-150 mirror under data/raw/kaggle_im417_150/ (417 PNGs, 417x22500 CSV).
  4. Zenodo 21158710 mirror under data/raw/zenodo_21158710/ (zip magic + size).

Usage: python scripts/parse_papers.py
"""
from __future__ import annotations

import csv
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ARXIV_IDS = [
    "2604.17828",  # Nair 2026 — Synthetic-Baseline Scorecard (key reference)
    "0901.3017",   # Yadav et al. 2009 — n-gram analysis
    "1005.4997",   # Sinha et al. 2010 — network analysis
    "1702.00523",  # Palaniappan & Adhikari 2017 — Deep Learning the Indus Script
    "2503.21074",  # Lakkadi Reddy 2025 — Indus vs Tibetan-Yi visual similarity
    "1812.00049",  # Rao 2018 — Indus economics / rationing
    "1509.09121",  # Ashraf & Sinha 2018 — directionality
]

CANONICAL_COLUMNS = [
    "Artifact_ID", "Corpus_Source", "Find_Spot", "Site_Region", "Object_Type",
    "Material", "Image_URL", "Image_License", "Sign_Sequence_Original",
    "Sign_Sequence_Normalized", "Canonical_Sign_Sequence", "Sign_System",
    "Reading_Direction", "Motif_Class", "Stroke_Mark_Count", "Date_BCE_Start",
    "Date_BCE_End", "Damage_Level", "Inscription_Length", "Duplicate_Of",
    "Record_Confidence",
]


def check_pdf(path: str) -> tuple[bool, str]:
    if not os.path.isfile(path):
        return False, "missing"
    with open(path, "rb") as f:
        magic = f.read(5)
    size = os.path.getsize(path)
    if magic != b"%PDF-":
        return False, f"bad magic {magic!r}"
    if size < 10_000:
        return False, f"suspiciously small ({size} bytes)"
    return True, f"OK ({size} bytes)"


def main() -> int:
    anomalies: list[str] = []
    access_blocked: list[str] = []
    checks: dict[str, str] = {}

    # 1. arXiv PDFs
    for aid in ARXIV_IDS:
        path = os.path.join(ROOT, "docs", "papers", f"{aid}.pdf")
        ok, msg = check_pdf(path)
        checks[f"pdf:{aid}"] = msg
        if not ok:
            anomalies.append(f"docs/papers/{aid}.pdf: {msg}")

    # 2. Notes files
    for rel in ("docs/arxiv_2604_17828_notes.md", "docs/papers/README.md"):
        path = os.path.join(ROOT, *rel.split("/"))
        if os.path.isfile(path) and os.path.getsize(path) > 500:
            checks[f"notes:{rel}"] = f"OK ({os.path.getsize(path)} bytes)"
        else:
            checks[f"notes:{rel}"] = "missing or too small"
            anomalies.append(f"{rel}: missing or too small")

    # 3. Kaggle IM-417-150 mirror
    kdir = os.path.join(ROOT, "data", "raw", "kaggle_im417_150")
    png_dir = os.path.join(kdir, "extracted", "IM_417_150_PNG")
    csv_path = os.path.join(kdir, "extracted", "im_417_150.csv")
    n_png = len([p for p in os.listdir(png_dir) if p.lower().endswith(".png")]) if os.path.isdir(png_dir) else 0
    csv_shape = ""
    if os.path.isfile(csv_path):
        with open(csv_path, newline="") as f:
            reader = csv.reader(f)
            first = next(reader, [])
            n_rows = 1 + sum(1 for _ in reader)
        csv_shape = f"{n_rows}x{len(first)}"
    checks["kaggle:pngs"] = str(n_png)
    checks["kaggle:csv_shape"] = csv_shape
    if n_png != 417:
        anomalies.append(f"kaggle_im417_150: expected 417 PNGs, found {n_png}")
    if csv_shape != "417x22500":
        anomalies.append(f"kaggle_im417_150: expected CSV 417x22500, got {csv_shape or 'missing'}")

    # 4. Zenodo 21158710 mirror
    zpath = os.path.join(ROOT, "data", "raw", "zenodo_21158710", "ivc2tyc-v1.0.0.zip")
    if os.path.isfile(zpath) and zipfile.is_zipfile(zpath):
        with zipfile.ZipFile(zpath) as zf:
            checks["zenodo:21158710"] = (
                f"OK ({os.path.getsize(zpath)} bytes, {len(zf.namelist())} members)"
            )
    else:
        checks["zenodo:21158710"] = "missing or not a zip"
        anomalies.append("data/raw/zenodo_21158710/ivc2tyc-v1.0.0.zip: missing or not a zip")

    # Outputs: header-only canonical CSV (this source has no inscription records)
    out_dir = os.path.join(ROOT, "data", "processed")
    os.makedirs(out_dir, exist_ok=True)
    csv_out = os.path.join(out_dir, "source_papers.csv")
    with open(csv_out, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(CANONICAL_COLUMNS)

    report = {
        "source": "papers",
        "records": 0,
        "records_with_text": 0,
        "unique_signs": 0,
        "fields_populated": {},
        "anomalies": anomalies,
        "access_blocked": access_blocked,
        "checks": checks,
    }
    report_out = os.path.join(out_dir, "report_papers.json")
    with open(report_out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(json.dumps(report, indent=2))
    return 1 if anomalies else 0


if __name__ == "__main__":
    sys.exit(main())
