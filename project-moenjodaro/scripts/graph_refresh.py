"""graph_refresh.py — the auto-update artery.

ONE command that re-reads the curated inputs (decipherments/approved_findings.json
+ all decipherments/*.csv layers) and rebuilds every graph-derived output with the
BEST ratcheted configuration (decipherments/graph_config_best.json; falls back to
the round-9 defaults when no ratchet session has run), then prints what changed
versus the previous artifacts (nodes / edges / role labels / atlas fields).

Rebuilt outputs:
  web/public/data/knowledge_graph.json      typed graph + roles (viewer data)
  web/public/data/propagation_curves.json   masked validation + baselines + null
  web/public/data/atlas.json                per-sign atlas records += graph_role/graph_prob
  decipherments/round9_graph_labels.csv     per-sign inferred roles + evidence
  decipherments/readings_v4_graph.csv       role-path readings + grammar anomalies
  decipherments/wiki/*.md + INDEX.md        backlinked wiki (RATCHET block preserved)

Deterministic (fixed seeds) — running it twice with unchanged inputs is a no-op,
which is the idempotence check. Future rounds auto-ingest by editing the curated
inputs and re-running this script; the ratchet loop (graph_ratchet.py) only ever
changes decipherments/graph_config_best.json, which this script then consumes.

Usage:
  .venv/Scripts/python.exe scripts/graph_refresh.py
"""
from __future__ import annotations
import json, math, os, random, re, sys
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import graph_ratchet as gr
from graph_ratchet import (ROOT, DEC, WEB, WIKI, BEST_PATH, ROLES, R_IX, COUPLED, SYNTAG,
                           BANNED_TOKENS, LEX, NUMERALS, SEED_ROLE, SEED_W, SIGNS, NID, N,
                           nodes, freq, df, comms, TWIN_FRAME_IDS, POSPROF,
                           default_config, cfg_hash, prep_structures, kernels, propagate,
                           make_folds, rewire_null, evaluate)

os.makedirs(WIKI, exist_ok=True)
RATCHET_BEGIN, RATCHET_END = "<!-- RATCHET:BEGIN -->", "<!-- RATCHET:END -->"

# ---------------------------------------------------------------- config
if os.path.exists(BEST_PATH):
    _best = json.load(open(BEST_PATH, encoding="utf-8"))
    CFG = _best["config"]
    CFG_HASH = _best.get("config_hash", cfg_hash(CFG))
    CFG_SRC = "graph_config_best.json (ratcheted)"
else:
    CFG = default_config()
    CFG_HASH = cfg_hash(CFG)
    CFG_SRC = "built-in round-9 defaults (no ratchet session found)"
PROMOTE_P = CFG["promotion_threshold"]
print(f"config: {CFG_SRC} | hash {CFG_HASH} | promotion threshold {PROMOTE_P}")

# ---------------------------------------------------------------- previous state
def _load_prev():
    prev = {"kg": None, "labels": None, "atlas": None, "wiki": {}}
    kgp = os.path.join(WEB, "knowledge_graph.json")
    if os.path.exists(kgp):
        prev["kg"] = json.load(open(kgp, encoding="utf-8"))
    lbp = os.path.join(DEC, "round9_graph_labels.csv")
    if os.path.exists(lbp):
        prev["labels"] = pd.read_csv(lbp, dtype=str).fillna("")
    atp = os.path.join(WEB, "atlas.json")
    if os.path.exists(atp):
        prev["atlas"] = json.load(open(atp, encoding="utf-8"))
    if os.path.isdir(WIKI):
        for fn in os.listdir(WIKI):
            if fn.endswith(".md"):
                prev["wiki"][fn] = open(os.path.join(WIKI, fn), encoding="utf-8").read()
    return prev

PREV = _load_prev()

# ---------------------------------------------------------------- rebuild
S = prep_structures(CFG)
edges = S["edges"]
etype_counts = Counter(e["type"] for e in edges)
maxw = S["maxw"]
print(f"edges: {dict(etype_counts)}")

