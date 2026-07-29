"""Round 9 — compiled knowledge graph (Karpathy pattern: raw layers -> typed graph
-> backlinked wiki -> auto-loop label propagation).

Compiles prior audited layers (LEX, bonds, paradigm classes, intents,
constellations, frozen blocks, communities, positional stats) into ONE typed
graph, then runs seeded functional-role label propagation with masked-recovery
validation against a degree-preserving null, plus an auto-promotion loop.

Roles are FUNCTIONAL (round-8 verdict: non-phonographic leaning). Nothing here
is a decipherment: propagated labels are reported as 'graph-inferred roles'.

Curated prior knowledge: decipherments/approved_findings.json is BINDING.
- approved_seed_labels enter as extra seeds at prior weight 0.6
  (E-grade conf>=70 LEX seeds stay at weight 1.0)
- approved_relations are implemented exactly (see EDGE BUILD + CONCORD below)
- everything in "excluded" is banned from node labels, seeds, and edge
  justifications (enforced by a final banned-token scan over all outputs).
  Concretely: G575's retracted 'GATE-MARK' gloss is stripped, the round-2
  'GATE_FORMULA' intent label is renamed to the structural
  'BLOCK_G017_G575_FORMULA', and A13/A15/LEX4 gloss files are never loaded.

Outputs:
  web/public/data/knowledge_graph.json
  web/public/data/propagation_curves.json
  decipherments/round9_graph_labels.csv
  decipherments/readings_v4_graph.csv
  decipherments/wiki/*.md  (top-100 signs + INDEX.md)
"""
from __future__ import annotations
import json, math, os, random, re, sys
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
random.seed(9)
np.random.seed(9)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEC = os.path.join(ROOT, "decipherments")
WEB = os.path.join(ROOT, "web", "public", "data")
WIKI = os.path.join(DEC, "wiki")
os.makedirs(WIKI, exist_ok=True)

# ---------------------------------------------------------------- LEX import
# generate_decipherments.py runs the whole pipeline at import; exec only the
# header (toks / DECOMP / LEX) so we inherit the canonical lexicon w/o side FX.
_src = open(os.path.join(ROOT, "scripts", "generate_decipherments.py"), encoding="utf-8").read()
_ns: dict = {"__file__": os.path.join(ROOT, "scripts", "generate_decipherments.py")}
exec(_src.split('df = pd.read_csv')[0], _ns)
toks, DECOMP, LEX = _ns["toks"], _ns["DECOMP"], dict(_ns["LEX"])

APPROVED = json.load(open(os.path.join(DEC, "approved_findings.json"), encoding="utf-8"))

# excluded-list enforcement: retracted gate semantics may not label G575
LEX["G575"] = ("", "A8", 0)  # gloss stripped; sign stays, undeciphered

BANNED_TOKENS = [
    "aracan", "nalvar", "uzhavan", "villavan",          # Sangam titles
    "cargo-boat", "balance-pan", "fishhook",             # LEX4 labels
    "asterism", "star/", "rebus",                        # star rebus
    "gate", "checkpoint", "tariff", "fee",               # gate-fee semantics
    "signature", "certif", "corporation",                # party sigs / motif prose
    "calendar",                                          # crescent calendar
]

ROLES = ["NUMERAL", "EMBLEM", "COMMODITY", "PERSON", "CLOSE", "LINK", "BLOCK-PART"]
R_IX = {r: i for i, r in enumerate(ROLES)}

# ---------------------------------------------------------------- corpus
df = pd.read_csv(os.path.join(ROOT, "data", "processed", "harappan_corpus_working.csv"),
                 dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_raw"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_raw"].map(len) > 0]
# reading order = REVERSE of stored unless explicitly L/R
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
print(f"corpus: {len(df)} texts, {sum(freq.values())} tokens, {len(SIGNS)} distinct signs")

# ---------------------------------------------------------------- layers
bonds = pd.read_csv(os.path.join(DEC, "bonded_pairs.csv"))
para = pd.read_csv(os.path.join(DEC, "paradigm_classes.csv"))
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

