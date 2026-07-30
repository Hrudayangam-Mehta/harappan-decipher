"""Sign Atlas: one PNG per glyph (all 698) + decipherment-status tables.

Outputs:
  data/derived/sign_atlas/G###.png          one image per sign (font-rendered)
  web/public/signs/G###.png                 copies for the website
  web/public/data/atlas.json                per-sign records for the /atlas route
  decipherments/sign_status_table.md        FULL table: image | code | freq | gloss | status
  decipherments/undeciphered_signs.md       the undeciphered subset (explicit deliverable)
"""
from __future__ import annotations
import json, os, re, shutil, sys
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_decipherments import LEX

LEX = dict(LEX)
LEX["G575"] = ("", "A8", 0)  # excluded-list enforcement: retracted reading stripped

# Curation-gate excluded-list enforcement (decipherments/approved_findings.json):
# any gloss carrying retracted/refuted semantics is stripped at record creation,
# whatever source (LEX/A13/A15/A16) it came from. Same token list as the
# round-9 banned-token scan (scripts/graph_ratchet.py BANNED_TOKENS).
BANNED_GLOSS_TOKENS = [
    "aracan", "nalvar", "uzhavan", "villavan",
    "cargo-boat", "balance-pan", "fishhook",
    "asterism", "star/", "rebus",
    "gate", "checkpoint", "tariff", "fee",
    "signature", "certif", "corporation",
    "calendar",
]

def enforce_exclusions(gloss, aid, conf, status):
    if gloss and any(tok in gloss.lower() for tok in BANNED_GLOSS_TOKENS):
        return "", "", 0, "UNDECIPHERED"
    return gloss, aid, conf, status

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "data", "raw", "indus-website", "src", "assets", "fonts", "sk_indus_script-webfont.ttf")
ATLAS = os.path.join(ROOT, "data", "derived", "sign_atlas")
WEBSIGNS = os.path.join(ROOT, "web", "public", "signs")
os.makedirs(ATLAS, exist_ok=True); os.makedirs(WEBSIGNS, exist_ok=True)

signs = pd.read_csv(os.path.join(ROOT, "data", "processed", "sidecar_induswebsite_signs.csv"), dtype=str).fillna("")
tax = pd.read_csv(os.path.join(ROOT, "data", "derived", "annotations", "gsign_visual_taxonomy.csv"), dtype=str).fillna("")
tax_map = {r["Sign_ID"]: r for _, r in tax.iterrows()}
try:
    induced = pd.read_csv(os.path.join(ROOT, "decipherments", "round2_induced_lexicon.csv"), dtype=str).fillna("")
    ind_map = {r["sign"]: r for _, r in induced.iterrows() if r["induced_gloss"]}
except FileNotFoundError:
    ind_map = {}
try:
    lex3 = pd.read_csv(os.path.join(ROOT, "decipherments", "lex3_full_glosses.csv"), dtype=str).fillna("")
    lex3_map = {r["sign"]: r for _, r in lex3.iterrows()}
except FileNotFoundError:
    lex3_map = {}
# A16 paradigm-class glosses (round 7 Kober grid): weak signs in a class with a strong anchor
a16_map = {}
try:
    pc = pd.read_csv(os.path.join(ROOT, "decipherments", "paradigm_classes.csv"), dtype=str).fillna("")
    for _, r in pc.iterrows():
        for g in str(r["members"]).split():
            strong = g in LEX and LEX[g][2] >= 45
            if not strong and r["anchor_gloss"] and r["anchor_gloss"] != "?":
                a16_map[g] = f"~class-of[{r['anchor_gloss']}] ({r['class']})"
except FileNotFoundError:
    pass

# corpus frequencies from the working set (reading-order independent)
work = pd.read_csv(os.path.join(ROOT, "data", "processed", "harappan_corpus_working.csv"), dtype=str).fillna("")
from collections import Counter
freq = Counter()
for seq in work[work["Sign_System"] == "G"]["Sign_Sequence_Normalized"]:
    for t in str(seq).split():
        if t and t not in {"/", "?"}:
            freq[t] += 1

