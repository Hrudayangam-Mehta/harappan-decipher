"""Phase 5a — the three highest-leverage pattern analyses (research_frontiers #1-3).

1. COMPOUND DECOMPOSITION (DC-1): re-encode lexicalized flanked/bracketed compounds
   as component sequences; measure the effect on numeral statistics.
2. REGISTER-ORDER ALGEBRA: in mixed-register texts, is cross-register order fixed?
   Are multi-register numerals adjacent (composite numbers) or split across nouns?
3. DOUBLET SEMANTICS: for near-duplicate pairs (one-slot substitution), do the swapped
   signs come from the same functional community (denomination swap -> C/D) or cross
   community (phonetic alternation -> A)?

Outputs: data/derived/sequence_stats/phase5_patterns.json (+ console summary)
"""
from __future__ import annotations
import json, math, os
from collections import Counter, defaultdict
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SS = os.path.join(ROOT, "data", "derived", "sequence_stats")

def toks(seq):
    return [t for t in str(seq).split() if t and t not in {"/", "?"} and not t.endswith("000")]

df = pd.read_csv(os.path.join(ROOT, "data", "processed", "harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_toks"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_toks"].map(len) > 0]
df["_toks"] = df.apply(lambda r: r["_toks"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_toks"])), axis=1)

# ---------- 1. compound decomposition ----------
# Decomposition table from vision (font atlas): compound -> component reading-order parts.
# Flanking stroke-pairs render as one pair each side => "G002-equivalent" flank; conservative:
# we decompose ONLY compounds whose components are unambiguous in the glyph image.
DECOMP = {
    "G222": ["G220"],                        # fish in brackets -> fish (brackets = enclosure)
    "G226": ["G002", "G220", "G002"],        # || fish ||
    "G232": ["G002", "G231", "G002"],        # || fish+stroke ||
    "G234": ["G002", "G220", "G002"],        # fish + side strokes (pair)
    "G236": ["G002", "G235", "G002"],        # || roofed fish ||
    "G241": ["G002", "G240", "G002"],        # || crossed fish ||
    "G048": ["G003"],                        # 3 strokes in ( )
    "G050": ["G035"],                        # 6 long strokes in ( )
    "G049": ["G005"],                        # dot row in ( ) ~ 5
    "G267": ["G255"],                        # bird in brackets
    "G269": ["G255"],                        # hatched bird in brackets
    "G804": ["G001", "G803", "G001"],        # | leaf | flanks
    "G807": ["G001", "G806", "G001"],
    "G842": ["G001", "G840", "G001"],
    "G910": ["G001", "G900", "G001"],        # flanked crescent
    "G912": ["G001", "G900", "G001"],
    "G907": ["G001", "G906", "G001"],
    "G236B": [],
}
def decompose(seq):
    out = []
    for t in seq:
        out.extend(DECOMP.get(t, [t]))
    return out

SHORT = {"G001","G002","G003","G004","G005","G006","G007"}
LONG = {"G031","G032","G033","G034","G035","G036","G041"}
STACK = {"G013","G014","G015","G016","G017","G018","G019"}
GRID = {"G055","G056"}
CRESC = {"G890","G892","G893","G896","G897","G900","G904","G905","G906","G908","G909","G798"}
FISH = {"G219","G220","G231","G233","G235","G240","G242","G243"}
ALLNUM = SHORT | LONG | STACK | GRID | CRESC
VAL = {"G001":1,"G002":2,"G003":3,"G004":4,"G005":5,"G006":6,"G007":7,
       "G031":1,"G032":2,"G033":3,"G034":2,"G035":6,"G036":3,"G041":3,
       "G013":3,"G015":5,"G016":6,"G017":7,"G018":8,"G019":9,"G055":12}

def reg(t):
    for name, s in (("SHORT",SHORT),("LONG",LONG),("STACK",STACK),("GRID",GRID),("CRESC",CRESC)):
        if t in s: return name
    return None

res = {}
for label, seqs in (("original", list(df["_toks"])), ("decomposed", [decompose(s) for s in df["_toks"]])):
    n_num = sum(1 for s in seqs for t in s if t in ALLNUM)
    n_tok = sum(len(s) for s in seqs)
    nf = sum(1 for s in seqs for a,b in zip(s,s[1:]) if reg(a) and b in FISH)
    res.setdefault("decomposition", {})[label] = {
        "tokens": n_tok, "numeral_tokens": n_num, "numeral_share": round(n_num/n_tok, 4),
        "num_then_fish_bigrams": nf,
        "texts_with_numeral": sum(1 for s in seqs if any(t in ALLNUM for t in s)),
    }

# ---------- 2. register-order algebra ----------
seqs = [decompose(s) for s in df["_toks"]]  # use decomposed corpus for the algebra
order_pairs = Counter()
adjacency = Counter()
composite_totals = []
for s in seqs:
    regs = [(i, t, reg(t)) for i, t in enumerate(s) if reg(t)]
    kinds = {r for _,_,r in regs}
    if len(kinds) >= 2:
        # pairwise order of DIFFERENT registers
        for i in range(len(regs)):
            for j in range(i+1, len(regs)):
                ra, rb = regs[i][2], regs[j][2]
                if ra != rb:
                    order_pairs[(ra, rb)] += 1        # ra occurs before rb (reading order)
                    adjacency["adjacent" if regs[j][0]-regs[i][0]==1 else "separated"] += 1
        # composite candidate: adjacent different-register numerals
        for i in range(len(regs)-1):
            a, b = regs[i], regs[i+1]
            if a[2] != b[2] and b[0]-a[0] == 1 and a[1] in VAL and b[1] in VAL:
                composite_totals.append((a[1], b[1], VAL[a[1]], VAL[b[1]]))
res["register_order"] = {
    "pair_order_counts": {f"{a}->{b}": c for (a,b), c in order_pairs.most_common()},
    "adjacency": dict(adjacency),
    "adjacent_composites_sample": [f"{a}({va})+{b}({vb})" for a,b,va,vb in composite_totals[:30]],
    "n_adjacent_composites": len(composite_totals),
    "composite_value_pairs": Counter((va, vb) for _,_,va,vb in composite_totals).most_common(15),
}

# ---------- 3. doublet semantics ----------
comm = json.load(open(os.path.join(ROOT, "data", "derived", "networks", "communities.json")))
sign2comm = {}
for ci, members in enumerate(comm["communities"]):
    for g in members:
        sign2comm[g] = ci
tax = pd.read_csv(os.path.join(ROOT, "data", "derived", "annotations", "gsign_visual_taxonomy.csv"), dtype=str).fillna("")
vclass = dict(zip(tax["Sign_ID"], tax["Visual_Class"]))

useq = [tuple(s) for s in dict.fromkeys(tuple(s) for s in seqs) if len(s) >= 4]
buckets = defaultdict(list)
for s in useq:
    for i in range(len(s)):
        buckets[(len(s), i, s[:i], s[i+1:])].append(s[i])
pairs = []
for (L, i, pre, post), alts in buckets.items():
    alts = sorted(set(alts))
    if len(alts) >= 2:
        for x in range(len(alts)):
            for y in range(x+1, len(alts)):
                pairs.append((alts[x], alts[y], i, L))
cls = Counter()
examples = defaultdict(list)
for a, b, i, L in pairs:
    both_num = (reg(a) is not None) and (reg(b) is not None)
    same_comm = sign2comm.get(a) is not None and sign2comm.get(a) == sign2comm.get(b)
    same_vcl = vclass.get(a, "?") == vclass.get(b, "??")
    if both_num:
        k = "numeral<->numeral"
    elif same_comm or same_vcl:
        k = "same-family"
    else:
        k = "cross-family"
    cls[k] += 1
    if len(examples[k]) < 12:
        examples[k].append(f"{a}<->{b}@pos{i}/{L}")
res["doublets"] = {"n_pairs": len(pairs), "classes": dict(cls), "examples": dict(examples)}

json.dump(res, open(os.path.join(SS, "phase5_patterns.json"), "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))