# positional profile
POSPROF = {}
pos_counts = defaultdict(lambda: [0, 0, 0])  # initial, medial, final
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
for _, r in posdf.iterrows():  # bh-significant enrichment overrides the heuristic
    s = r["sign"]
    if s in POSPROF and bool(r["bh_significant"]):
        if r["final_enrichment"] >= 2: POSPROF[s]["profile"] = "FINAL"
        elif r["initial_enrichment"] >= 2: POSPROF[s]["profile"] = "INITIAL"

# ---------------------------------------------------------------- seeds
SEED_ROLE, SEED_W = {}, {}

def seed(sign, role, w):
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
for role, signs in E_SEEDS.items():
    for s in signs:
        conf = LEX.get(s, ("", "", 0))[2]
        seed(s, role, 1.0 if conf >= 70 else 0.6)  # E-grade full weight, rest curated tier

APPROVED_ROLE_MAP = {"COMMODITY": "COMMODITY", "VESSEL_COMMODITY": "COMMODITY",
                     "EMBLEM": "EMBLEM", "PERSON": "PERSON", "CLOSE": "CLOSE", "LINK": "LINK"}
for k, signs in APPROVED["approved_seed_labels"].items():
    if k.startswith("_"):
        continue
    for s in signs:
        seed(s, APPROVED_ROLE_MAP[k], 0.6)

# block members with no other role are BLOCK-PART seeds (curated tier)
for blk in FROZEN_BLOCKS:
    for s in blk:
        if s not in SEED_ROLE:
            seed(s, "BLOCK-PART", 0.6)

SEED_ROLE = {s: r for s, r in SEED_ROLE.items() if s in freq}
SEED_W = {s: w for s, w in SEED_W.items() if s in SEED_ROLE}
print(f"seeds: {len(SEED_ROLE)} "
      f"(E-grade w=1.0: {sum(1 for w in SEED_W.values() if w == 1.0)}, "
      f"curated w=0.6: {sum(1 for w in SEED_W.values() if w < 1.0)})")

# ---------------------------------------------------------------- nodes
nodes, NID = [], {}
def add_node(nid, ntype, **attrs):
    NID[nid] = len(nodes)
    nodes.append({"id": nid, "type": ntype, **attrs})

for s in SIGNS:
    gloss, conf = ("", 0)
    if s in LEX:
        gloss, _, conf = LEX[s]
    grade = "E" if conf >= 70 else ("C" if (conf >= 40 or s in SEED_ROLE) else "I")
    add_node(s, "sign", label=gloss or s, gloss=gloss, conf=conf, grade=grade,
             freq=freq[s], community=COMMUNITY.get(s, -1), pos=POSPROF[s])

BLOCK_IDS = []
for blk in FROZEN_BLOCKS:
    bid = "BLOCK:" + "-".join(blk)
    BLOCK_IDS.append((bid, blk))
    add_node(bid, "block", label="[" + " ".join(blk) + "]", freq=0, community=-1, grade="C")
for _, r in para.iterrows():
    add_node("CLASS:" + r["class"], "class", label=f"{r['class']} (anchor {r['anchor']})",
             freq=0, community=-1, grade="C", members=r["members"].split())
INTENT_RENAME = {"GATE_FORMULA": "BLOCK_G017_G575_FORMULA"}  # retracted semantics -> structural name
intents["Intent"] = intents["Intent"].str.lstrip("~").replace(INTENT_RENAME)
GOOD_INTENTS = [i for i in intents["Intent"].unique() if i != "UNCLASSIFIED"]
for it in GOOD_INTENTS:
    add_node("INTENT:" + it, "group", label=it, freq=0, community=-1, grade="C")
for c in sorted(consts["Constellation"].unique()):
    add_node("CONST:" + c, "group", label=f"constellation {c}", freq=0, community=-1, grade="C")
for site in ["MD", "HARAPPA", "DHOLAVIRA", "LOTHAL", "KALIBANGAN"]:
    add_node("SITE:" + site, "site", label=site, freq=0, community=-1, grade="E")
