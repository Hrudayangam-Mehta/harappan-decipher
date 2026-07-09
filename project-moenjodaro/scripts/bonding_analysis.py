"""Sign-pair bonding: which adjacent pairs behave as FUSED UNITS ("words")?
Cohesion = count(a,b) / min(freq(a), freq(b))   (how much of the rarer sign's life
is spent glued to the other) ; order-fixity = count(a,b)/(count(a,b)+count(b,a)).
Pairs with cohesion >= 0.5 and fixity >= 0.9 and n >= 8 = ligature-grade bonds.
"""
import os, sys, json
from collections import Counter
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_decipherments import LEX, DECOMP, toks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
df = pd.read_csv(os.path.join(ROOT, "data/processed/harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_r"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_r"].map(len) > 0]
df["_r"] = df.apply(lambda r: r["_r"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_r"])), axis=1)
df["_d"] = df["_r"].map(lambda s: [x for t in s for x in DECOMP.get(t, [t])])

freq, big = Counter(), Counter()
for s in df["_d"]:
    for t in s: freq[t] += 1
    for a, b in zip(s, s[1:]): big[(a, b)] += 1

rows = []
seenpair = set()
for (a, b), c in big.items():
    if (b, a) in seenpair: continue
    seenpair.add((a, b))
    rev = big.get((b, a), 0)
    n = c + rev
    if n < 8: continue
    fwd, cnt = ((a, b), c) if c >= rev else ((b, a), rev)
    fixity = max(c, rev) / n
    coh = n / min(freq[a], freq[b])
    if coh >= 0.5 and fixity >= 0.85:
        ga = LEX.get(fwd[0], ("?",))[0]; gb = LEX.get(fwd[1], ("?",))[0]
        rows.append({"pair": f"{fwd[0]}+{fwd[1]}", "gloss": f"{ga} + {gb}", "n": n,
                     "fixity": round(fixity, 2), "cohesion": round(coh, 2)})
rows.sort(key=lambda r: -r["n"])
pd.DataFrame(rows).to_csv(os.path.join(ROOT, "decipherments", "bonded_pairs.csv"), index=False)
print(f"{len(rows)} ligature-grade bonds")
for r in rows[:25]:
    print(f"  {r['pair']} n={r['n']} fix={r['fixity']} coh={r['cohesion']}  [{r['gloss']}]")
