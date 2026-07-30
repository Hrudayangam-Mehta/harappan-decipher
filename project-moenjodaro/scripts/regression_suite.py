"""REGRESSION SUITE — machine-checkable invariants over every pipeline output
(ROL lever 1, GRAPH_ENGINEERING_MASTER_PROMPT_V2 §5: "Regression harness first
— the prerequisite multiplier for all other levers").

Invariants (each row prints PASS/FAIL; exit code 1 on ANY failure):
  R01 corpus census exact: 3,593 working G-texts / 12,643 tokens (pre-decomposition)
  R02 held-out file untouched: SHA256 of data/processed/held_out_test_set.csv
  R03 verified spine, jar-final share (held-out C1): 25.1% within ±1 pt
  R04 verified spine, [num][noun] order (held-out C3): ratio > 4 (verified 51:10)
  R05 verified spine, crescent-then-jar (held-out C4): ratio > 15 (verified 20:1)
  R06 translator determinism: rule_translator translate() re-derived on 20 fixed
      texts, twice, bit-identical, SHA256 == pinned baseline
  R07 translator/artifact sync: the same 20 rows in rule_based_translations.csv
      match the re-derived translations exactly
  R08 banned-token scan: curation-gate excluded semantics absent from all live
      decipherments/wiki/web outputs (substring scan, same list as round 9)
  R09 graph JSON schema: meta keys, unique node ids, role/type enums, all link
      endpoints resolve
  R10 graph edge census: per-type link counts exact; PARADIGM-ejection state
      consistent (no class nodes / IN-CLASS edges while the gate voids PARADIGM)
  R11 atlas record count exact (698) + graph_role/status enums valid

Usage:
  .venv/Scripts/python.exe scripts/regression_suite.py                    # check
  .venv/Scripts/python.exe scripts/regression_suite.py --update-baseline # re-pin
      (re-pinning is a DELIBERATE act after an approved gate/pipeline change;
       thresholds R03-R05 are never loosened by re-pinning — they are stored
       once and compared, not recomputed)
"""
from __future__ import annotations
import argparse, glob, hashlib, json, math, os, sys
from collections import Counter

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
DEC = os.path.join(ROOT, "decipherments")
WEB = os.path.join(ROOT, "web", "public", "data")
BASELINE_PATH = os.path.join(ROOT, "reports", "regression_baseline.json")

ROLES = ["NUMERAL", "EMBLEM", "COMMODITY", "PERSON", "CLOSE", "LINK", "BLOCK-PART"]

# ------------------------------------------------------------- shared loaders
def _exec_header(path, split_at="df = pd.read_csv", inject=None, strip=None):
    """Execute a script's header (everything before its corpus load) without its
    module-level pipeline side effects. Same device as round9_knowledge_graph.py."""
    src = open(path, encoding="utf-8").read().split(split_at)[0]
    for s in (strip or []):
        src = src.replace(s, "")
    ns = dict(inject or {})
    ns["__file__"] = path
    exec(src, ns)
    return ns

_gd_ns = _exec_header(os.path.join(SCRIPTS, "generate_decipherments.py"))
TOKS, DECOMP = _gd_ns["toks"], _gd_ns["DECOMP"]

def load_working():
    df = pd.read_csv(os.path.join(ROOT, "data", "processed", "harappan_corpus_working.csv"),
                     dtype=str).fillna("")
    df = df[df["Sign_System"] == "G"].copy()
    df["_raw"] = df["Sign_Sequence_Normalized"].map(TOKS)
    df = df[df["_raw"].map(len) > 0]
    df["_read"] = df.apply(lambda r: r["_raw"] if r["Reading_Direction"] == "L/R"
                           else list(reversed(r["_raw"])), axis=1)
    df["_seq"] = df["_read"].map(lambda s: [x for t in s for x in DECOMP.get(t, [t])])
    return df

