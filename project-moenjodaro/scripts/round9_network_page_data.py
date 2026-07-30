"""round9_network_page_data.py - compile web payload for the /network route.

Reads (all read-only):
  decipherments/round9_graph_labels.csv   (propagated role labels + evidence)
  decipherments/readings_v4_graph.csv     (role-path grammar check per text)
  web/public/data/knowledge_graph.json    (round-9 compiled graph, freq lookup)

Writes:
  web/public/data/network_view.json
    { "inferred": {...}, "anomalies": {...} }

The graph itself (knowledge_graph.json) and the validation curves
(propagation_curves.json) are consumed by the page directly; this script only
derives the two table/strip payloads that come from CSVs the web app cannot
parse at build time.
"""
import json
import os
import re

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEC = os.path.join(ROOT, "decipherments")
OUT = os.path.join(ROOT, "web", "public", "data", "network_view.json")

PROMOTION_P = 0.85  # round-9 promotion threshold (meta.honesty)


def parse_evidence(s):
    """'G035(BOND,0.65)|OBJ:POT(ON-OBJECT,0.10)' -> list of dicts."""
    if not isinstance(s, str) or not s.strip():
        return []
    out = []
    for part in s.split("|"):
        m = re.match(r"^(.+)\(([A-Z-]+),([0-9.]+)\)$", part.strip())
        if m:
            out.append({"ref": m.group(1), "type": m.group(2), "w": float(m.group(3))})
    return out


def main():
    kg = json.load(open(os.path.join(ROOT, "web", "public", "data",
                                     "knowledge_graph.json"), encoding="utf-8"))
    freq = {n["id"]: n.get("freq", 0) for n in kg["nodes"]}
    pos = {n["id"]: n.get("pos_profile") for n in kg["nodes"]}

    # ---- graph-inferred roles (previously-unlabeled signs) ----------------
    labels = pd.read_csv(os.path.join(DEC, "round9_graph_labels.csv"))
    pu = labels[labels["previously_unlabeled"] == True].copy()  # noqa: E712
    pu = pu.sort_values("prob", ascending=False)

    rows = []
    for _, r in pu.iterrows():
        ev = parse_evidence(r.get("evidence"))
        promoted = bool(r["prob"] >= PROMOTION_P)
        # below threshold: only keep evidence-backed leads (prior-only rows
        # at p~0.65 with empty evidence are positional-prior artifacts)
        if not promoted and (not ev or r["prob"] < 0.6):
            continue
        rows.append({
            "sign": r["sign"],
            "role": r["argmax_role"],
            "prob": round(float(r["prob"]), 3),
            "promoted": promoted,
            "freq": int(freq.get(r["sign"], 0)),
            "pos_profile": pos.get(r["sign"]),
            "evidence": ev[:3],
        })
        if len(rows) >= 12:
            break

    inferred = {
        "promotion_p": PROMOTION_P,
        "n_previously_unlabeled": int(len(pu)),
        "n_promoted": int((pu["prob"] >= PROMOTION_P).sum()),
        "rows": rows,
    }

    # ---- grammar anomalies -------------------------------------------------
    v4 = pd.read_csv(os.path.join(DEC, "readings_v4_graph.csv"))
    bad = v4[v4["Grammar_OK"] == False].copy()  # noqa: E712

    by_violation = {"V1:CLOSE-initial": 0, "V2:EMBLEM-final": 0, "V3:noun-num-order": 0}
    for v in bad["Violations"].fillna(""):
        for part in v.split(";"):
            if part in by_violation:
                by_violation[part] += 1

    bad["n_viol"] = bad["Violations"].fillna("").apply(lambda s: len([p for p in s.split(";") if p]))
    bad["n_tok"] = bad["Sequence_Reading_Order"].apply(lambda s: len(str(s).split()))
    sel = bad.sort_values(["n_viol", "n_tok"], ascending=[False, False]).head(30)

    def clean(v, fallback="?"):
        return v if isinstance(v, str) and v.strip() else fallback

    texts = []
    for _, r in sel.iterrows():
        texts.append({
            "id": clean(r["Artifact_ID"]),
            "site": clean(r["Site"], "unknown site"),
            "object": clean(r["Object_Type"], "?"),
            "seq": str(r["Sequence_Reading_Order"]).split(),
            "role_path": clean(r["Role_Path"]),
            "gloss": clean(r["Gloss_Reading"], ""),
            "violations": [p for p in str(r["Violations"]).split(";") if p],
            "open_record": bool(r["Open_Record"]),
            "twin_frame": bool(r["Twin_Frame"]),
        })

    anomalies = {
        "corpus": int(len(v4)),
        "total": int(len(bad)),
        "by_violation": by_violation,
        "rules": {
            "V1:CLOSE-initial": "a CLOSE operator opens the record (canonical grammar: CLOSE is terminal)",
            "V2:EMBLEM-final": "an EMBLEM sits in the final slot of a text of length >= 3 (emblems head records)",
            "V3:noun-num-order": "COMMODITY followed by a NUMERAL that serves no following noun (contradicts the approved 5:1 num-before-noun order)",
        },
        "texts": texts,
    }

    payload = {"inferred": inferred, "anomalies": anomalies}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print(f"wrote {OUT}: {len(rows)} inferred rows "
          f"({inferred['n_promoted']} promoted), {len(texts)} anomaly cards "
          f"of {len(bad)} total anomalies")


if __name__ == "__main__":
    main()
