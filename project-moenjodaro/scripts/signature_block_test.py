"""ROUND-3 LEAP TEST: are RARE signs enriched in post-operator tail blocks?

Claim (A14 candidate): in texts where the jar operator G740 occurs NON-finally,
the block AFTER the first G740 is a party/signature slot; rare signs (corpus
freq <= 3, incl. hapax) should concentrate there vs before it.
Control: length-matched expectation from within-text position alone (rare signs
could trivially prefer text-ends); so ALSO compare rare-sign rate in final
positions of ordinary final-G740 texts vs in tail blocks.
"""
import os, sys, json
from collections import Counter
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_decipherments import DECOMP, toks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
df = pd.read_csv(os.path.join(ROOT, "data/processed/harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_r"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_r"].map(len) > 0]
df["_r"] = df.apply(lambda r: r["_r"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_r"])), axis=1)
df["_d"] = df["_r"].map(lambda s: [x for t in s for x in DECOMP.get(t, [t])])

freq = Counter(t for s in df["_d"] for t in s)
RARE = {t for t, c in freq.items() if c <= 3}

pre_tok = post_tok = pre_rare = post_rare = 0
n_multi = 0
tail_lens = []
for s in df["_d"]:
    if "G740" in s and s[-1] != "G740" and len(s) >= 5:
        i = s.index("G740")
        head, tail = s[:i], s[i+1:]
        if not tail:
            continue
        n_multi += 1
        tail_lens.append(len(tail))
        pre_tok += len(head); post_tok += len(tail)
        pre_rare += sum(1 for t in head if t in RARE)
        post_rare += sum(1 for t in tail if t in RARE)

# control: rare rate at the LAST 3 positions of ordinary (final-G740) texts of len>=5
ctrl_tok = ctrl_rare = 0
for s in df["_d"]:
    if len(s) >= 5 and s[-1] == "G740":
        seg = s[-4:-1]
        ctrl_tok += len(seg)
        ctrl_rare += sum(1 for t in seg if t in RARE)

from scipy.stats import fisher_exact
odds, p = fisher_exact([[post_rare, post_tok - post_rare], [pre_rare, pre_tok - pre_rare]])
res = {
    "n_multi_record_texts": n_multi,
    "mean_tail_len": round(sum(tail_lens)/len(tail_lens), 2),
    "rare_rate_head": round(pre_rare/pre_tok, 4),
    "rare_rate_tail": round(post_rare/post_tok, 4),
    "enrichment_tail_vs_head": round((post_rare/post_tok)/(pre_rare/pre_tok), 2),
    "fisher_p": float(f"{p:.2e}"),
    "control_rare_rate_pre_terminal_ordinary": round(ctrl_rare/ctrl_tok, 4),
    "rare_defined_as": "corpus freq <= 3 (decomposed working set)",
}
json.dump(res, open(os.path.join(ROOT, "data/derived/sequence_stats/signature_block_test.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
