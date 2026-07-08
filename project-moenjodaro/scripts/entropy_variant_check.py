"""Which conditional-entropy estimator did arXiv:2604.17828 use? Target: 3.232 bits.
Variants tested on the induswebsite raw corpus (2,536 texts, matches their 2,511):
  V1 plain bigram H(X_n | X_{n-1})                       (our default; got 3.727)
  V2 with START token prepended to each text
  V3 with END token appended
  V4 with both START and END
  V5 chain-rule difference H(joint bigram) - H(unigram)
  V6 on dedup corpus, each of V1..V4
"""
import os, sys, math
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
from analysis_baselines import tokens

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = pd.read_csv(os.path.join(ROOT, "data", "processed", "source_induswebsite.csv"), dtype=str).fillna("")
seqs_raw = [t for t in src["Sign_Sequence_Normalized"].map(tokens) if t]
seqs_dedup = [list(t) for t in {tuple(s) for s in seqs_raw}]


def cond_H(seqs, start=False, end=False):
    big, uni = Counter(), Counter()
    for s in seqs:
        s2 = (["<S>"] if start else []) + list(s) + (["<E>"] if end else [])
        for a, b in zip(s2, s2[1:]):
            big[(a, b)] += 1
            uni[a] += 1
    n = sum(big.values())
    return -sum((c / n) * math.log2(c / uni[a]) for (a, _), c in
                ((k, v) for k, v in big.items()))


def joint_minus_marg(seqs):
    big = Counter()
    uni = Counter()
    for s in seqs:
        for a, b in zip(s, s[1:]):
            big[(a, b)] += 1
        for t in s:
            uni[t] += 1
    nb, nu = sum(big.values()), sum(uni.values())
    Hb = -sum((c / nb) * math.log2(c / nb) for c in big.values())
    Hu = -sum((c / nu) * math.log2(c / nu) for c in uni.values())
    return Hb - Hu

for name, seqs in [("raw", seqs_raw), ("dedup", seqs_dedup)]:
    print(f"--- {name} (n={len(seqs)}) ---")
    print(f"V1 plain          : {cond_H(seqs):.3f}")
    print(f"V2 +START         : {cond_H(seqs, start=True):.3f}")
    print(f"V3 +END           : {cond_H(seqs, end=True):.3f}")
    print(f"V4 +START+END     : {cond_H(seqs, start=True, end=True):.3f}")
    print(f"V5 H(big)-H(uni)  : {joint_minus_marg(seqs):.3f}")
