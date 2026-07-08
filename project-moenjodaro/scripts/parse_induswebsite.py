#!/usr/bin/env python3
"""Parser for the indus-website (Yajnadevam relational corpus) MySQL dump.

Source : data/raw/indus-website/population-script.sql
Outputs: data/processed/source_induswebsite.csv          (canonical schema v1.0)
         data/processed/sidecar_induswebsite_signs.csv
         data/processed/sidecar_induswebsite_similarity.csv
         data/processed/sidecar_induswebsite_iconography.csv
         data/processed/sidecar_induswebsite_concordance.csv
         data/processed/report_induswebsite.json
         logs/agent_induswebsite.log

Design notes
------------
* Generic INSERT parser: a character-level tokenizer walks each
  ``INSERT INTO <table> (<cols>) VALUES (...),(...);`` statement, handling
  single/double-quoted strings, backslash escapes, doubled quotes and NULL.
* GLYPHID 0 is the source's line-break/illegible marker (rendered "<br>" in
  GLYPH). Cross-checking against lipi shows it stands for BOTH lipi's "/"
  line separator and lipi's "000" illegible sign; the distinction is not
  recoverable from this source, so it is emitted as the G000 marker token.
* Sign_Sequence_Original is the ordered GLYPHID list joined with "-"
  (the source is relational; it has no verbatim text string).
* GLYPH.FREQUENCY is not populated by the dump (a trigger fills it at DB
  load time from GLYPHSEQUENCE inserts); we compute the same counts here.
* Verification: GLYPHIDs are compared numerically against lipi's +###+
  codes (lipi id integer part == SEALID) when the lipi CSV is present.
* Mock/demo tables (USER, DECIPHERMENT, SURVEY, WORKSON) are ignored:
  they contain fabricated sample data, not corpus data.
"""

import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = r"c:/Users/mehta/OneDrive/Documents/github/2026/harappan-decipher/project-moenjodaro"
SQL_PATH = os.path.join(ROOT, "data", "raw", "indus-website", "population-script.sql")
LIPI_CSV = os.path.join(ROOT, "data", "raw", "lipi", "src", "assets", "data", "inscriptions.csv")
OUT_DIR = os.path.join(ROOT, "data", "processed")
LOG_DIR = os.path.join(ROOT, "logs")

CANONICAL_COLUMNS = [
    "Artifact_ID", "Corpus_Source", "Find_Spot", "Site_Region", "Object_Type",
    "Material", "Image_URL", "Image_License", "Sign_Sequence_Original",
    "Sign_Sequence_Normalized", "Canonical_Sign_Sequence", "Sign_System",
    "Reading_Direction", "Motif_Class", "Stroke_Mark_Count", "Date_BCE_Start",
    "Date_BCE_End", "Damage_Level", "Inscription_Length", "Duplicate_Of",
    "Record_Confidence",
]

# Motif normalization. Grounded in the website's own legend
# (src/data/usefulMaps.js symbolMap) mapped onto the schema enum.
# "One-horned bull" == the unicorn motif. Codes the website itself labels
# "Unknown" (nan, S590, Mult, Scene, Othr, Unknown) -> "" (unknown).
MOTIF_MAP = {
    "None": "none",
    "Bull": "bull",
    "Bull2": "bull",
    "Bull3": "other:three-horned bull",
    "Bult": "zebu",                      # site legend: "Bull with hump"
    "Zebu": "zebu",
    "Gaur": "other:gaur",
    "CompBull": "other:composite animal (bull)",
    "Comp": "other:composite animal",
    "Rhin": "rhinoceros",
    "Gavi": "rhinoceros",                # per site legend (see anomaly note)
    "Gavi+Bult": "other:rhinoceros and bull",
    "Buff": "buffalo",
    "Goat": "goat",
    "Elep": "elephant",
    "Tigr": "tiger",
    "Htgr": "tiger",                     # site legend: "Hunting tiger"
    "T-A-T": "other:tiger-attacking-tiger",
    "T-M-T": "other:three-headed deity",
    "Anth": "other:anthropomorphic figure",
    "Fish": "other:fish",
    "Tri4": "other:three-fish motif",
    "Pipal": "other:pipal tree",
    "Phyt": "other:tree",
    "Bird": "other:bird",
    "Turt": "other:turtle",
    "Hare": "other:hare",
    "Ass": "other:ass",
    "Xhch": "geometric",                 # crosshatched square
    "Crs": "geometric",                  # cross
    "Cros": "geometric",                 # cross
    "Xcrs": "geometric",                 # crossed rods
    "Maze": "geometric",                 # maze pattern
    "Box": "geometric",
    "Loop": "geometric",
    "Misc": "other:miscellaneous",
    # website legend labels these "Unknown":
    "Unknown": "",
    "nan": "",
    "S590": "",
    "Mult": "",
    "Scene": "",
    "Othr": "",
}