for ob in ["SEAL", "TAB", "POT", "UC"]:
    add_node("OBJ:" + ob, "object", label=ob, freq=0, community=-1, grade="E",
             phonography_watch=(ob == "TAB"))  # GENRE_ANOMALY: annotate only

N = len(nodes)
print(f"nodes: {N} ({len(SIGNS)} signs + {N - len(SIGNS)} block/class/group/site/object)")

# ---------------------------------------------------------------- edges
edges = []  # dicts: source,target,type,weight,+annotations
def add_edge(a, b, etype, w, **ann):
    if a in NID and b in NID and w > 0:
        edges.append({"source": a, "target": b, "type": etype, "weight": round(float(w), 4), **ann})

# NEXT: directed bigram, count>=3, weight = PMI (positive part)
big = Counter()
for seq in texts:
    for a, b in zip(seq, seq[1:]):
        big[(a, b)] += 1
tot_big = sum(big.values())
uni = Counter()
for (a, b), c in big.items():
    uni[a] += c
uni2 = Counter()
for (a, b), c in big.items():
    uni2[b] += c

CLASS_OF = {}
for _, r in para.iterrows():
    for m in r["members"].split():
        CLASS_OF[m] = r["class"]
CLASS_MEMBERS = {r["class"]: r["members"].split() for _, r in para.iterrows()}
CLOSE_SEEDS = {s for s, r in SEED_ROLE.items() if r == "CLOSE"}

def pmi(a, b, c):
    return math.log2((c / tot_big) / ((uni[a] / tot_big) * (uni2[b] / tot_big)))

n_concord = 0
for (a, b), c in big.items():
    if c < 3:
        continue
    w = pmi(a, b, c)
    if w <= 0:
        continue
    ann = {}
    # CONCORD (approved, w=0.8): NEXT edges INTO close signs get paradigm-class
    # conditioning — blend class-level PMI with sign PMI at 0.8/0.2
    if b in CLOSE_SEEDS and a in CLASS_OF:
        cls = CLASS_OF[a]
        cc = sum(big.get((m, b), 0) for m in CLASS_MEMBERS[cls])
        ca = sum(uni.get(m, 0) for m in CLASS_MEMBERS[cls])
        if cc > 0 and ca > 0:
            class_pmi = math.log2((cc / tot_big) / ((ca / tot_big) * (uni2[b] / tot_big)))
            w = max(0.05, 0.8 * class_pmi + 0.2 * w)
            ann["concord"] = True
            n_concord += 1
    add_edge(a, b, "NEXT", w, count=c, **ann)

# FORMULA (approved, w=1.0): crescent-then-jar
n_formula = 0
for cr in CRESCENTS:
    if big.get((cr, "G740"), 0) >= 1:
        add_edge(cr, "G740", "FORMULA", 1.0, count=big[(cr, "G740")], approved=True)
        n_formula += 1

# BOND: all 24 audited bonds; approved BONDED_UNIT pairs at 0.9, rest 0.7
for _, r in bonds.iterrows():
    a, b = r["pair"].split("+")
    w = 0.9 if (a, b) in APPROVED_BOND_PAIRS else 0.7
    add_edge(a, b, "BOND", w, count=int(r["n"]), fixity=float(r["fixity"]))

# PARA: paradigm co-class (approved w=0.9)
for _, r in para.iterrows():
    ms = [m for m in r["members"].split() if m in NID]
    anchor = r["anchor"]
    for m in ms:
        if m != anchor:
            add_edge(anchor, m, "PARA", 0.9, cls=r["class"])
        add_edge(m, "CLASS:" + r["class"], "IN-CLASS", 1.0)

# IN-BLOCK (approved FROZEN_BLOCK w=0.9)
for bid, blk in BLOCK_IDS:
    for s in set(blk):
        add_edge(s, bid, "IN-BLOCK", 0.9)

# CO-TEXT: co-occurrence lift>=2, count>=5
co = Counter()
docf = Counter()
for seq in texts:
    us = sorted(set(seq))
    for s in us:
        docf[s] += 1
    for i in range(len(us)):
        for j in range(i + 1, len(us)):
            co[(us[i], us[j])] += 1
