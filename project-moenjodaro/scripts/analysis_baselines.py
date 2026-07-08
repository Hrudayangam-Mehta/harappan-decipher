"""Replicate published Indus-corpus baselines on OUR merged working corpus.

Targets (from literature / arXiv:2604.17828 lineage):
  Zipf slope ~ -1.49 | conditional entropy ~ 3.23 bits | mean length ~ 4.4 | hapax ~ 33%
  uniqueness ~ 98.3% (Kriger, on MD-unicorn subset; we compute corpus-wide + strata)

Because published values depend on filtering, stats are computed under 4 corpus views:
  A all primary records with text | B complete-only | C unique-texts-only | D complete+unique

Reads : data/processed/harappan_corpus_working.csv   (NEVER the held-out set)
Writes: data/derived/sequence_stats/baseline_replication.json + .md
"""
from __future__ import annotations

import json
import math
import os
import random
from collections import Counter

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, "data", "processed", "harappan_corpus_working.csv")
OUTD = os.path.join(ROOT, "data", "derived", "sequence_stats")
os.makedirs(OUTD, exist_ok=True)

SKIP_TOKENS = {"/", "?"}


def tokens(seq: str) -> list[str]:
    return [t for t in str(seq).split() if t and t not in SKIP_TOKENS and not t.endswith("000")]


def zipf_slope(freqs: list[int]) -> float:
    """OLS slope of log(freq) vs log(rank), ranks 1..N over all types."""
    f = np.sort(np.array(freqs))[::-1].astype(float)
    r = np.arange(1, len(f) + 1, dtype=float)
    lf, lr = np.log(f), np.log(r)
    return float(np.polyfit(lr, lf, 1)[0])


def unigram_entropy(counter: Counter) -> float:
    n = sum(counter.values())
    return -sum((c / n) * math.log2(c / n) for c in counter.values())


def conditional_entropy(seqs: list[list[str]]) -> float:
    """H(X_n | X_{n-1}) over observed bigrams."""
    big, uni = Counter(), Counter()
    for s in seqs:
        for a, b in zip(s, s[1:]):
            big[(a, b)] += 1
            uni[a] += 1
    n = sum(big.values())
    if n == 0:
        return float("nan")
    h = 0.0
    for (a, b), c in big.items():
        p_ab = c / n
        p_b_given_a = c / uni[a]
        h -= p_ab * math.log2(p_b_given_a)
    return h


def uniqueness_stats(seqs: list[list[str]], n_perm: int = 1000, seed: int = 42):
    joined = [" ".join(s) for s in seqs]
    obs = len(set(joined)) / len(joined)
    # frequency-preserving null: shuffle the token bag into the same length profile
    rng = random.Random(seed)
    bag = [t for s in seqs for t in s]
    lens = [len(s) for s in seqs]
    null = []
    for _ in range(n_perm):
        rng.shuffle(bag)
        out, i = [], 0
        for L in lens:
            out.append(" ".join(bag[i:i + L]))
            i += L
        null.append(len(set(out)) / len(out))
    null = np.array(null)
    pct = float((null < obs).mean() * 100)
    return obs, float(null.mean()), pct


def non_repetition_rate(seqs: list[list[str]]) -> float:
    """Fraction of inscriptions (len>=2) with no repeated sign."""
    elig = [s for s in seqs if len(s) >= 2]
    if not elig:
        return float("nan")
    return sum(1 for s in elig if len(set(s)) == len(s)) / len(elig)


def analyze(seqs: list[list[str]], n_perm: int) -> dict:
    seqs = [s for s in seqs if s]
    counter = Counter(t for s in seqs for t in s)
    lens = [len(s) for s in seqs]
    hapax = sum(1 for c in counter.values() if c == 1)
    uniq, null_mean, pct = uniqueness_stats(seqs, n_perm=n_perm)
    top67 = sum(c for _, c in counter.most_common(67)) / sum(counter.values())
    return {
        "n_inscriptions": len(seqs),
        "n_tokens": int(sum(counter.values())),
        "n_sign_types": len(counter),
        "mean_length": round(float(np.mean(lens)), 3),
        "median_length": float(np.median(lens)),
        "max_length": int(max(lens)),
        "zipf_slope": round(zipf_slope(list(counter.values())), 3),
        "unigram_entropy_bits": round(unigram_entropy(counter), 3),
        "conditional_entropy_bits": round(conditional_entropy(seqs), 3),
        "hapax_rate_types": round(hapax / len(counter), 3),
        "uniqueness_observed": round(uniq, 4),
        "uniqueness_null_mean": round(null_mean, 4),
        "uniqueness_percentile_vs_null": pct,
        "non_repetition_rate": round(non_repetition_rate(seqs), 4),
        "top67_coverage": round(top67, 3),
    }


def main(n_perm: int = 1000):
    df = pd.read_csv(WORK, dtype=str).fillna("")
    df = df[df["Canonical_Sign_Sequence"] != ""]
    df["_toks"] = df["Canonical_Sign_Sequence"].map(tokens)
    df = df[df["_toks"].map(len) > 0]

    views = {
        "A_all": df,
        "B_complete": df[df["Damage_Level"].isin(["0", "1"]) | (df["Damage_Level"] == "0.0")],
    }
    uniq_texts = df.drop_duplicates(subset=["Canonical_Sign_Sequence"])
    views["C_unique_texts"] = uniq_texts
    views["D_complete_unique"] = views["B_complete"].drop_duplicates(subset=["Canonical_Sign_Sequence"])

    results = {name: analyze(list(v["_toks"]), n_perm) for name, v in views.items() if len(v)}
    results["_targets"] = {
        "zipf_slope": -1.49, "conditional_entropy_bits": 3.23,
        "mean_length": 4.4, "hapax_rate_types": 0.33, "uniqueness_kriger_subset": 0.983,
    }
    with open(os.path.join(OUTD, "baseline_replication.json"), "w", encoding="utf8") as f:
        json.dump(results, f, indent=2)

    lines = ["# Baseline replication\n",
             "| view | N | tokens | types | mean len | Zipf | H1 | H(n|n-1) | hapax | uniq | uniq-null | non-rep |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, r in results.items():
        if name.startswith("_"):
            continue
        lines.append(
            f"| {name} | {r['n_inscriptions']} | {r['n_tokens']} | {r['n_sign_types']} | "
            f"{r['mean_length']} | {r['zipf_slope']} | {r['unigram_entropy_bits']} | "
            f"{r['conditional_entropy_bits']} | {r['hapax_rate_types']} | "
            f"{r['uniqueness_observed']} | {r['uniqueness_null_mean']} | {r['non_repetition_rate']} |")
    lines.append("\nTargets: Zipf -1.49 · H(n|n-1) 3.23 bits · mean 4.4 · hapax 33% · uniqueness 98.3% (Kriger MD-unicorn subset).")
    with open(os.path.join(OUTD, "baseline_replication.md"), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
