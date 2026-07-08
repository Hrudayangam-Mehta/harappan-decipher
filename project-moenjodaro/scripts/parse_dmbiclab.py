#!/usr/bin/env python
"""parse_dmbiclab.py — parser for the DM-BiCLab repo
"Deep-Learning-in-Archiving-Indus-Script-and-Motif-Information"
(JCAA 2025 paper: ASR-net grapheme recognition + MI-net motif identification;
NEH award PR-290075-23; https://github.com/DM-BiCLab/Deep-Learning-in-Archiving-Indus-Script-and-Motif-Information)

FINDING (verified by full-tree walk): the repo contains NO inscription-level
records and NO labeled image dataset — only model training code (with label
lists hard-coded) and 3 sample images. The full datasets are "obtained from
authors upon request" (README.md).  Therefore this parser emits SIDECARS only:

  data/processed/sidecar_dmbiclab_signs.csv   — label inventory
       (canonical sidecar columns: Sign_ID,Sign_System,Description,Unicode_Or_Image,Frequency)
  data/processed/sidecar_dmbiclab_images.csv  — image inventory (relative_path,label,split)
  data/processed/report_dmbiclab.json         — parser report
  data/raw/ACCESS_BLOCKED_dmbiclab.md         — stub for the request-only full dataset
  logs/agent_dmbiclab.log                     — run log

No source_dmbiclab.csv is written (records = 0); nothing is invented.

Label provenance inside the repo:
  * "Training and Validation Phase/MA.py"       -> 39 Mahadevan-1977 sign codes
    (M8 ... M403) + "Other"; plot title "Mahadevan Model ..." confirms M77 numbering.
  * "Training and Validation Phase/mobileNet.ipynb" -> 31-item list of undocumented
    hex-style grapheme codes ("E00-0" ... "E70-4") + "Other"; list contains a
    duplicated pair (E38-0, E39-6) => 29 unique entries, while the executed
    notebook output reports "Found 671 images belonging to 31 classes"
    (train) and "Found 162 images belonging to 31 classes" (validation).
  * "Training and Validation Phase/MI.py"       -> 11 motif class names.

Re-runnable; stdlib only.
"""

from __future__ import annotations

import ast
import csv
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(r"c:/Users/mehta/OneDrive/Documents/github/2026/harappan-decipher/project-moenjodaro")
RAW = PROJECT / "data" / "raw" / "Deep-Learning-in-Archiving-Indus-Script-and-Motif-Information"
PROCESSED = PROJECT / "data" / "processed"
LOGS = PROJECT / "logs"

SOURCE_TAG = "dmbiclab"
REPO_URL = "https://github.com/DM-BiCLab/Deep-Learning-in-Archiving-Indus-Script-and-Motif-Information"
LICENSE_NOTE = "CC0-1.0 (repo LICENSE file; applies to repo contents incl. sample images)"

IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".gif"}

LABELS_RE = re.compile(r"labels\s*=\s*(\[[^\]]*\])", re.S)


def extract_labels_from_text(text: str) -> list[str]:
    """Extract the first  labels = [ ... ]  literal list of strings from code text."""
    m = LABELS_RE.search(text)
    if not m:
        return []
    try:
        val = ast.literal_eval(m.group(1))
    except (ValueError, SyntaxError):
        return []
    return [str(v) for v in val] if isinstance(val, list) else []


def extract_labels_from_notebook(path: Path) -> tuple[list[str], list[str]]:
    """Return (labels, 'Found N images...' output lines) from a .ipynb file."""
    nb = json.loads(path.read_text(encoding="utf-8"))
    labels: list[str] = []
    found_lines: list[str] = []
    for cell in nb.get("cells", []):
        src = "".join(cell.get("source", []))
        if not labels:
            got = extract_labels_from_text(src)
            # skip empty init like `labels = []`
            if got:
                labels = got
        for out in cell.get("outputs", []):
            txt = ""
            if "text" in out:
                txt = "".join(out["text"])
            elif "data" in out and "text/plain" in out.get("data", {}):
                txt = "".join(out["data"]["text/plain"])
            for line in txt.splitlines():
                if "images belonging to" in line:
                    found_lines.append(line.strip())
    return labels, found_lines


def norm_mahadevan(label: str) -> str:
    """'M8' -> 'M008' (zero-pad to 3 digits per canonical token normalization)."""
    m = re.fullmatch(r"M(\d+)", label)
    return f"M{int(m.group(1)):03d}" if m else label


