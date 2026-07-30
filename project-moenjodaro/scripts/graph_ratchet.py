"""GRAPH AUTORESEARCH — the ratchet loop pointed at the round-9 graph pipeline's
OWN configuration (edge-type weights, role-coupling kernel smoothing, positional-
prior strength, promotion threshold, PMI/count/lift cutoffs for NEXT/CO-TEXT).

Protocol (per docs/GRAPH_ENGINEERING_MASTER_PROMPT.md §2 ratchet rules):
  LOOP: propose ONE bounded mutation from a fixed operator menu (hypothesis logged)
    -> evaluate masked-recovery accuracy (5 replicates x 5-fold, 20% masked,
       FIXED eval fold seeds 200+rep — the canonical round-9 eval family, held
       apart from the dev-time model-selection seeds 100+rep)
    -> also evaluate the degree-preserving null (seeds 300+rep) and the null GAP
    -> KEEP iff mean accuracy improves by >0.5 pts AND the null gap does not shrink
    -> append EVERY trial to decipherments/graph_ratchet_ledger.jsonl (commit-DAG:
       trial id, parent config hash, mutation, hypothesis, score, kept/reverted)
  BUDGET: 40 trials or 25 minutes, then stop; best config ->
       decipherments/graph_config_best.json, plus a confirmation run on an
       UNTOUCHED fold-seed family (900+rep) that the selection never saw.

The pipeline here is a faithful parameterization of scripts/round9_knowledge_graph.py
(same corpus loader, same seeds, same message-passing math — vectorized). At the
default config it reproduces the round-9 numbers (masked 0.381, null 0.267).
graph_refresh.py imports this module to rebuild all outputs with the best config.

GATE-AWARE (v2 §3): approved_findings.json ejections are honored generically.
With PARADIGM ejected (round-10 Test C, first gate ejection), PARA edges are the
pairwise frame-alternation links only (round-7 method, NO union-find), the 6
CLASS nodes and all IN-CLASS edges are gone, and the PARA/IN-CLASS type_mult
knobs plus promotion_threshold are pruned from the operator menu as dead knobs.
Per-fold score vectors are persisted in every ledger record so paired tests
remain computable after the fact.

Usage:
  .venv/Scripts/python.exe scripts/graph_ratchet.py            # full session
  .venv/Scripts/python.exe scripts/graph_ratchet.py --trials 2 # short smoke run
"""
from __future__ import annotations
import argparse, hashlib, json, math, os, random, sys, time
from collections import Counter, defaultdict
from datetime import datetime, timezone

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEC = os.path.join(ROOT, "decipherments")
WEB = os.path.join(ROOT, "web", "public", "data")
WIKI = os.path.join(DEC, "wiki")
LEDGER_PATH = os.path.join(DEC, "graph_ratchet_ledger.jsonl")
BEST_PATH = os.path.join(DEC, "graph_config_best.json")

EVAL_FOLD_BASE = 200      # canonical eval family (round-9 reported number)
DEV_FOLD_BASE = 100       # dev-time model selection used these — NEVER used here
CONFIRM_FOLD_BASE = 900   # untouched confirmation family, scored ONCE on the final best
NULL_SEED_BASE = 300
EPS = 1e-9

# ---------------------------------------------------------------- LEX import
_gd_path = os.path.join(ROOT, "scripts", "generate_decipherments.py")
_src = open(_gd_path, encoding="utf-8").read()
_ns: dict = {"__file__": _gd_path}
exec(_src.split('df = pd.read_csv')[0], _ns)
toks, DECOMP, LEX = _ns["toks"], _ns["DECOMP"], dict(_ns["LEX"])

APPROVED = json.load(open(os.path.join(DEC, "approved_findings.json"), encoding="utf-8"))
LEX["G575"] = ("", "A8", 0)  # excluded-list enforcement: retracted gloss stripped

# ------------------------------------------------------------- curation gate
def gate_relation(rtype):
    for rel in APPROVED.get("approved_relations", []):
        if rel.get("type") == rtype:
            return rel
    return None

def gate_active(rtype):
    """A gate relation is honored only while it stands: weight > 0 and no
    EJECTED marker. Ejections are read generically — any relation the gate
    voids stops shaping the graph on the next rebuild (v2 rule 2/§3)."""
    rel = gate_relation(rtype)
    return rel is not None and "EJECTED" not in rel and float(rel.get("weight", 0.0)) > 0.0

PARADIGM_EJECTED = not gate_active("PARADIGM")

BANNED_TOKENS = [
    "aracan", "nalvar", "uzhavan", "villavan",
    "cargo-boat", "balance-pan", "fishhook",
    "asterism", "star/", "rebus",
    "gate", "checkpoint", "tariff", "fee",
    "signature", "certif", "corporation",
    "calendar",
]

ROLES = ["NUMERAL", "EMBLEM", "COMMODITY", "PERSON", "CLOSE", "LINK", "BLOCK-PART"]
R_IX = {r: i for i, r in enumerate(ROLES)}
R_N = len(ROLES)
CATS = ["INITIAL", "MEDIAL", "FINAL", "FLAT"]
SYNTAG = {"NEXT", "FORMULA"}
COUPLED = {"BOND", "PARA", "CO-TEXT"}

# ---------------------------------------------------------------- corpus
df = pd.read_csv(os.path.join(ROOT, "data", "processed", "harappan_corpus_working.csv"),
                 dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_raw"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_raw"].map(len) > 0]
df["_read"] = df.apply(lambda r: r["_raw"] if r["Reading_Direction"] == "L/R"
                       else list(reversed(r["_raw"])), axis=1)
df["_seq"] = df["_read"].map(lambda s: [x for t in s for x in DECOMP.get(t, [t])])

SITE_MAP = {"Mohenjo-daro": "MD", "Harappa": "HARAPPA", "Dholavira": "DHOLAVIRA",
            "Lothal": "LOTHAL", "Kalibangan": "KALIBANGAN"}
def obj_of(o):
    for p, lab in (("SEAL", "SEAL"), ("TAB", "TAB"), ("POT", "POT"), ("UC", "UC")):
        if o.startswith(p):
            return lab
    return None
df["_site"] = df["Find_Spot"].map(lambda s: SITE_MAP.get(s))
df["_obj"] = df["Object_Type"].map(obj_of)

texts = df["_seq"].tolist()
freq = Counter(t for seq in texts for t in seq)
SIGNS = sorted(freq)

# ---------------------------------------------------------------- layers
bonds = pd.read_csv(os.path.join(DEC, "bonded_pairs.csv"))
para = pd.read_csv(os.path.join(DEC, "paradigm_classes.csv"))  # used ONLY while PARADIGM stands

