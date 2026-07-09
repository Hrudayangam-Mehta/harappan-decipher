"""ROUND 6 — period-true child-eye relabel (LEX4) + sign constellations + complete readings.

LEX4: every strong gloss relabeled as the OBJECT a Mohenjo-daro child would name —
constrained to things attested in the Indus material record (looms & combs, fishhooks,
storage jars, spindle whorls, boats, carts, harrows, rope & knots, drying racks,
balance pans, kilns, standards) — functional role kept in brackets.

CONSTELLATIONS: frequent order-free sign TRIOS (>=3 signs co-occurring in >=8 texts),
greedily deduped; for each, ALL working texts containing the trio are deciphered.

Outputs: decipherments/lex4_period_labels.csv
         decipherments/readings_complete_v2.csv   (ALL 3,593 texts, LEX4 voice)
         decipherments/constellation_readings.csv (every text of every constellation)
         decipherments/round6_constellations.md
"""
import json, os, sys
from collections import Counter, defaultdict
from itertools import combinations
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_decipherments import LEX, DECOMP, toks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "decipherments")

LEX4 = {  # sign: child/period label  [functional role kept]
 "G740": "big-eared storage jar [record closed]", "G741": "marked storage jar [closed]",
 "G742": "toothed storage jar [closed]", "G760": "jar with carrying-prongs [authority close]",
 "G400": "loom-comb / weaver's reed [tablet close]", "G520": "arrow [dispatch close]",
 "G390": "forked branch [close]", "G405": "winnowing rake [close]", "G407": "harrow on pole [close]",
 "G617": "sown field plot [allotment]", "G615": "field plot [allotment]", "G527": "triple loom-flag [filed]",
 "G700": "cup with a stick in it [measured]", "G705": "cup with a seed [jar-of-grain?]",
 "G706": "cup with a sprout [jar-of-drink?]",
 "G220": "fish", "G240": "trussed fish (tied for drying)", "G235": "fish under a drying roof",
 "G233": "gutted fish (scored)", "G231": "salted fish (dotted)", "G219": "fish with fins up",
 "G242": "horned fish", "G243": "fresh fish (scaled)",
 "G255": "perched bird", "G803": "leaf with a Y-vein", "G806": "leaf with branch-veins",
 "G388": "pipal leaf (the king-tree)", "G384": "budding pipal",
 "G415": "standing rake", "G416": "double rake", "G840": "two balance-pans (a weighing)",
 "G845": "crossed balance-pans", "G850": "bead (diamond-cut)",
 "G817": "pierced bead / cowrie [house-mark]", "G820": "spindle-whorl / cartwheel [house-mark]",
 "G861": "notched bead [house-mark]", "G920": "cargo-boat (hull + load) [house-mark]",
 "G921": "little cargo-boat [house-mark]", "G550": "drum / hourglass toy [house-mark]",
 "G692": "crossed sticks, heavy [house-mark]", "G690": "crossed sticks",
 "G503": "kiln / brick-stack", "G790": "ring / bangle", "G368": "woven pennant", "G365": "pennant",
 "G575": "gateway with a peg [checkpoint?]", "G460": "three hills", "G482": "house gable",
 "G090": "standing person [recipient]", "G100": "dancing person [role]",
 "G140": "fly-whisk bearer [attendant]", "G151": "seated elder (robed)", "G154": "robed elder",
 "G156": "elder with head-bar", "G125": "bowman", "G142": "person with two staves",
 "G176": "rope knot [binds the record]", "G590": "standard on a pole (procession sign)",
 "G060": "bent reed [links]", "G435": "fishhook", "G440": "gaff-hook", "G436": "bent hook",
 "G717": "banded horn", "G070": "four-branch pole", "G350": "dragonfly", "G413": "twig",
 "G055": "twelve-stroke tally-grid", "G056": "tally-grid",
 "G798": "two moons back-to-back [big number?]", "G900": "crescent moon [ten?]",
 "G904": "double crescent [twenty?]", "G892": "hatched half-moon [ten?]", "G890": "half-moon",
 "G001": "one stick", "G002": "two sticks", "G003": "three sticks", "G004": "four sticks",
 "G005": "five sticks", "G006": "six sticks", "G007": "seven sticks",
 "G031": "one rod", "G032": "two rods", "G033": "three rods", "G034": "two rods (narrow)",
 "G035": "six rods", "G036": "three rods", "G041": "three rods",
 "G013": "sticks above sticks (3)", "G015": "five stacked", "G016": "six stacked",
 "G017": "seven stacked", "G018": "eight stacked", "G019": "nine stacked",
}
pd.DataFrame([{"sign": k, "period_label": v, "prior_gloss": LEX.get(k, ("",))[0]} for k, v in LEX4.items()]
             ).to_csv(os.path.join(OUT, "lex4_period_labels.csv"), index=False)

