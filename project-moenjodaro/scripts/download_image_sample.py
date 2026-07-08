"""Download a stratified sample of seal photographs for the Phase 2 vision pass.

Sampling: from the WORKING set only (held-out stays unseen), stratified across
site x object-type x motif, deterministic (seeded), N configurable.
Writes  : data/raw/images/<Artifact_ID_sanitized>.jpg
          data/raw/images/sample_manifest.csv
"""
import hashlib
import os
import re
import sys
import time

import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "raw", "images")
os.makedirs(OUT, exist_ok=True)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 80

df = pd.read_csv(os.path.join(ROOT, "data", "processed", "harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[(df["Image_URL"] != "") & (df["Sign_Sequence_Normalized"] != "")]

def h(aid):
    return int(hashlib.sha256(f"vision42|{aid}".encode()).hexdigest(), 16)

df["_strat"] = df["Find_Spot"] + "|" + df["Object_Type"].str.split(":").str[0] + "|" + df["Motif_Class"]
df["_h"] = df["Artifact_ID"].map(h)
picked = (
    df.sort_values("_h").groupby("_strat", group_keys=False).head(2)  # breadth first
      .sort_values("_h").head(N)
)
if len(picked) < N:
    extra = df[~df["Artifact_ID"].isin(picked["Artifact_ID"])].sort_values("_h").head(N - len(picked))
    picked = pd.concat([picked, extra])

rows = []
s = requests.Session()
s.headers["User-Agent"] = "project-moenjodaro-research/1.0"
BASE = "https://indusscript.net/seal_images/"
for _, r in picked.iterrows():
    url = r["Image_URL"].split(";")[0].strip()
    if url and not url.lower().startswith("http"):
        url = BASE + url
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", r["Artifact_ID"]) + ".jpg"
    dest = os.path.join(OUT, safe)
    status = "cached" if os.path.exists(dest) else ""
    if not status:
        try:
            resp = s.get(url, timeout=30)
            if resp.status_code == 200 and resp.headers.get("Content-Type", "").startswith("image"):
                with open(dest, "wb") as f:
                    f.write(resp.content)
                status = "ok"
            else:
                status = f"http {resp.status_code}"
        except Exception as e:
            status = f"error {type(e).__name__}"
        time.sleep(0.4)  # be polite to indusscript.net
    rows.append({"Artifact_ID": r["Artifact_ID"], "file": safe, "url": url, "status": status,
                 "Find_Spot": r["Find_Spot"], "Object_Type": r["Object_Type"],
                 "Motif_Class": r["Motif_Class"], "catalog_sequence": r["Sign_Sequence_Normalized"],
                 "Reading_Direction": r["Reading_Direction"]})
pd.DataFrame(rows).to_csv(os.path.join(OUT, "sample_manifest.csv"), index=False)
ok = sum(1 for r in rows if r["status"] in ("ok", "cached"))
print(f"downloaded {ok}/{len(rows)} images -> {OUT}")
