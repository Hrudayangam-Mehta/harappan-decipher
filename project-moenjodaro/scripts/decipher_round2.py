"""ROUND-2 ITERATIVE DECIPHERMENT.

Loop: (1) classify INTENT of round-1 readings from verified structure;
      (2) cluster texts into template families (shared skeletons);
      (3) induce candidate glosses for UNREAD signs from the slots they occupy
          inside intent-classified texts (assumption A13, EXPERIMENTAL);
      (4) re-read the corpus with the induced lexicon -> round-2 readings;
      (5) emit prose translations for the most accurately matched texts.

Rebus update baked in: fish family glossed as counted commodity (celestial reading
FAILED the P5 stress test; see data/derived/sequence_stats/rebus_stress_test.json).
New formula from the stress test: [7s][GATE][RECEIVED] (G017 G575/G585 G740).

Outputs: decipherments/round2_readings.csv
         decipherments/round2_induced_lexicon.csv
         decipherments/round2_intents.csv
         (translations_round2.md is authored from these by the analyst)
"""
from __future__ import annotations
import json, os, sys
from collections import Counter, defaultdict
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_decipherments import LEX, DECOMP, toks  # reuse round-1 lexicon

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "decipherments")

NUM = {g for g, (t, a, c) in LEX.items() if a in ("A3", "A4")}
NOUN = {g for g, (t, a, c) in LEX.items() if a == "A7"}
HEAD = {g for g, (t, a, c) in LEX.items() if a == "A8"}
OPER = {g for g, (t, a, c) in LEX.items() if a == "A6"}
JAR = {"G740", "G741", "G742", "G760"}