def sha256_file(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()

# ------------------------------------------------- held-out spine (C1/C3/C4)
# EXACT definitions of scripts/heldout_validation.py (opened once, 2026-07-08).
HELD_FISH = {"G219", "G220", "G222", "G226", "G231", "G232", "G233", "G234",
             "G235", "G236", "G240", "G241", "G242", "G243"}
HELD_STROKES = {"G001", "G002", "G003", "G004", "G005", "G006", "G007", "G031", "G032",
                "G033", "G034", "G035", "G036", "G041", "G013", "G014", "G015", "G016",
                "G017", "G018", "G019", "G055", "G056"}
HELD_CRESC = {"G890", "G892", "G893", "G896", "G897", "G900", "G904", "G905",
              "G906", "G908", "G909", "G798"}

def heldout_spine():
    held = pd.read_csv(os.path.join(ROOT, "data", "processed", "held_out_test_set.csv"),
                       dtype=str).fillna("")
    held = held[held["Sign_System"] == "G"]
    def _t(seq):
        return [t for t in str(seq).split() if t and t not in {"/", "?"}
                and not t.endswith("000")]
    held["_toks"] = held["Sign_Sequence_Normalized"].map(_t)
    held = held[held["_toks"].map(len) > 0]
    held["_toks"] = held.apply(lambda r: r["_toks"] if r["Reading_Direction"] == "L/R"
                               else list(reversed(r["_toks"])), axis=1)
    seqs = [s for s in held["_toks"] if len(s) >= 2]
    finals = Counter(s[-1] for s in seqs)
    jar_share = finals["G740"] / sum(finals.values())
    nf = sum(1 for s in seqs for a, b in zip(s, s[1:]) if a in HELD_STROKES and b in HELD_FISH)
    fn = sum(1 for s in seqs for a, b in zip(s, s[1:]) if a in HELD_FISH and b in HELD_STROKES)
    cj = sum(1 for s in seqs for a, b in zip(s, s[1:]) if a in HELD_CRESC and b == "G740")
    jc = sum(1 for s in seqs for a, b in zip(s, s[1:]) if a == "G740" and b in HELD_CRESC)
    return {"jar_final_share": round(jar_share, 4),
            "num_noun": [nf, fn], "num_noun_ratio": round(nf / max(fn, 1), 3),
            "cresc_jar": [cj, jc], "cresc_jar_ratio": round(cj / max(jc, 1), 3)}

# ------------------------------------------------------- translator re-derive
def translator_hash(artifact_ids, df):
    rt_path = os.path.join(SCRIPTS, "rule_translator.py")
    ns = _exec_header(rt_path, inject={"DECOMP": DECOMP, "toks": TOKS},
                      strip=["from generate_decipherments import DECOMP, toks"])
    translate = ns["translate"]
    first = {}
    for _, r in df.iterrows():
        if r["Artifact_ID"] in artifact_ids and r["Artifact_ID"] not in first:
            first[r["Artifact_ID"]] = r["_seq"]
    lines = []
    for aid in artifact_ids:
        if aid not in first:
            lines.append(f"{aid}\t<MISSING>\t")
            continue
        tr, fired = translate(first[aid])
        lines.append(f"{aid}\t{tr}\t{'+'.join(fired)}")
    blob = "\n".join(lines)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest(), lines

def translator_csv_rows(artifact_ids):
    csv = pd.read_csv(os.path.join(DEC, "rule_based_translations.csv"), dtype=str).fillna("")
    out = {}
    for _, r in csv.iterrows():
        if r["Artifact_ID"] in artifact_ids and r["Artifact_ID"] not in out:
            out[r["Artifact_ID"]] = (r["Rule_Translation"], r["Rules_Fired"])
    return out

# --------------------------------------------------------------- banned scan
def banned_scan(banned_tokens, scan_files):
    hits = []
    for rel in scan_files:
        for p in sorted(glob.glob(os.path.join(ROOT, rel))):
            txt = open(p, encoding="utf-8").read().lower()
            for tok in banned_tokens:
                if tok in txt:
                    hits.append(f"{os.path.relpath(p, ROOT)}:{tok}")
    return hits

# ------------------------------------------------------------- graph checks
def graph_state():
    kg = json.load(open(os.path.join(WEB, "knowledge_graph.json"), encoding="utf-8"))
    approved = json.load(open(os.path.join(DEC, "approved_findings.json"), encoding="utf-8"))
    def _active(rtype):
        for rel in approved.get("approved_relations", []):
            if rel.get("type") == rtype:
                return "EJECTED" not in rel and float(rel.get("weight", 0.0)) > 0.0
        return False
    schema_errors = []
    meta = kg.get("meta", {})
    for k in ["round", "generated", "n_nodes", "n_links", "roles", "honesty"]:
        if k not in meta:
            schema_errors.append(f"meta.{k} missing")
    ids = [n.get("id") for n in kg.get("nodes", [])]
    if len(ids) != len(set(ids)):
        schema_errors.append("duplicate node ids")
    idset = set(ids)
    role_enum = set(ROLES) | {"UNRESOLVED"}
    for n in kg["nodes"]:
        for k in ("id", "type", "label", "grade"):
            if k not in n:
                schema_errors.append(f"node {n.get('id')} missing {k}")
                break
        if n.get("type") == "sign":
            if n.get("role") not in role_enum:
                schema_errors.append(f"sign {n['id']} role {n.get('role')} outside enum")
            if not (0.0 <= float(n.get("prob", -1)) <= 1.0):
                schema_errors.append(f"sign {n['id']} prob out of [0,1]")
    for l in kg["links"]:
        if l["source"] not in idset or l["target"] not in idset:
            schema_errors.append(f"dangling link {l['source']}->{l['target']}")
    if meta.get("n_nodes") != len(kg["nodes"]) or meta.get("n_links") != len(kg["links"]):
        schema_errors.append("meta counts != actual counts")
    node_types = Counter(n["type"] for n in kg["nodes"])
    link_census = Counter(l["type"] for l in kg["links"])
    ejection_errors = []
    if not _active("PARADIGM"):
        if node_types.get("class", 0):
            ejection_errors.append(f"{node_types['class']} class nodes present despite ejection")
        if link_census.get("IN-CLASS", 0):
            ejection_errors.append(f"{link_census['IN-CLASS']} IN-CLASS links despite ejection")
        if "PARADIGM" in meta.get("approved_relations_implemented", []):
            ejection_errors.append("meta still lists PARADIGM as implemented")
    return {"schema_errors": schema_errors[:8], "node_types": dict(node_types),
            "link_census": dict(link_census), "n_nodes": len(kg["nodes"]),
            "n_links": len(kg["links"]), "ejection_errors": ejection_errors}

def atlas_state():
    atlas = json.load(open(os.path.join(WEB, "atlas.json"), encoding="utf-8"))
    role_enum = set(ROLES) | {"UNRESOLVED"}
    status_enum = {"READ", "PARTIAL", "UNDECIPHERED", "NEW-PROPOSAL"}
    errors = []
    for rec in atlas:
        if rec.get("graph_role") not in role_enum:
            errors.append(f"{rec.get('sign')} graph_role {rec.get('graph_role')}")
        if rec.get("status") not in status_enum:
            errors.append(f"{rec.get('sign')} status {rec.get('status')}")
    return {"records": len(atlas), "errors": errors[:8]}

# --------------------------------------------------------------------- main
RESULTS = []

def check(cid, name, ok, expected, observed):
    RESULTS.append({"id": cid, "check": name, "pass": bool(ok),
                    "expected": expected, "observed": observed})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--update-baseline", action="store_true",
                    help="re-pin exact-value invariants (SHAs, censuses) — deliberate act only")
    args = ap.parse_args()

    df = load_working()
    n_texts = len(df)
    n_tokens_pre = int(df["_raw"].map(len).sum())
    held_sha = sha256_file(os.path.join(ROOT, "data", "processed", "held_out_test_set.csv"))
    spine = heldout_spine()
    gs = graph_state()
    at = atlas_state()

    if args.update_baseline or not os.path.exists(BASELINE_PATH):
        base = json.load(open(BASELINE_PATH, encoding="utf-8")) if os.path.exists(BASELINE_PATH) else {}
        tids = base.get("translator", {}).get("artifact_ids") or [
            "IWDB:300", "IWDB:1971", "IWDB:4182", "IWDB:4229", "LIPI:99.1",
            "LIPI:512.1", "LIPI:617.1", "LIPI:1073.1", "LIPI:1103.1", "LIPI:1182.1",
            "LIPI:1885.1", "LIPI:2063.1", "LIPI:2490.1", "LIPI:2582.1", "LIPI:2865.1",
            "LIPI:3043.1", "LIPI:3150.1", "LIPI:3299.1", "LIPI:3633.1", "SSC:3500-4000:235"]
        tr_sha, _ = translator_hash(tids, df)
        baseline = {
            "_meta": {
                "purpose": "Pinned invariants for scripts/regression_suite.py (v2 §5 lever 1). "
                           "Exact pins (SHAs/censuses/counts) are re-pinned ONLY by a deliberate "
                           "--update-baseline after an approved gate or pipeline change; the "
                           "spine thresholds are pre-registered constants and never move.",
                "pinned": pd.Timestamp.now("UTC").isoformat(),
            },
            "corpus": {"working_texts_G": n_texts, "tokens_pre_decomp": n_tokens_pre},
            "held_out_sha256": held_sha,
            "spine": {"jar_final_share_target": 0.251, "jar_final_share_tol": 0.01,
                      "num_noun_min_ratio": 4.0, "cresc_jar_min_ratio": 15.0},
            "translator": {"artifact_ids": tids, "sha256": tr_sha},
            "banned_tokens": ["aracan", "nalvar", "uzhavan", "villavan", "cargo-boat",
                              "balance-pan", "fishhook", "asterism", "star/", "rebus",
                              "gate", "checkpoint", "tariff", "fee", "signature",
                              "certif", "corporation", "calendar"],
            "banned_scan_files": ["web/public/data/knowledge_graph.json",
                                  "web/public/data/propagation_curves.json",
                                  "web/public/data/atlas.json",
                                  "web/public/data/rule_translations.json",
                                  "decipherments/round9_graph_labels.csv",
                                  "decipherments/readings_v4_graph.csv",
                                  "decipherments/rule_based_translations.csv",
                                  "decipherments/sign_status_table.md",
                                  "decipherments/undeciphered_signs.md",
                                  "decipherments/wiki/*.md"],
            "graph": {"n_nodes": gs["n_nodes"], "n_links": gs["n_links"],
                      "node_types": gs["node_types"], "link_census": gs["link_census"]},
            "atlas_records": at["records"],
        }
        os.makedirs(os.path.dirname(BASELINE_PATH), exist_ok=True)
        json.dump(baseline, open(BASELINE_PATH, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print(f"baseline written -> {os.path.relpath(BASELINE_PATH, ROOT)}")
        if args.update_baseline:
            print("re-pinned; now running the check pass against the new baseline")

    B = json.load(open(BASELINE_PATH, encoding="utf-8"))

    check("R01", "corpus census (texts, pre-decomp tokens)",
          n_texts == B["corpus"]["working_texts_G"]
          and n_tokens_pre == B["corpus"]["tokens_pre_decomp"],
          f"{B['corpus']['working_texts_G']}/{B['corpus']['tokens_pre_decomp']}",
          f"{n_texts}/{n_tokens_pre}")
    check("R02", "held-out SHA256 unchanged",
          held_sha == B["held_out_sha256"], B["held_out_sha256"][:16] + "…", held_sha[:16] + "…")
    sp = B["spine"]
    check("R03", "spine: jar final share (held-out C1)",
          abs(spine["jar_final_share"] - sp["jar_final_share_target"]) <= sp["jar_final_share_tol"],
          f"{sp['jar_final_share_target']}±{sp['jar_final_share_tol']}",
          spine["jar_final_share"])
    check("R04", "spine: [num][noun] ratio (held-out C3)",
          spine["num_noun_ratio"] > sp["num_noun_min_ratio"],
          f">{sp['num_noun_min_ratio']}",
          f"{spine['num_noun_ratio']} ({spine['num_noun'][0]}:{spine['num_noun'][1]})")
    check("R05", "spine: crescent-then-jar ratio (held-out C4)",
          spine["cresc_jar_ratio"] > sp["cresc_jar_min_ratio"],
          f">{sp['cresc_jar_min_ratio']}",
          f"{spine['cresc_jar_ratio']} ({spine['cresc_jar'][0]}:{spine['cresc_jar'][1]})")

    tids = B["translator"]["artifact_ids"]
    sha1, lines1 = translator_hash(tids, df)
    sha2, lines2 = translator_hash(tids, df)
    check("R06", "translator determinism (20 fixed texts, 2 runs + pin)",
          sha1 == sha2 == B["translator"]["sha256"],
          B["translator"]["sha256"][:16] + "…",
          f"{sha1[:16]}… / {sha2[:16]}…")
    csv_rows = translator_csv_rows(set(tids))
    mism = []
    for line in lines1:
        aid, tr, fired = line.split("\t")
        if aid not in csv_rows:
            mism.append(f"{aid}:absent")
        elif csv_rows[aid][0] != tr:
            mism.append(f"{aid}:translation-drift")
    check("R07", "translator/CSV sync (same 20 rows)", not mism, "0 mismatches",
          f"{len(mism)} ({'; '.join(mism[:3])})" if mism else "0 mismatches")

    hits = banned_scan(B["banned_tokens"], B["banned_scan_files"])
    check("R08", "banned-token scan (live outputs)", not hits, "0 hits",
          f"{len(hits)} ({'; '.join(hits[:3])})" if hits else "0 hits")

    errs = gs["schema_errors"] + gs["ejection_errors"]
    check("R09", "graph JSON schema + ejection consistency", not errs, "0 errors",
          f"{len(errs)} ({'; '.join(errs[:3])})" if errs else "0 errors")
    check("R10", "graph edge census exact",
          gs["n_nodes"] == B["graph"]["n_nodes"] and gs["n_links"] == B["graph"]["n_links"]
          and gs["link_census"] == B["graph"]["link_census"]
          and gs["node_types"] == B["graph"]["node_types"],
          f"{B['graph']['n_nodes']}n/{B['graph']['n_links']}l {B['graph']['link_census']}",
          f"{gs['n_nodes']}n/{gs['n_links']}l {gs['link_census']}")
    check("R11", "atlas records + enums",
          at["records"] == B["atlas_records"] and not at["errors"],
          f"{B['atlas_records']} records, enums valid",
          f"{at['records']} records, {len(at['errors'])} enum errors")

    wid = max(len(r["check"]) for r in RESULTS)
    print("\n=== REGRESSION SUITE ===")
    n_fail = 0
    for r in RESULTS:
        status = "PASS" if r["pass"] else "FAIL"
        if not r["pass"]:
            n_fail += 1
        print(f"[{status}] {r['id']} {r['check']:<{wid}}  expected {r['expected']}  |  got {r['observed']}")
    print(f"=== {len(RESULTS) - n_fail}/{len(RESULTS)} passed ===")
    if n_fail:
        print(f"REGRESSION FAILURES: {n_fail}")
        sys.exit(1)
    print("all invariants green")

if __name__ == "__main__":
    main()
