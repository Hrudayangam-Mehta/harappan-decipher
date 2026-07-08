#!/usr/bin/env python3
"""Parser: indus-valley-script-corpus (github, Michael Carlson, MIT) -> canonical schema.

Source tag: mayig
Input : data/raw/indus-valley-script-corpus/corpus/**/*.json  (one artefact per file;
        top-level JSON array = "sides" of the artefact, each side has id/description/graphemes)
        data/raw/indus-valley-script-corpus/features/P###.json (sign definitions, feature
        vector docs, Wells/Mahadevan/Parpola-V concordances)
Output: data/processed/source_mayig.csv
        data/processed/sidecar_mayig_signs.csv
        data/processed/sidecar_mayig_concordance.csv
        data/processed/sidecar_mayig_iconography.csv
        data/processed/sidecar_mayig_features.json
        data/processed/report_mayig.json
        logs/agent_mayig.log

Conventions taken from the repo README (data/raw/indus-valley-script-corpus/README.md):
- CISI text numbering: "the second Mohenjo-daro text is denoted 'M-2'" -> prefix M- = Mohenjo-daro.
  No other prefixes are documented in the README; any non-M prefix gets an empty Find_Spot.
- Graphemes are recorded left-to-right (of the sealing/impression) "with the understanding
  that the script is read right-to-left" -> Reading_Direction = R/L; NO reversal here.
- Default features precede sign-specific ones: features[0]=damage, features[1]=line,
  features[2]=uncertainty. Line feature drives multi-line ' / ' joins.
- Sign codes are the repo's simplified Parpola numbering (P###). P000 = section of
  significant damage / lost material (kept as token P000, analogous to ICIT G000).
- README "Notes on allograph selection" identifies the numerical signs as "the groups of
  vertical strokes"; the stroke-numeral set below is built from the features/*.json
  descriptions that are pure groups of vertical strokes with no added decoration.
"""

import csv
import json
import re
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(r"c:/Users/mehta/OneDrive/Documents/github/2026/harappan-decipher/project-moenjodaro")
RAW = ROOT / "data" / "raw" / "indus-valley-script-corpus"
CORPUS = RAW / "corpus"
FEATURES = RAW / "features"
OUT = ROOT / "data" / "processed"
LOGDIR = ROOT / "logs"

SOURCE = "mayig"

COLUMNS = [
    "Artifact_ID", "Corpus_Source", "Find_Spot", "Site_Region", "Object_Type",
    "Material", "Image_URL", "Image_License", "Sign_Sequence_Original",
    "Sign_Sequence_Normalized", "Canonical_Sign_Sequence", "Sign_System",
    "Reading_Direction", "Motif_Class", "Stroke_Mark_Count", "Date_BCE_Start",
    "Date_BCE_End", "Damage_Level", "Inscription_Length", "Duplicate_Of",
    "Record_Confidence",
]

# CISI prefix -> site, ONLY as documented in the repo README ("M-2" = Mohenjo-daro).
PREFIX_SITE = {"M": "Mohenjo-daro"}

# Canonical motif vocabulary from the schema; source descriptions are matched against it.
MOTIF_WORDS = [
    "unicorn", "bull", "zebu", "elephant", "rhinoceros", "tiger", "buffalo",
    "goat", "pashupati", "swastika", "geometric",
]

# Object-type nouns we accept from the description tail.
OBJECT_WORDS = {"seal": "SEAL", "sealing": "SEALING", "tablet": "TABLET", "pot": "POT"}

# Stroke-numeral signs: pure groups of vertical strokes per features/*.json descriptions
# (README: "the numerical signs, the groups of vertical strokes").
STROKE_SIGNS = {
    "P119", "P121", "P122", "P123", "P124", "P125", "P126", "P127", "P128",
    "P129", "P130", "P139", "P140", "P141", "P142", "P144", "P145", "P147",
    "P150", "P151", "P152", "P153",
}


