"""HELD-OUT VALIDATION — opened once, 2026-07-08.

Pre-registered claims (from working-set analysis, reports/structural_analysis.md):
  C1  G740 is terminal-enriched: share of reading-final slots >= 20% (working: ~25%)
  C2  Lens-family {G817,G820,G861,G920} initial share >= 3x their final share
  C3  [numeral][fish]: stroke numerals precede fish-family more often than follow (ratio > 1.5)
  C4  [crescent][G740] adjacency occurs and exceeds [G740][crescent] (ratio > 1.5)
  C5  Entropy funnel: H(final) < H(medial) < H(initial) for len>=3 texts
  C6  K2 non-repetition >= 90%
  C7  Numeral value 2 is the modal value with share >= 35% of stroke-numeral tokens
Each claim -> VERIFIED if it holds on the held-out set, else DEMOTED.
"""
import json, math, os
from collections import Counter
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
held = pd.read_csv(os.path.join(ROOT, "data", "processed", "held_out_test_set.csv"), dtype=str).fillna("")
held = held[held["Sign_System"] == "G"]

def toks(seq):
    return [t for t in str(seq).split() if t and t not in {"/", "?"} and not t.endswith("000")]

held["_toks"] = held["Sign_Sequence_Normalized"].map(toks)
held = held[held["_toks"].map(len) > 0]
held["_toks"] = held.apply(lambda r: r["_toks"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_toks"])), axis=1)
seqs = [s for s in held["_toks"] if len(s) >= 2]

LENS = {"G817", "G820", "G861", "G920"}
FISH = {"G219", "G220", "G222", "G226", "G231", "G232", "G233", "G234", "G235", "G236", "G240", "G241", "G242", "G243"}
STROKES = {"G001","G002","G003","G004","G005","G006","G007","G031","G032","G033","G034","G035","G036","G041","G013","G014","G015","G016","G017","G018","G019","G055","G056"}
CRESC = {"G890","G892","G893","G896","G897","G900","G904","G905","G906","G908","G909","G798"}
VAL = {"G001":1,"G002":2,"G003":3,"G004":4,"G005":5,"G006":6,"G007":7,"G031":1,"G032":2,"G033":3,"G034":2,"G035":6,"G036":3,"G041":3}

def H(c):
    n = sum(c.values())
    return -sum((v/n)*math.log2(v/n) for v in c.values()) if n else 0

res = {}
finals = Counter(s[-1] for s in seqs)
res["C1"] = {"g740_final_share": round(finals["G740"]/sum(finals.values()), 3), "pass": finals["G740"]/sum(finals.values()) >= 0.20}
ini = Counter(s[0] for s in seqs); fin = finals
lens_i = sum(ini[g] for g in LENS)/sum(ini.values()); lens_f = sum(fin[g] for g in LENS)/sum(fin.values())
res["C2"] = {"lens_initial_share": round(lens_i,3), "lens_final_share": round(lens_f,4), "pass": lens_i >= 3*lens_f}
nf = sum(1 for s in seqs for a,b in zip(s,s[1:]) if a in STROKES and b in FISH)
fn = sum(1 for s in seqs for a,b in zip(s,s[1:]) if a in FISH and b in STROKES)
res["C3"] = {"num_then_fish": nf, "fish_then_num": fn, "pass": nf >= 1.5*max(fn,1)}
cj = sum(1 for s in seqs for a,b in zip(s,s[1:]) if a in CRESC and b == "G740")
jc = sum(1 for s in seqs for a,b in zip(s,s[1:]) if a == "G740" and b in CRESC)
res["C4"] = {"crescent_then_jar": cj, "jar_then_crescent": jc, "pass": cj >= 1.5*max(jc,1)}
e3 = [s for s in seqs if len(s) >= 3]
Hi = H(Counter(s[0] for s in e3)); Hm = H(Counter(t for s in e3 for t in s[1:-1])); Hf = H(Counter(s[-1] for s in e3))
res["C5"] = {"H_initial": round(Hi,3), "H_medial": round(Hm,3), "H_final": round(Hf,3), "pass": Hf < Hm < Hi}
nr = sum(1 for s in seqs if len(set(s)) == len(s))/len(seqs)
res["C6"] = {"non_repetition": round(nr,4), "pass": nr >= 0.90}
vals = Counter(VAL[t] for s in held["_toks"] for t in s if t in VAL)
tot = sum(vals.values())
res["C7"] = {"value_dist": dict(sorted(vals.items())), "share_2": round(vals[2]/tot,3), "modal": vals.most_common(1)[0][0], "pass": vals.most_common(1)[0][0]==2 and vals[2]/tot >= 0.35}
res["_n_heldout_texts"] = len(held)
res["_verdict"] = {k: ("VERIFIED" if v.get("pass") else "DEMOTED") for k,v in res.items() if isinstance(v,dict) and "pass" in v}
json.dump(res, open(os.path.join(ROOT,"data","derived","sequence_stats","heldout_validation.json"),"w"), indent=1)
print(json.dumps(res, indent=1))