def _pairwise_alternation_links():
    """Round-7 frame-alternation pairs, re-derived inline from the corpus
    (scripts/round7_kober_grid.py steps 1-2 WITHOUT the union-find step).
    Round-10 Test C: the pairwise alternation SIGNAL stands (54 pairs vs 9
    token-bag null, z=12.5); the transitive CLASS PARTITION does not (P1 is a
    35-sign single-linkage blob). So when the gate ejects PARADIGM, PARA edges
    come from these pairwise links ONLY — no transitivity, no class nodes."""
    useq = [list(t) for t in dict.fromkeys(tuple(s) for s in texts) if len(t) >= 3]
    frames = defaultdict(set)
    for s in useq:
        for i in range(len(s)):
            frames[(len(s), i, tuple(s[:i]), tuple(s[i + 1:]))].add(s[i])
    pair_frames = Counter()
    for alts in frames.values():
        if len(alts) >= 2:
            alts = sorted(alts)
            for x in range(len(alts)):
                for y in range(x + 1, len(alts)):
                    pair_frames[(alts[x], alts[y])] += 1
    return {p: n for p, n in sorted(pair_frames.items()) if n >= 2}

PARA_PAIRS = _pairwise_alternation_links() if PARADIGM_EJECTED else None
intents = pd.read_csv(os.path.join(DEC, "round2_intents.csv"))
consts = pd.read_csv(os.path.join(DEC, "constellation_readings.csv"))
comms = json.load(open(os.path.join(ROOT, "data", "derived", "networks", "communities.json"),
                       encoding="utf-8"))
posdf = pd.read_csv(os.path.join(ROOT, "data", "derived", "sequence_stats", "positional_signs.csv"))

COMMUNITY = {}
for ci, members in enumerate(comms["communities"]):
    for s in members:
        COMMUNITY[s] = ci

FROZEN_BLOCKS = [["G255", "G435", "G690"], ["G001", "G840", "G001"],
                 ["G017", "G575"], ["G705", "G033", "G520"]]
APPROVED_BOND_PAIRS = {tuple(p) for rel in APPROVED["approved_relations"]
                       if rel["type"] == "BONDED_UNIT" for p in rel["pairs"]}
TWIN_FRAME_IDS = {aid for rel in APPROVED["approved_relations"] if rel["type"] == "TWIN_FRAMES"
                  for pair in rel["examples"] for aid in pair}
CRESCENTS = {"G798", "G890", "G892", "G893", "G900", "G904", "G905", "G906", "G908", "G909"}

# positional profile (identical to round 9)
POSPROF = {}
pos_counts = defaultdict(lambda: [0, 0, 0])
for seq in texts:
    if len(seq) == 1:
        pos_counts[seq[0]][0] += 1
        continue
    pos_counts[seq[0]][0] += 1
    pos_counts[seq[-1]][2] += 1
    for t in seq[1:-1]:
        pos_counts[t][1] += 1
for s in SIGNS:
    i, m, f = pos_counts[s]
    n = max(1, i + m + f)
    pi, pm, pf = i / n, m / n, f / n
    cat = "FLAT"
    if n >= 8:
        if pf >= 0.55: cat = "FINAL"
        elif pi >= 0.55: cat = "INITIAL"
        elif pm >= 0.6: cat = "MEDIAL"
    POSPROF[s] = {"p_initial": round(pi, 3), "p_medial": round(pm, 3),
                  "p_final": round(pf, 3), "profile": cat}
for _, r in posdf.iterrows():
    s = r["sign"]
    if s in POSPROF and bool(r["bh_significant"]):
        if r["final_enrichment"] >= 2: POSPROF[s]["profile"] = "FINAL"
        elif r["initial_enrichment"] >= 2: POSPROF[s]["profile"] = "INITIAL"

# ---------------------------------------------------------------- seeds
SEED_ROLE, SEED_W = {}, {}
def _seed(sign, role, w):
    if sign in SEED_ROLE and SEED_W[sign] >= w:
        return
    SEED_ROLE[sign], SEED_W[sign] = role, w

NUMERALS = (["G001", "G002", "G003", "G004", "G005", "G006", "G007"]
            + ["G031", "G032", "G033", "G034", "G035", "G036", "G041"]
            + ["G013", "G015", "G016", "G017", "G018", "G019"] + ["G055"])
E_SEEDS = {
    "NUMERAL": NUMERALS,
    "CLOSE": ["G740", "G741", "G742", "G760", "G400", "G520", "G390"],
    "EMBLEM": ["G817", "G820", "G861", "G920"],
    "COMMODITY": ["G220", "G240", "G235", "G233", "G231", "G219", "G242", "G243", "G803", "G806"],
    "PERSON": ["G090", "G100", "G140"],
}
for role, signs_ in E_SEEDS.items():
    for s in signs_:
        conf = LEX.get(s, ("", "", 0))[2]
        _seed(s, role, 1.0 if conf >= 70 else 0.6)
APPROVED_ROLE_MAP = {"COMMODITY": "COMMODITY", "VESSEL_COMMODITY": "COMMODITY",
                     "EMBLEM": "EMBLEM", "PERSON": "PERSON", "CLOSE": "CLOSE", "LINK": "LINK"}
for k, signs_ in APPROVED["approved_seed_labels"].items():
    if k.startswith("_"):
        continue
    for s in signs_:
        _seed(s, APPROVED_ROLE_MAP[k], 0.6)
for blk in FROZEN_BLOCKS:
    for s in blk:
        if s not in SEED_ROLE:
            _seed(s, "BLOCK-PART", 0.6)
SEED_ROLE = {s: r for s, r in SEED_ROLE.items() if s in freq}
SEED_W = {s: w for s, w in SEED_W.items() if s in SEED_ROLE}

# ---------------------------------------------------------------- nodes
nodes, NID = [], {}
def _add_node(nid, ntype, **attrs):
    NID[nid] = len(nodes)
    nodes.append({"id": nid, "type": ntype, **attrs})

for s in SIGNS:
    gloss, conf = ("", 0)
    if s in LEX:
        gloss, _, conf = LEX[s]
    grade = "E" if conf >= 70 else ("C" if (conf >= 40 or s in SEED_ROLE) else "I")
    _add_node(s, "sign", label=gloss or s, gloss=gloss, conf=conf, grade=grade,
              freq=freq[s], community=COMMUNITY.get(s, -1), pos=POSPROF[s])
BLOCK_IDS = []
for blk in FROZEN_BLOCKS:
    bid = "BLOCK:" + "-".join(blk)
    BLOCK_IDS.append((bid, blk))
    _add_node(bid, "block", label="[" + " ".join(blk) + "]", freq=0, community=-1, grade="C")
if not PARADIGM_EJECTED:  # gate ejection removes the class nodes entirely
    for _, r in para.iterrows():
        _add_node("CLASS:" + r["class"], "class", label=f"{r['class']} (anchor {r['anchor']})",
                  freq=0, community=-1, grade="C", members=r["members"].split())
INTENT_RENAME = {"GATE_FORMULA": "BLOCK_G017_G575_FORMULA"}
intents["Intent"] = intents["Intent"].str.lstrip("~").replace(INTENT_RENAME)
GOOD_INTENTS = [i for i in intents["Intent"].unique() if i != "UNCLASSIFIED"]
for it in GOOD_INTENTS:
    _add_node("INTENT:" + it, "group", label=it, freq=0, community=-1, grade="C")
for c in sorted(consts["Constellation"].unique()):
    _add_node("CONST:" + c, "group", label=f"constellation {c}", freq=0, community=-1, grade="C")
