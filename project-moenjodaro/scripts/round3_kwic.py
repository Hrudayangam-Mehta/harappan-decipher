"""Round-3 prep: longest texts + KWIC concordance for their unread signs."""
import sys, os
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
df["_len"] = df["_d"].map(len)

long = df[df["_len"] >= 11].sort_values("_len", ascending=False)
print("LONGEST TEXTS (working set):")
unread_pool = Counter()
for _, r in long.head(9).iterrows():
    seq = r["_d"]
    unread = [t for t in seq if t not in LEX]
    print(f"{r['Artifact_ID']} | {r['Find_Spot']} | {r['Motif_Class']} | len={len(seq)} | unread={len(unread)}")
    print("   " + " ".join(seq))
    unread_pool.update(set(unread))
print("\nBLOCKING SIGNS:", unread_pool.most_common())

for tgt, _ in unread_pool.most_common():
    ctx = Counter()
    pos = Counter()
    n = 0
    for s in df["_d"]:
        for i, t in enumerate(s):
            if t == tgt:
                n += 1
                L = s[i - 1] if i > 0 else "#"
                R = s[i + 1] if i < len(s) - 1 else "#"
                ctx[(L, R)] += 1
                pos["initial" if i == 0 else ("final" if i == len(s) - 1 else "medial")] += 1
    lex_l = lambda g: LEX.get(g, (g,))[0]
    tops = [f"[{lex_l(a)} _ {lex_l(b)}]x{c}" for (a, b), c in ctx.most_common(6)]
    print(f"\n{tgt} (n={n}) pos={dict(pos)}")
    print("   " + " | ".join(tops))