# --------------------------------------------------------------------------
# SQL INSERT parsing
# --------------------------------------------------------------------------

INSERT_RE = re.compile(
    r"INSERT\s+INTO\s+([A-Za-z_]+)\s*\(([^)]*)\)\s*VALUES", re.IGNORECASE
)


def parse_values_block(text, start):
    """Tokenize a VALUES list starting at `start` (after the VALUES keyword).

    Returns (list_of_tuples, end_index). Each tuple is a list of field
    values: str for quoted/unquoted literals, None for NULL.
    Handles ' and " strings, backslash escapes, doubled quotes, and stops at
    the statement-terminating ';' outside any string/parenthesis.
    """
    rows = []
    i = start
    n = len(text)
    depth = 0
    quote = None          # current quote char or None
    field_chars = []
    field_quoted = False
    current_row = None

    def close_field():
        nonlocal field_chars, field_quoted
        raw = "".join(field_chars)
        if field_quoted:
            current_row.append(raw)
        else:
            v = raw.strip()
            if v == "":
                pass  # ignore (e.g. whitespace between tuples)
            elif v.upper() == "NULL":
                current_row.append(None)
            else:
                current_row.append(v)
        field_chars = []
        field_quoted = False

    while i < n:
        c = text[i]
        if quote is not None:
            if c == "\\" and i + 1 < n:           # backslash escape
                field_chars.append(text[i + 1])
                i += 2
                continue
            if c == quote:
                if i + 1 < n and text[i + 1] == quote:  # doubled quote
                    field_chars.append(quote)
                    i += 2
                    continue
                quote = None
                i += 1
                continue
            field_chars.append(c)
            i += 1
            continue

        if c in ("'", '"'):
            if not field_quoted and not "".join(field_chars).strip():
                field_chars = []  # drop padding whitespace before the quote
            quote = c
            field_quoted = True
            i += 1
            continue
        if c == "(":
            depth += 1
            if depth == 1:
                current_row = []
            else:
                field_chars.append(c)
            i += 1
            continue
        if c == ")":
            depth -= 1
            if depth == 0:
                close_field()
                rows.append(current_row)
                current_row = None
            else:
                field_chars.append(c)
            i += 1
            continue
        if c == "," and depth == 1:
            close_field()
            i += 1
            continue
        if c == ";" and depth == 0:
            return rows, i + 1
        if depth >= 1:
            if field_quoted:
                # after a closing quote only whitespace may follow before , or )
                if not c.isspace():
                    raise ValueError(
                        "unexpected %r after quoted value near offset %d" % (c, i))
            else:
                field_chars.append(c)
        i += 1
    return rows, i