def load_sign_defs():
    """features/P###.json -> {code: def dict}."""
    defs = {}
    for f in sorted(FEATURES.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        defs[d["id"]] = d
    return defs


def norm_token(code, anomalies, where):
    """Normalize a sign token to P + 3-digit zero-padded code."""
    m = re.fullmatch(r"[Pp](\d+)", code.strip())
    if not m:
        anomalies.append(f"{where}: non-standard sign code {code!r} kept verbatim")
        return code.strip()
    return "P" + m.group(1).zfill(3)


def build_sequences(graphemes, anomalies, where):
    """Return (original, normalized, length, stroke_count) honoring line breaks."""
    orig_parts, norm_parts = [], []
    length = 0
    strokes = 0
    prev_line = None
    seen_lines = []
    for g in graphemes:
        feats = g.get("features", [])
        line = feats[1] if len(feats) >= 2 else 1
        if prev_line is not None and line != prev_line:
            orig_parts.append("/")
            norm_parts.append("/")
            if seen_lines and line in seen_lines:
                anomalies.append(f"{where}: non-monotonic line numbers {seen_lines + [line]}")
        if line not in seen_lines:
            seen_lines.append(line)
        prev_line = line
        tok = norm_token(g["id"], anomalies, where)
        orig_parts.append(g["id"])
        norm_parts.append(tok)
        length += 1
        if tok in STROKE_SIGNS:
            strokes += 1
    return " ".join(orig_parts), " ".join(norm_parts), length, strokes


def parse_description(desc):
    """'unicorn IV seal' -> (Object_Type, Motif_Class). Unknown parts -> ''/other."""
    d = desc.strip().lower()
    obj = ""
    for word, otype in OBJECT_WORDS.items():
        if re.search(rf"\b{word}\b", d):
            obj = otype
            break
    motif = ""
    for word in MOTIF_WORDS:
        if re.search(rf"\b{word}\b", d):
            motif = word
            break
    if not motif and d:
        # description exists but names no canonical motif
        head = re.sub(r"\b(seal|sealing|tablet|pot)\b", "", d).strip()
        motif = f"other:{head}" if head else ""
    return obj, motif


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    LOGDIR.mkdir(parents=True, exist_ok=True)

    sign_defs = load_sign_defs()
    anomalies = []
    rows = []
    sign_freq = Counter()
    concordance = []
    iconography = []
    features_sidecar = OrderedDict()
    prefixes = Counter()
    file_count = 0

    files = sorted(CORPUS.glob("**/*.json"))
    for f in files:
        file_count += 1
        rel = f.relative_to(RAW).as_posix()
        data = json.loads(f.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            anomalies.append(f"{rel}: top level is not a list; skipped")
            continue
        for side in data:
            sid = side.get("id", "").strip()
            desc = side.get("description", "").strip()
            graphemes = side.get("graphemes", [])
            where = f"{rel}:{sid}"
            if not sid:
                anomalies.append(f"{rel}: side with empty id; skipped")
                continue
            artifact_id = f"MAYIG:{sid}"

            pm = re.match(r"([A-Za-z]+)-", sid)
            prefix = pm.group(1) if pm else ""
            prefixes[prefix] += 1
            find_spot = PREFIX_SITE.get(prefix, "")
            if not find_spot:
                anomalies.append(f"{where}: prefix {prefix!r} not documented in README; Find_Spot left empty")

            obj_type, motif = parse_description(desc)

            orig, norm, length, strokes = build_sequences(graphemes, anomalies, where)
            for tok in norm.split():
                if tok != "/":
                    sign_freq[tok] += 1

            # per-grapheme damage sanity check (percent expected 0-100)
            for g in graphemes:
                feats = g.get("features", [])
                if len(feats) >= 1 and isinstance(feats[0], int) and feats[0] > 100:
                    anomalies.append(f"{where}: grapheme {g['id']} damage feature {feats[0]} > 100 (likely typo); preserved verbatim in features sidecar")

            # Record_Confidence: condition unknown -> 0.5 for completeness and damage terms
            has_site = 1 if find_spot else 0
            confidence = round(0.5 * 0.5 + 0.3 * 0.5 + 0.2 * has_site, 2)

            rows.append({
                "Artifact_ID": artifact_id,
                "Corpus_Source": SOURCE,
                "Find_Spot": find_spot,
                "Site_Region": "",
                "Object_Type": obj_type,
                "Material": "",
                "Image_URL": "",
                "Image_License": "",
                "Sign_Sequence_Original": orig,
                "Sign_Sequence_Normalized": norm,
                "Canonical_Sign_Sequence": "",
                "Sign_System": "P",
                "Reading_Direction": "R/L",
                "Motif_Class": motif,
                "Stroke_Mark_Count": strokes if length else "",
                "Date_BCE_Start": "",
                "Date_BCE_End": "",
                "Damage_Level": "",
                "Inscription_Length": length,
                "Duplicate_Of": "",
                "Record_Confidence": f"{confidence:.2f}",
            })

            concordance.append({
                "From_System": "MAYIG", "From_ID": artifact_id,
                "To_System": "CISI", "To_ID": sid,
                "Evidence": f"id field in {rel}",
            })
            if desc:
                iconography.append({"Artifact_ID": artifact_id, "Feature": desc})
            features_sidecar[artifact_id] = {
                "cisi_id": sid,
                "source_file": rel,
                "description": desc,
                "graphemes": [
                    {"sign": g["id"], "features": g.get("features", [])} for g in graphemes
                ],
            }

    # sign-level concordances from features/*.json for signs attested in this corpus
    for code in sorted(sign_freq):
        d = sign_defs.get(code)
        if not d:
            anomalies.append(f"sign {code}: no features/{code}.json definition found")
            continue
        ev = f"features/{code}.json"
        for v in d.get("parpola_graphemes", []):
            concordance.append({"From_System": "P", "From_ID": code,
                                "To_System": "Parpola-V", "To_ID": v, "Evidence": ev})
        for w in d.get("wells_graphemes", []):
            concordance.append({"From_System": "P", "From_ID": code,
                                "To_System": "Wells", "To_ID": w, "Evidence": ev})
        for m in d.get("mahadevan_graphemes", []):
            concordance.append({"From_System": "P", "From_ID": code,
                                "To_System": "Mahadevan", "To_ID": m, "Evidence": ev})

    # ---- write outputs ----
    src_path = OUT / f"source_{SOURCE}.csv"
    with src_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)

    signs_path = OUT / f"sidecar_{SOURCE}_signs.csv"
    with signs_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Sign_ID", "Sign_System", "Description", "Unicode_Or_Image", "Frequency"])
        for code, freq in sorted(sign_freq.items()):
            desc = sign_defs.get(code, {}).get("description", "")
            w.writerow([code, "P", desc, "", freq])

    conc_path = OUT / f"sidecar_{SOURCE}_concordance.csv"
    with conc_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["From_System", "From_ID", "To_System", "To_ID", "Evidence"])
        w.writeheader()
        w.writerows(concordance)

    icon_path = OUT / f"sidecar_{SOURCE}_iconography.csv"
    with icon_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["Artifact_ID", "Feature"])
        w.writeheader()
        w.writerows(iconography)

    feat_path = OUT / f"sidecar_{SOURCE}_features.json"
    feat_path.write_text(json.dumps(features_sidecar, indent=2), encoding="utf-8")

    records_with_text = sum(1 for r in rows if r["Inscription_Length"] and r["Inscription_Length"] > 0)
    fields_populated = {c: sum(1 for r in rows if str(r[c]) != "") for c in COLUMNS}
    report = {
        "source": SOURCE,
        "records": len(rows),
        "records_with_text": records_with_text,
        "unique_signs": len(sign_freq),
        "fields_populated": fields_populated,
        "anomalies": anomalies,
        "access_blocked": [],
    }
    report_path = OUT / f"report_{SOURCE}.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    log_lines = [
        f"parse_{SOURCE}.py run summary",
        f"input tree : {CORPUS}",
        f"files read : {file_count}",
        f"records    : {len(rows)} (one per artefact side; all files single-sided)",
        f"records with text: {records_with_text}",
        f"id prefixes: {dict(prefixes)} (M = Mohenjo-daro per repo README)",
        f"unique signs: {len(sign_freq)} (system P, repo's simplified Parpola numbering)",
        f"total sign tokens: {sum(sign_freq.values())}",
        "license    : MIT (LICENSE, (c) 2024 Michael Carlson); digitization of CISI (Parpola et al.)",
        "features arrays: [damage%, line, uncertainty%, *sign-specific] per README; preserved",
        f"  verbatim in {feat_path.name}",
        "reading direction: R/L per README ('script is read right-to-left'); grapheme order",
        "  is visual left-to-right of the SEALING (impression), NOT reversed at parse stage",
        "P000 = damage/lost-material marker (features/P000.json); kept as token P000",
        f"stroke-numeral set used for Stroke_Mark_Count: {sorted(STROKE_SIGNS)}",
        "  (pure vertical-stroke groups per features/*.json descriptions; README calls these",
        "   'the numerical signs, the groups of vertical strokes')",
        "multi-line sides joined with ' / ' via line feature (features[1])",
        "Record_Confidence = 0.5*0.5 + 0.3*0.5 + 0.2*has_site (condition unknown -> 0.5 terms)",
        f"anomalies ({len(anomalies)}):",
    ] + [f"  - {a}" for a in anomalies] + [
        "outputs:",
        f"  {src_path}",
        f"  {signs_path}",
        f"  {conc_path}",
        f"  {icon_path}",
        f"  {feat_path}",
        f"  {report_path}",
    ]
    (LOGDIR / f"agent_{SOURCE}.log").write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    print(f"records={len(rows)} with_text={records_with_text} unique_signs={len(sign_freq)} anomalies={len(anomalies)}")
    print(f"wrote {src_path}")


if __name__ == "__main__":
    main()