for site in ["MD", "HARAPPA", "DHOLAVIRA", "LOTHAL", "KALIBANGAN"]:
    _add_node("SITE:" + site, "site", label=site, freq=0, community=-1, grade="E")
for ob in ["SEAL", "TAB", "POT", "UC"]:
    _add_node("OBJ:" + ob, "object", label=ob, freq=0, community=-1, grade="E",
              phonography_watch=(ob == "TAB"))
N = len(nodes)

# ---------------------------------------------------------------- static edge inputs
big = Counter()
for seq in texts:
    for a, b in zip(seq, seq[1:]):
        big[(a, b)] += 1
tot_big = sum(big.values())
uni, uni2 = Counter(), Counter()
for (a, b), c in big.items():
    uni[a] += c
    uni2[b] += c

if PARADIGM_EJECTED:
    # CONCORD (still gate-approved, w=0.8) conditioned NEXT->CLOSE edges on the
    # paradigm class of the preceding sign. With the class partition voided,
    # the conditioning set falls back to each sign's PAIRWISE alternation
    # neighborhood ({sign} + directly linked partners) — local, no transitive
    # closure, so the P1 blob can never re-form through this path.
    _partners = defaultdict(set)
    for (a, b) in PARA_PAIRS:
        _partners[a].add(b)
        _partners[b].add(a)
    CLASS_OF = {s: s for s in _partners}
    CLASS_MEMBERS = {s: sorted({s} | _partners[s]) for s in _partners}
else:
    CLASS_OF = {}
    for _, r in para.iterrows():
        for m in r["members"].split():
            CLASS_OF[m] = r["class"]
    CLASS_MEMBERS = {r["class"]: r["members"].split() for _, r in para.iterrows()}
CLOSE_SEEDS = {s for s, r in SEED_ROLE.items() if r == "CLOSE"}

def _pmi(a, b, c):
    return math.log2((c / tot_big) / ((uni[a] / tot_big) * (uni2[b] / tot_big)))

co, docf = Counter(), Counter()
for seq in texts:
    us = sorted(set(seq))
    for s in us:
        docf[s] += 1
    for i in range(len(us)):
        for j in range(i + 1, len(us)):
            co[(us[i], us[j])] += 1
nT = len(texts)

def _mk_edge(a, b, etype, w, **ann):
    if a in NID and b in NID and w > 0:
        return {"source": a, "target": b, "type": etype, "weight": round(float(w), 4), **ann}
    return None

def _static_mid():
    """FORMULA + BOND + PARA/IN-CLASS + IN-BLOCK — config-independent."""
    out = []
    for cr in sorted(CRESCENTS):
        if big.get((cr, "G740"), 0) >= 1:
            e = _mk_edge(cr, "G740", "FORMULA", 1.0, count=big[(cr, "G740")], approved=True)
            if e: out.append(e)
    for _, r in bonds.iterrows():
        a, b = r["pair"].split("+")
        w = 0.9 if (a, b) in APPROVED_BOND_PAIRS else 0.7
        e = _mk_edge(a, b, "BOND", w, count=int(r["n"]), fixity=float(r["fixity"]))
        if e: out.append(e)
    if PARADIGM_EJECTED:
        # PARA = pairwise frame-alternation links ONLY, at the gate-independent
        # evidence weight 0.9, between the actual linked pairs. No anchor stars,
        # no union-find classes, no IN-CLASS edges.
        for (a, b), nfr in PARA_PAIRS.items():
            e = _mk_edge(a, b, "PARA", 0.9, frames=int(nfr), pairwise=True)
            if e: out.append(e)
    else:
        for _, r in para.iterrows():
            ms = [m for m in r["members"].split() if m in NID]
            anchor = r["anchor"]
            for m in ms:
                if m != anchor:
                    e = _mk_edge(anchor, m, "PARA", 0.9, cls=r["class"])
                    if e: out.append(e)
                e = _mk_edge(m, "CLASS:" + r["class"], "IN-CLASS", 1.0)
                if e: out.append(e)
    for bid, blk in BLOCK_IDS:
        for s in sorted(set(blk)):
            e = _mk_edge(s, bid, "IN-BLOCK", 0.9)
            if e: out.append(e)
    return out

def _static_post():
    """AT-SITE / ON-OBJECT (+ approved GENRE_LINK) + IN-GROUP — config-independent."""
    out = []
    def context_edges(col, prefix, etype):
        sub = df[df[col].notna()]
        cnt = defaultdict(Counter)
        for _, r in sub.iterrows():
            for t in set(r["_seq"]):
                cnt[t][r[col]] += 1
        cats = sorted({c for v in cnt.values() for c in v})
        col_tot = Counter()
        for v in cnt.values():
            col_tot.update(v)
        grand = sum(col_tot.values())
        for s in sorted(cnt):
            v = cnt[s]
            row_tot = sum(v.values())
            for cat in cats:
                o = v.get(cat, 0)
                e_ = row_tot * col_tot[cat] / grand
                if e_ > 0 and o >= 3:
                    resid = (o - e_) / math.sqrt(e_)
                    if resid > 2:
                        e = _mk_edge(s, prefix + cat, etype, min(resid, 5.0), obs=o)
                        if e: out.append(e)
    context_edges("_site", "SITE:", "AT-SITE")
    context_edges("_obj", "OBJ:", "ON-OBJECT")
    if not any(e for e in out if e["source"] == "G400" and e["target"] == "OBJ:TAB"):
        e = _mk_edge("G400", "OBJ:TAB", "ON-OBJECT", 4.0, approved=True)
        if e: out.append(e)
    for e in out:
        if e["source"] == "G400" and e["target"] == "OBJ:TAB":
            e["approved"] = True
    for c, g in consts.groupby("Constellation"):
        ms = {s for sig in g["Signs"] for s in sig.split("+")}
        for s in sorted(ms):
            e = _mk_edge(s, "CONST:" + c, "IN-GROUP", 1.0)
            if e: out.append(e)
    idf = df.merge(intents, on="Artifact_ID", how="left")
    icnt = defaultdict(Counter)
    for _, r in idf.iterrows():
        it = r["Intent"]
        if isinstance(it, str) and it in GOOD_INTENTS:
            for t in set(r["_seq"]):
                icnt[t][it] += 1
    itot = Counter()
    for v in icnt.values():
        itot.update(v)
    grand_i = sum(itot.values())
    for s in sorted(icnt):
        v = icnt[s]
        row_tot = sum(v.values())
        for it, o in v.items():
            e_ = row_tot * itot[it] / grand_i
            if e_ > 0 and o >= 5:
                resid = (o - e_) / math.sqrt(e_)
                if resid > 2:
                    e = _mk_edge(s, "INTENT:" + it, "IN-GROUP", min(resid, 5.0), obs=o)
                    if e: out.append(e)
    return out

STATIC_MID = _static_mid()
STATIC_POST = _static_post()

