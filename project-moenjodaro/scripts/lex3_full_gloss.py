"""LEX3 — Fable's own functional glosses for EVERY sign not yet strongly read (A15).

Method (fully mechanical + my vision taxonomy, so it is reproducible and falsifiable):
  FAMILY  = Visual_Class from gsign_visual_taxonomy.csv where I read the glyph directly;
            otherwise extrapolated from the nearest taxonomized code within +/-6
            (the font orders shape-series contiguously: claws 290-306, bowties 540-565,
            jars 740-773, lenses 790-845...), else UNKNOWN-FORM.
  ROLE    = behavioral slot from the working corpus (reading order, decomposed):
            HEAD   if initial-share >= 0.45          (opens records)
            CLOSE  if final-share  >= 0.45           (closes records)
            GOOD   if after-quantity share >= 0.30   (counted item)
            MOD    if pre-terminal share >= 0.35     (modifies the close)
            ITEM   otherwise-medial                  (payload member)
            RARE   n < 3 (role unassignable)
  GLOSS   = FAMILY-ROLE? at confidence 20-40 (HYPOTHETICAL, A15).
Every gloss is a testable claim: the role predicts future positional behavior.
Outputs: decipherments/lex3_full_glosses.csv + coverage report.
"""
from __future__ import annotations
import json, os, sys
from collections import Counter, defaultdict
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_decipherments import LEX, DECOMP, toks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tax = pd.read_csv(os.path.join(ROOT, "data/derived/annotations/gsign_visual_taxonomy.csv"), dtype=str).fillna("")
fam_direct = {r["Sign_ID"]: r["Visual_Class"] for _, r in tax.iterrows() if r["Visual_Class"]}
signs = pd.read_csv(os.path.join(ROOT, "data/processed/sidecar_induswebsite_signs.csv"), dtype=str).fillna("")
all_ids = [s for s in signs["Sign_ID"] if s.startswith("G")]

def gnum(g):
    return int(g[1:])

tax_nums = sorted((gnum(g), f) for g, f in fam_direct.items())
def family(g):
    if g in fam_direct:
        return fam_direct[g], "vision"
    n = gnum(g)
    best, bd = None, 99
    for tn, f in tax_nums:
        d = abs(tn - n)
        if d < bd:
            best, bd = f, d
    if bd <= 6:
        return best, f"series±{bd}"
    return "UNKNOWN-FORM", "none"

df = pd.read_csv(os.path.join(ROOT, "data/processed/harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_r"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_r"].map(len) > 0]
df["_r"] = df.apply(lambda r: r["_r"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_r"])), axis=1)
df["_d"] = df["_r"].map(lambda s: [x for t in s for x in DECOMP.get(t, [t])])

NUMALL = {g for g, (t, a, c) in LEX.items() if a in ("A3", "A4")}
OPER = {g for g, (t, a, c) in LEX.items() if a == "A6"}
stats = defaultdict(lambda: {"n": 0, "ini": 0, "fin": 0, "aq": 0, "pt": 0})
for s in df["_d"]:
    L = len(s)
    for i, t in enumerate(s):
        st = stats[t]
        st["n"] += 1
        if i == 0: st["ini"] += 1
        if i == L - 1: st["fin"] += 1
        if i > 0 and s[i-1] in NUMALL: st["aq"] += 1
        if i == L - 2 and s[-1] in OPER: st["pt"] += 1

ROLE_WORD = {"HEAD": "opener", "CLOSE": "closer", "GOOD": "counted-item",
             "MOD": "close-modifier", "ITEM": "payload-item", "RARE": "rare-unplaceable"}
rows = []
for g in all_ids:
    strong = g in LEX and LEX[g][2] >= 45
    if strong:
        continue
    st = stats.get(g, {"n": 0, "ini": 0, "fin": 0, "aq": 0, "pt": 0})
    n = st["n"]
    if n >= 3:
        shares = {"HEAD": st["ini"]/n, "CLOSE": st["fin"]/n, "GOOD": st["aq"]/n, "MOD": st["pt"]/n}
        role = "ITEM"
        if shares["HEAD"] >= 0.45: role = "HEAD"
        elif shares["CLOSE"] >= 0.45: role = "CLOSE"
        elif shares["GOOD"] >= 0.30: role = "GOOD"
        elif shares["MOD"] >= 0.35: role = "MOD"
        conf = 40 if n >= 10 else 30
    else:
        role, conf = "RARE", 20
    fam, src = family(g)
    prior = LEX.get(g, ("", "", 0))
    gloss = f"{fam}·{role}?"
    rows.append({"sign": g, "n_corpus": n, "family": fam, "family_source": src,
                 "role": role, "role_word": ROLE_WORD[role], "gloss": gloss,
                 "confidence": conf, "assumption": "A15",
                 "prior_gloss": prior[0], "prior_conf": prior[2],
                 "evidence": f"ini={st['ini']} fin={st['fin']} after_qty={st['aq']} preterm={st['pt']} of n={n}"})
out = pd.DataFrame(rows).sort_values("n_corpus", ascending=False)
out.to_csv(os.path.join(ROOT, "decipherments", "lex3_full_glosses.csv"), index=False)

# coverage with LEX + LEX3
lex3 = {r["sign"]: (r["gloss"], "A15", r["confidence"]) for _, r in out.iterrows()}
def cov(seqs, L2):
    tok = sum(len(s) for s in seqs)
    hit = sum(1 for s in seqs for t in s if t in LEX or t in L2)
    return hit / tok
seqs = list(df["_d"])
report = {"signs_glossed_A15": len(rows),
          "coverage_LEX_only": round(cov(seqs, {}), 4),
          "coverage_LEX_plus_LEX3": round(cov(seqs, lex3), 4),
          "role_distribution": dict(Counter(r["role"] for r in rows)),
          "family_source": dict(Counter(r["family_source"] == "vision" and "vision" or (r["family_source"] == "none" and "unknown" or "series") for r in rows))}
json.dump(report, open(os.path.join(ROOT, "decipherments", "lex3_report.json"), "w"), indent=1)
print(json.dumps(report, indent=1))