def main() -> int:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    log: list[str] = [f"[{datetime.now(timezone.utc).isoformat()}] parse_dmbiclab.py run"]
    anomalies: list[str] = []

    if not RAW.is_dir():
        print(f"FATAL: raw repo not found at {RAW}", file=sys.stderr)
        return 1

    # ---- 1. extract label lists ------------------------------------------------
    ma_path = RAW / "Training and Validation Phase" / "MA.py"
    mi_path = RAW / "Training and Validation Phase" / "MI.py"
    nb_path = RAW / "Training and Validation Phase" / "mobileNet.ipynb"

    ma_labels = extract_labels_from_text(ma_path.read_text(encoding="utf-8"))
    mi_labels = extract_labels_from_text(mi_path.read_text(encoding="utf-8"))
    nb_labels, nb_found = extract_labels_from_notebook(nb_path)

    log.append(f"MA.py grapheme labels (Mahadevan M77): {len(ma_labels)} -> {ma_labels}")
    log.append(f"MI.py motif labels: {len(mi_labels)} -> {mi_labels}")
    log.append(f"mobileNet.ipynb grapheme labels (undocumented hex codes): {len(nb_labels)} -> {nb_labels}")
    log.append(f"mobileNet.ipynb dataset-size evidence: {nb_found}")

    if len(ma_labels) != 40:
        anomalies.append(f"MA.py label list expected 40 entries (Dense(40) head), got {len(ma_labels)}")
    if len(mi_labels) != 11:
        anomalies.append(f"MI.py motif label list expected 11 entries (fc2 out=11 in MotifIdentification.ipynb), got {len(mi_labels)}")

    # mobileNet list known issues
    dupes = sorted({x for x in nb_labels if nb_labels.count(x) > 1})
    if dupes:
        anomalies.append(
            f"mobileNet.ipynb label list has duplicated entries {dupes}: 31 items but only "
            f"{len(dict.fromkeys(nb_labels))} unique, while executed output reports 31 directory-derived classes "
            f"('Found 671 images belonging to 31 classes' train / 'Found 162 images belonging to 31 classes' val). "
            f"The hard-coded list is therefore not a reliable class index."
        )
    if "EOF-C" in nb_labels:
        anomalies.append("mobileNet.ipynb label 'EOF-C' uses letter O where sibling codes use zero (likely typo for 'E0F-C'); kept verbatim.")
    anomalies.append(
        "mobileNet.ipynb 'E##-#' hex-style grapheme codes are undocumented in the repo; "
        "no mapping to Mahadevan/ICIT numbering is provided anywhere in the repo, so no concordance sidecar was emitted."
    )
    anomalies.append(
        "No inscription-level records, no per-class image counts, and no image dataset in the repo: "
        "README states full datasets are available from authors upon request -> source_dmbiclab.csv NOT emitted (0 records); "
        "see data/raw/ACCESS_BLOCKED_dmbiclab.md."
    )

    # ---- 2. signs sidecar (label inventory) -------------------------------------
    signs_rows: list[dict[str, str]] = []

    for lab in ma_labels:
        if lab == "Other":
            continue
        signs_rows.append({
            "Sign_ID": norm_mahadevan(lab),
            "Sign_System": "M",
            "Description": (
                f"Grapheme class label '{lab}' (Mahadevan 1977 sign number) from "
                f"'Training and Validation Phase/MA.py' ResNet50 classifier; plot title "
                f"'Mahadevan Model Training and Validation Accuracy' confirms M77 numbering"
            ),
            "Unicode_Or_Image": "",
            "Frequency": "",  # per-class image counts not present in repo
        })

    seen = set()
    for lab in nb_labels:
        if lab == "Other" or lab in seen:
            continue
        seen.add(lab)
        signs_rows.append({
            "Sign_ID": lab,
            "Sign_System": "other:undocumented hex grapheme code (dmbiclab mobileNet.ipynb; numbering system not stated in repo)",
            "Description": (
                "Grapheme class label from 'Training and Validation Phase/mobileNet.ipynb' "
                "(ResNet50 run: 671 train / 162 val images, 31 directory-derived classes)"
            ),
            "Unicode_Or_Image": "",
            "Frequency": "",
        })

    # catch-all class appears in both grapheme label lists
    signs_rows.append({
        "Sign_ID": "Other",
        "Sign_System": "other:catch-all class (not a sign)",
        "Description": "Catch-all 'Other' class present in both MA.py and mobileNet.ipynb grapheme label lists",
        "Unicode_Or_Image": "",
        "Frequency": "",
    })

    for lab in mi_labels:
        signs_rows.append({
            "Sign_ID": lab,
            "Sign_System": "other:motif class (dmbiclab MI-net; iconographic motif, not a script sign)",
            "Description": "Motif class label from 'Training and Validation Phase/MI.py' and MotifIdentification.ipynb (11-class motif classifier)",
            "Unicode_Or_Image": "",
            "Frequency": "",
        })

    signs_csv = PROCESSED / f"sidecar_{SOURCE_TAG}_signs.csv"
    with signs_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["Sign_ID", "Sign_System", "Description", "Unicode_Or_Image", "Frequency"])
        w.writeheader()
        w.writerows(signs_rows)
    log.append(f"wrote {signs_csv} ({len(signs_rows)} rows)")

    # ---- 3. image inventory sidecar ---------------------------------------------
    image_rows: list[dict[str, str]] = []
    for p in sorted(RAW.rglob("*")):
        if ".git" in p.parts or not p.is_file() or p.suffix.lower() not in IMG_EXT:
            continue
        rel = p.relative_to(RAW).as_posix()
        label = ""
        # Only label what the source itself states: 'Sample_Swatik.PNG' names the
        # motif class the repo spells 'swastik' in its MI.py label list.
        if p.stem.lower() in {"sample_swatik", "sample_swastik"}:
            label = "swastik"
        image_rows.append({"relative_path": rel, "label": label, "split": "sample"})

    images_csv = PROCESSED / f"sidecar_{SOURCE_TAG}_images.csv"
    with images_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["relative_path", "label", "split"])
        w.writeheader()
        w.writerows(image_rows)
    log.append(f"wrote {images_csv} ({len(image_rows)} rows)")

    # ---- 4. ACCESS_BLOCKED stub for the request-only full dataset ----------------
    stub = PROJECT / "data" / "raw" / "ACCESS_BLOCKED_dmbiclab.md"
    stub.write_text(
        "# ACCESS BLOCKED: DM-BiCLab full image datasets (dmbiclab)\n\n"
        f"- Repo: {REPO_URL}\n"
        "- Context: JCAA 2025 paper on deep learning for archiving Indus script graphemes\n"
        "  (ASR-net / grapheme identification) and seal motifs (MI-net / motif identification);\n"
        "  NEH award PR-290075-23.\n"
        "- What is missing: the labeled training/validation/test image datasets themselves.\n"
        "  Executed notebook outputs prove they exist (mobileNet.ipynb: 'Found 671 images\n"
        "  belonging to 31 classes' train, 'Found 162 images belonging to 31 classes' val;\n"
        "  Cross_Validation.ipynb trains on a substantially larger combined set), but the repo\n"
        "  ships only 3 sample images (one seal, one grapheme crop, one swastik motif crop).\n"
        "- Why blocked: README.md 'Data' section states: \"The full data sets may be obtained\n"
        "  from authors upon request.\"\n"
        "- How a human can obtain it: contact the DM-BiCLab authors (GitHub org DM-BiCLab)\n"
        "  / the JCAA 2025 paper's corresponding author and request the grapheme and motif\n"
        "  image datasets.\n"
        "- Known label sets (extracted to data/processed/sidecar_dmbiclab_signs.csv):\n"
        "  39 Mahadevan-1977 sign classes + 'Other' (MA.py); 29 unique undocumented hex-style\n"
        "  grapheme codes incl. 'Other' (mobileNet.ipynb); 11 motif classes (MI.py).\n"
        f"- Repo license: {LICENSE_NOTE}. License of the withheld image datasets: unknown.\n",
        encoding="utf-8",
    )
    log.append(f"wrote {stub}")

    # ---- 5. report ----------------------------------------------------------------
    unique_grapheme_signs = len([r for r in signs_rows if r["Sign_System"] == "M"]) + len(seen)
    report = {
        "source": SOURCE_TAG,
        "records": 0,
        "records_with_text": 0,
        "unique_signs": unique_grapheme_signs,
        "fields_populated": {
            "sidecar_signs_rows": len(signs_rows),
            "sidecar_images_rows": len(image_rows),
            "mahadevan_grapheme_classes": len(ma_labels) - (1 if "Other" in ma_labels else 0),
            "hexcode_grapheme_classes_unique": len(seen),
            "motif_classes": len(mi_labels),
        },
        "anomalies": anomalies,
        "access_blocked": [
            f"{REPO_URL} — full grapheme/motif image datasets not in repo; README: 'The full data sets may be obtained from authors upon request.' See data/raw/ACCESS_BLOCKED_dmbiclab.md"
        ],
        "sign_system": "M (Mahadevan 1977) for MA.py labels; other/undocumented hex codes for mobileNet.ipynb labels",
        "license": LICENSE_NOTE,
        "dataset_evidence": nb_found,
    }
    report_path = PROCESSED / f"report_{SOURCE_TAG}.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    log.append(f"wrote {report_path}")

    # ---- 6. log --------------------------------------------------------------------
    log_path = LOGS / f"agent_{SOURCE_TAG}.log"
    with log_path.open("a", encoding="utf-8") as f:
        f.write("\n".join(log) + "\n")

    print(f"OK: {len(signs_rows)} sign-inventory rows, {len(image_rows)} image rows, 0 inscription records (none in source).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