# ---------------------------------------------------------------- config
def default_config():
    return {
        "type_mult": {"BOND": 1.0, "PARA": 0.9, "NEXT": 0.4, "FORMULA": 0.4, "CO-TEXT": 0.2,
                      "AT-SITE": 0.1, "ON-OBJECT": 0.1, "IN-CLASS": 0.1, "IN-GROUP": 0.1,
                      "IN-BLOCK": 0.1},
        "fw_gain": 4.0, "cp_gain": 1.0, "cx_gain": 1.0,
        "kernel_alpha": 0.5,        # Laplace smoothing of T and per-type K kernels
        "prior_alpha": 0.5,         # Laplace smoothing of the positional prior
        "prior_strength": 1.0,      # exponent (temperature) on the positional prior
        "damp": 0.6,
        "next_min_count": 3, "next_min_pmi": 0.0,
        "cotext_min_count": 5, "cotext_min_lift": 2.0,
        "promotion_threshold": 0.85,  # auto-loop promotion cutoff (post-validation stage)
    }

def cfg_hash(cfg):
    return hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:12]

# ---------------------------------------------------------------- edge build
def build_edges(cfg):
    edges = []
    for (a, b) in sorted(big):
        c = big[(a, b)]
        if c < cfg["next_min_count"]:
            continue
        w = _pmi(a, b, c)
        if w <= cfg["next_min_pmi"]:
            continue
        ann = {}
        if b in CLOSE_SEEDS and a in CLASS_OF:
            cls = CLASS_OF[a]
            cc = sum(big.get((m, b), 0) for m in CLASS_MEMBERS[cls])
            ca = sum(uni.get(m, 0) for m in CLASS_MEMBERS[cls])
            if cc > 0 and ca > 0:
                class_pmi = math.log2((cc / tot_big) / ((ca / tot_big) * (uni2[b] / tot_big)))
                w = max(0.05, 0.8 * class_pmi + 0.2 * w)
                ann["concord"] = True
        e = _mk_edge(a, b, "NEXT", w, count=c, **ann)
        if e: edges.append(e)
    edges.extend(STATIC_MID)
    for (a, b) in sorted(co):
        c = co[(a, b)]
        if c < cfg["cotext_min_count"]:
            continue
        lift = (c / nT) / ((docf[a] / nT) * (docf[b] / nT))
        if lift >= cfg["cotext_min_lift"]:
            e = _mk_edge(a, b, "CO-TEXT", math.log2(lift), count=c, lift=round(lift, 2))
            if e: edges.append(e)
    edges.extend(STATIC_POST)
    return edges

def prep_structures(cfg):
    """Edges + normalized-weight message arrays for the propagation."""
    edges = build_edges(cfg)
    etypes = Counter(e["type"] for e in edges)
    maxw = {t: max(e["weight"] for e in edges if e["type"] == t) for t in etypes}
    def wn(e):
        return cfg["type_mult"][e["type"]] * e["weight"] / maxw[e["type"]]
    fw = [(NID[e["source"]], NID[e["target"]], wn(e), e) for e in edges if e["type"] in SYNTAG]
    cp = [(NID[e["source"]], NID[e["target"]], wn(e), e) for e in edges if e["type"] in COUPLED]
    cx = [(NID[e["source"]], NID[e["target"]], wn(e), e) for e in edges
          if e["type"] not in SYNTAG | COUPLED]
    S = {"edges": edges, "maxw": maxw, "etypes": dict(etypes),
         "fw": fw, "cp": cp, "cx": cx,
         "msg": _msg_arrays(fw, cp, cx)}
    return S

def _msg_arrays(fw, cp, cx):
    FI = np.array([i for i, j, w, e in fw], dtype=np.int64)
    FJ = np.array([j for i, j, w, e in fw], dtype=np.int64)
    FW = np.array([w for i, j, w, e in fw], dtype=np.float64)
    cp_arr = {}
    for t in COUPLED:
        rows = [(i, j, w) for i, j, w, e in cp if e["type"] == t]
        cp_arr[t] = (np.array([r[0] for r in rows], dtype=np.int64),
                     np.array([r[1] for r in rows], dtype=np.int64),
                     np.array([r[2] for r in rows], dtype=np.float64))
    A_cx = np.zeros((N, N))
    for i, j, w, e in cx:
        A_cx[i, j] += w
        A_cx[j, i] += w
    return {"fw": (FI, FJ, FW), "cp": cp_arr, "A_cx": A_cx}

# ---------------------------------------------------------------- kernels & prior
def estimate_T(cfg, seed_role, masked):
    """Role-transition kernel from raw corpus bigrams between unmasked seeds.
    Corpus-derived: null runs keep it (the null isolates graph TOPOLOGY)."""
    C = np.full((R_N, R_N), cfg["kernel_alpha"])
    for (a, b), cnt in big.items():
        if a in seed_role and b in seed_role and not (masked and (a in masked or b in masked)):
            C[R_IX[seed_role[a]], R_IX[seed_role[b]]] += cnt
    return C / C.sum(axis=1, keepdims=True)

def estimate_K(cfg, S, seed_role, masked):
    """Per-type symmetric role-coupling kernels from seed pairs on ORIGINAL edges."""
    K = {}
    for t in COUPLED:
        C = np.full((R_N, R_N), cfg["kernel_alpha"])
        for i, j, w, e in S["cp"]:
            if e["type"] != t:
                continue
            a, b = e["source"], e["target"]
            if a in seed_role and b in seed_role and not (masked and (a in masked or b in masked)):
                cnt = e.get("count", 1)
                C[R_IX[seed_role[a]], R_IX[seed_role[b]]] += cnt
                C[R_IX[seed_role[b]], R_IX[seed_role[a]]] += cnt
        K[t] = C / C.sum(axis=1, keepdims=True)
    return K

def estimate_prior(cfg, seed_role, masked):
    """P(role | positional profile) from unmasked seeds, sharpened by prior_strength."""
    C = np.full((len(CATS), R_N), cfg["prior_alpha"])
    for s, r in seed_role.items():
        if masked and s in masked:
            continue
        C[CATS.index(POSPROF[s]["profile"]), R_IX[r]] += 1
    C = C / C.sum(axis=1, keepdims=True)
    if cfg["prior_strength"] != 1.0:
        C = C ** cfg["prior_strength"]
        C = C / C.sum(axis=1, keepdims=True)
    P0 = np.full((N, R_N), 1.0 / R_N)
    for s in SIGNS:
        P0[NID[s]] = C[CATS.index(POSPROF[s]["profile"])]
    return P0

def kernels(cfg, S, seed_role, masked, identity_kernels=False, use_prior=True):
    if identity_kernels:
        T = np.eye(R_N) * 0.9 + np.full((R_N, R_N), 0.1 / R_N)
        K = {t: T.copy() for t in COUPLED}
    else:
        T = estimate_T(cfg, seed_role, masked)
        K = estimate_K(cfg, S, seed_role, masked)
    P0 = estimate_prior(cfg, seed_role, masked) if use_prior else np.full((N, R_N), 1.0 / R_N)
    return T, K, P0

