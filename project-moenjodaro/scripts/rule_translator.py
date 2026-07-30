"""RULE-BASED TRANSLATOR — deterministic, rule-ID-traceable translation of every text.

Ordered rules (R1-R12). Every output cites the rules that fired. No free composition:
if no rule matches a token, it renders as [G###] untranslated. Rules derive 1:1 from
verified/supported findings (source noted per rule in TRANSLATION_RULES.md).

Outputs: decipherments/rule_based_translations.csv  (all texts)
         decipherments/TRANSLATION_RULES.md         (the rule table)
         web/public/data/rule_translations.json     (top examples for the site)
"""
import json, os, sys
from collections import Counter
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_decipherments import DECOMP, toks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "decipherments")

NUMV = {"G001":1,"G002":2,"G003":3,"G004":4,"G005":5,"G006":6,"G007":7,
        "G031":1,"G032":2,"G033":3,"G034":2,"G035":6,"G036":3,"G041":3,
        "G013":3,"G015":5,"G016":6,"G017":7,"G018":8,"G019":9,"G055":12}
REG = {**{g:"A" for g in ["G001","G002","G003","G004","G005","G006","G007"]},
       **{g:"B" for g in ["G031","G032","G033","G034","G035","G036","G041"]},
       **{g:"S" for g in ["G013","G015","G016","G017","G018","G019"]}, "G055":"G"}
CRESC = {"G900":"C1","G890":"C1","G892":"C1","G893":"C1","G904":"C2","G908":"C4","G909":"C3","G798":"C2p","G906":"C1f","G905":"C1x"}
NOUN = {"G220":"fish","G240":"fish·crossed","G235":"fish·roofed","G233":"fish·scored",
        "G231":"fish·dotted","G219":"fish·finned","G242":"fish·horned","G243":"fish·scaled",
        "G255":"bird","G803":"leaf·Y","G806":"leaf·veined","G388":"pipal","G384":"pipal·bud",
        "G415":"rake","G416":"rake·double","G840":"lens-pair","G705":"vessel·a","G706":"vessel·b","G700":"vessel·c"}
# G575 carries NO gloss: its retracted reading is on the curation exclusion list
# (approved_findings.json "excluded"); it renders untranslated [G575] by design.
EMB = {"G817":"oval","G820":"wheel","G861":"diamond","G920":"boat","G921":"boat·small",
       "G550":"hourglass","G692":"X-heavy","G503":"cone","G790":"ring","G368":"pennant","G850":"diamond·2"}
PERS = {"G090":"person","G100":"person·2","G140":"whisk-bearer","G151":"elder·1","G154":"elder·2","G156":"elder·3","G125":"bowman","G142":"person+2"}
CLOSE = {"G740":"T1","G741":"T1·marked","G742":"T1·toothed","G400":"T2·tablet","G520":"T3·noun-class","G390":"T4","G405":"T4·rake","G407":"T4·harrow","G617":"T5·plot","G615":"T5","G527":"T6"}
BONDS = [("G760","G740","CLOSE[T1·authority]","R2a"),("G255","G435","«block-1a»","R2b"),
         ("G435","G690","«block-1b»","R2b"),("G692","G060","EMBLEM[X-heavy·linked]","R2c"),
         ("G817","G002","EMBLEM[oval-2]","R2d"),("G861","G002","EMBLEM[diamond-2]","R2d"),
         ("G820","G002","EMBLEM[wheel-2]","R2d")]