def parse_sql(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    tables = defaultdict(list)
    columns = {}
    for m in INSERT_RE.finditer(text):
        table = m.group(1).upper()
        cols = [c.strip().upper() for c in m.group(2).split(",")]
        rows, _end = parse_values_block(text, m.end())
        columns[table] = cols
        for r in rows:
            tables[table].append(dict(zip(cols, r)))
    return tables, columns


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def g_token(glyph_id):
    return "G%03d" % glyph_id


def norm_motif(desc, anomalies, unmapped):
    if desc is None or desc == "":
        return ""
    if desc in MOTIF_MAP:
        return MOTIF_MAP[desc]
    unmapped[desc] += 1
    return "other:%s" % desc


def lipi_code_list(text):
    """Parse a lipi text like '+032-031/151-740+' into ints; '/'->0, 000->0."""
    codes = []
    for tok in re.findall(r"\d{3}|/", text):
        codes.append(0 if tok == "/" else int(tok))
    return [0 if c == 0 else c for c in codes]


def verify_against_lipi(seq_by_seal, log_lines):
    """Compare GLYPHSEQUENCE glyph-id lists against lipi's +###+ codes."""
    if not os.path.exists(LIPI_CSV):
        return {"available": False}
    lipi_by_seal = defaultdict(list)
    with open(LIPI_CSV, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            rid = row.get("id", "")
            txt = (row.get("text") or "").strip()
            if not rid or not txt or "+" not in txt:
                continue
            base = rid.split(".")[0]
            if base.isdigit():
                lipi_by_seal[int(base)].append(lipi_code_list(txt))
    comparable = matched = 0
    mismatch_examples = []
    for seal_id, glyphs in seq_by_seal.items():
        cands = lipi_by_seal.get(seal_id)
        if not cands:
            continue
        comparable += 1
        ours = [g for (_idx, g) in glyphs]
        ours_cmp = [0 if g == 0 else g for g in ours]
        if any(ours_cmp == c for c in cands):
            matched += 1
        elif len(mismatch_examples) < 5:
            mismatch_examples.append(
                {"seal": seal_id, "iwdb": ours_cmp, "lipi": cands}
            )
    rate = round(matched / comparable, 4) if comparable else None
    res = {
        "available": True,
        "comparable_seals": comparable,
        "exact_matches": matched,
        "match_rate": rate,
        "mismatch_examples": mismatch_examples,
    }
    log_lines.append(
        "lipi verification: %d/%d seals match exactly (rate=%s)"
        % (matched, comparable, rate)
    )
    return res


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(LOG_DIR, exist_ok=True)
    log_lines = []
    anomalies = []
    unmapped_motifs = Counter()

    tables, columns = parse_sql(SQL_PATH)
    for t in sorted(tables):
        log_lines.append("parsed table %-20s rows=%d cols=%s"
                         % (t, len(tables[t]), columns[t]))

    # ---- lookups -----------------------------------------------------------
    sites = {}
    for r in tables.get("SITE", []):
        sites[r["SITEID"]] = r.get("NAME") or ""

    features = {}
    for r in tables.get("FEATURE", []):
        features[int(r["QUALITYID"])] = r.get("QUALITY") or ""

    glyph_unicode = {}
    for r in tables.get("GLYPH", []):
        glyph_unicode[int(r["GLYPHID"])] = r.get("UNICODE") or ""

    inscription = {}
    for r in tables.get("INSCRIPTION", []):
        inscription[int(r["SEALID"])] = (r.get("ISCOMPLETE"), r.get("DIRECTION"))

    iconography = {}
    for r in tables.get("ICONOGRAPHY", []):
        iconography[int(r["SEALID"])] = r.get("DESCRIPTION") or ""

    icono_features = defaultdict(list)
    for r in tables.get("ICONOGRAPHYFEATURES", []):
        icono_features[int(r["SEALID"])].append(int(r["QUALITYID"]))

    seq_by_seal = defaultdict(list)
    for r in tables.get("GLYPHSEQUENCE", []):
        seq_by_seal[int(r["SEALID"])].append((int(r["IDX"]), int(r["GLYPHID"])))
    for seal_id, pairs in seq_by_seal.items():
        pairs.sort(key=lambda p: p[0])
        idxs = [p[0] for p in pairs]
        if len(set(idxs)) != len(idxs):
            anomalies.append("seal %d: duplicate IDX values in GLYPHSEQUENCE" % seal_id)
        if idxs and idxs != list(range(idxs[0], idxs[0] + len(idxs))):
            anomalies.append("seal %d: non-contiguous IDX values %s" % (seal_id, idxs))

    seals = {int(r["SEALID"]): r for r in tables.get("SEAL", [])}

    # referential checks
    orphan_seq = sorted(set(seq_by_seal) - set(seals))
    if orphan_seq:
        anomalies.append("GLYPHSEQUENCE seals missing from SEAL: %s" % orphan_seq)
    orphan_insc = sorted(set(inscription) - set(seals))
    if orphan_insc:
        anomalies.append("INSCRIPTION seals missing from SEAL: %s" % orphan_insc)
    used_glyphs = {g for pairs in seq_by_seal.values() for (_i, g) in pairs}
    ghost_glyphs = sorted(used_glyphs - set(glyph_unicode))
    if ghost_glyphs:
        anomalies.append("GLYPHIDs used in sequences but absent from GLYPH: %s"
                         % ghost_glyphs)

    # ---- canonical rows ----------------------------------------------------
    unknown_site_count = 0
    multi_type_count = 0
    rows_out = []
    for seal_id in sorted(seals):
        seal = seals[seal_id]
        artifact_id = "IWDB:%d" % seal_id

        site_name = sites.get(seal.get("SITEID") or "", "")
        if site_name == "Unknown":
            site_name = ""
            unknown_site_count += 1

        qualities = [features[q] for q in sorted(icono_features.get(seal_id, []))
                     if q in features]
        if len(qualities) > 1:
            multi_type_count += 1
        object_type = ";".join(qualities)

        material = seal.get("MATERIAL") or ""

        pairs = seq_by_seal.get(seal_id, [])
        glyph_ids = [g for (_i, g) in pairs]
        original = "-".join(str(g) for g in glyph_ids)
        normalized = " ".join(g_token(g) for g in glyph_ids)
        length = len(glyph_ids)

        isc, direction = inscription.get(seal_id, (None, None))
        reading_direction = direction or ""
        if isc == "Y":
            damage = 0
        elif isc == "N":
            damage = 3
        else:
            damage = ""

        motif = norm_motif(iconography.get(seal_id, ""), anomalies, unmapped_motifs)

        complete_term = 1.0 if isc == "Y" else (0.0 if isc == "N" else 0.5)
        damage_term = (1 - damage / 5.0) if damage != "" else 0.5
        site_term = 1.0 if site_name else 0.0
        confidence = round(0.5 * complete_term + 0.3 * damage_term + 0.2 * site_term, 2)

        rows_out.append({
            "Artifact_ID": artifact_id,
            "Corpus_Source": "indus-website",
            "Find_Spot": site_name,
            "Site_Region": "",
            "Object_Type": object_type,
            "Material": material,
            "Image_URL": "",
            "Image_License": "",
            "Sign_Sequence_Original": original,
            "Sign_Sequence_Normalized": normalized,
            "Canonical_Sign_Sequence": "",
            "Sign_System": "G",
            "Reading_Direction": reading_direction,
            "Motif_Class": motif,
            "Stroke_Mark_Count": "",
            "Date_BCE_Start": "",
            "Date_BCE_End": "",
            "Damage_Level": damage,
            "Inscription_Length": length,
            "Duplicate_Of": "",
            "Record_Confidence": "%.2f" % confidence,
        })

    if unknown_site_count:
        anomalies.append('SITE "Unknown" (SI22) mapped to empty Find_Spot for %d seals'
                         % unknown_site_count)
    if multi_type_count:
        anomalies.append("%d seals have multiple FEATURE qualities; Object_Type "
                         "joined with ';'" % multi_type_count)
    if unmapped_motifs:
        anomalies.append("motif codes without legend mapping (kept as other:<code>): %s"
                         % dict(unmapped_motifs))
    if used_glyphs & {0}:
        anomalies.append(
            "GLYPHID 0 ('<br>' in GLYPH) conflates lipi's '/' line separator and "
            "'000' illegible marker; emitted uniformly as G000 marker token")
    anomalies.append("Gavi mapped to rhinoceros per the website's own legend "
                     "(usefulMaps.js); note Gavi usually denotes gharial in "
                     "Wells-style codes")

    src_csv = os.path.join(OUT_DIR, "source_induswebsite.csv")
    with open(src_csv, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CANONICAL_COLUMNS)
        w.writeheader()
        w.writerows(rows_out)

    # ---- sidecars ----------------------------------------------------------
    glyph_freq = Counter(g for pairs in seq_by_seal.values() for (_i, g) in pairs)
    signs_csv = os.path.join(OUT_DIR, "sidecar_induswebsite_signs.csv")
    with open(signs_csv, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["Sign_ID", "Sign_System", "Description", "Unicode_Or_Image",
                    "Frequency"])
        for gid in sorted(glyph_unicode):
            w.writerow([g_token(gid), "G", "", glyph_unicode[gid],
                        glyph_freq.get(gid, 0)])

    sim_csv = os.path.join(OUT_DIR, "sidecar_induswebsite_similarity.csv")
    sim_rows = tables.get("GLYPHSIMILARITY", [])
    with open(sim_csv, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["Sign_ID_1", "Sign_ID_2", "Source_Evidence"])
        for r in sim_rows:
            w.writerow([g_token(int(r["GLYPHID1"])), g_token(int(r["GLYPHID2"])),
                        "indus-website GLYPHSIMILARITY table (allograph candidates)"])

    icon_csv = os.path.join(OUT_DIR, "sidecar_induswebsite_iconography.csv")
    icon_count = 0
    with open(icon_csv, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["Artifact_ID", "Feature"])
        for seal_id in sorted(icono_features):
            for q in sorted(icono_features[seal_id]):
                if q in features:
                    w.writerow(["IWDB:%d" % seal_id, features[q]])
                    icon_count += 1
                else:
                    anomalies.append("seal %d references unknown QUALITYID %d"
                                     % (seal_id, q))

    conc_csv = os.path.join(OUT_DIR, "sidecar_induswebsite_concordance.csv")
    conc_count = 0
    with open(conc_csv, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["From_System", "From_ID", "To_System", "To_ID", "Evidence"])
        for seal_id in sorted(seals):
            cisi = seals[seal_id].get("CISI")
            if cisi:
                w.writerow(["IWDB", "IWDB:%d" % seal_id, "CISI", cisi,
                            "SEAL.CISI column in population-script.sql"])
                conc_count += 1

    # ---- verification ------------------------------------------------------
    verification = verify_against_lipi(seq_by_seal, log_lines)

    # ---- report ------------------------------------------------------------
    records_with_text = sum(1 for r in rows_out if r["Sign_Sequence_Normalized"])
    unique_signs = len(used_glyphs - {0})
    fields_populated = {
        col: sum(1 for r in rows_out if str(r[col]) != "") for col in CANONICAL_COLUMNS
    }
    report = {
        "source": "indus-website",
        "records": len(rows_out),
        "records_with_text": records_with_text,
        "unique_signs": unique_signs,
        "fields_populated": fields_populated,
        "anomalies": anomalies,
        "access_blocked": [],
        "verification": verification,
        "glyph_inventory_size": len(glyph_unicode),
        "similarity_pairs": len(sim_rows),
        "iconography_feature_rows": icon_count,
        "concordance_rows": conc_count,
    }
    report_path = os.path.join(OUT_DIR, "report_induswebsite.json")
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)

    log_lines.append("records=%d records_with_text=%d unique_signs(non-zero)=%d"
                     % (len(rows_out), records_with_text, unique_signs))
    log_lines.append("similarity_pairs=%d iconography_rows=%d concordance_rows=%d"
                     % (len(sim_rows), icon_count, conc_count))
    for a in anomalies:
        log_lines.append("ANOMALY: %s" % a)
    log_path = os.path.join(LOG_DIR, "agent_induswebsite.log")
    with open(log_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")

    print(json.dumps({k: report[k] for k in
                      ("records", "records_with_text", "unique_signs")},
                     indent=2))
    print("verification:", json.dumps(verification.get("match_rate")),
          "(%s/%s)" % (verification.get("exact_matches"),
                       verification.get("comparable_seals")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