# ---------------------------------------------------------------- propagation
def propagate(cfg, S, seed_role, seed_w, masked=None, eval_set=None, TKP=None, msg=None,
              identity_kernels=False, use_prior=True, max_iter=60, tol=1e-4):
    """Log-domain excess-belief message passing (vectorized round-9 math).
    msg: message arrays to pass over (defaults to S['msg']; nulls pass rewired arrays
    while kernels stay estimated from the ORIGINAL edges)."""
    m = msg if msg is not None else S["msg"]
    if TKP is None:
        TKP = kernels(cfg, S, seed_role, masked, identity_kernels, use_prior)
    T, K, P0 = TKP
    Y = np.zeros((N, R_N))
    c = np.zeros((N, 1))
    for s, r in seed_role.items():
        if masked and s in masked:
            continue
        Y[NID[s], R_IX[r]] = 1.0
        c[NID[s], 0] = seed_w[s]
    F = (1 - c) * P0 + c * Y
    F = F / F.sum(1, keepdims=True)
    logP0 = np.log(P0 + EPS)
    FI, FJ, FW = m["fw"]
    fwg, cpg, cxg, damp = cfg["fw_gain"], cfg["cp_gain"], cfg["cx_gain"], cfg["damp"]
    PT_f = np.log(P0 @ T.T + EPS)   # prior side of syntagmatic messages (constant)
    PT_r = np.log(P0 @ T + EPS)
    PK = {t: (np.log(P0 @ K[t].T + EPS), np.log(P0 @ K[t] + EPS)) for t in COUPLED}
    curve = []
    for _ in range(max_iter):
        L = cxg * (m["A_cx"] @ (np.log(F + EPS) - logP0))
        if len(FI):
            Xf = np.log(F @ T.T + EPS) - PT_f
            Xr = np.log(F @ T + EPS) - PT_r
            np.add.at(L, FI, fwg * FW[:, None] * Xf[FJ])
            np.add.at(L, FJ, fwg * FW[:, None] * Xr[FI])
        for t, (CI, CJ, CW) in m["cp"].items():
            if not len(CI):
                continue
            Kt = K[t]
            Xf = np.log(F @ Kt.T + EPS) - PK[t][0]
            Xr = np.log(F @ Kt + EPS) - PK[t][1]
            np.add.at(L, CI, cpg * CW[:, None] * Xf[CJ])
            np.add.at(L, CJ, cpg * CW[:, None] * Xr[CI])
        L = L + logP0
        L = L - L.max(1, keepdims=True)
        M = np.exp(L)
        M = M / M.sum(1, keepdims=True)
        M = damp * M + (1 - damp) * F
        F_new = (1 - c) * M + c * Y
        delta = np.abs(F_new - F).max()
        F = F_new
        if eval_set:
            hit = sum(1 for s in eval_set if ROLES[int(F[NID[s]].argmax())] == seed_role[s])
            curve.append(hit / len(eval_set))
        if delta < tol:
            break
    return F, curve

# ---------------------------------------------------------------- null model
def rewire_null(S, rng):
    """Degree-preserving rewiring per edge group (round-9 procedure). Returns
    message arrays only — kernels/prior are computed from the original edges."""
    fw2 = [[i, j, w] for i, j, w, e in S["fw"]]
    for _ in range(10 * len(fw2)):
        e1, e2 = rng.randrange(len(fw2)), rng.randrange(len(fw2))
        if e1 == e2:
            continue
        if fw2[e1][0] != fw2[e2][1] and fw2[e2][0] != fw2[e1][1]:
            fw2[e1][1], fw2[e2][1] = fw2[e2][1], fw2[e1][1]
    cp2 = [[i, j, w, e["type"]] for i, j, w, e in S["cp"]]
    for _ in range(10 * len(cp2)):
        e1, e2 = rng.randrange(len(cp2)), rng.randrange(len(cp2))
        a, b = cp2[e1][0], cp2[e1][1]
        cc, dd = cp2[e2][0], cp2[e2][1]
        if len({a, b, cc, dd}) == 4:
            cp2[e1][1], cp2[e2][1] = dd, b
    cx2 = [[i, j, w] for i, j, w, e in S["cx"]]
    sign_idx = [NID[s] for s in SIGNS]
    for e in cx2:
        e[0] = rng.choice(sign_idx)
    FI = np.array([r[0] for r in fw2], dtype=np.int64)
    FJ = np.array([r[1] for r in fw2], dtype=np.int64)
    FW = np.array([r[2] for r in fw2], dtype=np.float64)
    cp_arr = {}
    for t in COUPLED:
        rows = [r for r in cp2 if r[3] == t]
        cp_arr[t] = (np.array([r[0] for r in rows], dtype=np.int64),
                     np.array([r[1] for r in rows], dtype=np.int64),
                     np.array([r[2] for r in rows], dtype=np.float64))
    A2 = np.zeros((N, N))
    for i, j, w in cx2:
        A2[i, j] += w
        A2[j, i] += w
    return {"fw": (FI, FJ, FW), "cp": cp_arr, "A_cx": A2}

# ---------------------------------------------------------------- evaluation
def make_folds(rep, base=EVAL_FOLD_BASE):
    sl = sorted(SEED_ROLE)
    random.Random(base + rep).shuffle(sl)
    return [sl[i::5] for i in range(5)]

def evaluate(cfg, S, fold_base=EVAL_FOLD_BASE, n_reps=5, null_reps=5, with_null=True):
    """Masked recovery on the FIXED eval protocol + degree-preserving null gap."""
    accs, prior_hits = [], []
    kern_cache = {}
    for rep in range(n_reps):
        for fi, masked in enumerate(make_folds(rep, fold_base)):
            mset = set(masked)
            TKP = kernels(cfg, S, SEED_ROLE, mset)
            if rep == 0:
                kern_cache[fi] = TKP
            _, curve = propagate(cfg, S, SEED_ROLE, SEED_W, masked=mset, eval_set=masked, TKP=TKP)
            accs.append(curve[-1])
            P0 = TKP[2]
            prior_hits.append(np.mean([ROLES[int(P0[NID[s]].argmax())] == SEED_ROLE[s]
                                       for s in masked]))
    out = {"masked_acc": float(np.mean(accs)), "masked_std": float(np.std(accs)),
           "prior_only": float(np.mean(prior_hits)), "per_fold": [round(a, 4) for a in accs]}
    if with_null:
        folds0 = make_folds(0, fold_base)
        null_means = []
        for nr in range(null_reps):
            rng = random.Random(NULL_SEED_BASE + nr)
            msg = rewire_null(S, rng)
            a = []
            for fi, masked in enumerate(folds0):
                _, curve = propagate(cfg, S, SEED_ROLE, SEED_W, masked=set(masked),
                                     eval_set=masked, TKP=kern_cache[fi], msg=msg)
                a.append(curve[-1])
            null_means.append(float(np.mean(a)))
        out["null_acc"] = float(np.mean(null_means))
        out["null_per_rep"] = [round(a, 4) for a in null_means]
        out["null_gap"] = out["masked_acc"] - out["null_acc"]
    return out

