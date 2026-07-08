"""Generate assumption-tagged candidate readings ("decipherments") for every
working-corpus text, into decipherments/.

These are FUNCTIONAL readings (what each sign DOES + numeric values), not phonetic
translations. Every gloss traces to an assumption ID in decipherments/ASSUMPTIONS.md.
Tier: EXPERIMENTAL unless the underlying construction is VERIFIED.

Outputs:
  decipherments/readings_all.csv     every text: token glosses, reading, coverage, tier
  decipherments/readings_all.json
  decipherments/showcase.md          best-covered inscriptions, prose readings
"""
from __future__ import annotations
import json, os
from collections import Counter
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "decipherments")
os.makedirs(OUT, exist_ok=True)

def toks(seq):
    return [t for t in str(seq).split() if t and t not in {"/", "?"} and not t.endswith("000")]

DECOMP = {
    "G222": ["G220"], "G226": ["G002","G220","G002"], "G232": ["G002","G231","G002"],
    "G234": ["G002","G220","G002"], "G236": ["G002","G235","G002"], "G241": ["G002","G240","G002"],
    "G048": ["G003"], "G050": ["G035"], "G049": ["G005"],
    "G267": ["G255"], "G269": ["G255"],
    "G804": ["G001","G803","G001"], "G807": ["G001","G806","G001"], "G842": ["G001","G840","G001"],
    "G910": ["G001","G900","G001"], "G912": ["G001","G900","G001"], "G907": ["G001","G906","G001"],
}

# gloss: (text, assumption_id, confidence 0-100)
LEX = {
    # numerals — unit A (short strokes)  [A3, constructions VERIFIED]
    **{g: (f"{v}₁", "A3", 85) for g, v in
       {"G001":1,"G002":2,"G003":3,"G004":4,"G005":5,"G006":6,"G007":7}.items()},
    # unit B (long strokes)
    **{g: (f"{v}₂", "A3", 80) for g, v in
       {"G031":1,"G032":2,"G033":3,"G034":2,"G035":6,"G036":3,"G041":3}.items()},
    # stacked register (values provisional)
    **{g: (f"{v}ₛ", "A3", 55) for g, v in
       {"G013":3,"G015":5,"G016":6,"G017":7,"G018":8,"G019":9}.items()},
    "G055": ("12-GRID", "A3", 60), "G056": ("12-GRID", "A3", 50),
    # crescent denominations [A4]
    "G900": ("TEN?", "A4", 55), "G890": ("TEN?", "A4", 45), "G892": ("TEN?", "A4", 45),
    "G893": ("TEN?", "A4", 40), "G904": ("TWENTY?", "A4", 50), "G908": ("FORTY?", "A4", 35),
    "G909": ("THIRTY?", "A4", 35), "G798": ("PAIRED-TEN?", "A4", 45), "G906": ("TEN-FACING?", "A4", 35),
    "G905": ("TEN+?", "A4", 35),
    # terminal operators [A6]
    "G740": ("RECEIVED/DUE", "A6", 70), "G741": ("RECEIVED(marked)", "A6", 55),
    "G742": ("RECEIVED(marked)", "A6", 50), "G760": ("RECEIVED-BY-AUTHORITY?", "A6", 45),
    "G400": ("RECORDED", "A6", 60), "G520": ("ISSUED?", "A6", 50), "G390": ("CLOSED?", "A6", 45),
    "G405": ("CLOSED?(rake)", "A6", 40), "G407": ("CLOSED?(rake)", "A6", 40),
    "G700": ("MEASURED-OUT?", "A6", 45), "G617": ("ALLOTMENT?", "A6", 40), "G615": ("ALLOTMENT?", "A6", 40),
    "G527": ("FILED?", "A6", 35),
    # commodity / countable nouns [A7]
    "G220": ("FISH₁", "A7", 65), "G240": ("FISH₂(crossed)", "A7", 60),
    "G235": ("FISH₃(roofed)", "A7", 60), "G233": ("FISH₄(marked)", "A7", 55),
    "G231": ("FISH₅(dotted)", "A7", 55), "G219": ("FISH₆", "A7", 45),
    "G242": ("FISH(horned)", "A7", 40), "G243": ("FISH(scaled)", "A7", 40),
    "G255": ("BIRD", "A7", 50), "G803": ("LEAF₁", "A7", 45), "G806": ("LEAF₂", "A7", 45),
    "G840": ("DOUBLE-LENS-GOOD?", "A7", 35), "G845": ("DOUBLE-LENS-GOOD?", "A7", 30),
    "G415": ("RAKE-GOOD?", "A7", 35), "G416": ("RAKE-GOOD?(dbl)", "A7", 30),
    "G705": ("JAR-OF-X₁", "A7", 45), "G706": ("JAR-OF-X₂", "A7", 45),
    "G388": ("PIPAL", "A7", 45), "G384": ("PIPAL(bud)", "A7", 35),
    # header / issuer marks [A8]
    "G820": ("OFFICE-WHEEL", "A8", 55), "G817": ("OFFICE-OVAL", "A8", 55),
    "G861": ("OFFICE-DIAMOND", "A8", 55), "G920": ("OFFICE-CURVE", "A8", 45),
    "G550": ("OFFICE-HOURGLASS", "A8", 45), "G692": ("OFFICE-X", "A8", 40),
    "G690": ("MARK-X", "A8", 35), "G503": ("OFFICE-CONE", "A8", 40),
    "G790": ("OFFICE-RING", "A8", 35), "G368": ("BANNER", "A8", 40), "G365": ("BANNER", "A8", 35),
    "G575": ("GATE-MARK", "A8", 35), "G850": ("OFFICE-DIAMOND₂", "A8", 35),
    # roles / animates [A9]
    "G090": ("PERSON/SERVANT", "A9", 50), "G100": ("PERSON₂", "A9", 45),
    "G140": ("WHISK-BEARER", "A9", 45), "G151": ("DIGNITARY₁", "A9", 40),
    "G154": ("DIGNITARY₂", "A9", 40), "G156": ("DIGNITARY₃", "A9", 40),
    "G125": ("ARCHER?", "A9", 30), "G142": ("PERSON+2", "A9", 30),
    # connectives / unclassified frequent [A10]
    "G060": ("(link)", "A10", 30), "G176": ("(bond)", "A10", 30), "G590": ("STANDARD", "A10", 35),
    "G435": ("(hook)", "A10", 25), "G440": ("(hook)", "A10", 25), "G436": ("(hook)", "A10", 25),
    "G460": ("PEAKS", "A10", 30), "G530": ("(bowtie-x)", "A10", 20), "G482": ("(gable)", "A10", 25),
    "G923": ("(arc)", "A10", 20), "G717": ("(horn)", "A10", 20), "G070": ("POLE-4", "A10", 25),
    "G495": ("(tusk)", "A10", 20), "G350": ("(insect)", "A10", 20), "G413": ("TWIG", "A10", 25),
}

