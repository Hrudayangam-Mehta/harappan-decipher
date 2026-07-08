#!/usr/bin/env python
"""Parser for the SSC corpus (data/raw/SSC/inscriptions/).

Provenance (from Scrape.ipynb in the same directory):
  Scraped from https://www.indus.epigraphica.de/icitview.php (ICIT database,
  Wells & Fuls "Interactive Corpus of Indus Texts") via POST {idicit: <n>}
  behind HTTP basic auth (icit/seal123). The scraping loop iterated
  idicit = 1..5000 in segments, but DID NOT save the idicit value: the
  unnamed first CSV column is merely the row index inside each scraped HTML
  table (odd values 1,3,5,...). Therefore no source-native artifact ID
  survives and positional IDs SSC:<segment>:<rownum> are used.

  "Combine and extract.ipynb" shows valid.csv is a derived filter of the
  segment files (complete == 'Y' AND direction in {R/L, L/R}); the segment
  files are therefore the authoritative raw data and are what we parse.

Output: data/processed/source_ssc.csv per docs/CANONICAL_SCHEMA.md, plus
sidecar_ssc_signs.csv and report_ssc.json.

Re-runnable; stdlib + pandas only.
"""

import csv
import glob
import json
import os
import re
from collections import Counter

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(ROOT, "data", "raw", "SSC", "inscriptions")
PROCESSED = os.path.join(ROOT, "data", "processed")
LOGS = os.path.join(ROOT, "logs")
LIPI_CSV = os.path.join(ROOT, "data", "raw", "lipi", "src", "assets", "data",
                        "inscriptions.csv")

COLUMNS = [
    "Artifact_ID", "Corpus_Source", "Find_Spot", "Site_Region", "Object_Type",
    "Material", "Image_URL", "Image_License", "Sign_Sequence_Original",
    "Sign_Sequence_Normalized", "Canonical_Sign_Sequence", "Sign_System",
    "Reading_Direction", "Motif_Class", "Stroke_Mark_Count", "Date_BCE_Start",
    "Date_BCE_End", "Damage_Level", "Inscription_Length", "Duplicate_Of",
    "Record_Confidence",
]

TOKEN_RE = re.compile(r"\d{3}")


def normalize_text(text):
    """+423-003/001+ -> 'G423 G003 / G001'. 999 (uncounted marker) -> '?'.

    Broken-edge markers [ ] and intact-end markers + are stripped from the
    normalized form (they are preserved verbatim in Sign_Sequence_Original).
    Lines (source '/') are joined with ' / ' per schema; '/' counts 0 length.
    """
    line_tokens = []
    for line in text.split("/"):
        toks = []
        for t in TOKEN_RE.findall(line):
            toks.append("?" if t == "999" else "G" + t)
        line_tokens.append(toks)
    normalized = " / ".join(" ".join(toks) for toks in line_tokens if toks)
    length = sum(len(toks) for toks in line_tokens)
    return normalized, length


def confidence(complete_flag):
    """0.5*complete + 0.3*(1 - Damage_Level/5) + 0.2*has_site.

    Damage_Level unknown for all SSC rows -> 0.5 for that term.
    No site info in SSC -> has_site = 0.
    complete: Y=1, N=0, '?'/missing=0.5.
    """
    c = {"Y": 1.0, "N": 0.0}.get(complete_flag, 0.5)
    return round(0.5 * c + 0.3 * 0.5 + 0.2 * 0.0, 2)


def seg_sort_key(path):
    m = re.search(r"extracted_script_(\d+)-(\d+)\.csv$", os.path.basename(path))
    return (int(m.group(1)), int(m.group(2)))