df = pd.read_csv(os.path.join(ROOT, "data", "processed", "harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_r"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_r"].map(len) > 0]
df["_r"] = df.apply(lambda r: r["_r"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_r"])), axis=1)
df["_d"] = df["_r"].map(lambda s: [x for t in s for x in DECOMP.get(t, [t])])

# ---------- 1. intent classification ----------
def intent(seq):
    S = set(seq)
    has_qty = bool(S & NUM)
    qty_noun_pairs = sum(1 for a, b in zip(seq, seq[1:]) if a in NUM and b in NOUN)
    if len(seq) >= 3 and all(t in NUM or t in JAR for t in seq) and seq[-1] in JAR:
        return "RECEIPT_PURE"                    # quantities + jar only
    if "G017" in seq and ("G575" in seq or "G585" in seq) and seq[-1] in JAR:
        return "GATE_FORMULA"                    # [7s][GATE][RECEIVED] discovery
    if seq[-1] == "G400":
        return "TABLET_RECORD"
    if seq[-1] in {"G617", "G615"}:
        return "ALLOTMENT"
    if qty_noun_pairs >= 2:
        return "LEDGER_MULTI"
    if seq[0] in HEAD and has_qty and seq[-1] in OPER:
        return "ENTITLEMENT"
    if seq[0] in HEAD and seq[-1] in OPER:
        return "ENTITLEMENT_NO_QTY"
    if has_qty and seq[-1] in JAR:
        return "RECEIPT"
    if not has_qty and len(S & OPER) == 0 and len(seq) <= 3:
        return "EMBLEM_SHORT"
    if seq[-1] in OPER:
        return "CLOSED_RECORD"
    return "UNCLASSIFIED"

df["_intent"] = df["_d"].map(intent)

# ---------- 2. template families ----------
fam = defaultdict(list)
for idx, s in zip(df.index, df["_d"]):
    if len(s) >= 3:
        for i in range(len(s) - 2):
            fam[tuple(s[i:i+3])].append(idx)
text_family = defaultdict(set)
for tri, idxs in fam.items():
    if len(set(idxs)) >= 3:
        for i in idxs:
            text_family[i].add(tri)

# propagate intent within trigram families (majority vote over classified co-members)
fam_intent = {}
for tri, idxs in fam.items():
    votes = Counter(df.loc[i, "_intent"] for i in set(idxs) if df.loc[i, "_intent"] != "UNCLASSIFIED")
    if votes:
        top, n = votes.most_common(1)[0]
        if n >= 3:
            fam_intent[tri] = top
prop = 0
for i in df.index:
    if df.loc[i, "_intent"] == "UNCLASSIFIED" and i in text_family:
        votes = Counter(fam_intent[t] for t in text_family[i] if t in fam_intent)
        if votes:
            df.loc[i, "_intent"] = "~" + votes.most_common(1)[0][0]   # ~ = family-propagated
            prop += 1

# ---------- 3. slot-based gloss induction for unread signs ----------
slots = defaultdict(Counter)
for s, it in zip(df["_d"], df["_intent"]):
    it = it.lstrip("~")
    for i, t in enumerate(s):
        if t in LEX:
            continue
        feats = []
        if i == 0: feats.append("initial")
        if i == len(s) - 1: feats.append("final")
        if i > 0 and s[i-1] in NUM: feats.append("after_qty")
        if i + 1 < len(s) and s[i+1] in NUM: feats.append("before_qty")
        if i + 1 < len(s) and s[i+1] in JAR: feats.append("before_jar")
        if i + 1 == len(s) - 1 and s[-1] in OPER: feats.append("preterminal")
        for f in feats or ["medial_plain"]:
            slots[t][f"{it}|{f}"] += 1
        slots[t]["_n"] += 1

induced = {}
rows = []
for g, c in slots.items():
    n = c["_n"]
    if n < 5:
        continue
    feats = Counter()
    for k, v in c.items():
        if k == "_n":
            continue
        _, f = k.split("|")
        feats[f] += v
    top_f, nf = feats.most_common(1)[0]
    share = nf / n
    gloss, conf = None, 0
    if top_f == "after_qty" and share >= 0.4:
        gloss, conf = f"GOOD?[{g}]", 35
    elif top_f == "initial" and share >= 0.5:
        gloss, conf = f"HEADER?[{g}]", 30
    elif top_f in ("before_jar", "preterminal") and share >= 0.4:
        gloss, conf = f"MODIF?[{g}]", 25
    elif top_f == "final" and share >= 0.5:
        gloss, conf = f"CLOSER?[{g}]", 30
    if gloss:
        induced[g] = (gloss, "A13", conf)
    rows.append({"sign": g, "n": n, "top_slot": top_f, "slot_share": round(share, 2),
                 "induced_gloss": gloss or "", "confidence": conf})
pd.DataFrame(rows).sort_values("n", ascending=False).to_csv(
    os.path.join(OUT, "round2_induced_lexicon.csv"), index=False)

# ---------- 4. round-2 readings ----------
LEX2 = {**LEX, **induced}
out_rows = []
for _, r in df.iterrows():
    seq = r["_d"]
    glosses, confs, hit = [], [], 0
    for t in seq:
        if t in LEX2:
            g, aid, cc = LEX2[t]
            glosses.append(g); confs.append(cc); hit += 1
        else:
            glosses.append(f"⟨{t}⟩")
    out_rows.append({
        "Artifact_ID": r["Artifact_ID"], "Find_Spot": r["Find_Spot"], "Motif_Class": r["Motif_Class"],
        "Object_Type": r["Object_Type"], "Intent": r["_intent"],
        "Sequence_Reading_Order": " ".join(seq), "Functional_Reading": " · ".join(glosses),
        "Coverage": round(hit / len(seq), 2), "Mean_Confidence": round(sum(confs) / len(confs), 1) if confs else 0,
        "Length": len(seq), "Tier": "EXPERIMENTAL",
    })
o = pd.DataFrame(out_rows).sort_values(["Coverage", "Mean_Confidence", "Length"], ascending=[False, False, False])
o.to_csv(os.path.join(OUT, "round2_readings.csv"), index=False)
df[["Artifact_ID", "_intent"]].rename(columns={"_intent": "Intent"}).to_csv(
    os.path.join(OUT, "round2_intents.csv"), index=False)

r1 = pd.read_csv(os.path.join(OUT, "readings_all.csv"), dtype=str)
stats = {
    "intent_distribution": dict(Counter(df["_intent"]).most_common()),
    "family_propagated": prop,
    "induced_glosses": len(induced),
    "coverage_round1_mean": round(pd.to_numeric(r1["Coverage"]).mean(), 3),
    "coverage_round2_mean": round(o["Coverage"].mean(), 3),
    "full_coverage_len4_round2": int(((o["Coverage"] >= 0.99) & (o["Length"] >= 4)).sum()),
}
json.dump(stats, open(os.path.join(OUT, "round2_stats.json"), "w"), indent=1)
print(json.dumps(stats, indent=1))