# ---------------------------------------------------------------- operator menu
TM_FACTORS = [0.5, 0.7, 1.5, 2.0]
GAIN_FACTORS = [0.5, 0.7, 1.5, 2.0]
ALPHA_MENU = [0.1, 0.25, 0.5, 1.0, 2.0]
PRIOR_STRENGTH_MENU = [0.5, 0.75, 1.0, 1.25, 1.5, 2.0]
DAMP_MENU = [0.4, 0.5, 0.6, 0.7, 0.8]
NEXT_COUNT_MENU = [2, 3, 4, 5]
NEXT_PMI_MENU = [0.0, 0.25, 0.5]
COTEXT_COUNT_MENU = [3, 4, 5, 6, 8]
COTEXT_LIFT_MENU = [1.5, 2.0, 2.5, 3.0]
PROMOTE_MENU = [0.75, 0.80, 0.85, 0.90]

TYPE_NOTE = {
    "NEXT": "directed bigram edges (bulk of the graph, weakest evidence tier)",
    "CO-TEXT": "document co-occurrence edges (weakest tier, high volume)",
    "BOND": "24 audited high-fixity bonds (strongest tier)",
    "PARA": "paradigm co-class edges (Kober grid)",
    "FORMULA": "approved crescent-then-jar formula edges",
    "AT-SITE": "site-enrichment context relays",
    "ON-OBJECT": "object-type context relays",
    "IN-CLASS": "class-membership relays",
    "IN-GROUP": "constellation/intent relays",
    "IN-BLOCK": "frozen-block membership relays",
}

# DEAD KNOBS pruned from the operator menu (v2 §2: mutations provably
# score-identical, or obsoleted by a gate ejection, leave the menu):
#  - type_mult.PARA: the class-weight knob was the session's one falsely-kept
#    mutation (trial 2, reverted by the confirmation guard); after the PARADIGM
#    ejection PARA edges carry the fixed gate-independent evidence weight and
#    the knob is retired from mutation.
#  - type_mult.IN-CLASS: zero IN-CLASS edges exist post-ejection -> provably
#    score-identical.
#  - promotion_threshold: post-validation stage only; provably invisible to
#    masked recovery (ledger trial 14: delta_acc 0.0000 exactly).
DEAD_KNOBS = ({"PARA", "IN-CLASS"} if PARADIGM_EJECTED else set())

def propose(cfg, rng, tried):
    """ONE bounded mutation from the fixed menu; returns (new_cfg, mutation, hypothesis)."""
    ops = (["type_mult"] * 30 + ["gain"] * 12 + ["kernel_alpha"] * 8 + ["prior_alpha"] * 6 +
           ["prior_strength"] * 8 + ["damp"] * 6 + ["next_cutoff"] * 8 +
           ["cotext_cutoff"] * 8)  # promotion_threshold pruned (dead knob, see above)
    for _ in range(300):
        op = rng.choice(ops)
        new = json.loads(json.dumps(cfg))
        if op == "type_mult":
            t = rng.choice([k for k in sorted(cfg["type_mult"]) if k not in DEAD_KNOBS])
            f = rng.choice(TM_FACTORS)
            old = cfg["type_mult"][t]
            val = round(min(2.0, max(0.02, old * f)), 4)
            if val == old:
                continue
            new["type_mult"][t] = val
            direction = "Up" if val > old else "Down"
            hyp = (f"{direction}-weight {t} edges ({TYPE_NOTE[t]}) {old}->{val}: recovery gains "
                   f"iff their learned role-coupling carries signal beyond the positional prior"
                   if val > old else
                   f"{direction}-weight {t} edges ({TYPE_NOTE[t]}) {old}->{val}: recovery gains "
                   f"iff these edges mostly relay prior echo/noise into the message pool")
            mut = {"operator": "scale_type_mult", "param": f"type_mult.{t}", "old": old, "new": val}
        elif op == "gain":
            which = rng.choice(["fw_gain", "cp_gain", "cx_gain"])
            f = rng.choice(GAIN_FACTORS)
            old = cfg[which]
            val = round(min(12.0, max(0.05, old * f)), 4)
            if val == old:
                continue
            new[which] = val
            fam = {"fw_gain": "syntagmatic (NEXT/FORMULA via transition kernel T)",
                   "cp_gain": "coupled (BOND/PARA/CO-TEXT via learned kernels K)",
                   "cx_gain": "context relay (site/object/group adjacency)"}[which]
            hyp = (f"Set {which} {old}->{val}: rebalance the {fam} message family against the "
                   f"positional prior; expect a gain iff that family is currently "
                   f"{'under' if val > old else 'over'}-trusted")
            mut = {"operator": "scale_gain", "param": which, "old": old, "new": val}
        elif op == "kernel_alpha":
            val = rng.choice([v for v in ALPHA_MENU if v != cfg["kernel_alpha"]])
            old = cfg["kernel_alpha"]
            new["kernel_alpha"] = val
            hyp = (f"Kernel Laplace alpha {old}->{val}: with 71 seeds the T/K role-coupling "
                   f"estimates are thin; {'sharper kernels exploit real couplings' if val < old else 'heavier smoothing damps overfit rare role-pairs'}")
            mut = {"operator": "set_kernel_alpha", "param": "kernel_alpha", "old": old, "new": val}
        elif op == "prior_alpha":
            val = rng.choice([v for v in ALPHA_MENU if v != cfg["prior_alpha"]])
            old = cfg["prior_alpha"]
            new["prior_alpha"] = val
            hyp = (f"Positional-prior Laplace alpha {old}->{val}: "
                   f"{'sharper' if val < old else 'flatter'} per-position role estimates from "
                   f"the same 71 seeds")
            mut = {"operator": "set_prior_alpha", "param": "prior_alpha", "old": old, "new": val}
        elif op == "prior_strength":
            val = rng.choice([v for v in PRIOR_STRENGTH_MENU if v != cfg["prior_strength"]])
            old = cfg["prior_strength"]
            new["prior_strength"] = val
            hyp = (f"Prior strength (exponent) {old}->{val}: "
                   f"{'sharpen the positional anchor (graph must beat a stronger prior-only signal)' if val > old else 'flatten the anchor so graph messages carry more of the decision'}")
            mut = {"operator": "set_prior_strength", "param": "prior_strength", "old": old, "new": val}
        elif op == "damp":
            val = rng.choice([v for v in DAMP_MENU if v != cfg["damp"]])
            old = cfg["damp"]
            new["damp"] = val
            hyp = (f"Damping {old}->{val}: {'faster belief commitment' if val > old else 'more conservative mixing'} "
                   f"in the fixed-point iteration; affects which basins the propagation settles in")
            mut = {"operator": "set_damp", "param": "damp", "old": old, "new": val}
        elif op == "next_cutoff":
            if rng.random() < 0.5:
                val = rng.choice([v for v in NEXT_COUNT_MENU if v != cfg["next_min_count"]])
                old = cfg["next_min_count"]
                new["next_min_count"] = val
                hyp = (f"NEXT admission count {old}->{val}: "
                       f"{'admit rarer bigrams (more edges, more noise)' if val < old else 'restrict to better-attested bigrams (fewer, cleaner edges)'}")
                mut = {"operator": "set_next_cutoff", "param": "next_min_count", "old": old, "new": val}
            else:
                val = rng.choice([v for v in NEXT_PMI_MENU if v != cfg["next_min_pmi"]])
                old = cfg["next_min_pmi"]
                new["next_min_pmi"] = val
                hyp = (f"NEXT PMI floor {old}->{val}: drop weak-association bigram edges; "
                       f"gain iff low-PMI NEXT edges are net noise carriers")
                mut = {"operator": "set_next_cutoff", "param": "next_min_pmi", "old": old, "new": val}
        elif op == "cotext_cutoff":
            if rng.random() < 0.5:
                val = rng.choice([v for v in COTEXT_COUNT_MENU if v != cfg["cotext_min_count"]])
                old = cfg["cotext_min_count"]
                new["cotext_min_count"] = val
                hyp = (f"CO-TEXT admission count {old}->{val}: "
                       f"{'admit rarer co-occurrences' if val < old else 'restrict to better-attested co-occurrences'}")
                mut = {"operator": "set_cotext_cutoff", "param": "cotext_min_count", "old": old, "new": val}
            else:
                val = rng.choice([v for v in COTEXT_LIFT_MENU if v != cfg["cotext_min_lift"]])
                old = cfg["cotext_min_lift"]
                new["cotext_min_lift"] = val
                hyp = (f"CO-TEXT lift floor {old}->{val}: "
                       f"{'admit weaker associations' if val < old else 'keep only stronger associations'}")
                mut = {"operator": "set_cotext_cutoff", "param": "cotext_min_lift", "old": old, "new": val}
        elif op == "promotion_threshold":  # pruned from ops (dead knob); kept for explicit re-add
            val = rng.choice([v for v in PROMOTE_MENU if v != cfg["promotion_threshold"]])
            old = cfg["promotion_threshold"]
            new["promotion_threshold"] = val
            hyp = (f"Promotion threshold {old}->{val}: post-validation auto-loop stage only — "
                   f"expected NO effect on masked recovery (kept only if the metric moves, "
                   f"so this should be reverted; menu completeness trial)")
            mut = {"operator": "set_promotion_threshold", "param": "promotion_threshold",
                   "old": old, "new": val}
        if cfg_hash(new) in tried:
            continue
        return new, mut, hyp
    return None