nT = len(texts)
n_cotext = 0
for (a, b), c in co.items():
    if c < 5:
        continue
    lift = (c / nT) / ((docf[a] / nT) * (docf[b] / nT))
    if lift >= 2:
        add_edge(a, b, "CO-TEXT", math.log2(lift), count=c, lift=round(lift, 2))
        n_cotext += 1

# AT-SITE / ON-OBJECT: chi2 standardized residual > 2 (and obs>=3)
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
    made = 0
    for s, v in cnt.items():
        row_tot = sum(v.values())
        for cat in cats:
            o = v.get(cat, 0)
            e = row_tot * col_tot[cat] / grand
            if e > 0 and o >= 3:
                resid = (o - e) / math.sqrt(e)
                if resid > 2:
                    add_edge(s, prefix + cat, etype, min(resid, 5.0), obs=o)
                    made += 1
    return made

n_site = context_edges("_site", "SITE:", "AT-SITE")
n_obj = context_edges("_obj", "OBJ:", "ON-OBJECT")
# GENRE_LINK (approved w=0.8): G400 -> TAB guaranteed present
if not any(e for e in edges if e["source"] == "G400" and e["target"] == "OBJ:TAB"):
    add_edge("G400", "OBJ:TAB", "ON-OBJECT", 4.0, approved=True)
for e in edges:
    if e["source"] == "G400" and e["target"] == "OBJ:TAB":
        e["approved"] = True

# IN-GROUP: constellation membership + intent association (residual>2, obs>=5)
for c, g in consts.groupby("Constellation"):
    ms = {s for sig in g["Signs"] for s in sig.split("+")}
    for s in ms:
        add_edge(s, "CONST:" + c, "IN-GROUP", 1.0)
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
for s, v in icnt.items():
    row_tot = sum(v.values())
    for it, o in v.items():
        e = row_tot * itot[it] / grand_i
        if e > 0 and o >= 5:
            resid = (o - e) / math.sqrt(e)
            if resid > 2:
                add_edge(s, "INTENT:" + it, "IN-GROUP", min(resid, 5.0), obs=o)

etype_counts = Counter(e["type"] for e in edges)
print("edges:", dict(etype_counts), f"| concord-conditioned NEXT->CLOSE: {n_concord}, formula: {n_formula}")

# ---------------------------------------------------------------- propagation
TYPE_MULT = {"BOND": 1.0, "PARA": 0.9, "NEXT": 0.4, "FORMULA": 0.4, "CO-TEXT": 0.2,
             "AT-SITE": 0.1, "ON-OBJECT": 0.1, "IN-CLASS": 0.1, "IN-GROUP": 0.1, "IN-BLOCK": 0.1}
maxw = {t: max(e["weight"] for e in edges if e["type"] == t) for t in etype_counts}

W = np.zeros((N, N))
for e in edges:
    i, j = NID[e["source"]], NID[e["target"]]
    w = TYPE_MULT[e["type"]] * e["weight"] / maxw[e["type"]]
    W[i, j] += w
    W[j, i] += w  # propagate symmetrically

def row_norm(M):
    d = M.sum(axis=1, keepdims=True)
    d[d == 0] = 1.0
    return M / d

def propagate(Wm, seed_role, seed_w, masked=None, eval_set=None, max_iter=300, tol=1e-5):
    """Soft-clamped label propagation. Returns (F, curve) where curve is
    per-iteration accuracy on eval_set (masked seeds)."""
    S = row_norm(Wm)
    Y = np.zeros((N, len(ROLES)))
    c = np.zeros((N, 1))
    for s, r in seed_role.items():
        if masked and s in masked:
            continue
        Y[NID[s], R_IX[r]] = 1.0
        c[NID[s], 0] = seed_w[s]
    F = np.full((N, len(ROLES)), 1.0 / len(ROLES))
    F = (1 - c) * F + c * Y
    curve = []
    for _ in range(max_iter):
        F_new = S @ F
        F_new = (1 - c) * F_new + c * Y
        rs = F_new.sum(axis=1, keepdims=True)
        rs[rs == 0] = 1.0
        F_new = F_new / rs
        delta = np.abs(F_new - F).max()
        F = F_new
        if eval_set:
            hit = sum(1 for s in eval_set if ROLES[int(F[NID[s]].argmax())] == seed_role[s])
            curve.append(hit / len(eval_set))
        if delta < tol:
            break
    return F, curve

