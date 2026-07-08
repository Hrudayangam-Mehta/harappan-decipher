"""Phase 3 structural battery on the WORKING corpus (held-out never touched).

Outputs (data/derived/):
  sequence_stats/positional_signs.csv      chi2 + Cramér's V per sign (>=5 occ), BH-FDR
  sequence_stats/positional_entropy.json   per-position entropy + permutation null
  sequence_stats/numeral_subsystem.json    numeral register analyses
  sequence_stats/numeral_neighbors.csv     what numerals count (PMI neighbors)
  sequence_stats/templates.json            repeated n-grams + template families
  sequence_stats/cross_site.json           per-site stats + MD-vs-Harappa grammar tests
  sequence_stats/kriger_discriminators.json K1-K5 on full corpus + strata
  networks/bigraph.json                    directed bigram graph (nodes/links, PMI)
  networks/communities.json                Louvain communities
  networks/motif_conditioned.json          per-motif terminal profiles + top bigrams
"""
from __future__ import annotations

import json
import math
import os
import random
from collections import Counter, defaultdict

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SS = os.path.join(ROOT, "data", "derived", "sequence_stats")
NW = os.path.join(ROOT, "data", "derived", "networks")
os.makedirs(SS, exist_ok=True); os.makedirs(NW, exist_ok=True)

SKIP = {"/", "?"}

def toks(seq):
    return [t for t in str(seq).split() if t and t not in SKIP and not t.endswith("000")]

