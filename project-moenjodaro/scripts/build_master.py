"""Build the unified Harappan master corpus from per-source canonical CSVs.

Inputs : data/processed/source_*.csv           (canonical schema v1.0)
         data/processed/sidecar_*_concordance.csv
Outputs: data/processed/harappan_corpus_master.csv / .json / .sqlite
         data/processed/artifact_concordance.csv        (artifact-level M/P/G/CISI links)
         data/processed/sign_concordance_candidates.csv (P<->G positional-alignment votes)
         data/processed/held_out_test_set.csv           (15%, written ONCE, guarded)
         data/processed/harappan_corpus_working.csv     (the 85% used for analysis)
         data/processed/master_build_stats.json

Design rules:
- Never invent data; merging only links records, it does not synthesize fields.
- Primary-record election among cross-source duplicates of the same physical artifact
  (matched via CISI id): priority lipi > induswebsite > mayig > ssc > others.
  Non-primary rows are kept with Duplicate_Of -> primary Artifact_ID.
- Held-out split is seeded (42), stratified by (Find_Spot, Object_Type-prefix), and the
  script REFUSES to overwrite an existing held_out_test_set.csv.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC = os.path.join(ROOT, "data", "processed")

SCHEMA = [
    "Artifact_ID", "Corpus_Source", "Find_Spot", "Site_Region", "Object_Type",
    "Material", "Image_URL", "Image_License", "Sign_Sequence_Original",
    "Sign_Sequence_Normalized", "Canonical_Sign_Sequence", "Sign_System",
    "Reading_Direction", "Motif_Class", "Stroke_Mark_Count", "Date_BCE_Start",
    "Date_BCE_End", "Damage_Level", "Inscription_Length", "Duplicate_Of",
    "Record_Confidence",
]

SOURCE_PRIORITY = ["lipi", "indus-website", "mayig", "ssc", "dmbiclab", "mahadevan"]


def load_sources() -> pd.DataFrame:
    frames = []
    for path in sorted(glob.glob(os.path.join(PROC, "source_*.csv"))):
        df = pd.read_csv(path, dtype=str).fillna("")
        missing = [c for c in SCHEMA if c not in df.columns]
        if missing:
            print(f"[WARN] {os.path.basename(path)} missing columns {missing} -> skipped")
            continue
        frames.append(df[SCHEMA])
        print(f"[OK] {os.path.basename(path)}: {len(df)} rows")
    if not frames:
        sys.exit("No source_*.csv files found — run parsers first.")
    return pd.concat(frames, ignore_index=True)


def norm_cisi(c: str) -> str:
    """Normalize CISI ids like 'M-1A', 'm 0001 a', 'H-103' to a canonical key."""
    c = str(c).strip().upper()
    if not c or c in {"-", "--", "NONE", "NAN"}:
        return ""
    m = re.match(r"^([A-Z]{1,4})[-\s]*0*(\d+)\s*([A-Z]?)", c)
    if not m:
        return c
    return f"{m.group(1)}-{int(m.group(2))}{m.group(3)}"


def load_concordances() -> pd.DataFrame:
    rows = []
    for path in sorted(glob.glob(os.path.join(PROC, "sidecar_*_concordance.csv"))):
        df = pd.read_csv(path, dtype=str).fillna("")
        cols = {c.lower(): c for c in df.columns}
        for _, r in df.iterrows():
            vals = [str(v) for v in r.values]
            rows.append({"file": os.path.basename(path), "raw": "|".join(vals)})
        print(f"[OK] concordance sidecar {os.path.basename(path)}: {len(df)} rows")
    return pd.DataFrame(rows)


def build_artifact_concordance(master: pd.DataFrame) -> pd.DataFrame:
    """Group records by normalized CISI key -> artifact-level cross-catalog table."""
    by_cisi = defaultdict(dict)
    for _, r in master.iterrows():
        key = r["_cisi_key"]
        if not key:
            continue
        by_cisi[key][r["Corpus_Source"]] = r["Artifact_ID"]
    recs = []
    for key, srcmap in sorted(by_cisi.items()):
        recs.append({
            "CISI_Key": key,
            "n_sources": len(srcmap),
            **{f"id_{s}": srcmap.get(s, "") for s in SOURCE_PRIORITY},
        })
    return pd.DataFrame(recs)


def elect_primaries(master: pd.DataFrame) -> pd.DataFrame:
    """Mark cross-source duplicates; elect one primary per artifact.

    Linking layers, in order:
      1. CISI base key (side letters stripped: M-1A -> M-1) across sources.
      2. SSC -> lipi verbatim text match (SSC is the same ICIT scrape, no ids:
         demote every SSC row whose normalized sequence exists in lipi).
    """
    prio = {s: i for i, s in enumerate(SOURCE_PRIORITY)}
    master["_prio"] = master["Corpus_Source"].map(lambda s: prio.get(s, 99))
    master["Is_Primary"] = True

    master["_cisi_base"] = master["_cisi_key"].map(
        lambda k: re.sub(r"([A-Z]+)$", "", k.split("-")[0] + "-" + k.split("-")[1]) if k and "-" in k else k
    )
    for key, grp in master[master["_cisi_base"] != ""].groupby("_cisi_base"):
        if len(grp) < 2:
            continue
        primary_idx = grp.sort_values(["_prio", "Artifact_ID"]).index[0]
        primary_id = master.at[primary_idx, "Artifact_ID"]
        for idx in grp.index:
            if idx == primary_idx:
                continue
            master.at[idx, "Is_Primary"] = False
            if not master.at[idx, "Duplicate_Of"]:
                master.at[idx, "Duplicate_Of"] = primary_id

    lipi_by_text = {}
    lipi_rows = master[master["Corpus_Source"] == "lipi"]
    for idx, r in lipi_rows.iterrows():
        lipi_by_text.setdefault(r["Sign_Sequence_Normalized"], r["Artifact_ID"])
    ssc_mask = master["Corpus_Source"] == "ssc"
    demoted = 0
    for idx in master[ssc_mask].index:
        txt = master.at[idx, "Sign_Sequence_Normalized"]
        hit = lipi_by_text.get(txt)
        if hit:
            master.at[idx, "Is_Primary"] = False
            if not master.at[idx, "Duplicate_Of"]:
                master.at[idx, "Duplicate_Of"] = hit
            demoted += 1
    print(f"[DEDUP] SSC rows demoted by verbatim lipi text match: {demoted}")

    # intra-source duplicates already carry Duplicate_Of from parsers
    master.loc[master["Duplicate_Of"] != "", "Is_Primary"] = False
    return master


def sign_concordance_votes(master: pd.DataFrame) -> pd.DataFrame:
    """P<->G candidate sign mappings by aligning equal-length sequences of the
    same artifact (CISI-matched) recorded in both systems."""
    votes = Counter()
    evid = defaultdict(set)
    for key, grp in master[master["_cisi_base"] != ""].groupby("_cisi_base"):
        systems = {}
        for _, r in grp.iterrows():
            seq = [t for t in str(r["Sign_Sequence_Normalized"]).split() if t != "/"]
            if seq:
                systems.setdefault(r["Sign_System"], []).append((seq, r["Artifact_ID"]))
        if "G" in systems and "P" in systems:
            for gseq, gid in systems["G"]:
                for pseq, pid in systems["P"]:
                    if len(gseq) == len(pseq):
                        for g, p in zip(gseq, pseq):
                            votes[(g, p)] += 1
                            evid[(g, p)].add(key)
    rows = [{"G_sign": g, "P_sign": p, "votes": n,
             "n_artifacts": len(evid[(g, p)]),
             "example_artifacts": ";".join(sorted(evid[(g, p)])[:5])}
            for (g, p), n in votes.most_common()]
    return pd.DataFrame(rows)


def canonicalize(master: pd.DataFrame) -> pd.DataFrame:
    """Canonical sequence: G-system tokens map 1:1 to canonical C tokens (G is the
    largest system and becomes the canonical backbone). Other systems stay empty
    until a verified sign concordance exists."""
    def conv(row):
        if row["Sign_System"] != "G" or not row["Sign_Sequence_Normalized"]:
            return ""
        return " ".join(
            ("/" if t == "/" else "C" + t[1:]) for t in row["Sign_Sequence_Normalized"].split()
        )
    master["Canonical_Sign_Sequence"] = master.apply(conv, axis=1)
    return master


def held_out_split(primaries: pd.DataFrame):
    held_path = os.path.join(PROC, "held_out_test_set.csv")
    work_path = os.path.join(PROC, "harappan_corpus_working.csv")
    if os.path.exists(held_path):
        print("[GUARD] held_out_test_set.csv exists — split NOT regenerated.")
        held = pd.read_csv(held_path, dtype=str).fillna("")
        held_ids = set(held["Artifact_ID"])
        work = primaries[~primaries["Artifact_ID"].isin(held_ids)]
        work.to_csv(work_path, index=False)
        return held, work
    with_text = primaries[primaries["Sign_Sequence_Normalized"] != ""].copy()

    def strat_key(r):
        return f"{r['Find_Spot']}|{str(r['Object_Type']).split(':')[0]}"

    with_text["_strat"] = with_text.apply(strat_key, axis=1)

    def stable_hash(aid):
        return int(hashlib.sha256(f"moenjodaro42|{aid}".encode()).hexdigest(), 16) % 10_000

    held_ids = set()
    for _, grp in with_text.groupby("_strat"):
        ranked = grp.assign(_h=grp["Artifact_ID"].map(stable_hash)).sort_values("_h")
        k = max(1, round(0.15 * len(ranked))) if len(ranked) >= 4 else 0
        held_ids.update(ranked.head(k)["Artifact_ID"])
    held = primaries[primaries["Artifact_ID"].isin(held_ids)].drop(columns=["_strat"], errors="ignore")
    work = primaries[~primaries["Artifact_ID"].isin(held_ids)].drop(columns=["_strat"], errors="ignore")
    held.to_csv(held_path, index=False)
    work.to_csv(work_path, index=False)
    print(f"[SPLIT] held-out {len(held)} / working {len(work)} (seeded, stratified)")
    return held, work


def write_outputs(master, concord, signvotes, held, work):
    out_cols = SCHEMA + ["Is_Primary"]
    m = master[out_cols + ["_cisi_key"]].rename(columns={"_cisi_key": "CISI_Key"})
    m.to_csv(os.path.join(PROC, "harappan_corpus_master.csv"), index=False)
    m.to_json(os.path.join(PROC, "harappan_corpus_master.json"), orient="records", force_ascii=False, indent=1)
    concord.to_csv(os.path.join(PROC, "artifact_concordance.csv"), index=False)
    signvotes.to_csv(os.path.join(PROC, "sign_concordance_candidates.csv"), index=False)

    db = os.path.join(PROC, "harappan_corpus_master.sqlite")
    if os.path.exists(db):
        os.remove(db)
    con = sqlite3.connect(db)
    m.to_sql("corpus", con, index=False)
    concord.to_sql("artifact_concordance", con, index=False)
    if len(signvotes):
        signvotes.to_sql("sign_concordance_candidates", con, index=False)
    for side in glob.glob(os.path.join(PROC, "sidecar_*.csv")):
        name = re.sub(r"\W+", "_", os.path.splitext(os.path.basename(side))[0])
        try:
            pd.read_csv(side, dtype=str).fillna("").to_sql(name, con, index=False)
        except Exception as e:  # sidecars are heterogeneous; skip broken ones loudly
            print(f"[WARN] sqlite skip {side}: {e}")
    con.commit(); con.close()

    stats = {
        "total_records": int(len(m)),
        "primary_records": int(m["Is_Primary"].sum()) if m["Is_Primary"].dtype == bool else int((m["Is_Primary"] == True).sum()),
        "records_with_text": int((m["Sign_Sequence_Normalized"] != "").sum()),
        "by_source": m["Corpus_Source"].value_counts().to_dict(),
        "by_site_top": m[m["Is_Primary"] == True]["Find_Spot"].value_counts().head(20).to_dict(),
        "held_out": int(len(held)),
        "working": int(len(work)),
        "cisi_linked_artifacts": int((concord["n_sources"] >= 2).sum()) if len(concord) else 0,
        "sign_concordance_pairs": int(len(signvotes)),
    }
    with open(os.path.join(PROC, "master_build_stats.json"), "w", encoding="utf8") as f:
        json.dump(stats, f, indent=2)
    print(json.dumps(stats, indent=2))


def main():
    master = load_sources()
    load_concordances()  # printed for visibility; artifact linking uses _cisi_key below
    # CISI key: prefer explicit concordance sidecar values embedded per-source later;
    # for now derive from Artifact_ID-adjacent field if the parser put CISI into the
    # concordance sidecar, else try to recover from the master itself via sidecars.
    cisi_map = {}
    for path in sorted(glob.glob(os.path.join(PROC, "sidecar_*_concordance.csv"))):
        df = pd.read_csv(path, dtype=str).fillna("")
        lower = {c.lower(): c for c in df.columns}
        idc = next((lower[c] for c in lower if c in {"artifact_id", "from_id", "id", "source_id"}), None)
        cc = next((lower[c] for c in lower if "cisi" in c or c in {"to_id"}), None)
        if idc and cc:
            for _, r in df.iterrows():
                if r[idc] and r[cc]:
                    cisi_map[str(r[idc]).strip()] = norm_cisi(r[cc])
    master["_cisi_key"] = master["Artifact_ID"].map(lambda a: cisi_map.get(a, ""))
    print(f"[LINK] {sum(1 for v in master['_cisi_key'] if v)} records carry a CISI key")

    master = elect_primaries(master)
    master = canonicalize(master)
    concord = build_artifact_concordance(master)
    signvotes = sign_concordance_votes(master)
    primaries = master[master["Is_Primary"]].copy()
    held, work = held_out_split(primaries)
    write_outputs(master, concord, signvotes, held, work)


if __name__ == "__main__":
    main()
