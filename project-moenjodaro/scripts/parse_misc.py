#!/usr/bin/env python
"""parse_misc.py — parse four small raw repos into canonical-schema outputs.

Sources handled (all under data/raw/):
  1. ivc2tyc/                 -> sidecar_ivc2tyc_signs.csv (ICIT sign inventory + glyph images)
  2. IVC_script_decoded/      -> source_ivcdecoded.csv (556 Mahadevan-numbered sequences)
                                 + sidecar_ivcdecoded_derived_*.csv (derived lexicon/segmentation)
  3. ivc_script/ (agnelsh)    -> nothing extracted (no genuine Indus corpus data; see log)
  4. Indus-Valley-Text-Analysis/ -> source_ivta_embedded.csv (10 verbatim ICIT non-core
                                 records recovered from executed notebook outputs)
                                 + ACCESS_BLOCKED_ivta.md stub for the external ICIT csv inputs

Conforms to docs/CANONICAL_SCHEMA.md v1.0. Never invents data: unknown -> "".
Re-runnable; stdlib only (pandas used only for final verification if available).
"""

import csv
import html as html_mod
import json
import os
import re
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(ROOT, "data", "raw")
PROC = os.path.join(ROOT, "data", "processed")
LOGS = os.path.join(ROOT, "logs")

CANON_COLS = [
    "Artifact_ID", "Corpus_Source", "Find_Spot", "Site_Region", "Object_Type",
    "Material", "Image_URL", "Image_License", "Sign_Sequence_Original",
    "Sign_Sequence_Normalized", "Canonical_Sign_Sequence", "Sign_System",
    "Reading_Direction", "Motif_Class", "Stroke_Mark_Count", "Date_BCE_Start",
    "Date_BCE_End", "Damage_Level", "Inscription_Length", "Duplicate_Of",
    "Record_Confidence",
]

log_lines = []
anomalies = []
access_blocked = []
files_written = []