df = pd.read_csv(os.path.join(ROOT, "data", "processed", "harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_toks"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_toks"].map(len) > 0]

# READING-ORDER CANONIZATION (empirically established):
# ICIT-lineage sources store sequences in VISUAL left-to-right order of the impression,
# while the script reads right-to-left => stored order is the REVERSE of reading order.
# Evidence: G740 (jar), the literature's canonical TERMINAL sign, sits at stored
# position 0 in the raw battery run. We therefore reverse R/L (and unknown, 83% prior)
# texts; explicit L/R texts (pottery graffiti) keep stored order.
def reading_order(row):
    t = row["_toks"]
    return t if row["Reading_Direction"] == "L/R" else list(reversed(t))
df["_toks"] = df.apply(reading_order, axis=1)
seqs_all = list(df["_toks"])
seqs = [s for s in seqs_all if len(s) >= 2]          # positional work needs len>=2
uniq_seqs = [list(t) for t in dict.fromkeys(tuple(s) for s in seqs_all)]

tax = pd.read_csv(os.path.join(ROOT, "data", "derived", "annotations", "gsign_visual_taxonomy.csv"), dtype=str).fillna("")
NUMERAL_CLASSES = {"NUM_SHORT", "NUM_LONG", "NUM_STACKED", "NUM_GRID"}
numerals = {r["Sign_ID"]: r for _, r in tax.iterrows() if r["Visual_Class"] in NUMERAL_CLASSES}
num_value = {g: float(r["Numeral_Value_Candidate"]) for g, r in numerals.items() if r["Numeral_Value_Candidate"]}
crescents = {r["Sign_ID"] for _, r in tax.iterrows() if r["Visual_Class"] in {"SEMICIRCLE", "CRESCENT", "CRESCENT_PAIR", "CRESCENT_MULTI", "CRESCENT_STACK"}}

# ---------- 1. positional ----------
def pos_class(i, L):
    return "initial" if i == 0 else ("final" if i == L - 1 else "medial")

sign_pos = defaultdict(Counter)
marg = Counter()
for s in seqs:
    for i, t in enumerate(s):
        pc = pos_class(i, len(s))
        sign_pos[t][pc] += 1
        marg[pc] += 1
total = sum(marg.values())
marg_p = {k: v / total for k, v in marg.items()}
rows = []
for g, c in sign_pos.items():
    n = sum(c.values())
    if n < 5:
        continue
    obs = np.array([[c["initial"], c["medial"], c["final"]],
                    [marg["initial"] - c["initial"], marg["medial"] - c["medial"], marg["final"] - c["final"]]])
    try:
        chi2, p, _, _ = chi2_contingency(obs)
        v = math.sqrt(chi2 / (obs.sum() * 1))          # 2x3 table: min(r-1,c-1)=1
    except ValueError:
        chi2, p, v = float("nan"), 1.0, 0.0
    exp_final = n * marg_p["final"]
    rows.append({"sign": g, "n": n,
                 "p_initial": round(c["initial"] / n, 3), "p_medial": round(c["medial"] / n, 3),
                 "p_final": round(c["final"] / n, 3), "chi2": round(chi2, 2), "p_value": p,
                 "cramers_v": round(v, 4),
                 "final_enrichment": round((c["final"] / n) / marg_p["final"], 2),
                 "initial_enrichment": round((c["initial"] / n) / marg_p["initial"], 2)})
pos_df = pd.DataFrame(rows).sort_values("cramers_v", ascending=False)
# Benjamini-Hochberg
m = len(pos_df)
pos_df = pos_df.sort_values("p_value").reset_index(drop=True)
pos_df["bh_significant"] = [p <= (i + 1) / m * 0.05 for i, p in enumerate(pos_df["p_value"])]
pos_df.to_csv(os.path.join(SS, "positional_signs.csv"), index=False)
sig = pos_df[pos_df["bh_significant"]]
terminal_signs = sig[(sig["final_enrichment"] > 1.5)].sort_values("n", ascending=False)
initial_signs = sig[(sig["initial_enrichment"] > 1.5)].sort_values("n", ascending=False)

# ---------- 2. positional entropy ----------
def H(counter):
    n = sum(counter.values())
    return -sum((c / n) * math.log2(c / n) for c in counter.values()) if n else 0.0

pos_entropy = {}
for L in range(3, 9):
    sub = [s for s in seqs if len(s) == L]
    if len(sub) < 30:
        continue
    pos_entropy[str(L)] = {"n": len(sub),
                            "H": [round(H(Counter(s[i] for s in sub)), 3) for i in range(L)]}
rng = random.Random(7)
null_prof = defaultdict(list)
for it in range(1000):
    for L, d in pos_entropy.items():
        Li = int(L)
        sub = [s for s in seqs if len(s) == Li]
        flat = [t for s in sub for t in s]
        rng.shuffle(flat)
        sh = [flat[i * Li:(i + 1) * Li] for i in range(len(sub))]
        null_prof[L].append([H(Counter(s[i] for s in sh)) for i in range(Li)])
pos_entropy_out = {}
for L, d in pos_entropy.items():
    nulls = np.array(null_prof[L])
    pos_entropy_out[L] = {**d,
        "null_mean": [round(x, 3) for x in nulls.mean(0)],
        "null_sd": [round(x, 3) for x in nulls.std(0)],
        "z": [round((d["H"][i] - nulls.mean(0)[i]) / (nulls.std(0)[i] or 1e-9), 2) for i in range(int(L))]}
json.dump(pos_entropy_out, open(os.path.join(SS, "positional_entropy.json"), "w"), indent=1)

# ---------- 3. numeral subsystem ----------
def register(g):
    return numerals[g]["Visual_Class"] if g in numerals else ("CRESCENT" if g in crescents else None)

num_stats = {"registers": {}, "value_distribution": {}, "positions": {}, "cooccurrence": {}, "benford": {}, "binary_weights": {}}
reg_counts = defaultdict(Counter)
val_counts = Counter()
pos_hist = defaultdict(Counter)
for s in seqs:
    L = len(s)
    for i, t in enumerate(s):
        r = register(t)
        if r:
            reg_counts[r][t] += 1
            relpos = "initial" if i == 0 else ("final" if i == L - 1 else f"medial")
            pos_hist[r][relpos] += 1
            if t in num_value:
                val_counts[int(num_value[t])] += 1
num_stats["registers"] = {r: dict(c.most_common()) for r, c in reg_counts.items()}
num_stats["value_distribution"] = dict(sorted(val_counts.items()))
num_stats["positions"] = {r: dict(c) for r, c in pos_hist.items()}
tot_v = sum(v for k, v in val_counts.items() if 1 <= k <= 9)
benford = {str(d): round(math.log10(1 + 1 / d), 3) for d in range(1, 10)}
observed = {str(d): round(val_counts.get(d, 0) / tot_v, 3) for d in range(1, 10)}
num_stats["benford"] = {"expected_benford": benford, "observed": observed}
pow2 = sum(val_counts.get(d, 0) for d in (1, 2, 4, 8))
num_stats["binary_weights"] = {"powers_of_2_share": round(pow2 / tot_v, 3),
                                "note": "share of numeral tokens with value in {1,2,4,8}"}
short_ids = {g for g, r in numerals.items() if r["Visual_Class"] == "NUM_SHORT"}
long_ids = {g for g, r in numerals.items() if r["Visual_Class"] == "NUM_LONG"}
both = sum(1 for s in seqs if set(s) & short_ids and set(s) & long_ids)
either = sum(1 for s in seqs if set(s) & (short_ids | long_ids))
num_stats["cooccurrence"] = {"texts_with_short": sum(1 for s in seqs if set(s) & short_ids),
                              "texts_with_long": sum(1 for s in seqs if set(s) & long_ids),
                              "texts_with_both": both, "texts_with_either": either,
                              "crescent_texts": sum(1 for s in seqs if set(s) & crescents),
                              "crescent_and_stroke": sum(1 for s in seqs if set(s) & crescents and set(s) & (short_ids | long_ids))}
json.dump(num_stats, open(os.path.join(SS, "numeral_subsystem.json"), "w"), indent=1)

# numeral neighbors: what do numerals count?
big = Counter()
uni = Counter()
for s in seqs:
    for t in s:
        uni[t] += 1
    for a, b in zip(s, s[1:]):
        big[(a, b)] += 1
Nb = sum(big.values())
rows = []
numeral_all = set(numerals) | crescents
for (a, b), c in big.items():
    a_num, b_num = a in numeral_all, b in numeral_all
    if a_num == b_num:
        continue
    if c < 3:
        continue
    pmi = math.log2((c / Nb) / ((uni[a] / Nb) * (uni[b] / Nb)))
    rows.append({"numeral": a if a_num else b, "neighbor": b if a_num else a,
                 "direction": "num->x" if a_num else "x->num", "count": c, "pmi": round(pmi, 2),
                 "neighbor_reg": register(a if not a_num else b) or ""})
pd.DataFrame(rows).sort_values(["count"], ascending=False).to_csv(os.path.join(SS, "numeral_neighbors.csv"), index=False)

# ---------- 4. networks ----------
nodes = [{"id": g, "freq": uni[g]} for g in uni]
links = []
for (a, b), c in big.items():
    if c < 2:
        continue
    pmi = math.log2((c / Nb) / ((uni[a] / Nb) * (uni[b] / Nb)))
    links.append({"source": a, "target": b, "count": c, "pmi": round(pmi, 2)})
json.dump({"nodes": nodes, "links": links}, open(os.path.join(NW, "bigraph.json"), "w"))
import networkx as nx
G = nx.Graph()
for l in links:
    if l["pmi"] > 0:
        w = l["pmi"] * l["count"]
        if G.has_edge(l["source"], l["target"]):
            G[l["source"]][l["target"]]["weight"] += w
        else:
            G.add_edge(l["source"], l["target"], weight=w)
comms = nx.community.louvain_communities(G, weight="weight", seed=42)
comms = sorted(comms, key=len, reverse=True)
json.dump({"n_communities": len(comms),
           "communities": [sorted(c, key=lambda g: -uni[g])[:25] for c in comms if len(c) >= 3]},
          open(os.path.join(NW, "communities.json"), "w"), indent=1)

# motif conditioning
def motif_bucket(mc):
    if mc == "unicorn":
        return "unicorn"
    if mc in {"bull", "zebu", "other:gaur", "buffalo", "other:bult"}:
        return "bovine"
    if mc == "none":
        return "none"
    return None
motif_out = {}
for bucket in ("unicorn", "bovine", "none"):
    sub = [s for s, mc in zip(df["_toks"], df["Motif_Class"]) if len(s) >= 2 and motif_bucket(mc) == bucket]
    if not sub:
        continue
    term = Counter(s[-1] for s in sub)
    init = Counter(s[0] for s in sub)
    bb = Counter()
    for s in sub:
        for a, b in zip(s, s[1:]):
            bb[(a, b)] += 1
    motif_out[bucket] = {"n_texts": len(sub),
                          "top_terminal": term.most_common(10),
                          "top_initial": init.most_common(10),
                          "top_bigrams": [["|".join(k), v] for k, v in bb.most_common(15)]}
json.dump(motif_out, open(os.path.join(NW, "motif_conditioned.json"), "w"), indent=1)

# ---------- 5. templates ----------
ngram_texts = defaultdict(set)
for idx, s in enumerate(uniq_seqs):
    for n in (3, 4, 5, 6):
        for i in range(len(s) - n + 1):
            ngram_texts[tuple(s[i:i + n])].add(idx)
rep = {n: sorted(((" ".join(k), len(v)) for k, v in ngram_texts.items() if len(k) == n and len(v) >= 2),
                 key=lambda x: -x[1]) for n in (3, 4, 5, 6)}
templates = {"repeated_ngram_counts": {str(n): len(v) for n, v in rep.items()},
             "top_repeated": {str(n): v[:20] for n, v in rep.items()}}
json.dump(templates, open(os.path.join(SS, "templates.json"), "w"), indent=1)

# ---------- 6. cross-site ----------
site_out = {}
for site, grp in df.groupby("Find_Spot"):
    ss_ = [s for s in grp["_toks"] if s]
    if len(ss_) < 20 or not site:
        continue
    c = Counter(t for s in ss_ for t in s)
    site_out[site] = {"n_texts": len(ss_), "tokens": sum(c.values()), "types": len(c),
                       "mean_len": round(float(np.mean([len(s) for s in ss_])), 2),
                       "hapax_rate": round(sum(1 for v in c.values() if v == 1) / len(c), 3),
                       "top5": c.most_common(5)}
def js_div(p, q):
    keys = set(p) | set(q)
    P = np.array([p.get(k, 0) for k in keys], float); P = P / P.sum()
    Q = np.array([q.get(k, 0) for k in keys], float); Q = Q / Q.sum()
    M = (P + Q) / 2
    def kl(a, b):
        mask = a > 0
        return float((a[mask] * np.log2(a[mask] / b[mask])).sum())
    return 0.5 * kl(P, M) + 0.5 * kl(Q, M)
md = [s for s, site in zip(df["_toks"], df["Find_Spot"]) if site == "Mohenjo-daro" and len(s) >= 2]
hp = [s for s, site in zip(df["_toks"], df["Find_Spot"]) if site == "Harappa" and len(s) >= 2]
cross = {"terminal_JS_MD_vs_HP": round(js_div(Counter(s[-1] for s in md), Counter(s[-1] for s in hp)), 4),
         "initial_JS_MD_vs_HP": round(js_div(Counter(s[0] for s in md), Counter(s[0] for s in hp)), 4),
         "unigram_JS_MD_vs_HP": round(js_div(Counter(t for s in md for t in s), Counter(t for s in hp for t in s)), 4)}
# null: random split of pooled texts, same sizes
pool = md + hp
null_js = []
rng2 = random.Random(11)
for _ in range(200):
    rng2.shuffle(pool)
    a, b = pool[:len(md)], pool[len(md):]
    null_js.append(js_div(Counter(s[-1] for s in a), Counter(s[-1] for s in b)))
cross["terminal_JS_null_mean"] = round(float(np.mean(null_js)), 4)
cross["terminal_JS_null_p95"] = round(float(np.percentile(null_js, 95)), 4)
json.dump({"per_site": site_out, "cross": cross}, open(os.path.join(SS, "cross_site.json"), "w"), indent=1)

# ---------- 7. Kriger discriminators ----------
def k_battery(sub, label, n_perm=500):
    sub = [s for s in sub if s]
    if len(sub) < 30:
        return None
    joined = [" ".join(s) for s in sub]
    obs_u = len(set(joined)) / len(joined)
    bag = [t for s in sub for t in s]; lens = [len(s) for s in sub]
    rngk = random.Random(5)
    null_u = []
    for _ in range(n_perm):
        rngk.shuffle(bag)
        out, i = [], 0
        for L in lens:
            out.append(tuple(bag[i:i + L])); i += L
        null_u.append(len(set(out)) / len(out))
    elig = [s for s in sub if len(s) >= 2]
    nonrep = sum(1 for s in elig if len(set(s)) == len(s)) / len(elig)
    edge = [s for s in elig]
    H_first = H(Counter(s[0] for s in edge)); H_last = H(Counter(s[-1] for s in edge))
    H_mid = H(Counter(t for s in edge if len(s) > 2 for t in s[1:-1]))
    # K5: near-duplicate pairs differing by exactly one substitution.
    # Restricted to length>=4 unique texts: for shorter texts a one-slot difference
    # is not a meaningful "near-duplicate" (any two bigrams sharing one sign qualify).
    from collections import defaultdict as dd
    buckets = dd(list)
    useq = [tuple(s) for s in dict.fromkeys(tuple(s) for s in sub) if len(s) >= 4]
    for s in useq:
        for i in range(len(s)):
            buckets[(len(s), i, s[:i], s[i+1:])].append(s)
    sub_pos = Counter()
    pairs = set()
    for (L, i, pre, post), grp in buckets.items():
        if len(grp) >= 2:
            for a in range(len(grp)):
                for b in range(a + 1, len(grp)):
                    key = (grp[a], grp[b])
                    if key not in pairs:
                        pairs.add(key)
                        sub_pos["initial" if i == 0 else ("final" if i == L - 1 else "medial")] += 1
    return {"label": label, "n": len(sub),
            "K1_uniqueness": round(obs_u, 4), "K1_null_mean": round(float(np.mean(null_u)), 4),
            "K1_above_null": obs_u > float(np.percentile(null_u, 97.5)),
            "K2_nonrepetition": round(nonrep, 4),
            "K3_edge_vs_middle_H": {"H_initial": round(H_first, 3), "H_medial": round(H_mid, 3), "H_final": round(H_last, 3)},
            "K5_near_dup_pairs": dict(sub_pos), "K5_total_pairs": len(pairs)}

md_uni = [s for s, site, mc in zip(df["_toks"], df["Find_Spot"], df["Motif_Class"])
          if site == "Mohenjo-daro" and mc == "unicorn"]
krig = {"full_working": k_battery(seqs_all, "full working set"),
        "md_unicorn": k_battery(md_uni, "Mohenjo-daro unicorn seals (Kriger stratum)"),
        "K4_note": "numeral value distribution + Benford comparison in numeral_subsystem.json"}
json.dump(krig, open(os.path.join(SS, "kriger_discriminators.json"), "w"), indent=1)

print("battery complete")
print("terminal signs (BH-sig, enrich>1.5):", terminal_signs["sign"].head(12).tolist())
print("initial signs:", initial_signs["sign"].head(12).tolist())
print("communities:", len(comms), "sizes:", [len(c) for c in comms[:10]])
print("cross-site:", cross)
print("K:", json.dumps(krig["full_working"], indent=1)[:400])