df = pd.read_csv(os.path.join(ROOT, "data", "processed", "harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_raw"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_raw"].map(len) > 0]
df["_read"] = df.apply(lambda r: r["_raw"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_raw"])), axis=1)
df["_dec"] = df["_read"].map(lambda s: [x for t in s for x in DECOMP.get(t, [t])])

rows = []
for _, r in df.iterrows():
    seq = r["_dec"]
    glosses, conf, hit = [], [], 0
    for t in seq:
        if t in LEX:
            g, aid, c = LEX[t]
            glosses.append(f"{g}")
            conf.append(c)
            hit += 1
        else:
            glosses.append(f"⟨{t}⟩")
    coverage = hit / len(seq)
    rows.append({
        "Artifact_ID": r["Artifact_ID"], "Find_Spot": r["Find_Spot"], "Motif_Class": r["Motif_Class"],
        "Object_Type": r["Object_Type"], "Reading_Direction": r["Reading_Direction"],
        "Sequence_Reading_Order": " ".join(seq),
        "Functional_Reading": " · ".join(glosses),
        "Coverage": round(coverage, 2), "Mean_Confidence": round(sum(conf)/len(conf), 1) if conf else 0,
        "Length": len(seq), "Tier": "EXPERIMENTAL",
    })
out = pd.DataFrame(rows).sort_values(["Coverage", "Length"], ascending=[False, False])
out.to_csv(os.path.join(OUT, "readings_all.csv"), index=False)
out.to_json(os.path.join(OUT, "readings_all.json"), orient="records", force_ascii=False, indent=1)

full = out[(out["Coverage"] >= 0.99) & (out["Length"] >= 4)]
stats = {"texts": len(out), "full_coverage_len4plus": len(full),
         "coverage>=0.8": int((out["Coverage"] >= 0.8).sum()),
         "coverage>=0.6": int((out["Coverage"] >= 0.6).sum()),
         "mean_coverage": round(out["Coverage"].mean(), 3)}
print(json.dumps(stats, indent=1))
print(full.head(30)[["Artifact_ID","Find_Spot","Sequence_Reading_Order","Functional_Reading"]].to_string(index=False))
