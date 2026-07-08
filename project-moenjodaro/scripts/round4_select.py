"""Round-4 candidate selection: linked, fully-strong-glossable, image-bearing texts
not used in any previous showcase. For each candidate print a full dossier:
tokens w/ gloss+conf, parallel texts (shared >=3-grams), near-duplicates, image path.
"""
import os, sys
from collections import defaultdict
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_decipherments import LEX, DECOMP, toks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USED = {"LIPI:228.1","LIPI:3801.1","LIPI:2824.1","LIPI:3239.1","LIPI:1906.1","LIPI:52.1","IWDB:52",
        "LIPI:2768.1","LIPI:2853.1","LIPI:1898.1","LIPI:3779.1","LIPI:2582.1","LIPI:2644.1",
        "LIPI:3150.1","LIPI:99.1","LIPI:1073.1","LIPI:1885.1","LIPI:1971.1","IWDB:1971",
        "LIPI:1020.1","LIPI:3077.1","LIPI:2551.1","LIPI:2757.1","LIPI:2832.1","LIPI:5361.1",
        "LIPI:1536.1","LIPI:4010.1","LIPI:317.1","LIPI:1103.1","LIPI:2063.1","LIPI:3711.1",
        "SSC:2000-2500:147","SSC:750-1000:148","SSC:1-100:75","SSC:2500-3000:324","LIPI:2566.1"}

df = pd.read_csv(os.path.join(ROOT, "data/processed/harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_r"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_r"].map(len) > 0]
df["_r"] = df.apply(lambda r: r["_r"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_r"])), axis=1)
df["_d"] = df["_r"].map(lambda s: [x for t in s for x in DECOMP.get(t, [t])])

# index n-grams for linkage
tri_idx = defaultdict(set)
for aid, s in zip(df["Artifact_ID"], df["_d"]):
    for i in range(len(s) - 2):
        tri_idx[tuple(s[i:i+3])].add(aid)

def strong(t):
    return t in LEX and LEX[t][2] >= 45

cands = []
for _, r in df.iterrows():
    s = r["_d"]
    if len(s) < 6 or r["Artifact_ID"] in USED:
        continue
    if not all(strong(t) for t in s):
        continue
    links = set()
    for i in range(len(s) - 2):
        links |= tri_idx[tuple(s[i:i+3])]
    links.discard(r["Artifact_ID"])
    if not links:
        continue
    minconf = min(LEX[t][2] for t in s)
    cands.append({"aid": r["Artifact_ID"], "site": r["Find_Spot"], "motif": r["Motif_Class"],
                  "otype": r["Object_Type"], "img": r["Image_URL"], "len": len(s),
                  "minconf": minconf, "nlinks": len(links), "seq": s,
                  "links": sorted(links)[:8]})
cands.sort(key=lambda c: (-c["len"], -c["minconf"], -c["nlinks"]))
print(f"{len(cands)} candidates\n")
for c in cands[:8]:
    print(f"== {c['aid']} | {c['site']} | {c['motif']} | {c['otype']} | len={c['len']} minconf={c['minconf']} links={c['nlinks']} img={'Y' if c['img'] else 'N'}")
    print("   seq:   " + " ".join(c["seq"]))
    print("   gloss: " + " · ".join(f"{LEX[t][0]}({LEX[t][2]})" for t in c["seq"]))
    print("   linked:" + ", ".join(c["links"]))
    if c["img"]:
        print("   image: " + c["img"])
    print()
