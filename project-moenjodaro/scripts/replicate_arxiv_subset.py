"""Exact-replication check of arXiv:2604.17828 on its own corpus lineage.

The paper used the ICIT/Yajnadevam seal-database extraction: 2,511 raw -> 1,916
exact-dedup inscriptions, 11,110 tokens (raw), 584 sign types, H(bigram)=3.232,
Zipf=-1.492, hapax 33.2%, mean 4.42. Our source_induswebsite.csv (2,543 records)
is the same lineage. This script mirrors their pipeline on that source alone.
NOTE: uses the FULL source file (not the working set) because this is a
replication audit of published numbers, not hypothesis formation.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
from analysis_baselines import tokens, zipf_slope, unigram_entropy, conditional_entropy, analyze

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = pd.read_csv(os.path.join(ROOT, "data", "processed", "source_induswebsite.csv"), dtype=str).fillna("")
src["_toks"] = src["Sign_Sequence_Normalized"].map(tokens)
src = src[src["_toks"].map(len) > 0]

views = {
    "raw": src,
    "dedup_exact": src.drop_duplicates(subset=["Sign_Sequence_Normalized"]),
}
out = {}
for name, v in views.items():
    out[name] = analyze(list(v["_toks"]), n_perm=200)
out["_paper"] = {"raw_n": 2511, "dedup_n": 1916, "tokens_raw": 11110, "types": 584,
                  "zipf": -1.492, "cond_H": 3.232, "hapax": 0.332, "mean_len": 4.42}
print(json.dumps(out, indent=2))
with open(os.path.join(ROOT, "data", "derived", "sequence_stats", "arxiv_replication_check.json"), "w") as f:
    json.dump(out, f, indent=2)