def translate(seq):
    fired = set(); toks2 = seq[:]
    # R2: bonded units (leftmost-first single pass)
    out = []; i = 0
    while i < len(toks2):
        matched = False
        if i+2 < len(toks2) and toks2[i] == "G001" and toks2[i+1] == "G840" and toks2[i+2] == "G001":
            out.append(("STAMP[1·lens·1]", "R2e")); fired.add("R2e"); i += 3; matched = True
        if not matched:
            for a, b, unit, rid in BONDS:
                if i+1 < len(toks2) and toks2[i] == a and toks2[i+1] == b:
                    out.append((unit, rid)); fired.add(rid); i += 2; matched = True; break
        if not matched:
            out.append((toks2[i], None)); i += 1
    # R3-R8: token classification + local syntax
    parts = []
    j = 0
    while j < len(out):
        t, pre = out[j]
        nxt = out[j+1][0] if j+1 < len(out) else None
        if pre:  # already a unit
            parts.append(t)
        elif t in NUMV and isinstance(nxt, str) and nxt in NOUN:
            parts.append(f"{NUMV[t]}{REG.get(t,'')}×{NOUN[nxt]}"); fired.add("R4"); j += 2; continue
        elif t in NOUN and isinstance(nxt, str) and nxt in NUMV:
            parts.append(f"{NOUN[t]}:{NUMV[nxt]}{REG.get(nxt,'')}(enum)"); fired.add("R5"); j += 2; continue
        elif t in NUMV:
            parts.append(f"{NUMV[t]}{REG.get(t,'')}"); fired.add("R3")
        elif t in CRESC:
            parts.append(f"CRESC[{CRESC[t]}]"); fired.add("R6")
        elif t in NOUN:
            parts.append(f"«{NOUN[t]}»"); fired.add("R7")
        elif t in EMB and j == 0:
            parts.append(f"HOUSE[{EMB[t]}]:"); fired.add("R8")
        elif t in EMB:
            parts.append(f"mark[{EMB[t]}]"); fired.add("R8b")
        elif t in PERS:
            parts.append(f"PERSON[{PERS[t]}]"); fired.add("R9")
        elif t in CLOSE and j == len(out)-1:
            parts.append(f"—CLOSE[{CLOSE[t]}]"); fired.add("R10")
        elif t in CLOSE:
            parts.append(f"close[{CLOSE[t]}]·medial"); fired.add("R10b")
        else:
            parts.append(f"[{t}]"); fired.add("R12")
        j += 1
    if out and out[-1][0] not in CLOSE and not (out[-1][1] == "R2a"):
        parts.append("(open-record)"); fired.add("R11")
    return " ".join(parts), sorted(fired)

df = pd.read_csv(os.path.join(ROOT, "data/processed/harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_r"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_r"].map(len) > 0]
df["_r"] = df.apply(lambda r: r["_r"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_r"])), axis=1)
df["_d"] = df["_r"].map(lambda s: [x for t in s for x in DECOMP.get(t, [t])])

rows = []
rule_use = Counter()
for _, r in df.iterrows():
    tr, fired = translate(r["_d"])
    rule_use.update(fired)
    unt = tr.count("[G")
    rows.append({"Artifact_ID": r["Artifact_ID"], "Site": r["Find_Spot"],
                 "Sequence": " ".join(r["_d"]), "Rule_Translation": tr,
                 "Rules_Fired": "+".join(fired), "Untranslated_Tokens": unt})
o = pd.DataFrame(rows)
o.to_csv(os.path.join(OUT, "rule_based_translations.csv"), index=False)
full = o[o["Untranslated_Tokens"] == 0]
sample = pd.concat([full[full["Sequence"].str.count(" ") >= 5].head(12), full.head(6)]).drop_duplicates("Artifact_ID")
json.dump({"rule_usage": dict(rule_use.most_common()),
           "n_texts": len(o), "fully_rule_translated": int((o["Untranslated_Tokens"] == 0).sum()),
           "examples": sample.to_dict(orient="records")},
          open(os.path.join(ROOT, "web", "public", "data", "rule_translations.json"), "w"), indent=0)
print(json.dumps({"texts": len(o), "fully_rule_translated": int((o['Untranslated_Tokens']==0).sum()),
                  "rule_usage": dict(rule_use.most_common())}, indent=1))