# ---------------------------------------------------------------- session
def append_ledger(rec):
    with open(LEDGER_PATH, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

def run_session(max_trials=40, budget_s=1500, seed=4242):
    session = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    rng = random.Random(seed)

    best_cfg = default_config()
    best_hash = cfg_hash(best_cfg)
    S = prep_structures(best_cfg)
    print(f"[session {session}] baseline edges: {S['etypes']}")
    t1 = time.time()
    best = evaluate(best_cfg, S)
    print(f"[trial 0/BASELINE] acc={best['masked_acc']:.4f}±{best['masked_std']:.4f} "
          f"null={best['null_acc']:.4f} gap={best['null_gap']:.4f} "
          f"prior_only={best['prior_only']:.4f} ({time.time()-t1:.1f}s)")
    append_ledger({
        "trial": 0, "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "session": session, "parent_hash": None, "config_hash": best_hash,
        "mutation": {"operator": "BASELINE", "param": None, "old": None, "new": None},
        "hypothesis": "Round-9 shipped configuration re-evaluated under the fixed protocol "
                      "(eval fold seeds 200+rep, null seeds 300+rep).",
        "score": {k: best[k] for k in ("masked_acc", "masked_std", "null_acc", "null_gap",
                                       "prior_only")},
        # per-fold vectors persisted so paired tests stay computable (v2 §2;
        # audit paradigm_limitations.md §1.5e: the ledger used to destroy them)
        "per_fold": best["per_fold"], "null_per_rep": best.get("null_per_rep"),
        "edges": S["etypes"], "kept": True, "reason": "baseline",
        "elapsed_s": round(time.time() - t1, 1)})

    tried = {best_hash}
    kept_trials = []
    trial = 0
    while trial < max_trials:
        if time.time() - t0 > budget_s:
            print(f"[stop] wall-clock budget ({budget_s}s) reached at trial {trial}")
            break
        prop = propose(best_cfg, rng, tried)
        if prop is None:
            print("[stop] operator menu exhausted around current best")
            break
        trial += 1
        new_cfg, mut, hyp = prop
        new_hash = cfg_hash(new_cfg)
        tried.add(new_hash)
        t1 = time.time()
        S2 = prep_structures(new_cfg)
        sc = evaluate(new_cfg, S2)
        d_acc = sc["masked_acc"] - best["masked_acc"]
        d_gap = sc["null_gap"] - best["null_gap"]
        kept = (d_acc > 0.005) and (d_gap >= -1e-12)
        if kept:
            reason = f"acc +{d_acc*100:.2f} pts (> 0.5) and null gap {'+' if d_gap>=0 else ''}{d_gap*100:.2f} pts (not shrunk)"
        elif d_acc > 0.005:
            reason = f"REVERTED: acc +{d_acc*100:.2f} pts but null gap shrank {d_gap*100:.2f} pts (topology-signal guard)"
        else:
            reason = f"REVERTED: acc {'+' if d_acc>=0 else ''}{d_acc*100:.2f} pts (<= 0.5 pt threshold)"
        append_ledger({
            "trial": trial, "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "session": session, "parent_hash": best_hash, "config_hash": new_hash,
            "mutation": mut, "hypothesis": hyp,
            "score": {k: sc[k] for k in ("masked_acc", "masked_std", "null_acc", "null_gap",
                                         "prior_only")},
            "per_fold": sc["per_fold"], "null_per_rep": sc.get("null_per_rep"),
            "delta_acc_vs_best": round(d_acc, 4), "delta_gap_vs_best": round(d_gap, 4),
            "edges": S2["etypes"], "kept": kept, "reason": reason,
            "elapsed_s": round(time.time() - t1, 1)})
        print(f"[trial {trial}] {mut['param']} {mut['old']}->{mut['new']} | "
              f"acc={sc['masked_acc']:.4f} (Δ{d_acc*100:+.2f}) gap={sc['null_gap']:.4f} "
              f"(Δ{d_gap*100:+.2f}) -> {'KEPT' if kept else 'reverted'} ({time.time()-t1:.1f}s)")
        if kept:
            best_cfg, best, best_hash, S = new_cfg, sc, new_hash, S2
            kept_trials.append(trial)
            _write_best(best_cfg, best_hash, best, None, None, session, kept_trials,
                        trial, time.time() - t0, final=False)

    # confirmation on an untouched fold-seed family (selection never saw these folds)
    print("[confirm] scoring baseline + best on untouched fold family (900+rep) ...")
    base_cfg = default_config()
    confirm_base = evaluate(base_cfg, prep_structures(base_cfg), fold_base=CONFIRM_FOLD_BASE)
    confirm_best = (confirm_base if best_hash == cfg_hash(base_cfg)
                    else evaluate(best_cfg, S, fold_base=CONFIRM_FOLD_BASE))
    operative_cfg, verdict = _finalize(best_cfg, best_hash, best, confirm_best, confirm_base,
                                       session, kept_trials, trial, time.time() - t0)
    print(json.dumps({
        "session": session, "trials": trial, "kept": kept_trials,
        "best_acc_eval": round(best["masked_acc"], 4),
        "best_gap_eval": round(best["null_gap"], 4),
        "confirm_best_acc": round(confirm_best["masked_acc"], 4),
        "confirm_base_acc": round(confirm_base["masked_acc"], 4),
        "confirmation_verdict": verdict,
        "elapsed_min": round((time.time() - t0) / 60, 1)}, indent=1))
    return operative_cfg, best

def _finalize(best_cfg, best_hash, best_score, confirm_best, confirm_base, session,
              kept_trials, n_trials, elapsed_s):
    """Confirmation guard (memo Move 3: tune-family gains must transfer). The kept
    config becomes operative ONLY if it does not score below the baseline on the
    untouched confirmation fold family; otherwise revert to the baseline config and
    record the candidate + the failed transfer in the ledger (failures are evidence)."""
    base_cfg = default_config()
    if not kept_trials:
        verdict = "NO-KEPT-MUTATIONS"
        transfer_ok = True
    elif confirm_best["masked_acc"] + 1e-12 >= confirm_base["masked_acc"]:
        verdict = "TRANSFERRED"
        transfer_ok = True
    else:
        verdict = "NOT-TRANSFERRED-REVERTED"
        transfer_ok = False
    operative_cfg = best_cfg if transfer_ok else base_cfg
    operative_hash = cfg_hash(operative_cfg)
    # kept_trials must describe the OPERATIVE config, not the selection track:
    # a confirmation revert empties it (audit §1.3.4: '_meta.kept_trials [2]'
    # against a baseline config_hash misled readers). The selection-track kept
    # list survives in kept_trials_selection for provenance.
    out = {
        "_meta": {
            "purpose": "Operative configuration for the graph pipeline, selected by the "
                       "graph ratchet (scripts/graph_ratchet.py). graph_refresh.py rebuilds "
                       "all graph outputs with THIS config.",
            "session": session, "final": True, "n_trials": n_trials,
            "kept_trials": kept_trials if transfer_ok else [],
            "kept_trials_selection": kept_trials, "elapsed_s": round(elapsed_s, 1),
            "eval_protocol": "5x5-fold masked recovery, fold seeds 200+rep (dev seeds were "
                             "100+rep; confirmation family 900+rep scored once at the end)",
            "keep_rule": "mean accuracy +>0.5 pts AND degree-preserving null gap not shrunk",
            "confirmation_rule": "kept config must not score below baseline on the untouched "
                                 "900+rep fold family, else revert to baseline",
        },
        "confirmation_verdict": verdict,
        "config_hash": operative_hash,
        "config": operative_cfg,
        "score_eval_family_best": {k: round(v, 4) for k, v in best_score.items()
                                   if isinstance(v, (int, float))},
        "score_confirm_family_best": {k: round(v, 4) for k, v in confirm_best.items()
                                      if isinstance(v, (int, float))},
        "score_confirm_family_baseline": {k: round(v, 4) for k, v in confirm_base.items()
                                          if isinstance(v, (int, float))},
    }
    if not transfer_ok:
        out["candidate_config"] = best_cfg
        out["candidate_hash"] = best_hash
    json.dump(out, open(BEST_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    append_ledger({
        "trial": "CONFIRMATION", "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "session": session, "parent_hash": best_hash, "config_hash": operative_hash,
        "mutation": {"operator": "CONFIRMATION_GUARD", "param": "fold_family",
                     "old": EVAL_FOLD_BASE, "new": CONFIRM_FOLD_BASE},
        "hypothesis": "Kept mutations must transfer to an untouched fold family; a gain that "
                      "exists only on the selection folds is fold-noise fit, not signal.",
        "score": {"confirm_best_acc": round(confirm_best["masked_acc"], 4),
                  "confirm_base_acc": round(confirm_base["masked_acc"], 4),
                  "confirm_best_gap": round(confirm_best.get("null_gap", 0), 4),
                  "confirm_base_gap": round(confirm_base.get("null_gap", 0), 4)},
        "per_fold_confirm_best": confirm_best.get("per_fold"),
        "per_fold_confirm_base": confirm_base.get("per_fold"),
        "kept": transfer_ok, "reason": verdict, "elapsed_s": 0.0})
    return operative_cfg, verdict

def finalize_from_stored():
    """Re-apply the confirmation guard to an already-written graph_config_best.json
    (uses the stored scores; no recomputation)."""
    data = json.load(open(BEST_PATH, encoding="utf-8"))
    meta = data["_meta"]
    cand_cfg = data.get("candidate_config") or data["config"]
    cand_hash = data.get("candidate_hash") or data.get("config_hash", cfg_hash(cand_cfg))
    best_score = data.get("score_eval_family_best") or data.get("score_eval_family")
    cb = data["score_confirm_family_best"]
    cb0 = data["score_confirm_family_baseline"]
    kept_sel = meta.get("kept_trials_selection", meta["kept_trials"])
    _, verdict = _finalize(cand_cfg, cand_hash, best_score, cb, cb0, meta["session"],
                           kept_sel, meta["n_trials"], meta["elapsed_s"])
    print(f"finalize_from_stored: verdict {verdict}")

def _write_best(cfg, h, score, confirm_best, confirm_base, session, kept_trials,
                n_trials, elapsed_s, final):
    out = {
        "_meta": {
            "purpose": "Best configuration found by the graph ratchet (scripts/graph_ratchet.py). "
                       "graph_refresh.py rebuilds all graph outputs with THIS config.",
            "session": session, "final": final, "n_trials": n_trials,
            "kept_trials": kept_trials, "elapsed_s": round(elapsed_s, 1),
            "eval_protocol": "5x5-fold masked recovery, fold seeds 200+rep (dev seeds were "
                             "100+rep; confirmation family 900+rep scored once at the end)",
            "keep_rule": "mean accuracy +>0.5 pts AND degree-preserving null gap not shrunk",
        },
        "config_hash": h,
        "config": cfg,
        "score_eval_family": {k: round(v, 4) for k, v in score.items()
                              if isinstance(v, (int, float))},
    }
    if confirm_best is not None:
        out["score_confirm_family_best"] = {k: round(v, 4) for k, v in confirm_best.items()
                                            if isinstance(v, (int, float))}
        out["score_confirm_family_baseline"] = {k: round(v, 4) for k, v in confirm_base.items()
                                                if isinstance(v, (int, float))}
    json.dump(out, open(BEST_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- main
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=40)
    ap.add_argument("--minutes", type=float, default=25.0)
    ap.add_argument("--seed", type=int, default=4242)
    ap.add_argument("--finalize-only", action="store_true",
                    help="re-apply the confirmation guard to the stored best-config file")
    args = ap.parse_args()
    if args.finalize_only:
        finalize_from_stored()
    else:
        print(f"corpus: {len(df)} texts, {sum(freq.values())} tokens, {len(SIGNS)} signs | "
              f"seeds: {len(SEED_ROLE)} | nodes: {N}")
        run_session(max_trials=args.trials, budget_s=args.minutes * 60, seed=args.seed)
