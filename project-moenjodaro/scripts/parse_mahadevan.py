# -*- coding: utf-8 -*-
"""parse_mahadevan.py — audit-gated parser for the Mahadevan-lineage raw corpora.

Inputs audited (data/raw/mahadevan/):
  1. holdatllc/indus_corpus_2.csv          — "M77-numbered" token table (7,002 tokens / 1,670 seals)
  2. div3_ivs_corpus.csv (+ _cleaned)      — unknown provenance, audited below
  3. glossa-lab/mahadevan_corpus_flat.txt  — OCR-derived M77 sequence reconstruction
  4. glossa-lab/mahadevan_parpola_crosswalk_v2.json, glossa-lab/fuls_mahadevan_crosswalk.txt

OUTPUT: data/processed/source_mahadevan.csv (canonical schema v1.0) and
data/processed/report_mahadevan.json.

RESULT OF AUDIT (2026-07, agent_mahadevan2 — see logs/agent_mahadevan2.log):
ALL candidate sequence datasets FAILED authenticity/quality gates, so this
parser intentionally emits a HEADER-ONLY source_mahadevan.csv (0 rows).
Per CANONICAL_SCHEMA.md prohibitions we never invent or launder rows.

Why each dataset was rejected (gates re-verified programmatically below):

  [holdatllc/indus_corpus_2.csv] — REJECTED: fabricated/synthetic corpus.
    - Anachronistic sites: contains Dholavira (106 seals, excavated 1989+),
      Rakhigarhi (33, excavated 1997+), Surkotada (61) and Banawali (60) at
      volumes impossible for a corpus published in 1977.
    - Fabricated artifact IDs: "cisi_number" values run strictly sequentially
      1..N per site prefix in file order (M-0001..M-0606, H-0001..H-0492, ...)
      and use "DK" as a Dholavira prefix (DK is a Mohenjo-daro excavation
      area; CISI uses no such Dholavira prefix).
    - Cross-check vs the lipi G-corpus via sidecar_lipi_concordance.csv:
      of 1,203 seals joinable by CISI id, sequence LENGTH agreement is 13.6%,
      BELOW the random-pairing baseline of ~15% -> the CISI ids carry no
      information about the real artifacts.
    - Positional structure contradicts Mahadevan 1977: the jar sign M342
      (most frequent sign, famously text-FINAL in reading order) is final in
      only 12.0% and initial in 2.1% of its 584 occurrences -> sequences
      match NEITHER reading order NOR reversed/visual order (see reading-
      direction note below).
    - Length distribution truncated to 2..8 signs; real M77 has hundreds of
      1-sign texts and texts up to 14+ signs. Only 19 duplicate-sequence
      clusters vs the many duplicates of the real corpus.
    - Sign frequency MARGINALS mimic real M77 (M342 top, then M267/M099/
      M176/M211...), i.e. plausible-looking rank statistics grafted onto
      invented sequences — the classic signature of generated data.

  [div3_ivs_corpus.csv / div3_ivs_corpus_cleaned.csv] — REJECTED for THIS
    source (not Mahadevan data at all): a verbatim copy of the Yajnadevam
    "lipi" corpus already ingested as source_lipi.csv (5,679/5,679 ids match;
    text fields byte-identical; sign codes are ICIT/G-style, max 999 > 417).
    The "_cleaned" file only strips readings/translations and normalizes
    None/0.0. Ingesting it as Sign_System=M would double-count 5,679 records
    under a wrong sign system.

  [glossa-lab/mahadevan_corpus_flat.txt] — REJECTED: OCR garbage, exactly as
    the glossa-lab NOTEBOOK_OCR_ADVISORY.md / pipeline provenance warned.
    Produced by ABBYY OCR of the archive.org scan + "sign-rank-correlation
    glyph mapping" (see glossa-lab/indus_m77.py header and
    m77_raw_glyphs_signs.txt, which is literal OCR noise: '¥ ¥ ¥ ¥ ...').
    60.2% of its tokens are codes > 417 (impossible in M77, whose sign list
    ends at 417); one bogus code ('047'/'820'-class artifacts) dominates.

  [crosswalks] — REJECTED, no sidecar_mahadevan_concordance.csv emitted:
    - mahadevan_parpola_crosswalk_v2.json: 175 of 179 entries are trivial
      identity mappings (M-number == P-number) which its own _doc admits are
      inferred, its stats block is self-inconsistent (claims 179 entries,
      confidence counts sum to 38), and 7 of the 13 "confirmed" pairs in the
      sibling glossa-lab data_quality_report.md directly CONTRADICT it
      (e.g. report: P073->M066, P122->M342; v2: M073->P073, M122->P122).
      glossa-lab's own ingest_holdatllc.py flags P122<->M342 as wrong, a
      third mutually-contradictory opinion from the same lab.
    - fuls_mahadevan_crosswalk.txt: 34 rows; 23 tagged src='big' carry no
      description, no evidence and 'Unknown' class; the 11 'lit' rows carry
      descriptions that partly contradict the real M77 sign list (e.g. M342
      described as "short horizontal stroke"; M342 is the jar sign). The same
      lab's phase104_ocr_mahadevan.py embeds an invented "Mahadevan sign
      description" table (M001='fish sign'; the real M77 fish is 59 and
      M001 is an anthropomorph), demonstrating fabricated reference data in
      this lineage. Not publication-grade evidence; not emitted.

READING-DIRECTION CONVENTION (recorded here for any future authentic M77
ingest): Mahadevan 1977 publishes every text in READING order, normalized
left-to-right (first-read sign printed first), regardless of the visual
right-to-left course typical of seal impressions. An authentic M77-derived
dataset must therefore be stored with source order preserved (NO reversal,
per schema) and Reading_Direction='L/R' meaning "normalized reading order",
with the terminal jar-sign (M342) test as the orientation diagnostic:
M342 predominantly at the LAST token position => reading order; M342
predominantly FIRST => visually/reversed stored (record 'R/L'). The
holdatllc candidate failed this diagnostic in both directions (12% final /
2% initial), which is diagnostic of shuffled or synthetic sequences, not of
either storage convention.

How to obtain authentic M77 data: see data/raw/ACCESS_BLOCKED_mahadevan.md.

Usage:
    .venv/Scripts/python.exe scripts/parse_mahadevan.py
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "mahadevan"
PROC = ROOT / "data" / "processed"

CANONICAL_COLUMNS = [
    "Artifact_ID", "Corpus_Source", "Find_Spot", "Site_Region", "Object_Type",
    "Material", "Image_URL", "Image_License", "Sign_Sequence_Original",
    "Sign_Sequence_Normalized", "Canonical_Sign_Sequence", "Sign_System",
    "Reading_Direction", "Motif_Class", "Stroke_Mark_Count", "Date_BCE_Start",
    "Date_BCE_End", "Damage_Level", "Inscription_Length", "Duplicate_Of",
    "Record_Confidence",
]

# Sites whose excavation post-dates Mahadevan 1977 (cannot appear in M77).
ANACHRONISTIC_SITES = {"Dholavira", "Rakhigarhi"}
M77_MAX_SIGN = 417


def audit_holdatllc() -> dict:
    """Authenticity gates for holdatllc/indus_corpus_2.csv. Returns findings."""
    path = RAW / "holdatllc" / "indus_corpus_2.csv"
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    seals: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        seals[r["form"]].append(r)
    seq, site, cisi = {}, {}, {}
    for form, toks in seals.items():
        toks.sort(key=lambda r: int(r["position"]))
        seq[form] = [r["letters"] for r in toks]
        site[form] = toks[0]["site"]
        cisi[form] = toks[0]["cisi_number"]

    findings: dict = {"file": str(path.relative_to(ROOT)), "seals": len(seals),
                      "tokens": len(rows)}

    # Gate 1: anachronistic sites.
    site_counts = Counter(site.values())
    findings["anachronistic_site_seals"] = {
        s: site_counts[s] for s in ANACHRONISTIC_SITES if site_counts.get(s)}

    # Gate 2: fabricated CISI ids (strictly sequential per prefix, in order).
    per_pref: dict[str, list[int]] = defaultdict(list)
    for form in sorted(seals, key=lambda f: int(f.split("_")[1])):
        pref, num = cisi[form].split("-")
        per_pref[pref].append(int(num))
    findings["cisi_ids_sequential_per_prefix"] = all(
        v == list(range(1, len(v) + 1)) for v in per_pref.values())

    # Gate 3: jar-sign orientation diagnostic.
    m342_final = m342_init = m342_tot = 0
    for s in seq.values():
        for i, t in enumerate(s):
            if t == "M342":
                m342_tot += 1
                m342_final += (i == len(s) - 1)
                m342_init += (i == 0)
    findings["m342_final_pct"] = round(100 * m342_final / max(m342_tot, 1), 1)
    findings["m342_initial_pct"] = round(100 * m342_init / max(m342_tot, 1), 1)

    # Gate 4: length agreement vs lipi G-corpus through CISI concordance.
    lipi_conc = {r["To_ID"]: r["From_ID"] for r in csv.DictReader(
        open(PROC / "sidecar_lipi_concordance.csv", encoding="utf-8-sig"))
        if r["To_System"] == "CISI"}
    lipi_len = {}
    for r in csv.DictReader(open(PROC / "source_lipi.csv", encoding="utf-8-sig")):
        toks = [t for t in r["Sign_Sequence_Normalized"].split() if t != "/"]
        lipi_len[r["Artifact_ID"]] = len(toks)

    def norm(c: str) -> str:
        m = re.fullmatch(r"([A-Z]+)-0*(\d+)", c)
        return f"{m.group(1)}-{int(m.group(2))}" if m else c

    matched = agree = 0
    for form, c in cisi.items():
        lid = lipi_conc.get(norm(c))
        if lid and lid in lipi_len:
            matched += 1
            agree += (lipi_len[lid] == len(seq[form]))
    findings["cisi_join_matched"] = matched
    findings["cisi_join_length_agreement_pct"] = (
        round(100 * agree / matched, 1) if matched else None)

    # Gate 5: truncated length distribution (real M77 has 1-sign texts).
    lens = Counter(len(s) for s in seq.values())
    findings["length_min"] = min(lens)
    findings["length_max"] = max(lens)

    findings["verdict"] = "REJECT"
    findings["reasons"] = [
        f"anachronistic sites for a 1977 corpus: {findings['anachronistic_site_seals']}",
        "cisi_number values are synthetic (strictly sequential 1..N per prefix "
        "in file order; 'DK' used as a Dholavira prefix)"
        if findings["cisi_ids_sequential_per_prefix"] else "",
        f"jar sign M342 final-position rate {findings['m342_final_pct']}% "
        f"(real M77: predominantly final); initial {findings['m342_initial_pct']}% "
        "-> matches neither reading nor reversed order",
        f"CISI-joined length agreement vs lipi {findings['cisi_join_length_agreement_pct']}% "
        "(~random-pairing baseline 15%)",
        f"length range {findings['length_min']}..{findings['length_max']} "
        "(real M77: 1..17+)",
    ]
    findings["reasons"] = [r for r in findings["reasons"] if r]
    return findings


def audit_div3() -> dict:
    """div3_ivs_corpus.csv: duplicate of the already-ingested lipi corpus."""
    path = RAW / "div3_ivs_corpus.csv"
    div3 = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    lipi = {r["Artifact_ID"]: r for r in csv.DictReader(
        open(PROC / "source_lipi.csv", encoding="utf-8-sig"))}
    shared = sum(1 for r in div3 if ("LIPI:" + r["id"]) in lipi)
    same_text = sum(
        1 for r in div3
        if ("LIPI:" + r["id"]) in lipi
        and r["text"].strip() == lipi["LIPI:" + r["id"]]["Sign_Sequence_Original"].strip())
    max_code = max(int(c) for r in div3 for c in re.findall(r"\d{3}", r["text"]))
    return {
        "file": str(path.relative_to(ROOT)), "rows": len(div3),
        "ids_shared_with_source_lipi": shared, "verbatim_text_matches": same_text,
        "max_sign_code": max_code, "verdict": "REJECT",
        "reasons": [
            f"{shared}/{len(div3)} ids and {same_text} verbatim text fields match "
            "source_lipi.csv -> duplicate of the Yajnadevam/lipi corpus, not Mahadevan data",
            f"sign codes are ICIT/G-style (max {max_code} > {M77_MAX_SIGN}), Sign_System would be G not M",
        ],
    }


def audit_glossa_flat() -> dict:
    """glossa-lab/mahadevan_corpus_flat.txt: OCR-derived reconstruction."""
    path = RAW / "glossa-lab" / "mahadevan_corpus_flat.txt"
    toks = [t for line in path.read_text(encoding="utf-8", errors="ignore").splitlines()
            for t in line.split() if t.isdigit()]
    invalid = sum(1 for t in toks if int(t) > M77_MAX_SIGN)
    return {
        "file": str(path.relative_to(ROOT)), "tokens": len(toks),
        "invalid_code_pct": round(100 * invalid / max(len(toks), 1), 1),
        "verdict": "REJECT",
        "reasons": [
            f"{round(100 * invalid / max(len(toks), 1), 1)}% of tokens are codes > "
            f"{M77_MAX_SIGN} (impossible in M77): product of ABBYY OCR + "
            "'sign-rank-correlation glyph mapping' (see glossa-lab/indus_m77.py, "
            "m77_raw_glyphs_signs.txt) — OCR garbage per the glossa-lab advisory",
        ],
    }


def audit_crosswalks() -> dict:
    """Both crosswalk candidates; neither is credible enough to emit."""
    cw = json.loads((RAW / "glossa-lab" / "mahadevan_parpola_crosswalk_v2.json")
                    .read_text(encoding="utf-8"))
    entries = cw["crosswalk"]
    ident = sum(
        1 for mid, e in entries.items()
        if str(e.get("parpola_id", "")).lstrip("P").isdigit()
        and int(str(e["parpola_id"]).lstrip("P")) == int(mid.lstrip("M")))
    # 'Confirmed' pairs from glossa-lab/data_quality_report.md section 5.
    dq = {"P001": "M001", "P003": "M003", "P073": "M066", "P086": "M077",
          "P094": "M086", "P108": "M100", "P121": "M339", "P122": "M342",
          "P145": "M140", "P202": "M201", "P324": "M320", "P332": "M330",
          "P385": "M380"}
    contra = 0
    for p, m in dq.items():
        pn = int(p.lstrip("P"))
        for mid, e in entries.items():
            pe = str(e.get("parpola_id", "")).lstrip("P")
            if pe.isdigit() and int(pe) == pn:
                contra += (mid != m)
                break
    ft = (RAW / "glossa-lab" / "fuls_mahadevan_crosswalk.txt").read_text(
        encoding="utf-8", errors="ignore")
    frows = re.findall(r"^\s*\d+\s+\d+\s+\S+\s+.*?\s+(lit|big)\s*$", ft, re.M)
    return {
        "mahadevan_parpola_crosswalk_v2.json": {
            "entries": len(entries), "identity_mappings": ident,
            "contradictions_vs_data_quality_report": f"{contra}/{len(dq)}",
            "stats_block_selfconsistent": sum(cw["stats"]["by_confidence"].values())
            == cw["stats"]["total_entries"],
            "verdict": "REJECT",
        },
        "fuls_mahadevan_crosswalk.txt": {
            "rows": len(frows),
            "unexplained_'big'_rows": frows.count("big"),
            "verdict": "REJECT",
        },
        "reasons": [
            f"v2: {ident}/{len(entries)} entries are inferred identity mappings; "
            f"{contra}/{len(dq)} contradict the sibling data_quality_report.md "
            "'confirmed' crosswalk; stats block self-inconsistent",
            f"fuls: {frows.count('big')}/{len(frows)} rows carry no evidence "
            "('big' tag, class '?', 'Unknown'); 'lit' descriptions partly "
            "contradict the real M77 sign list (M342 described as a stroke; "
            "it is the jar sign)",
        ],
    }


def main() -> None:
    PROC.mkdir(parents=True, exist_ok=True)
    findings = {
        "holdatllc_indus_corpus_2": audit_holdatllc(),
        "div3_ivs_corpus": audit_div3(),
        "glossa_mahadevan_corpus_flat": audit_glossa_flat(),
        "crosswalks": audit_crosswalks(),
    }

    # No dataset passed: emit header-only canonical CSV (0 records).
    out_csv = PROC / "source_mahadevan.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(CANONICAL_COLUMNS)

    report = {
        "source": "mahadevan",
        "records": 0,
        "records_with_text": 0,
        "unique_signs": 0,
        "fields_populated": {},
        "anomalies": [
            "NO dataset in data/raw/mahadevan/ passed the authenticity audit; "
            "source_mahadevan.csv intentionally emitted with 0 rows.",
            *findings["holdatllc_indus_corpus_2"]["reasons"],
            *findings["div3_ivs_corpus"]["reasons"],
            *findings["glossa_mahadevan_corpus_flat"]["reasons"],
            *findings["crosswalks"]["reasons"],
            "No sidecar_mahadevan_concordance.csv emitted: both crosswalk "
            "candidates failed credibility audit.",
            "Reading-direction convention for any future authentic M77 ingest: "
            "M77 texts are published in READING order normalized left-to-right; "
            "store source order unreversed with Reading_Direction='L/R' and "
            "verify with the terminal jar-sign (M342) diagnostic.",
        ],
        "access_blocked": [
            "Authentic Mahadevan 1977 concordance exists only as an image scan "
            "(archive.org item TheIndusScript.TextConcordanceAndTables"
            "IravathanMahadevan, ABBYY OCR unusable for sign codes). "
            "See data/raw/ACCESS_BLOCKED_mahadevan.md for acquisition paths.",
        ],
        "audit_findings": findings,
    }
    out_json = PROC / "report_mahadevan.json"
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False),
                        encoding="utf-8")
    print(f"Wrote {out_csv} (0 records, header only)")
    print(f"Wrote {out_json}")
    for name, f in findings.items():
        v = f.get("verdict") or "see sub-entries"
        print(f"  {name}: {v}")


if __name__ == "__main__":
    main()