def label(t):
    if t in LEX4: return LEX4[t]
    if t in LEX: return LEX[t][0]
    return f"[{t}]"

df = pd.read_csv(os.path.join(ROOT, "data/processed/harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_r"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_r"].map(len) > 0]
df["_r"] = df.apply(lambda r: r["_r"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_r"])), axis=1)
df["_d"] = df["_r"].map(lambda s: [x for t in s for x in DECOMP.get(t, [t])])

# complete readings v2 — EVERY text
rows = [{"Artifact_ID": r["Artifact_ID"], "Find_Spot": r["Find_Spot"], "Object_Type": r["Object_Type"],
         "Motif": r["Motif_Class"], "Length": len(r["_d"]),
         "Sequence": " ".join(r["_d"]),
         "Child_Period_Reading": " · ".join(label(t) for t in r["_d"])}
        for _, r in df.iterrows()]
pd.DataFrame(rows).to_csv(os.path.join(OUT, "readings_complete_v2.csv"), index=False)

# constellations: frequent trios
trio = Counter()
for s in df["_d"]:
    S = sorted(set(s))
    if 3 <= len(S) <= 12:
        for c in combinations(S, 3):
            trio[c] += 1
cands = [(c, n) for c, n in trio.items() if n >= 8]
cands.sort(key=lambda x: -x[1])
picked, used = [], Counter()
for c, n in cands:
    if any(used[g] >= 2 for g in c):
        continue
    picked.append((c, n))
    for g in c: used[g] += 1
    if len(picked) >= 10: break

con_rows = []
md = ["# Round 6 — Sign Constellations, All Member Texts Deciphered",
      "**Child-eye, period-true voice (LEX4).** A constellation = three signs that recur together (order-free) in ≥8 texts. Every working-corpus text containing the full trio is read below/in `constellation_readings.csv`. Tier: EXPERIMENTAL.\n"]
for ci, (c, n) in enumerate(picked, 1):
    members = ", ".join(f"{g} ({label(g)})" for g in c)
    md.append(f"\n## Constellation C{ci} — {n} texts\n**Signs:** {members}\n")
    hits = df[df["_d"].map(lambda s, c=c: set(c) <= set(s))]
    for _, r in hits.iterrows():
        reading = " · ".join(label(t) for t in r["_d"])
        con_rows.append({"Constellation": f"C{ci}", "Signs": "+".join(c), "Artifact_ID": r["Artifact_ID"],
                         "Site": r["Find_Spot"], "Reading": reading})
    for _, r in hits.head(5).iterrows():
        md.append(f"- **{r['Artifact_ID']}** ({r['Find_Spot'] or 'unprov.'}): {' · '.join(label(t) for t in r['_d'])}")
    if len(hits) > 5:
        md.append(f"- …and {len(hits)-5} more in `constellation_readings.csv`")
pd.DataFrame(con_rows).to_csv(os.path.join(OUT, "constellation_readings.csv"), index=False)
with open(os.path.join(OUT, "round6_constellations.md"), "w", encoding="utf8") as f:
    f.write("\n".join(md) + "\n")

print(json.dumps({"complete_readings": len(rows), "constellations": [
    {"signs": "+".join(c), "n_texts": n} for c, n in picked],
    "constellation_texts_total": len(con_rows)}, indent=1))