# masked validation (canonical eval protocol, fold seeds 200+rep)
fold_curves, fold_acc, prior_accs, ident_accs = [], [], [], []
kern_cache = {}
for rep in range(5):
    for fi, masked in enumerate(make_folds(rep)):
        mset = set(masked)
        TKP = kernels(CFG, S, SEED_ROLE, mset)
        if rep == 0:
            kern_cache[fi] = TKP
        _, curve = propagate(CFG, S, SEED_ROLE, SEED_W, masked=mset, eval_set=masked, TKP=TKP)
        fold_acc.append(curve[-1])
        if rep == 0:
            fold_curves.append(curve)
        P0 = TKP[2]
        prior_accs.append(np.mean([ROLES[int(P0[NID[s]].argmax())] == SEED_ROLE[s]
                                   for s in masked]))
        if rep < 2:
            _, cv = propagate(CFG, S, SEED_ROLE, SEED_W, masked=mset, eval_set=masked,
                              identity_kernels=True)
            ident_accs.append(cv[-1])
masked_acc = float(np.mean(fold_acc))
masked_std = float(np.std(fold_acc))
prior_only_acc = float(np.mean(prior_accs))
identity_acc = float(np.mean(ident_accs))
maxlen = max(len(c) for c in fold_curves)
mean_curve = [float(np.mean([c[min(i, len(c) - 1)] for c in fold_curves])) for i in range(maxlen)]
print(f"masked-recovery accuracy (5x5-fold, 20% masked): {masked_acc:.3f} +- {masked_std:.3f}")
print(f"baselines: positional-prior-only {prior_only_acc:.3f}, "
      f"identity-kernel ablation {identity_acc:.3f}")

# degree-preserving null (rewired topology, kernels kept)
null_accs = []
folds0 = make_folds(0)
for nr in range(5):
    rng = random.Random(gr.NULL_SEED_BASE + nr)
    msg = rewire_null(S, rng)
    accs = []
    for fi, masked in enumerate(folds0):
        _, curve = propagate(CFG, S, SEED_ROLE, SEED_W, masked=set(masked), eval_set=masked,
                             TKP=kern_cache[fi], msg=msg)
        accs.append(curve[-1])
    null_accs.append(float(np.mean(accs)))
null_acc = float(np.mean(null_accs))
print(f"degree-preserving null accuracy: {null_acc:.3f} "
      f"(reps {['%.2f' % a for a in null_accs]})")

# auto-promotion loop at the ratcheted threshold
cur_role, cur_w = dict(SEED_ROLE), dict(SEED_W)
rounds_log = []
F_final = None
for rnd in range(1, 30):
    F_final, _ = propagate(CFG, S, cur_role, cur_w)
    promos = []
    for s in SIGNS:
        if s in cur_role:
            continue
        p = F_final[NID[s]]
        if p.max() >= PROMOTE_P:
            promos.append((s, ROLES[int(p.argmax())], float(p.max())))
    for s, r, p in promos:
        cur_role[s] = r
        cur_w[s] = min(p, 0.9)
    rounds_log.append({"round": rnd, "promotions": len(promos),
                       "promoted": [{"sign": s, "role": r, "prob": round(p, 3)}
                                    for s, r, p in promos[:40]]})
    print(f"auto-loop round {rnd}: {len(promos)} promotions")
    if not promos:
        break
n_rounds = len(rounds_log)
total_promotions = sum(r["promotions"] for r in rounds_log)

final_role, final_prob = {}, {}
for s in SIGNS:
    p = F_final[NID[s]]
    final_role[s] = ROLES[int(p.argmax())]
    final_prob[s] = float(p.max())

def role_thresholded(s):
    return final_role[s] if final_prob[s] >= 0.5 else "UNRESOLVED"

prev_unlabeled = [s for s in SIGNS if s not in LEX and s not in SEED_ROLE]
gained = [s for s in prev_unlabeled if final_prob[s] >= PROMOTE_P]
print(f"previously-unlabeled signs: {len(prev_unlabeled)}; "
      f"graph-inferred roles at p>={PROMOTE_P}: {len(gained)} "
      f"(masked-recovery {masked_acc:.1%} vs null {null_acc:.1%})")