def log(msg):
    line = "[{}] {}".format(datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ"), msg)
    log_lines.append(line)
    print(line)


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    files_written.append(path)
    log("wrote {} ({} data rows)".format(os.path.relpath(path, ROOT), len(rows)))


def blank_record():
    return {c: "" for c in CANON_COLS}


# --------------------------------------------------------------------------
# 1. ivc2tyc — ICIT sign inventory (reference/indus/ICIT.html) + glyph images
# --------------------------------------------------------------------------
def parse_ivc2tyc():
    repo = os.path.join(RAW, "ivc2tyc")
    html_path = os.path.join(repo, "reference", "indus", "ICIT.html")
    img_dir = os.path.join(repo, "datasets", "indus")
    with open(html_path, encoding="utf-8", errors="replace") as f:
        doc = f.read()

    rows_out = []
    tr_blocks = re.findall(r"<tr>(.*?)</tr>", doc, flags=re.S)
    for block in tr_blocks:
        tds = re.findall(r"<td[^>]*>(.*?)</td>", block, flags=re.S)
        if len(tds) < 13:
            continue  # header row (uses <th>) or malformed

        def clean(cell):
            cell = re.sub(r"<[^>]+>", "", cell)  # strip tags (img handled separately)
            return html_mod.unescape(cell).strip()

        vals = [clean(t) for t in tds]
        (id_sign, klass, set_, graph, type_, components, _img_cell, variants,
         function, ligatur, value, frequency, comment) = vals[:13]
        if not id_sign.isdigit():
            anomalies.append("ivc2tyc: non-numeric IDsign row skipped: %r" % id_sign)
            continue
        sid = id_sign.zfill(3)

        desc_parts = []
        for name, v in [("class", klass), ("set", set_), ("graph", graph),
                        ("type", type_), ("components", components),
                        ("variants", variants), ("function", function),
                        ("ligatur", ligatur), ("value", value), ("comment", comment)]:
            if v and v != "-":
                desc_parts.append("{}={}".format(name, v))
        desc = "ICIT sign list (indus.epigraphica.de, Wells-Fuls): " + "; ".join(desc_parts)

        img_rel = ""
        img_abs = os.path.join(img_dir, "{}.jpg".format(id_sign))
        if os.path.isfile(img_abs):
            img_rel = "ivc2tyc/datasets/indus/{}.jpg".format(id_sign)  # relative to data/raw/
        else:
            anomalies.append("ivc2tyc: sign %s listed in ICIT.html but no glyph image in datasets/indus/" % id_sign)

        freq = frequency if frequency.replace(",", "").isdigit() else ""
        rows_out.append(["G" + sid, "G", desc, img_rel, freq])

    n_jpg = len([f for f in os.listdir(img_dir) if f.lower().endswith(".jpg")])
    if n_jpg != len([r for r in rows_out if r[3]]):
        anomalies.append("ivc2tyc: %d jpg files in datasets/indus but %d rows matched an image"
                         % (n_jpg, len([r for r in rows_out if r[3]])))

    out = os.path.join(PROC, "sidecar_ivc2tyc_signs.csv")
    write_csv(out, ["Sign_ID", "Sign_System", "Description", "Unicode_Or_Image", "Frequency"], rows_out)
    log("ivc2tyc: %d ICIT signs parsed from reference/indus/ICIT.html; %d glyph images present"
        % (len(rows_out), n_jpg))
    log("ivc2tyc numbering system: ICIT 'IDsign' numeric codes (indus.epigraphica.de sign list, "
        "Wells-Fuls) -> Sign_System 'G' per canonical schema. Image files datasets/indus/<IDsign>.jpg "
        "were downloaded by notebooks/datasets.ipynb from the auth-walled ICIT sign list.")
    log("ivc2tyc comparative datasets for later cross-script work (relative to data/raw/): "
        "ivc2tyc/datasets/proto_cuneiform (2089 imgs, CDLI-style names), "
        "ivc2tyc/datasets/proto_elamite (1510 imgs), ivc2tyc/datasets/yi (2922 imgs), "
        "ivc2tyc/datasets/standard_yi (1138 imgs, Unicode-named yi_U+A000...), "
        "ivc2tyc/datasets/naxi_dongba (2121 imgs), ivc2tyc/datasets/old_naxi (2380 imgs), "
        "ivc2tyc/datasets/ba-shu (281 imgs). Full archive: Zenodo doi:10.5281/zenodo.20755243.")
    return rows_out


# --------------------------------------------------------------------------
# 2. IVC_script_decoded — 556-line corpus (Mahadevan numbering) + derived CSVs
# --------------------------------------------------------------------------
def parse_ivcdecoded():
    repo = os.path.join(RAW, "IVC_script_decoded")
    src = os.path.join(repo, "dataset", "dataset_IVC.csv")
    records = []
    max_sign = 0
    uniq = set()
    with open(src, encoding="utf-8-sig") as f:
        for i, raw_line in enumerate(f, start=1):
            line = raw_line.rstrip("\r\n")
            if not line.strip():
                anomalies.append("ivcdecoded: blank line %d in dataset_IVC.csv" % i)
                continue
            toks = [t.strip() for t in line.split(",") if t.strip()]
            norm = []
            for t in toks:
                if t.isdigit():
                    norm.append("M" + t.zfill(3))
                    max_sign = max(max_sign, int(t))
                    uniq.add("M" + t.zfill(3))
                else:
                    anomalies.append("ivcdecoded: non-numeric token %r on line %d" % (t, i))
                    norm.append("?")
            rec = blank_record()
            rec["Artifact_ID"] = "IVCDEC:%d" % i
            rec["Corpus_Source"] = "other:ivc_script_decoded"
            rec["Sign_Sequence_Original"] = line
            rec["Sign_Sequence_Normalized"] = " ".join(norm)
            rec["Sign_System"] = "M"
            rec["Reading_Direction"] = "unknown"
            rec["Inscription_Length"] = str(len(norm))
            # condition unknown (0.5 both terms), no site -> 0.5*0.5 + 0.3*0.5 + 0.2*0
            rec["Record_Confidence"] = "0.40"
            records.append(rec)

    out = os.path.join(PROC, "source_ivcdecoded.csv")
    write_csv(out, CANON_COLS, [[r[c] for c in CANON_COLS] for r in records])
    log("ivcdecoded: %d sequences; %d unique signs; max sign number %d (<=417, consistent with "
        "Mahadevan 1977 numbering as stated in README section 2: 'IVC unique symbols list "
        "(approximately 417 unique symbols) provided by Iravatham Mahadevan')."
        % (len(records), len(uniq), max_sign))
    log("ivcdecoded provenance: repo github.com/ramnerd/IVC_script_decoded; input corpus "
        "dataset/dataset_IVC.csv (556 comma-separated numeric lines, no artifact IDs, no sites); "
        "README cites Mahadevan 1977 corpus as the input feature space. No find-spot, object type, "
        "direction, or condition info is given -> those fields left empty / unknown.")

    # derived outputs (analysis products of that repo, NOT primary data)
    lex_src = os.path.join(repo, "dataset", "output", "IVC", "lexicon_categories.csv")
    lex_dst = os.path.join(PROC, "sidecar_ivcdecoded_derived_lexicon_categories.csv")
    with open(lex_src, encoding="utf-8-sig", newline="") as f:
        lex_rows = list(csv.reader(f))
    with open(lex_dst, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(lex_rows)
    files_written.append(lex_dst)
    log("wrote {} ({} data rows) — verbatim copy of IVC_script_decoded/dataset/output/IVC/"
        "lexicon_categories.csv".format(os.path.relpath(lex_dst, ROOT), len(lex_rows) - 1))

    bnd_src = os.path.join(repo, "dataset", "output", "IVC", "boundary_IVC.txt")
    bnd_rows = []
    with open(bnd_src, encoding="utf-8-sig") as f:
        for i, raw_line in enumerate(f, start=1):
            line = raw_line.rstrip("\r\n")
            if line.strip():
                bnd_rows.append(["IVCDEC:%d" % i, line])
    if len(bnd_rows) != len(records):
        anomalies.append("ivcdecoded: boundary_IVC.txt has %d lines but corpus has %d"
                         % (len(bnd_rows), len(records)))
    bnd_dst = os.path.join(PROC, "sidecar_ivcdecoded_derived_segmented_texts.csv")
    write_csv(bnd_dst, ["Artifact_ID", "Segmented_Sequence_Verbatim"], bnd_rows)
    return records, uniq


# --------------------------------------------------------------------------
# 4. Indus-Valley-Text-Analysis — recover embedded ICIT rows from notebook output
# --------------------------------------------------------------------------
def _parse_pandas_blocks(text):
    """Parse a pandas wide-frame repr (column blocks separated by blank lines).
    Returns dict: index_token -> {col: value} for the columns we can name.
    Data-row fields are split on 2+ spaces (safe here: no value in this table
    contains 2 consecutive spaces)."""
    merged = {}
    blocks = [b for b in re.split(r"\n\s*\n", text) if b.strip()]
    for block in blocks:
        lines = [ln for ln in block.split("\n") if ln.strip()]
        header = lines[0].rstrip()
        if header.endswith("\\"):
            header = header[:-1].rstrip()
        # name blocks by signature columns
        if re.search(r"\bicit_id\b", header) and re.search(r"\bsite\b", header):
            cols = ["icit_id", "site", "keywords", "text_class", "lines"]
        elif re.search(r"\bdirection\b", header) and re.search(r"\btext\b", header):
            cols = ["direction", "text", "signs", "complete"]
        else:
            continue  # alignment/linearized/reversed blocks not needed
        for ln in lines[1:]:
            ln = ln.rstrip()
            if ln.endswith("\\"):
                ln = ln[:-1].rstrip()
            fields = re.split(r"\s{2,}", ln.strip())
            if len(fields) != len(cols) + 1:
                anomalies.append("ivta: unexpected field count %d in row %r" % (len(fields), ln[:60]))
                continue
            idx = fields[0]
            merged.setdefault(idx, {})
            for c, v in zip(cols, fields[1:]):
                merged[idx][c] = v
    return merged


def _norm_icit_text(text):
    """Verbatim ICIT text like '+390-004-002-705-127+' -> ('G390 G004 ...', n_tokens)."""
    body = text.strip().strip("+").strip("[]")
    body = body.replace("]", "").replace("[", "")
    # '/' separates lines in ICIT notation -> ' / ' join, counts 0 length
    parts = re.split(r"/", body)
    out_tokens = []
    n = 0
    for pi, part in enumerate(parts):
        if pi > 0:
            out_tokens.append("/")
        for t in part.split("-"):
            t = t.strip()
            if not t:
                continue
            if t.isdigit():
                out_tokens.append("G" + t.zfill(3))
                n += 1
            else:
                anomalies.append("ivta: non-numeric sign token %r in %r" % (t, text))
                out_tokens.append("?")
                n += 1
    return " ".join(out_tokens), n


def _motif_from_keywords(kw):
    if not kw or kw == "NaN":
        return ""
    k = kw.lower()
    if k.startswith("bull"):
        return "bull"
    if k.startswith("gaur"):
        return "other:" + kw.lower()
    return "other:" + kw.lower()


def parse_ivta():
    repo = os.path.join(RAW, "Indus-Valley-Text-Analysis")
    nb_path = os.path.join(repo, "ICITTextAnalysis-InputDataProcessing-All.ipynb")
    with open(nb_path, encoding="utf-8") as f:
        nb = json.load(f)

    target_text = None
    for cell in nb.get("cells", []):
        for o in cell.get("outputs", []):
            t = o.get("text") or o.get("data", {}).get("text/plain") or []
            s = "".join(t)
            if "Indus non-core region site texts" in s and "icit_id" in s:
                target_text = s
                break
        if target_text:
            break
    if target_text is None:
        anomalies.append("ivta: could not find embedded non-core table in notebook outputs")
        return [], set()

    m = re.search(r"has\s+(\d+)\s+rows", target_text)
    expected = int(m.group(1)) if m else -1
    table_txt = target_text.split("rows", 1)[1]
    merged = _parse_pandas_blocks(table_txt)
    if expected != -1 and len(merged) != expected:
        anomalies.append("ivta: notebook says %d rows, parsed %d" % (expected, len(merged)))

    records = []
    uniq = set()
    for idx in sorted(merged, key=lambda x: int(x)):
        row = merged[idx]
        needed = ("icit_id", "site", "text")
        if not all(k in row for k in needed):
            anomalies.append("ivta: incomplete row for pandas index %s: %s" % (idx, sorted(row)))
            continue
        norm, n = _norm_icit_text(row["text"])
        uniq.update(t for t in norm.split() if t != "/")
        rec = blank_record()
        rec["Artifact_ID"] = "IVTA:%s" % row["icit_id"]
        rec["Corpus_Source"] = "other:ivta_embedded"
        rec["Find_Spot"] = row["site"]
        rec["Site_Region"] = "non-core"  # notebook's own classification of these sites
        rec["Object_Type"] = "" if row.get("text_class", "NaN") == "NaN" else row["text_class"]
        rec["Sign_Sequence_Original"] = row["text"]
        rec["Sign_Sequence_Normalized"] = norm
        rec["Sign_System"] = "G"
        d = row.get("direction", "")
        rec["Reading_Direction"] = d if d in ("R/L", "L/R") else "unknown"
        rec["Motif_Class"] = _motif_from_keywords(row.get("keywords", ""))
        complete = row.get("complete", "")
        if complete == "Y":
            rec["Damage_Level"] = "0"
            conf = 0.5 * 1 + 0.3 * 1.0 + 0.2 * 1
        elif complete == "N":
            rec["Damage_Level"] = "3"
            conf = 0.5 * 0 + 0.3 * (1 - 3 / 5) + 0.2 * 1
        else:
            conf = 0.5 * 0.5 + 0.3 * 0.5 + 0.2 * 1
        rec["Inscription_Length"] = str(n)
        rec["Record_Confidence"] = "%.2f" % conf
        records.append(rec)

    out = os.path.join(PROC, "source_ivta_embedded.csv")
    write_csv(out, CANON_COLS, [[r[c] for c in CANON_COLS] for r in records])
    log("ivta: recovered %d complete ICIT non-core (West/Central Asia) records verbatim from "
        "executed output of ICITTextAnalysis-InputDataProcessing-All.ipynb (the only fully "
        "untruncated corpus table embedded in the repo). These duplicate ICIT records "
        "(icit_id preserved in Artifact_ID) and should be reconciled with any icit-scrape "
        "source at merge time." % len(records))

    # access-blocked external inputs
    blocked = [
        ("icit_text_text_corpus.csv", "main ICIT text corpus, 4999 rows loaded in notebooks from "
         "../../IndusCorpusUtils/data/icit_corpus/ (columns: icit_id, site, keywords, text_class, "
         "lines, direction, text, signs, complete, alignment, sign height, text_images, "
         "linearized_text)"),
        ("icit_sign_corpus.csv", "ICIT sign list, 709 rows (columns: id_sign, sign_class, set, "
         "graph, type, image, variants, function, ligatur, value, frequency, comment)"),
        ("icit_text_corpus.csv", "older/richer ICIT text corpus used by "
         "old/ICITTextAnalysisAndPredictor-LanguageModel.ipynb; includes archaeological metadata "
         "and concordance columns: area, section, block, house, cisi, m77_id, excavation, id_no, "
         "reference, period, phase, boss, shape, depth"),
        ("multi_line_texts.csv / train_texts.csv / test_texts.csv (+ _rev variants)",
         "derived train/test splits referenced by the notebooks"),
        ("ICIT sign image files (sign###.jpg)", "from the ICIT website; needed for notebook "
         "rendering only"),
    ]
    for name, desc in blocked:
        access_blocked.append("Indus-Valley-Text-Analysis: %s — NOT in repo. %s. README: 'Get the "
                              "csv input files with Indus text data (not in GitHub). Contact Varun "
                              "Venkatesh for this.' Underlying source: ICIT (Wells & Fuls), "
                              "indus.epigraphica.de (restricted access)." % (name, desc))

    stub = os.path.join(RAW, "ACCESS_BLOCKED_ivta.md")
    with open(stub, "w", encoding="utf-8") as f:
        f.write("# ACCESS BLOCKED — Indus-Valley-Text-Analysis external inputs\n\n")
        f.write("The notebooks in `data/raw/Indus-Valley-Text-Analysis/` analyze the ICIT corpus "
                "but the input CSVs are NOT in the repository.\n\n")
        f.write("Files loaded (exact paths from notebook code):\n\n")
        f.write("- `../../IndusCorpusUtils/data/icit_corpus/icit_sign_corpus.csv` (709 rows)\n")
        f.write("- `../../IndusCorpusUtils/data/icit_corpus/icit_text_text_corpus.csv` (4999 rows)\n")
        f.write("- `../../IndusCorpusUtils/data/icit_corpus/icit_text_corpus.csv` (older corpus with "
                "archaeology + m77_id/CISI concordance columns)\n")
        f.write("- `multi_line_texts.csv`, `train_texts.csv`, `test_texts.csv` (+ `_rev` variants), "
                "`pickle/*.pkl` intermediates\n")
        f.write("- ICIT sign images `sign###.jpg` (display only)\n\n")
        f.write("What they contain: the International Corpus of Indus Texts (ICIT, Wells & Fuls, "
                "indus.epigraphica.de) exported to CSV from raw HTML by the repo author.\n\n")
        f.write("How a human can obtain them:\n\n")
        f.write("1. Contact the repo author Varun Venkatesh (per README of "
                "github repo Indus-Valley-Text-Analysis).\n")
        f.write("2. Or obtain access to ICIT at https://www.indus.epigraphica.de/ (restricted; "
                "basic-auth; see also data/raw/ivc2tyc/notebooks/datasets.ipynb which scripts an "
                "authenticated download of the sign list, and data/raw/ivc2tyc/reference/indus/"
                "ICIT.html which is a saved copy of the 715-row sign-list table).\n\n")
        f.write("Partial recovery already done: 10 complete non-core ICIT records were recovered "
                "verbatim from executed notebook outputs into "
                "`data/processed/source_ivta_embedded.csv`; truncated previews of the 4999-row "
                "corpus (~40 distinct rows) remain embedded in other cell outputs.\n")
    files_written.append(stub)
    log("wrote " + os.path.relpath(stub, ROOT))
    return records, uniq


# --------------------------------------------------------------------------
def main():
    os.makedirs(PROC, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)

    sign_rows = parse_ivc2tyc()
    dec_records, dec_uniq = parse_ivcdecoded()

    # 3. ivc_script (agnelsh) — report only
    log("ivc_script: inspected Database/ERD.sql + Database/Union.sql (Tamil POS-tagging table "
        "schemas: clitics, completetamildata, morphemes, pronouns; and a UNION building "
        "all_logograms from Tamil lemma/morpheme/clitic/letter tables) — NO Indus corpus data. "
        "Preprocessing/ + Machine_Learning/ contain only Tamil training data (UFAL TamilTB "
        "converted to a synthetic logosyllabic encoding; features.csv = 62k rows of Tamil letter "
        "features). The only Indus-related content is derived images: images/indushistograms/"
        "*.PNG (positional histograms named by ICIT sign numbers 415..940) and "
        "Statistical_Analysis/Histograms2/*.png. Their Indus data came from private access to the "
        "Wells-Fuls ICIT database (README: 'Through Dr. Andreas Fuls, we received access to this "
        "database') and was never committed. Nothing extracted.")
    access_blocked.append("ivc_script: Wells-Fuls ICIT corpus database used for "
                          "Statistical_Analysis histograms was accessed privately via Dr. Andreas "
                          "Fuls and is not in the repo (only derived PNG histograms exist).")

    ivta_records, ivta_uniq = parse_ivta()

    # provenance notes for derived ivcdecoded copies
    log("ivcdecoded derived-file provenance: sidecar_ivcdecoded_derived_lexicon_categories.csv "
        "and sidecar_ivcdecoded_derived_segmented_texts.csv are ANALYSIS PRODUCTS of "
        "github.com/ramnerd/IVC_script_decoded (unsupervised boundary detection + lexical "
        "category clustering over the Mahadevan-numbered corpus). They are hypotheses, not "
        "primary data. The repo's Decoded/decoded.txt and Decoded/decoded_words.json contain "
        "speculative Old Tamil readings; per schema prohibitions these were NOT copied into any "
        "canonical field (left in raw repo).")

    all_records = dec_records + ivta_records
    with_text = sum(1 for r in all_records if r["Sign_Sequence_Normalized"])
    g_signs = {r[0] for r in sign_rows} | ivta_uniq
    unknown_g = sorted(t for t in ivta_uniq if t not in {r[0] for r in sign_rows})
    if unknown_g:
        anomalies.append("ivta: sign tokens in embedded texts absent from ivc2tyc ICIT.html sign "
                         "inventory: %s (snapshot difference between ICIT exports)" % ", ".join(unknown_g))
    unique_signs = len(g_signs) + len(dec_uniq)

    fields_populated = {c: sum(1 for r in all_records if str(r[c]).strip() != "") for c in CANON_COLS}
    report = {
        "source": "misc",
        "records": len(all_records),
        "records_with_text": with_text,
        "unique_signs": unique_signs,
        "fields_populated": fields_populated,
        "anomalies": anomalies,
        "access_blocked": access_blocked,
    }
    rep_path = os.path.join(PROC, "report_misc.json")
    with open(rep_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    files_written.append(rep_path)
    log("wrote " + os.path.relpath(rep_path, ROOT))

    log_path = os.path.join(LOGS, "agent_misc.log")
    with open(log_path, "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines) + "\n")
        if anomalies:
            f.write("\nANOMALIES:\n" + "\n".join("- " + a for a in anomalies) + "\n")
        if access_blocked:
            f.write("\nACCESS_BLOCKED:\n" + "\n".join("- " + a for a in access_blocked) + "\n")
    print("log written to", log_path)

    # verification
    try:
        import pandas as pd
        for name, exp in [("source_ivcdecoded.csv", len(dec_records)),
                          ("source_ivta_embedded.csv", len(ivta_records)),
                          ("sidecar_ivc2tyc_signs.csv", len(sign_rows))]:
            df = pd.read_csv(os.path.join(PROC, name), dtype=str)
            assert len(df) == exp, "%s: %d rows != expected %d" % (name, len(df), exp)
            print("VERIFY %s: %d rows OK" % (name, len(df)))
        df = pd.read_csv(os.path.join(PROC, "source_ivcdecoded.csv"), dtype=str)
        assert list(df.columns) == CANON_COLS, "column mismatch"
        print("VERIFY canonical columns OK")
    except ImportError:
        print("pandas not available; skipped dataframe verification")
    return report


if __name__ == "__main__":
    main()
