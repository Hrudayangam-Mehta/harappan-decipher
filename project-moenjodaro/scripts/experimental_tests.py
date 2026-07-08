"""Phase 5 — MDL compression test + five novel hypotheses (H1-H5), tested honestly.

H1 Additive numerals: values 8/9 are written as composites [2][6s]/[2][7s]; single-sign
   8/9 should be rarer than their composite spellings.
H2 Register order: SHORT->LONG preference should be STRONGER when adjacent (composite
   numbers have fixed internal order) than when separated (independent counts).
H3 Office-mark site exclusivity: header lens/diamond signs are site-skewed (issuer marks).
H4 Terminal-operator genre split: G740 (jar) closes seals; G400 (comb) closes tablets.
H5 Mass-duplicate formulas are tablet/Harappa phenomena (production economy).
MDL: real corpus compresses better under a bigram model than length/frequency-matched
   shuffles (structure beyond unigram frequencies).
"""
import json, math, os, random, zlib
from collections import Counter, defaultdict
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SS = os.path.join(ROOT, "data", "derived", "sequence_stats")

def toks(seq):
    return [t for t in str(seq).split() if t and t not in {"/", "?"} and not t.endswith("000")]

df = pd.read_csv(os.path.join(ROOT, "data", "processed", "harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_t"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_t"].map(len) > 0]
df["_t"] = df.apply(lambda r: r["_t"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_t"])), axis=1)
seqs = list(df["_t"])
res = {}

# --- H1 additive numerals ---
n_g018, n_g019 = sum(s.count("G018") for s in seqs), sum(s.count("G019") for s in seqs)
comp = Counter()
for s in seqs:
    for a, b in zip(s, s[1:]):
        if a == "G002" and b in ("G016", "G017"):
            comp[(a, b)] += 1
res["H1_additive"] = {"single_sign_8_G018": n_g018, "single_sign_9_G019": n_g019,
                      "composite_2+6s": comp[("G002","G016")], "composite_2+7s": comp[("G002","G017")],
                      "verdict": "SUPPORTED" if comp[("G002","G016")] + comp[("G002","G017")] > n_g018 + n_g019 else "NOT SUPPORTED"}

SHORT = {"G001","G002","G003","G004","G005","G006","G007"}
LONG = {"G031","G032","G033","G034","G035","G036","G041"}
def reg(t): return "S" if t in SHORT else ("L" if t in LONG else None)

# --- H2 order rigidity by adjacency ---
adj = Counter(); sep = Counter()
for s in seqs:
    marks = [(i, reg(t)) for i, t in enumerate(s) if reg(t)]
    for x in range(len(marks)):
        for y in range(x+1, len(marks)):
            (i, ra), (j, rb) = marks[x], marks[y]
            if ra != rb:
                (adj if j - i == 1 else sep)[f"{ra}->{rb}"] += 1
def share(c):
    t = c["S->L"] + c["L->S"]
    return round(c["S->L"] / t, 3) if t else None
res["H2_order_rigidity"] = {"adjacent": dict(adj), "separated": dict(sep),
                            "S_before_L_share_adjacent": share(adj), "S_before_L_share_separated": share(sep),
                            "verdict": "SUPPORTED" if (share(adj) or 0) > (share(sep) or 0) else "NOT SUPPORTED"}

# --- H3 office-mark site exclusivity ---
HEAD = ["G817", "G820", "G861", "G920", "G550", "G503", "G692"]
sites = ["Mohenjo-daro", "Harappa", "Dholavira", "Lothal", "Kalibangan", "Chanhu-daro"]
site_tok = {st: Counter(t for s, sp in zip(df["_t"], df["Find_Spot"]) if sp == st for t in s) for st in sites}
tot = {st: sum(c.values()) for st, c in site_tok.items()}
h3 = {}
from scipy.stats import chi2_contingency
for g in HEAD:
    row = [site_tok[st][g] for st in sites]
    other = [tot[st] - site_tok[st][g] for st in sites]
    if sum(row) < 10:
        continue
    chi2, p, _, _ = chi2_contingency([row, other])
    shares = {st: round(site_tok[st][g] / tot[st] * 1000, 2) for st in sites}
    h3[g] = {"per_mille_by_site": shares, "chi2": round(chi2, 1), "p": float(f"{p:.2e}")}
res["H3_site_exclusivity"] = h3

# --- H4 terminal operator genre split ---
h4 = defaultdict(Counter)
for s, ot in zip(df["_t"], df["Object_Type"]):
    if len(s) >= 2:
        h4[ot.split(":")[0]][s[-1]] += 1
res["H4_genre_terminals"] = {k: {"G740": v["G740"], "G400": v["G400"], "n": sum(v.values()),
                                  "jar_share": round(v["G740"]/sum(v.values()), 3),
                                  "comb_share": round(v["G400"]/sum(v.values()), 3)}
                             for k, v in h4.items() if sum(v.values()) >= 50}

# --- H5 duplicate geography ---
tex = Counter(tuple(s) for s in seqs)
dup_texts = {t for t, c in tex.items() if c >= 3 and len(t) >= 3}
h5 = Counter(); h5o = Counter()
for s, sp, ot in zip(df["_t"], df["Find_Spot"], df["Object_Type"]):
    b = ot.split(":")[0]
    if tuple(s) in dup_texts:
        h5[(sp or "unknown", b)] += 1
        h5o[b] += 1
res["H5_duplicate_geography"] = {"by_site_type_top": [f"{k[0]}|{k[1]}:{v}" for k, v in h5.most_common(10)],
                                  "by_object_type": dict(h5o.most_common())}

# --- MDL ---
def bigram_bits(seqs):
    big, uni = Counter(), Counter()
    for s in seqs:
        for t in s: uni[t] += 1
        for a, b in zip(s, s[1:]): big[(a, b)] += 1
    V = len(uni); Nu = sum(uni.values())
    bits = 0.0
    for s in seqs:
        bits += -math.log2((uni[s[0]] + 1) / (Nu + V))
        for a, b in zip(s, s[1:]):
            bits += -math.log2((big[(a, b)] + 1) / (uni[a] + V))
    return bits
rng = random.Random(3)
real = bigram_bits(seqs)
nulls = []
for _ in range(20):
    bag = [t for s in seqs for t in s]; rng.shuffle(bag)
    out, i = [], 0
    for s in seqs:
        out.append(bag[i:i+len(s)]); i += len(s)
    nulls.append(bigram_bits(out))
import statistics
res["MDL"] = {"real_bits_per_token": round(real / sum(len(s) for s in seqs), 3),
              "null_bits_per_token_mean": round(statistics.mean(nulls) / sum(len(s) for s in seqs), 3),
              "compression_gain_pct": round((1 - real / statistics.mean(nulls)) * 100, 1)}

json.dump(res, open(os.path.join(SS, "experimental_tests.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
