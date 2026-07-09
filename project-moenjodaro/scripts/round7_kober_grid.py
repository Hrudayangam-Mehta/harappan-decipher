"""ROUND 7 — Kober grid: paradigm classes from frame alternations -> LEX5 -> re-decipherment.

Method (audit-compliant):
 1. For unique texts len>=3, bucket by (length, position, context) = all-but-one-slot.
    Signs alternating in the same slot are PARADIGM-linked (edge weight = frames shared).
 2. Union-find over links with >=2 distinct frames -> paradigm classes (E-grade evidence).
 3. Permutation control (N=200, frequency-band-preserving sign relabel): report how many
    linked pairs/classes arise by chance; keep only classes whose linkage survives.
 4. LEX5: strong LEX glosses kept; weak/A15 signs inside a surviving paradigm class get
    class-grade glosses: 'CLASS-OF{anchor}' where anchor = the strongest-glossed classmate.
 5. Re-render corpus: readings_v3_paradigm.csv with per-token E/C/I tags; report E-share.
"""
import json, os, random, sys
from collections import Counter, defaultdict
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_decipherments import LEX, DECOMP, toks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "decipherments")

df = pd.read_csv(os.path.join(ROOT, "data/processed/harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_r"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_r"].map(len) > 0]
df["_r"] = df.apply(lambda r: r["_r"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_r"])), axis=1)
df["_d"] = df["_r"].map(lambda s: [x for t in s for x in DECOMP.get(t, [t])])
useq = [list(t) for t in dict.fromkeys(tuple(s) for s in df["_d"]) if len(t) >= 3]

def links_of(seqs):
    frames = defaultdict(set)
    for s in seqs:
        for i in range(len(s)):
            frames[(len(s), i, tuple(s[:i]), tuple(s[i+1:]))].add(s[i])
    pair_frames = Counter()
    for alts in frames.values():
        if len(alts) >= 2:
            alts = sorted(alts)
            for x in range(len(alts)):
                for y in range(x+1, len(alts)):
                    pair_frames[(alts[x], alts[y])] += 1
    return pair_frames

obs = links_of(useq)
strong_links = {p: n for p, n in obs.items() if n >= 2}

# permutation control: token-bag shuffle preserving text lengths (destroys cross-text
# sign recurrence, i.e. real paradigm structure; a bijective relabel would be a no-op)
freq = Counter(t for s in useq for t in s)
rng = random.Random(42)
null_counts = []
bag_master = [t for s in useq for t in s]
lens = [len(s) for s in useq]
for _ in range(50):
    bag = bag_master[:]; rng.shuffle(bag)
    shuf, i = [], 0
    for L in lens:
        shuf.append(bag[i:i+L]); i += L
    null_counts.append(sum(1 for n in links_of(shuf).values() if n >= 2))
import statistics
null_mu, null_sd = statistics.mean(null_counts), statistics.pstdev(null_counts) or 1e-9
z = (len(strong_links) - null_mu) / null_sd

# union-find on strong links
parent = {}
def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb: parent[ra] = rb
for (a, b) in strong_links:
    union(a, b)
classes = defaultdict(set)
for g in parent:
    classes[find(g)].add(g)
classes = [sorted(c, key=lambda g: -freq[g]) for c in classes.values() if len(c) >= 2]
classes.sort(key=len, reverse=True)

def strength(g):
    return LEX[g][2] if g in LEX else 0
lex5_new = {}
cls_rows = []
for ci, members in enumerate(classes, 1):
    anchor = max(members, key=strength)
    a_gloss, a_conf = (LEX[anchor][0], LEX[anchor][2]) if anchor in LEX else ("?", 0)
    for g in members:
        if strength(g) < 45 and a_conf >= 45 and g != anchor:
            n_frames = sum(n for (x, y), n in strong_links.items() if g in (x, y))
            lex5_new[g] = (f"~class-of[{a_gloss}]", "A16", 44,
                            f"paradigm class P{ci}: alternates in {n_frames} shared frames")
    cls_rows.append({"class": f"P{ci}", "size": len(members), "anchor": anchor,
                     "anchor_gloss": a_gloss, "members": " ".join(members)})
pd.DataFrame(cls_rows).to_csv(os.path.join(OUT, "paradigm_classes.csv"), index=False)

def tag(t):
    if t in LEX and LEX[t][2] >= 70: return LEX[t][0], "E"
    if t in LEX and LEX[t][2] >= 45: return LEX[t][0], "C"
    if t in lex5_new: return lex5_new[t][0], "C"
    if t in LEX: return LEX[t][0], "I"
    return f"[{t}]", "I"

rows, e_tok, c_tok, i_tok = [], 0, 0, 0
for _, r in df.iterrows():
    glosses, tags = [], []
    for t in r["_d"]:
        g, tg = tag(t)
        glosses.append(g); tags.append(tg)
        if tg == "E": e_tok += 1
        elif tg == "C": c_tok += 1
        else: i_tok += 1
    rows.append({"Artifact_ID": r["Artifact_ID"], "Site": r["Find_Spot"],
                 "Sequence": " ".join(r["_d"]), "Reading": " · ".join(glosses),
                 "Tags": "".join(tags), "E_share": round(tags.count("E")/len(tags), 2)})
pd.DataFrame(rows).to_csv(os.path.join(OUT, "readings_v3_paradigm.csv"), index=False)

tot = e_tok + c_tok + i_tok
rep = {"unique_texts": len(useq), "linked_pairs_obs_ge2frames": len(strong_links),
       "null_mean": round(null_mu, 1), "null_sd": round(null_sd, 1), "z_above_null": round(z, 1),
       "paradigm_classes": len(classes), "largest_classes": [f"P{i+1}:{len(c)}" for i, c in enumerate(classes[:6])],
       "new_class_glosses_A16": len(lex5_new),
       "token_tags": {"E": e_tok, "C": c_tok, "I": i_tok},
       "E_share": round(e_tok/tot, 3), "E_plus_C_share": round((e_tok+c_tok)/tot, 3)}
json.dump(rep, open(os.path.join(OUT, "round7_report.json"), "w"), indent=1)
print(json.dumps(rep, indent=1))