# ---- 5-fold masked validation (mask 20% of seeds) ----
seed_list = sorted(SEED_ROLE)
random.shuffle(seed_list)
folds = [seed_list[i::5] for i in range(5)]
fold_curves, fold_acc = [], []
for k, masked in enumerate(folds):
    _, curve = propagate(W, SEED_ROLE, SEED_W, masked=set(masked), eval_set=masked)
    fold_curves.append(curve)
    fold_acc.append(curve[-1])
masked_acc = float(np.mean(fold_acc))
maxlen = max(len(c) for c in fold_curves)
mean_curve = [float(np.mean([c[min(i, len(c) - 1)] for c in fold_curves])) for i in range(maxlen)]
print(f"masked-recovery accuracy (5-fold, 20% masked): {masked_acc:.3f}  folds={['%.2f' % a for a in fold_acc]}")

# ---- degree-preserving null (double-edge swaps, weights ride along) ----
def rewire(Wm, n_swap_mult=10):
    iu = np.triu_indices(N, k=1)
    ii, jj = iu[0][Wm[iu] > 0], iu[1][Wm[iu] > 0]
    ww = Wm[ii, jj].copy()
    E = len(ww)
    ii, jj = ii.copy(), jj.copy()
    existing = set(zip(ii.tolist(), jj.tolist()))
    swaps = 0
    for _ in range(n_swap_mult * E):
        e1, e2 = random.randrange(E), random.randrange(E)
        a, b = ii[e1], jj[e1]
        cc, dd = ii[e2], jj[e2]
        x1, y1 = (min(a, dd), max(a, dd))
        x2, y2 = (min(cc, b), max(cc, b))
        if x1 == y1 or x2 == y2 or (x1, y1) in existing or (x2, y2) in existing:
            continue
        existing.discard((min(a, b), max(a, b)))
        existing.discard((min(cc, dd), max(cc, dd)))
        existing.add((x1, y1)); existing.add((x2, y2))
        ii[e1], jj[e1] = x1, y1
        ii[e2], jj[e2] = x2, y2
        swaps += 1
    Wn = np.zeros_like(Wm)
    Wn[ii, jj] = ww
    Wn[jj, ii] = ww
    return Wn, swaps

null_accs = []
for rep in range(3):
    Wn, nsw = rewire(W)
    accs = []
    for masked in folds:
        _, curve = propagate(Wn, SEED_ROLE, SEED_W, masked=set(masked), eval_set=masked)
        accs.append(curve[-1])
    null_accs.append(float(np.mean(accs)))
null_acc = float(np.mean(null_accs))
print(f"degree-preserving null accuracy: {null_acc:.3f} (reps {['%.2f' % a for a in null_accs]})")

# ---- AUTO-LOOP: full seeds -> converge -> promote maxprob>=0.85 -> repeat ----
cur_role, cur_w = dict(SEED_ROLE), dict(SEED_W)
rounds_log = []
F_final = None
for rnd in range(1, 30):
    F_final, _ = propagate(W, cur_role, cur_w)
    promos = []
    for s in SIGNS:
        if s in cur_role:
            continue
        p = F_final[NID[s]]
        if p.max() >= 0.85:
            promos.append((s, ROLES[int(p.argmax())], float(p.max())))
    for s, r, p in promos:
        cur_role[s] = r
        cur_w[s] = min(p, 0.9)  # promoted seeds never outrank E-grade priors
    rounds_log.append({"round": rnd, "promotions": len(promos),
                       "promoted": [{"sign": s, "role": r, "prob": round(p, 3)}
                                    for s, r, p in promos[:40]]})
    print(f"auto-loop round {rnd}: {len(promos)} promotions")
    if not promos:
        break