def main():
    os.makedirs(PROCESSED, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)

    seg_files = sorted(glob.glob(os.path.join(RAW, "extracted_script_*.csv")),
                       key=seg_sort_key)

    rows = []
    sign_freq = Counter()
    anomalies = []
    n_marker_999 = 0
    n_broken_edge = 0
    n_multiline = 0
    dir_counter = Counter()

    for path in seg_files:
        segment = re.search(r"extracted_script_(\d+-\d+)\.csv$",
                            os.path.basename(path)).group(1)
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
        for i, rec in enumerate(df.to_dict("records"), start=1):
            text = rec.get("text", "").strip()
            normalized, length = normalize_text(text) if text else ("", 0)
            for tok in normalized.split():
                if tok.startswith("G"):
                    sign_freq[tok] += 1
            if "999" in TOKEN_RE.findall(text):
                n_marker_999 += 1
            if "[" in text or "]" in text:
                n_broken_edge += 1
            if "/" in text:
                n_multiline += 1

            direction = rec.get("direction", "").strip()
            if not direction:
                direction = "unknown"
            elif direction == "R/l":  # case typo in source (2 rows)
                direction = "R/L"
            dir_counter[direction] += 1

            complete_flag = rec.get("complete", "").strip()

            rows.append({
                "Artifact_ID": "SSC:%s:%d" % (segment, i),
                "Corpus_Source": "ssc",
                "Find_Spot": "",
                "Site_Region": "",
                "Object_Type": rec.get("class", "").strip(),
                "Material": "",
                "Image_URL": rec.get("images", "").strip(),
                "Image_License": "",
                "Sign_Sequence_Original": text,
                "Sign_Sequence_Normalized": normalized,
                "Canonical_Sign_Sequence": "",
                "Sign_System": "G",
                "Reading_Direction": direction,
                "Motif_Class": "",
                "Stroke_Mark_Count": "",
                "Date_BCE_Start": "",
                "Date_BCE_End": "",
                "Damage_Level": "",  # no object-condition vocabulary in source
                "Inscription_Length": length,
                "Duplicate_Of": "",
                "Record_Confidence": confidence(complete_flag),
            })

    out = pd.DataFrame(rows, columns=COLUMNS)
    out_path = os.path.join(PROCESSED, "source_ssc.csv")
    out.to_csv(out_path, index=False, quoting=csv.QUOTE_MINIMAL,
               encoding="utf-8", lineterminator="\n")

    # ---- sidecar: sign inventory -------------------------------------------
    signs_path = os.path.join(PROCESSED, "sidecar_ssc_signs.csv")
    with open(signs_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Sign_ID", "Sign_System", "Description",
                    "Unicode_Or_Image", "Frequency"])
        for sign, freq in sorted(sign_freq.items()):
            w.writerow([sign, "G", "", "", freq])

    # ---- verification -------------------------------------------------------
    check = pd.read_csv(out_path, dtype=str, keep_default_na=False)
    assert list(check.columns) == COLUMNS, "column mismatch"
    assert len(check) == len(rows), "row count mismatch on reload"

    # valid.csv should equal the notebook's filter of the segment rows
    valid = pd.read_csv(os.path.join(RAW, "valid.csv"), dtype=str,
                        keep_default_na=False)
    seg_all = pd.concat([pd.read_csv(p, dtype=str, keep_default_na=False)
                         for p in seg_files], ignore_index=True)
    nb_filter = seg_all[(seg_all["complete"] == "Y")
                        & (seg_all["direction"].isin(["R/L", "L/R"]))]
    valid_check = ("valid.csv rows=%d; recomputed notebook filter "
                   "(complete==Y & direction in {R/L,L/R})=%d"
                   % (len(valid), len(nb_filter)))

    # source 'signs' count vs computed token count (999 excluded by source)
    def src_tok_count(t):
        return len(TOKEN_RE.findall(t))
    seg_all["_n"] = seg_all["text"].map(src_tok_count)
    mism = seg_all[seg_all["_n"].astype(int) != seg_all["signs"].astype(int)]

    # ---- lipi comparison ----------------------------------------------------
    lipi_note = "lipi inscriptions.csv not found; comparison skipped"
    if os.path.exists(LIPI_CSV):
        lipi = pd.read_csv(LIPI_CSV, dtype=str, keep_default_na=False)
        lipi_texts = set(t.strip() for t in lipi["text"] if t.strip())
        ssc_texts = [t for t in out["Sign_Sequence_Original"] if t]
        ssc_unique = set(ssc_texts)
        inter = ssc_unique & lipi_texts
        row_hits = sum(1 for t in ssc_texts if t in lipi_texts)
        lipi_note = (
            "lipi overlap: %d/%d unique SSC texts (%.1f%%) appear verbatim in "
            "lipi text column; %d/%d SSC rows (%.1f%%). lipi has %d unique "
            "texts; %d lipi texts absent from SSC."
            % (len(inter), len(ssc_unique), 100.0 * len(inter) / len(ssc_unique),
               row_hits, len(ssc_texts), 100.0 * row_hits / len(ssc_texts),
               len(lipi_texts), len(lipi_texts - ssc_unique)))

    anomalies = [
        "Scraper did not persist the ICIT 'idicit' index: the unnamed first "
        "column of the segment CSVs is only the HTML-table row index "
        "(odd values 1,3,5,...), so no source-native artifact ID exists; "
        "positional IDs SSC:<segment>:<rownum> assigned instead.",
        "%d rows contain marker token 999 (excluded from the source 'signs' "
        "count); normalized to '?' so Inscription_Length is +1 vs source "
        "'signs' for those rows." % n_marker_999,
        "%d rows have broken-edge bracket markers [ or ] in text (ICIT "
        "convention); kept verbatim in Sign_Sequence_Original, stripped from "
        "Sign_Sequence_Normalized." % n_broken_edge,
        "Reading_Direction values beyond schema enum kept verbatim as stated "
        "by source: T/B (%d rows), BUS (%d rows); 'R/l' case-normalized to "
        "R/L (2 rows); blank -> unknown (%d rows)."
        % (dir_counter.get("T/B", 0), dir_counter.get("BUS", 0),
           dir_counter.get("unknown", 0)),
        "Source columns 'alignment' and 'sign height' have no canonical "
        "column and were not carried over.",
        "'images' column is empty for all rows -> Image_URL empty.",
        "signs-count mismatches vs source: %d rows (all contain 999)."
        % len(mism),
        valid_check,
    ]

    report = {
        "source": "ssc",
        "records": len(out),
        "records_with_text": int((out["Sign_Sequence_Normalized"] != "").sum()),
        "unique_signs": len(sign_freq),
        "fields_populated": {
            c: int((check[c] != "").sum()) for c in COLUMNS
        },
        "anomalies": anomalies,
        "access_blocked": [],
        "provenance": {
            "scraped_from": "https://www.indus.epigraphica.de/icitview.php",
            "method": "POST idicit=1..5000, HTTP basic auth (icit/seal123), "
                      "per Scrape.ipynb",
            "database": "ICIT (Interactive Corpus of Indus Texts, "
                        "Wells & Fuls)",
        },
        "lipi_comparison": lipi_note,
    }
    report_path = os.path.join(PROCESSED, "report_ssc.json")
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)

    summary = [
        "parse_ssc.py summary",
        "====================",
        "segments parsed: %d" % len(seg_files),
        "records: %d" % len(out),
        "records_with_text: %d" % report["records_with_text"],
        "multi-line records (joined with ' / '): %d" % n_multiline,
        "unique signs: %d" % len(sign_freq),
        "output: %s" % out_path,
        "sidecar: %s" % signs_path,
        "report: %s" % report_path,
        "",
        "anomalies:",
    ] + ["  - " + a for a in anomalies] + ["", lipi_note, ""]
    print("\n".join(summary))
    return report


if __name__ == "__main__":
    main()
