#!/usr/bin/env python
"""Parser for Yajnadevam's lipi corpus app (PRIMARY SOURCE).

Source: data/raw/lipi/src/assets/data/ (inscriptions.csv + JSON sidecars)
Output: data/processed/source_lipi.csv (canonical schema v1.0) plus sidecars:
    sidecar_lipi_signs.csv        - sign inventory from symbol-frequency.json
    sidecar_lipi_claims.csv       - QUARANTINED Sanskrit reading hypotheses
    sidecar_lipi_concordance.csv  - LIPI id <-> CISI number mapping
    sidecar_lipi_iconography.csv  - raw symbol/cult/direction values preserved
    report_lipi.json              - parser report

ID scheme note: lipi ids are "<artifact>.<inscription>" - the fractional part
enumerates distinct inscriptions/sides on the SAME physical artifact (rows
sharing a base id share the same `cisi` number and a `sides` count > 1).
Each row is therefore one inscription record; Artifact_ID = LIPI:<id> keeps
the full id so records remain unique.

Text encoding notes (verified against source data):
    +###-###+   normal bounded sequence of 3-digit ICIT/G sign codes
    /           line separator inside a sequence  -> " / " in normalized
    ] leading   broken/lost start of inscription  -> "?" token at start
    [ trailing  broken/lost end of inscription    -> "?" token at end
    000         illegible sign                    -> G000 (kept, counts as 1)
Inscription_Length counts G-tokens only ("/" and "?" count 0).
"""

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "lipi" / "src" / "assets" / "data"
IMG_DIR = ROOT / "data" / "raw" / "lipi" / "public" / "seal_images"
OUT = ROOT / "data" / "processed"
LOGS = ROOT / "logs"

CANONICAL_COLUMNS = [
    "Artifact_ID", "Corpus_Source", "Find_Spot", "Site_Region", "Object_Type",
    "Material", "Image_URL", "Image_License", "Sign_Sequence_Original",
    "Sign_Sequence_Normalized", "Canonical_Sign_Sequence", "Sign_System",
    "Reading_Direction", "Motif_Class", "Stroke_Mark_Count", "Date_BCE_Start",
    "Date_BCE_End", "Damage_Level", "Inscription_Length", "Duplicate_Of",
    "Record_Confidence",
]

TOKEN_RE = re.compile(r"^\d{3}$")


def clean(value):
    """Source uses '-' / '--' as null markers; treat as empty."""
    v = (value or "").strip()
    return "" if v in {"-", "--"} else v


def normalize_text(text, anomalies, rid):
    """+410-017+ -> (normalized tokens list, n_sign_tokens)."""
    t = text.strip()
    tokens = []
    broken_start = t.startswith("]")
    broken_end = t.endswith("[")
    core = t
    if broken_start:
        core = core[1:]
    if broken_end:
        core = core[:-1]
    core = core.strip("+")
    if broken_start:
        tokens.append("?")
    n_signs = 0
    for i, line in enumerate(core.split("/")):
        if i > 0:
            tokens.append("/")
        for raw_tok in line.split("-"):
            raw_tok = raw_tok.strip()
            if not raw_tok:
                continue
            if not TOKEN_RE.match(raw_tok):
                if raw_tok.isdigit():
                    anomalies.append(
                        f"{rid}: non-3-digit token '{raw_tok}' in text '{text}' (zero-padded)")
                    raw_tok = raw_tok.zfill(3)
                else:
                    anomalies.append(
                        f"{rid}: non-numeric token '{raw_tok}' in text '{text}' (kept as ?)")
                    tokens.append("?")
                    continue
            tokens.append("G" + raw_tok)
            n_signs += 1
    if broken_end:
        tokens.append("?")
    return tokens, n_signs


# --- Motif normalization ------------------------------------------------
# App source (src/scripts/index/filter.js) rewrites "unicorn" -> "bull1":
# Bull1 is the internal name for the unicorn motif.  "Bull:i*" is treated as
# a spelling variant of "Bull1*" (same ':J'/':S' subtype letters).
GEOMETRIC = {"cros", "crs", "xcrs", "xhch", "maze", "tri4", "loop", "box", "x"}
DIRECT = {
    "zebu": "zebu", "elep": "elephant", "rhin": "rhinoceros",
    "tigr": "tiger", "buff": "buffalo", "swas": "swastika",
    "bull": "bull", "bull2": "bull", "bull3": "bull",
}


def motif_class(symbol, notes):
    s = symbol.strip()
    if "pashupati" in (notes or "").lower():
        return "pashupati"
    if s in {"", "-", "?", "Unknown"}:
        return ""
    if s == "None":
        return "none"
    low = s.lower()
    if low.startswith("bull1") or low.startswith("bull:i"):
        return "unicorn"
    if low.startswith("goat"):
        return "goat"
    if low in DIRECT:
        return DIRECT[low]
    if low in GEOMETRIC:
        return "geometric"
    return "other:" + low