n_rounds = len(rounds_log)
total_promotions = sum(r["promotions"] for r in rounds_log)

# final role table
final_role, final_prob = {}, {}
for s in SIGNS:
    p = F_final[NID[s]]
    final_role[s] = ROLES[int(p.argmax())]
    final_prob[s] = float(p.max())

prev_unlabeled = [s for s in SIGNS if s not in LEX and s not in SEED_ROLE]
gained = [s for s in prev_unlabeled if final_prob[s] >= 0.85]
print(f"previously-unlabeled signs: {len(prev_unlabeled)}; "
      f"graph-inferred roles at p>=0.85: {len(gained)} "
      f"(masked-recovery {masked_acc:.1%} vs null {null_acc:.1%})")

# ---------------------------------------------------------------- outputs
# neighbor evidence (top contributors to inferred role)
nbrs = defaultdict(list)
for e in edges:
    i, j = e["source"], e["target"]
    w = TYPE_MULT[e["type"]] * e["weight"] / maxw[e["type"]]
    nbrs[i].append((j, e["type"], w))
    nbrs[j].append((i, e["type"], w))

def top_evidence(s, k=3):
    r = final_role[s]
    contrib = []
    for j, t, w in nbrs.get(s, []):
        pj = F_final[NID[j], R_IX[r]]
        contrib.append((w * pj, j, t))
    contrib.sort(reverse=True)
    return "|".join(f"{j}({t},{c:.2f})" for c, j, t in contrib[:k])

lab_rows = []
for s in SIGNS:
    lab_rows.append({"sign": s, "inferred_role": final_role[s], "prob": round(final_prob[s], 3),
                     "seed": s in SEED_ROLE,
                     "previously_unlabeled": s in prev_unlabeled,
                     "evidence": top_evidence(s)})
pd.DataFrame(lab_rows).sort_values("prob", ascending=False).to_csv(
    os.path.join(DEC, "round9_graph_labels.csv"), index=False, encoding="utf-8")

# ---- readings v4: role-path rendering + grammar anomalies ----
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
    """Violations of the canonical record grammar (header EMBLEM* .. body .. CLOSE):
    V1 CLOSE-initial, V2 EMBLEM-final (len>=3), V3 noun-num order at segment end
    (contradicts approved num_before_noun 5:1)."""
    v = []
    if len(rs) >= 2 and rs[0] == "CLOSE":
        v.append("V1:CLOSE-initial")
    if len(rs) >= 3 and rs[-1] == "EMBLEM":
        v.append("V2:EMBLEM-final")
    for i in range(len(rs) - 1):
        if rs[i] == "COMMODITY" and rs[i + 1] == "NUMERAL":
            nxt = rs[i + 2] if i + 2 < len(rs) else None
            if nxt != "COMMODITY":  # numeral not serving a following noun
                v.append("V3:noun-num-order")
                break
    return v

v4_rows, anomalies = [], 0
for _, r in df.iterrows():
    seq = r["_seq"]
    rs = [role_of(t) for t in seq]
    viols = grammar_check(rs)
    open_rec = len(seq) >= 5 and rs[-1] != "CLOSE"  # approved OPEN_RECORD text attribute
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

# ---- knowledge_graph.json (nodes + capped links, x seeded by community) ----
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
        on["role"] = final_role[nid]
        on["prob"] = round(final_prob[nid], 3)
        on["seed"] = nid in SEED_ROLE
        on["graph_inferred"] = nid in prev_unlabeled and final_prob[nid] >= 0.85
        on["pos_profile"] = nd["pos"]["profile"]
    if nd.get("phonography_watch"):
        on["phonography_watch"] = True
    out_nodes.append(on)

STRUCTURAL = {"BOND", "PARA", "IN-BLOCK", "FORMULA", "IN-CLASS", "IN-GROUP"}
struct = [e for e in edges if e["type"] in STRUCTURAL]
rest = sorted([e for e in edges if e["type"] not in STRUCTURAL],
              key=lambda e: -(TYPE_MULT[e["type"]] * e["weight"] / maxw[e["type"]]))