# ---------------------------------------------------------------- outputs
T_FIN = gr.estimate_T(CFG, cur_role, None)
K_FIN = gr.estimate_K(CFG, S, cur_role, None)
nbrs = defaultdict(list)
for e in edges:
    i, j = e["source"], e["target"]
    w = CFG["type_mult"][e["type"]] * e["weight"] / maxw[e["type"]]
    nbrs[i].append((j, e["type"], w, "fwd"))
    if i != j:
        nbrs[j].append((i, e["type"], w, "rev"))

def top_evidence(s, k=3):
    ri = R_IX[final_role[s]]
    contrib, seen = [], set()
    for j, t, w, d in nbrs.get(s, []):
        if (j, t) in seen:
            continue
        seen.add((j, t))
        Fj = F_final[NID[j]]
        if t in SYNTAG:
            msg = (Fj @ T_FIN.T)[ri] if d == "fwd" else (Fj @ T_FIN)[ri]
        elif t in COUPLED:
            msg = (Fj @ K_FIN[t].T)[ri]
        else:
            msg = Fj[ri]
        contrib.append((w * msg, j, t))
    contrib.sort(reverse=True)
    return "|".join(f"{j}({t},{c:.2f})" for c, j, t in contrib[:k])

lab_rows = []
for s in SIGNS:
    lab_rows.append({"sign": s, "inferred_role": role_thresholded(s),
                     "argmax_role": final_role[s], "prob": round(final_prob[s], 3),
                     "seed": s in SEED_ROLE,
                     "previously_unlabeled": s in prev_unlabeled,
                     "evidence": top_evidence(s)})
pd.DataFrame(lab_rows).sort_values("prob", ascending=False).to_csv(
    os.path.join(DEC, "round9_graph_labels.csv"), index=False, encoding="utf-8")

# readings v4
NUM_VAL = {}
for s in NUMERALS:
    if s in LEX:
        m = re.match(r"(\d+)", LEX[s][0])
        if m:
            NUM_VAL[s] = int(m.group(1))

def role_of(t):
    if final_prob.get(t, 0) >= 0.5:
        return final_role[t]
    return "UNK"

def role_tok(t):
    r = role_of(t)
    if r == "NUMERAL" and t in NUM_VAL:
        return f"NUMERAL({NUM_VAL[t]})"
    if r == "BLOCK-PART":
        return "BLOCK"
    return r

def gloss_tok(t):
    if t in LEX and LEX[t][0]:
        return LEX[t][0]
    r = role_of(t)
    return f"<{t}:{r}>" if r != "UNK" else f"<{t}>"

def grammar_check(rs):
    v = []
    if len(rs) >= 2 and rs[0] == "CLOSE":
        v.append("V1:CLOSE-initial")
    if len(rs) >= 3 and rs[-1] == "EMBLEM":
        v.append("V2:EMBLEM-final")
    for i in range(len(rs) - 1):
        if rs[i] == "COMMODITY" and rs[i + 1] == "NUMERAL":
            nxt = rs[i + 2] if i + 2 < len(rs) else None
            if nxt != "COMMODITY":
                v.append("V3:noun-num-order")
                break
    return v

v4_rows, anomalies = [], 0
for _, r in df.iterrows():
    seq = r["_seq"]
    rs = [role_of(t) for t in seq]
    viols = grammar_check(rs)
    open_rec = len(seq) >= 5 and rs[-1] != "CLOSE"
    if viols:
        anomalies += 1
    v4_rows.append({
        "Artifact_ID": r["Artifact_ID"], "Site": r["Find_Spot"], "Object_Type": r["Object_Type"],
        "Sequence_Reading_Order": " ".join(seq),
        "Role_Path": ">".join(role_tok(t) for t in seq),
        "Gloss_Reading": " . ".join(gloss_tok(t) for t in seq),
        "Grammar_OK": not viols, "Violations": ";".join(viols),
        "Open_Record": open_rec, "Twin_Frame": r["Artifact_ID"] in TWIN_FRAME_IDS,
    })
pd.DataFrame(v4_rows).to_csv(os.path.join(DEC, "readings_v4_graph.csv"),
                             index=False, encoding="utf-8")
print(f"readings_v4: {len(v4_rows)} texts, {anomalies} grammar anomalies, "
      f"{sum(1 for r in v4_rows if r['Open_Record'])} open records")