def damage_level(preservation, condition, all_illegible, anomalies, rid):
    p = preservation.strip().lower()
    c = condition.strip().lower()
    if p == "complsete":  # source typo
        anomalies.append(f"{rid}: preservation typo 'complsete' read as 'complete'")
        p = "complete"
    if p in {"", "-"}:
        return ""
    if p == "complete":
        if c == "poor":
            return 1
        return 0  # good/fine/fair, or condition unknown
    if p in {"chipped", "slightly chipped"}:
        return 2
    if p == "partly damaged":
        return 3
    if p == "fragment":
        return 5 if all_illegible else 4
    anomalies.append(f"{rid}: unmapped preservation value '{preservation}'")
    return ""


def reading_direction(raw):
    v = raw.strip()
    if v.upper() == "R/L":
        return "R/L"
    if v.upper() == "L/R":
        return "L/R"
    return "unknown"


def record_confidence(complete_flag, dmg, has_site):
    comp = {"Y": 1.0, "N": 0.0}.get(complete_flag.strip(), 0.5)
    dmg_term = (1 - dmg / 5.0) if dmg != "" else 0.5
    return round(0.5 * comp + 0.3 * dmg_term + 0.2 * (1.0 if has_site else 0.0), 2)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    anomalies = []

    with open(RAW / "inscriptions.csv", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    def g(r, k):
        return (r.get(k) or "").strip()

    with open(RAW / "seal_id_and_image_mapping.json", encoding="utf-8") as f:
        image_map = json.load(f)

    known_ids = {r["id"] for r in rows if r.get("id")}

    records = []
    claims = []
    concordance = []
    iconography = []
    records_with_text = 0
    seen_ids = set()

    for r in rows:
        rid = g(r, "id")
        if not rid:
            anomalies.append("row with empty id skipped")
            continue
        if rid in seen_ids:
            anomalies.append(f"{rid}: duplicate id")
        seen_ids.add(rid)
        artifact_id = f"LIPI:{rid}"

        text = g(r, "text")
        if text:
            tokens, n_signs = normalize_text(text, anomalies, rid)
        else:
            tokens, n_signs = [], 0
            anomalies.append(f"{rid}: empty text field")
        if n_signs > 0:
            records_with_text += 1
        normalized = " ".join(tokens)
        if text and not (text.startswith(("+", "]")) and text.endswith(("+", "["))):
            anomalies.append(f"{rid}: unterminated text bounds '{text}'")

        # duplicates: sanskrit column "ref:<id>"
        sanskrit = g(r, "sanskrit")
        translation = g(r, "translation")
        duplicate_of = ""
        if sanskrit.startswith("ref:"):
            target = sanskrit[4:].strip()
            duplicate_of = f"LIPI:{target}"
            if target not in known_ids:
                anomalies.append(f"{rid}: ref target '{target}' not found in corpus")
        elif sanskrit or translation:
            claims.append({"id": rid, "sanskrit": sanskrit, "translation": translation})

        # image via CISI id
        cisi = clean(g(r, "cisi"))
        image_url = ""
        if cisi:
            concordance.append({
                "From_System": "LIPI", "From_ID": artifact_id,
                "To_System": "CISI", "To_ID": cisi,
                "Evidence": "cisi column of lipi inscriptions.csv",
            })
            for img in image_map.get(cisi, []):
                if (IMG_DIR / img).is_file():
                    image_url = f"data/raw/lipi/public/seal_images/{img}"
                    break

        symbol = g(r, "symbol")
        notes = g(r, "notes")
        motif = motif_class(symbol, notes)

        # iconography sidecar: preserve raw vocab that canonical columns lose
        if symbol not in {"", "-", "None"}:
            iconography.append({"Artifact_ID": artifact_id, "Feature": f"symbol:{symbol}"})
        cult = g(r, "cult")
        if cult not in {"", "-", "None"}:
            iconography.append({"Artifact_ID": artifact_id, "Feature": f"cult:{cult}"})
        raw_dir = g(r, "dir.")
        if raw_dir not in {"", "-"} and reading_direction(raw_dir) == "unknown":
            iconography.append({"Artifact_ID": artifact_id, "Feature": f"direction:{raw_dir}"})

        all_illegible = n_signs > 0 and all(t in {"G000", "/", "?"} for t in tokens)
        dmg = damage_level(g(r, "preservation"), g(r, "condition"), all_illegible,
                           anomalies, rid)

        site = g(r, "site")
        find_spot = "" if site in {"", "-", "Unknown"} else site
        has_site = bool(find_spot)

        # sanity: computed length vs source "text length" column
        src_len = g(r, "text length")
        if src_len.isdigit() and int(src_len) != n_signs:
            anomalies.append(
                f"{rid}: computed length {n_signs} != source 'text length' {src_len}")

        records.append({
            "Artifact_ID": artifact_id,
            "Corpus_Source": "lipi",
            "Find_Spot": find_spot,
            "Site_Region": clean(g(r, "region")),
            "Object_Type": clean(g(r, "type")),
            "Material": clean(g(r, "material")),
            "Image_URL": image_url,
            "Image_License": "",
            "Sign_Sequence_Original": text,
            "Sign_Sequence_Normalized": normalized,
            "Canonical_Sign_Sequence": "",
            "Sign_System": "G",
            "Reading_Direction": reading_direction(raw_dir),
            "Motif_Class": motif,
            "Stroke_Mark_Count": "",   # source does not distinguish stroke numerals
            "Date_BCE_Start": "",      # source gives site periods, no BCE dates
            "Date_BCE_End": "",
            "Damage_Level": dmg,
            "Inscription_Length": n_signs,
            "Duplicate_Of": duplicate_of,
            "Record_Confidence": f"{record_confidence(g(r, 'complete'), dmg, has_site):.2f}",
        })

    # --- write canonical output -----------------------------------------
    def write_csv(path, fieldnames, data):
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(data)

    write_csv(OUT / "source_lipi.csv", CANONICAL_COLUMNS, records)

    # --- sidecar: signs ---------------------------------------------------
    with open(RAW / "symbol-frequency.json", encoding="utf-8") as f:
        freq = json.load(f)
    signs = []
    for code, count in sorted(freq.items()):
        if not TOKEN_RE.match(code):
            anomalies.append(f"symbol-frequency.json: non-3-digit sign code '{code}'")
        desc = "illegible/damaged sign placeholder" if code == "000" else ""
        # app renders glyphs at U+E000 + code (src/scripts/index/filter.js:123)
        uni = f"U+{0xE000 + int(code):04X}" if code.isdigit() else ""
        signs.append({
            "Sign_ID": "G" + code.zfill(3), "Sign_System": "G",
            "Description": desc, "Unicode_Or_Image": uni, "Frequency": count,
        })
    write_csv(OUT / "sidecar_lipi_signs.csv",
              ["Sign_ID", "Sign_System", "Description", "Unicode_Or_Image", "Frequency"],
              signs)

    # --- sidecar: claims (quarantined hypotheses) -------------------------
    write_csv(OUT / "sidecar_lipi_claims.csv", ["id", "sanskrit", "translation"], claims)

    # --- sidecar: concordance --------------------------------------------
    write_csv(OUT / "sidecar_lipi_concordance.csv",
              ["From_System", "From_ID", "To_System", "To_ID", "Evidence"], concordance)

    # --- sidecar: iconography --------------------------------------------
    write_csv(OUT / "sidecar_lipi_iconography.csv", ["Artifact_ID", "Feature"], iconography)

    # --- report -----------------------------------------------------------
    unique_signs = len({t for rec in records
                        for t in rec["Sign_Sequence_Normalized"].split()
                        if t.startswith("G")})
    fields_populated = {col: sum(1 for rec in records if rec[col] != "")
                        for col in CANONICAL_COLUMNS}
    # keep the report anomaly list readable: bucket the bulk length mismatches
    length_mism = [a for a in anomalies if "!= source 'text length'" in a]
    listed = [a for a in anomalies if "!= source 'text length'" not in a]
    report = {
        "source": "lipi",
        "records": len(records),
        "records_with_text": records_with_text,
        "unique_signs": unique_signs,
        "fields_populated": fields_populated,
        "anomalies": listed + ([f"{len(length_mism)} rows: computed sign count differs "
                                f"from source 'text length' column (source counts "
                                f"differently around 000/damage; ours = G-token count)"]
                               if length_mism else []),
        "access_blocked": [],
    }
    with open(OUT / "report_lipi.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    summary = (
        f"parse_lipi.py: {len(records)} records ({records_with_text} with >=1 legible-slot "
        f"sign token), {unique_signs} unique G signs, {len(claims)} quarantined claims, "
        f"{len(concordance)} CISI concordance rows, {len(signs)} sign inventory rows, "
        f"{len(iconography)} iconography features, "
        f"{sum(1 for rec in records if rec['Duplicate_Of'])} duplicates, "
        f"{sum(1 for rec in records if rec['Image_URL'])} images resolved. "
        f"{len(listed)} listed anomalies + {len(length_mism)} length-count notes."
    )
    print(summary)
    return report


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