glyph_font = ImageFont.truetype(FONT, 64)
CELL = 88
records = []
for _, r in signs.iterrows():
    g = r["Sign_ID"]
    m = re.match(r"&#x([0-9A-Fa-f]+);", r["Unicode_Or_Image"])
    if not m:
        continue
    ch = chr(int(m.group(1), 16))
    img = Image.new("RGB", (CELL, CELL), "white")
    d = ImageDraw.Draw(img)
    try:
        bbox = d.textbbox((0, 0), ch, font=glyph_font)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        d.text(((CELL - w) / 2 - bbox[0], (CELL - h) / 2 - bbox[1]), ch, font=glyph_font, fill="black")
    except Exception:
        d.text((30, 30), "?", fill="red")
    img.save(os.path.join(ATLAS, f"{g}.png"))
    shutil.copyfile(os.path.join(ATLAS, f"{g}.png"), os.path.join(WEBSIGNS, f"{g}.png"))

    n = freq.get(g, 0)
    gloss, aid, conf, status = "", "", 0, "UNDECIPHERED"
    if g in LEX and LEX[g][0]:
        gloss, aid, conf = LEX[g]
        status = "READ" if conf >= 45 else "PARTIAL"
    elif g in ind_map:
        gloss, aid, conf = ind_map[g]["induced_gloss"], "A13", int(float(ind_map[g]["confidence"] or 0))
        status = "PARTIAL"
    elif g in a16_map:
        gloss, aid, conf = a16_map[g], "A16", 44
        status = "NEW-PROPOSAL"
    elif g in lex3_map:
        r3 = lex3_map[g]
        gloss, aid, conf = r3["gloss"], "A15", int(float(r3["confidence"] or 0))
        status = "UNDECIPHERED" if r3["role"] == "RARE" else "NEW-PROPOSAL"
    gloss, aid, conf, status = enforce_exclusions(gloss, aid, conf, status)
    shape = tax_map.get(g, {}).get("Shape_Description", "") if g in tax_map else ""
    records.append({"sign": g, "freq": n, "gloss": gloss, "assumption": aid,
                    "confidence": conf, "status": status, "shape": shape})

records.sort(key=lambda x: -x["freq"])
json.dump(records, open(os.path.join(ROOT, "web", "public", "data", "atlas.json"), "w", encoding="utf8"),
          ensure_ascii=False, indent=0)

def table(rows, img_prefix):
    lines = ["| Sign | Code | Freq | Shape (vision) | Gloss | Basis | Conf | Status |",
             "|---|---|---|---|---|---|---|---|"]
    for x in rows:
        lines.append(f"| ![{x['sign']}]({img_prefix}/{x['sign']}.png) | **{x['sign']}** | {x['freq']} | "
                     f"{x['shape']} | {x['gloss']} | {x['assumption']} | {x['confidence'] or ''} | {x['status']} |")
    return "\n".join(lines)

hdr = ("# Complete Sign Atlas — all font-attested signs\n\n"
       f"Rendered from the ICIT-lineage font. Status: READ = functional gloss (conf ≥45, A1–A12) · "
       f"PARTIAL = weak/slot-induced gloss (A10/A13) · UNDECIPHERED = no gloss assigned. "
       f"All glosses are EXPERIMENTAL-tier functional readings, not phonetic values.\n\n")
counts = Counter(x["status"] for x in records)
hdr += f"**{len(records)} signs · READ {counts['READ']} · PARTIAL {counts['PARTIAL']} · UNDECIPHERED {counts['UNDECIPHERED']}**\n\n"
with open(os.path.join(ROOT, "decipherments", "sign_status_table.md"), "w", encoding="utf8") as f:
    f.write(hdr + table(records, "../data/derived/sign_atlas") + "\n")

und = [x for x in records if x["status"] == "UNDECIPHERED"]
newp = [x for x in records if x["status"] == "NEW-PROPOSAL"]
u_hdr = ("# Undeciphered & Newly-Proposed Signs\n\n"
         "Two lists. **Part 1 — STILL UNDECIPHERED**: no functional proposal beyond a shape family "
         "(rare signs, statistically unreadable). **Part 2 — PREVIOUSLY UNDECIPHERED, NOW FILLED BY THIS "
         "PROJECT**: signs that had no reading in any prior catalog work here, carrying OUR proposals "
         "(A15 behavioral-role extrapolation; A16 paradigm-class from the Kober grid) — all HYPOTHESIS-tier, "
         "each a falsifiable positional prediction.\n\n"
         f"**Part 1: {len(und)} still undeciphered ({sum(x['freq'] for x in und)} tokens) · "
         f"Part 2: {len(newp)} newly proposed ({sum(x['freq'] for x in newp)} tokens)**\n\n## Part 1 — Still undeciphered\n\n")
with open(os.path.join(ROOT, "decipherments", "undeciphered_signs.md"), "w", encoding="utf8") as f:
    f.write(u_hdr + table(und, "../data/derived/sign_atlas") +
            "\n\n## Part 2 — Previously undeciphered, now filled by this project (A15/A16)\n\n" +
            table(newp, "../data/derived/sign_atlas") + "\n")

print(json.dumps({"total": len(records), **counts,
                  "undeciphered_tokens": sum(x['freq'] for x in und),
                  "top_undeciphered": [f"{x['sign']}(n={x['freq']})" for x in und[:15]]}, indent=1))