out_links = (struct + rest)[:4000]
kg = {
    "meta": {
        "round": 9, "generated": "round9_knowledge_graph.py",
        "n_nodes": len(out_nodes), "n_links": len(out_links),
        "roles": ROLES,
        "honesty": (f"{len(gained)} previously-unlabeled signs carry GRAPH-INFERRED ROLES "
                    f"at p>=0.85 (NOT decipherments); masked-recovery accuracy "
                    f"{masked_acc:.3f} vs degree-preserving null {null_acc:.3f}"),
        "approved_relations_implemented": [r["type"] for r in APPROVED["approved_relations"]],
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
        "design": "5-fold, 20% of seeds masked per fold; accuracy = argmax-role recovery",
        "per_fold_final": [round(a, 4) for a in fold_acc],
        "mean_final_accuracy": round(masked_acc, 4),
        "mean_curve_per_iteration": [round(a, 4) for a in mean_curve],
        "fold_curves": [[round(a, 4) for a in c] for c in fold_curves],
    },
    "null": {"model": "degree-preserving double-edge swap (weights ride along), 3 reps x 5 folds",
             "per_rep": [round(a, 4) for a in null_accs], "mean_accuracy": round(null_acc, 4)},
    "auto_loop": {"rounds": rounds_log, "n_rounds": n_rounds,
                  "total_promotions": total_promotions},
}
json.dump(curves, open(os.path.join(WEB, "propagation_curves.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# ---- wiki: top-100 signs, backlinked ----
examples_of = defaultdict(list)
for r in sorted(v4_rows, key=lambda r: -len(r["Sequence_Reading_Order"])):
    for t in set(r["Sequence_Reading_Order"].split()):
        if len(examples_of[t]) < 3:
            examples_of[t].append(r)

top100 = sorted(SIGNS, key=lambda s: -freq[s])[:100]
by_type = defaultdict(lambda: defaultdict(list))
for e in edges:
    w = TYPE_MULT[e["type"]] * e["weight"] / maxw[e["type"]]
    by_type[e["source"]][e["type"]].append((w, e["target"]))
    by_type[e["target"]][e["type"]].append((w, e["source"]))

for s in top100:
    nd = nodes[NID[s]]
    role, prob = final_role[s], final_prob[s]
    status = "seed" if s in SEED_ROLE else ("graph-inferred" if prob >= 0.85 else "tentative")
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
       f"**Honesty**: {len(gained)} previously-unlabeled signs gained *graph-inferred roles* "
       f"at p>=0.85. Masked-recovery accuracy {masked_acc:.1%} (degree-preserving null "
       f"{null_acc:.1%}). These are structural role inferences, not decipherments.",
       "",
       "**Worked example (approved)**: the Dholavira board reads as two records headed by "
       "the same emblem [[G820]] — the logographic reading passed 3 sub-predictions.",
       "",
       "**Watch-list**: TAB stratum uniquely shows positive dAlt (+0.90, underpowered) — "
       "phonography watch flag annotates the `OBJ:TAB` node; it does not alter propagation.",
       "",
       "| sign | gloss | role (p) | grade | freq |", "|---|---|---|---|---|"]
for s in top100:
    nd = nodes[NID[s]]
    idx.append(f"| [[{s}]] | {nd['gloss'] or '—'} | {final_role[s]} ({final_prob[s]:.2f}) "
               f"| {nd['grade']} | {freq[s]} |")
with open(os.path.join(WIKI, "INDEX.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(idx) + "\n")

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

print(json.dumps({
    "masked_recovery_accuracy": round(masked_acc, 4),
    "null_accuracy": round(null_acc, 4),
    "auto_loop_rounds": n_rounds,
    "total_promotions": total_promotions,
    "graph_inferred_roles_p85_prev_unlabeled": len(gained),
    "anomalies": anomalies,
    "nodes": len(out_nodes), "edges_total": len(edges), "links_exported": len(out_links),
}, indent=1))