# knowledge_graph.json
def layout_xy(comm, rng):
    if comm < 0:
        cx, cy = 0.0, 0.0
    else:
        ang = 2 * math.pi * comm / max(1, comms["n_communities"])
        cx, cy = 420 * math.cos(ang), 420 * math.sin(ang)
    return round(cx + rng.uniform(-110, 110), 1), round(cy + rng.uniform(-110, 110), 1)

rng = random.Random(99)
out_nodes = []
for nd in nodes:
    nid = nd["id"]
    x, y = layout_xy(nd.get("community", -1), rng)
    on = {"id": nid, "label": nd["label"], "type": nd["type"], "grade": nd.get("grade", "I"),
          "freq": nd.get("freq", 0), "community": nd.get("community", -1), "x": x, "y": y}
    if nd["type"] == "sign":
        on["role"] = role_thresholded(nid)
        on["prob"] = round(final_prob[nid], 3)
        on["seed"] = nid in SEED_ROLE
        on["graph_inferred"] = nid in prev_unlabeled and final_prob[nid] >= PROMOTE_P
        on["pos_profile"] = nd["pos"]["profile"]
    if nd.get("phonography_watch"):
        on["phonography_watch"] = True
    out_nodes.append(on)

STRUCTURAL = {"BOND", "PARA", "IN-BLOCK", "FORMULA", "IN-CLASS", "IN-GROUP"}
struct = [e for e in edges if e["type"] in STRUCTURAL]
rest = sorted([e for e in edges if e["type"] not in STRUCTURAL],
              key=lambda e: -(CFG["type_mult"][e["type"]] * e["weight"] / maxw[e["type"]]))
out_links = (struct + rest)[:4000]
kg = {
    "meta": {
        "round": 9, "generated": "graph_refresh.py (ratcheted config)",
        "config_hash": CFG_HASH,
        "n_nodes": len(out_nodes), "n_links": len(out_links),
        "roles": ROLES,
        "honesty": (f"{len(gained)} previously-unlabeled signs carry GRAPH-INFERRED ROLES "
                    f"at p>={PROMOTE_P} (NOT decipherments); masked-recovery accuracy "
                    f"{masked_acc:.3f}+-{masked_std:.3f} vs degree-preserving null "
                    f"{null_acc:.3f} (positional-prior-only baseline {prior_only_acc:.3f}; "
                    f"chance {1/len(ROLES):.3f})"),
        "approved_relations_implemented": [r["type"] for r in gr.APPROVED["approved_relations"]
                                           if gr.gate_active(r["type"])],
        "ejected_relations": [r["type"] for r in gr.APPROVED["approved_relations"]
                              if not gr.gate_active(r["type"])],
        **({"paradigm_ejection": (
            f"PARADIGM voided by round-10 Test C (first curation ejection): the union-find "
            f"class partition was a transitivity artifact. PARA = {etype_counts.get('PARA', 0)} "
            f"pairwise frame-alternation links (w=0.9); CLASS nodes and IN-CLASS edges removed. "
            f"The pairwise alternation signal stands (54 pairs vs 9 token-bag null, z=12.5).")}
           if gr.PARADIGM_EJECTED else {}),
        "tab_phonography_watch": "TAB subgraph flagged (dAlt +0.90, underpowered); annotation only",
        "twin_frames": sorted(TWIN_FRAME_IDS),
        "board_reading": "Dholavira board = two records headed by emblem G820 (worked example, wiki INDEX)",
    },
    "nodes": out_nodes,
    "links": [{"source": e["source"], "target": e["target"], "type": e["type"],
               "weight": e["weight"]} for e in out_links],
}
json.dump(kg, open(os.path.join(WEB, "knowledge_graph.json"), "w", encoding="utf-8"),
          ensure_ascii=False)

curves = {
    "masked_validation": {
        "design": ("5 replicates x 5-fold, 20% of seeds masked per fold; accuracy = "
                   "argmax-role recovery; fold seeds differ from dev-time model selection"),
        "model": (f"log-domain excess-belief message passing under ratcheted config "
                  f"{CFG_HASH} (see decipherments/graph_config_best.json + "
                  f"graph_ratchet_ledger.jsonl); gains: syntagmatic x{CFG['fw_gain']}, "
                  f"coupled x{CFG['cp_gain']}, context x{CFG['cx_gain']} on TYPE_MULT weights"),
        "per_fold_final": [round(a, 4) for a in fold_acc],
        "mean_final_accuracy": round(masked_acc, 4),
        "std_final_accuracy": round(masked_std, 4),
        "mean_curve_per_iteration": [round(a, 4) for a in mean_curve],
        "fold_curves_rep0": [[round(a, 4) for a in c] for c in fold_curves],
    },
    "baselines": {
        "chance": round(1 / len(ROLES), 4),
        "majority_class": round(max(Counter(SEED_ROLE.values()).values()) / len(SEED_ROLE), 4),
        "positional_prior_only": round(prior_only_acc, 4),
        "identity_kernel_ablation": round(identity_acc, 4),
        "note": ("identity-kernel ablation = the naive 'neighbors share roles' reading; "
                 "it lands at the null because NEXT/BOND/CO-TEXT edges are syntagmatic "
                 "(they connect DIFFERENT roles), which is why edge types carry learned "
                 "coupling kernels instead"),
    },
    "null": {"model": ("degree-preserving rewiring per edge group (directed target swaps for "
                       "NEXT/FORMULA, double-edge swaps for BOND/PARA/CO-TEXT, sign-endpoint "
                       "permutation for context edges); kernels and prior kept — null isolates "
                       "graph topology; 5 rewiring replicates"),
             "per_rep": [round(a, 4) for a in null_accs], "mean_accuracy": round(null_acc, 4)},
    "auto_loop": {"rounds": rounds_log, "n_rounds": n_rounds,
                  "total_promotions": total_promotions,
                  "promotion_threshold": PROMOTE_P},
    "config": {"hash": CFG_HASH, "source": CFG_SRC},
}
json.dump(curves, open(os.path.join(WEB, "propagation_curves.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# wiki (top-100 signs) + INDEX.md with RATCHET block preserved
examples_of = defaultdict(list)
for r in sorted(v4_rows, key=lambda r: -len(r["Sequence_Reading_Order"])):
    for t in set(r["Sequence_Reading_Order"].split()):
        if len(examples_of[t]) < 3:
            examples_of[t].append(r)

top100 = sorted(SIGNS, key=lambda s: -freq[s])[:100]
by_type = defaultdict(lambda: defaultdict(list))
for e in edges:
    w = CFG["type_mult"][e["type"]] * e["weight"] / maxw[e["type"]]
    by_type[e["source"]][e["type"]].append((w, e["target"]))
    by_type[e["target"]][e["type"]].append((w, e["source"]))

for s in top100:
    nd = nodes[NID[s]]
    role, prob = role_thresholded(s), final_prob[s]
    status = "seed" if s in SEED_ROLE else ("graph-inferred" if prob >= PROMOTE_P else "tentative")
    lines = [f"# {s}" + (f" — {nd['gloss']}" if nd["gloss"] else ""), ""]
    lines.append(f"- **Functional role**: {role} (p={prob:.2f}, {status}) — graph-inferred "
                 "roles are NOT decipherments")
    lines.append(f"- **Gloss**: {nd['gloss'] or '(undeciphered)'} | grade **{nd['grade']}** "
                 f"(conf {nd['conf']})")
    lines.append(f"- **Frequency**: {freq[s]} | community {nd['community']} | "
                 f"position: {nd['pos']['profile']} "
                 f"(i={nd['pos']['p_initial']}, m={nd['pos']['p_medial']}, f={nd['pos']['p_final']})")
    lines.append("")
    lines.append("## Strongest neighbors")
    for et in ["BOND", "PARA", "NEXT", "FORMULA", "CO-TEXT", "IN-BLOCK", "IN-CLASS",
               "IN-GROUP", "AT-SITE", "ON-OBJECT"]:
        tops = sorted(by_type[s].get(et, []), reverse=True)[:3]
        if tops:
            links = ", ".join(f"[[{t}]]" if t.startswith("G") else f"`{t}`" for _, t in tops)
            lines.append(f"- **{et}**: {links}")
    lines.append("")
    lines.append("## Example texts")
    for ex in examples_of.get(s, [])[:3]:
        lines.append(f"- `{ex['Artifact_ID']}` ({ex['Site'] or '?'}, {ex['Object_Type']}): "
                     f"`{ex['Sequence_Reading_Order']}` -> {ex['Role_Path']}")
        lines.append(f"  - {ex['Gloss_Reading']}")
    with open(os.path.join(WIKI, f"{s}.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

idx = ["# Round-9 sign wiki (top 100 by frequency)", "",
       f"Compiled knowledge graph: {len(out_nodes)} nodes, {len(edges)} typed edges "
       f"({len(out_links)} exported). Roles are functional (round-8: non-phonographic leaning).",
       "",
       f"Rebuilt by `scripts/graph_refresh.py` under ratcheted config `{CFG_HASH}`.",
       "",
       f"**Honesty**: {len(gained)} previously-unlabeled signs gained *graph-inferred roles* "
       f"at p>={PROMOTE_P}. Masked-recovery accuracy {masked_acc:.1%} (degree-preserving null "
       f"{null_acc:.1%}). These are structural role inferences, not decipherments.",
       ""] + ([
       f"**Ejection (first exercised, round-10 Test C)**: the PARADIGM class partition in "
       f"`approved_findings.json` is VOIDED — P1–P6 were union-find transitivity artifacts "
       f"(P1: one 35-sign blob spanning all 7 roles). PARA edges are now the "
       f"{etype_counts.get('PARA', 0)} pairwise frame-alternation links only (w=0.9); the 6 "
       f"CLASS nodes and all IN-CLASS edges are removed. The pairwise alternation signal "
       f"itself stands (54 pairs vs 9 expected under the token-bag null, z=12.5) — the "
       f"transitive classes do not.",
       ""] if gr.PARADIGM_EJECTED else []) + [
       "**Worked example (approved)**: the Dholavira board reads as two records headed by "
       "the same emblem [[G820]] — the logographic reading passed 3 sub-predictions.",
       "",
       "**Watch-list**: TAB stratum uniquely shows positive dAlt (+0.90, underpowered) — "
       "phonography watch flag annotates the `OBJ:TAB` node; it does not alter propagation.",
       "",
       "| sign | gloss | role (p) | grade | freq |", "|---|---|---|---|---|"]
for s in top100:
    nd = nodes[NID[s]]
    idx.append(f"| [[{s}]] | {nd['gloss'] or '—'} | {role_thresholded(s)} ({final_prob[s]:.2f}) "
               f"| {nd['grade']} | {freq[s]} |")
index_body = "\n".join(idx) + "\n"
prev_index = PREV["wiki"].get("INDEX.md", "")
if RATCHET_BEGIN in prev_index and RATCHET_END in prev_index:
    block = prev_index[prev_index.index(RATCHET_BEGIN):
                       prev_index.index(RATCHET_END) + len(RATCHET_END)]
    index_body += "\n" + block + "\n"
with open(os.path.join(WIKI, "INDEX.md"), "w", encoding="utf-8") as fh:
    fh.write(index_body)

# atlas.json: merge graph roles into the per-sign atlas records
atlas_changes = 0
if PREV["atlas"] is not None:
    atlas = json.loads(json.dumps(PREV["atlas"]))  # deep copy
    for rec in atlas:
        s = rec.get("sign")
        if s in NID and s in final_role:
            new_vals = {"graph_role": role_thresholded(s),
                        "graph_prob": round(final_prob[s], 3),
                        "graph_seed": s in SEED_ROLE}
        else:
            new_vals = {"graph_role": "UNRESOLVED", "graph_prob": 0.0, "graph_seed": False}
        if any(rec.get(k) != v for k, v in new_vals.items()):
            atlas_changes += 1
        rec.update(new_vals)
    json.dump(atlas, open(os.path.join(WEB, "atlas.json"), "w", encoding="utf8"),
              ensure_ascii=False, indent=0)

# ---------------------------------------------------------------- banned scan
outputs = [os.path.join(WEB, "knowledge_graph.json"), os.path.join(WEB, "propagation_curves.json"),
           os.path.join(DEC, "round9_graph_labels.csv"), os.path.join(DEC, "readings_v4_graph.csv"),
           os.path.join(WIKI, "INDEX.md")] + [os.path.join(WIKI, f"{s}.md") for s in top100]
violations = []
for p in outputs:
    txt = open(p, encoding="utf-8").read().lower()
    for tok in BANNED_TOKENS:
        if tok in txt:
            violations.append((os.path.basename(p), tok))
if violations:
    raise SystemExit(f"BANNED TOKEN LEAK: {violations}")
print("banned-token scan: clean across", len(outputs), "output files")
for rec in (json.load(open(os.path.join(WEB, "atlas.json"), encoding="utf8"))
            if PREV["atlas"] is not None else []):
    if rec.get("graph_role") not in set(ROLES) | {"UNRESOLVED"}:
        raise SystemExit(f"atlas graph_role outside enum: {rec}")

# ---------------------------------------------------------------- diff report
def _diff():
    rep = {"nodes": {}, "links": {}, "labels": {}, "atlas": {}, "wiki": {}}
    if PREV["kg"] is not None:
        old_roles = {n["id"]: n.get("role") for n in PREV["kg"]["nodes"] if n.get("type") == "sign"}
        new_roles = {n["id"]: n.get("role") for n in out_nodes if n.get("type") == "sign"}
        changed = sorted(s for s in new_roles if s in old_roles and old_roles[s] != new_roles[s])
        added_n = sorted(set(n["id"] for n in out_nodes) - set(n["id"] for n in PREV["kg"]["nodes"]))
        removed_n = sorted(set(n["id"] for n in PREV["kg"]["nodes"]) - set(n["id"] for n in out_nodes))
        old_l = {(l["source"], l["target"], l["type"]) for l in PREV["kg"]["links"]}
        new_l = {(l["source"], l["target"], l["type"]) for l in kg["links"]}
        rep["nodes"] = {"before": len(PREV["kg"]["nodes"]), "after": len(out_nodes),
                        "added": len(added_n), "removed": len(removed_n)}
        rep["links"] = {"before": len(PREV["kg"]["links"]), "after": len(kg["links"]),
                        "added": len(new_l - old_l), "removed": len(old_l - new_l)}
        rep["labels"] = {"role_changes": len(changed),
                         "examples": [f"{s}: {old_roles[s]} -> {new_roles[s]}" for s in changed[:12]]}
    if PREV["labels"] is not None:
        old_map = dict(zip(PREV["labels"]["sign"], PREV["labels"]["inferred_role"]))
        chg = sum(1 for r in lab_rows if old_map.get(r["sign"], r["inferred_role"]) != r["inferred_role"])
        rep["labels"]["csv_role_changes"] = chg
    rep["atlas"] = {"records_with_graph_fields_changed": atlas_changes}
    wiki_chg = 0
    for fn in [f"{s}.md" for s in top100] + ["INDEX.md"]:
        new_txt = open(os.path.join(WIKI, fn), encoding="utf-8").read()
        if PREV["wiki"].get(fn) != new_txt:
            wiki_chg += 1
    rep["wiki"] = {"pages_changed": wiki_chg, "pages_total": len(top100) + 1}
    return rep

diff = _diff()
print("=== REFRESH DIFF (vs previous artifacts) ===")
print(json.dumps(diff, indent=1))
no_change = (diff.get("labels", {}).get("role_changes", 0) == 0
             and diff.get("labels", {}).get("csv_role_changes", 0) == 0
             and diff.get("links", {}).get("added", 1) == 0
             and diff.get("links", {}).get("removed", 1) == 0
             and diff.get("atlas", {}).get("records_with_graph_fields_changed", 1) == 0
             and diff.get("wiki", {}).get("pages_changed", 1) == 0)
print("refresh result:", "NO CHANGES (idempotent re-run)" if no_change else "artifacts updated")
print(json.dumps({"masked_acc": round(masked_acc, 4), "null_acc": round(null_acc, 4),
                  "prior_only": round(prior_only_acc, 4), "config_hash": CFG_HASH,
                  "promotions": total_promotions, "graph_inferred_prev_unlabeled": len(gained),
                  "nodes": len(out_nodes), "edges_total": len(edges),
                  "links_exported": len(out_links)}, indent=1))
