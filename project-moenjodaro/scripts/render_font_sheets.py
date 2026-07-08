"""Render every G-glyph from Yajnadevam's sk_indus_script font to labeled contact
sheets so Fable's vision can identify sign shapes (numerals, fish, jar, etc.).

Reads : data/raw/lipi/src/assets/fonts/sk_indus_script-webfont.ttf
        data/processed/sidecar_induswebsite_signs.csv  (G-code -> &#xE2C9; codepoints)
Writes: data/derived/font_sheets/sheet_##.png  (grid of glyphs, each labeled G###)
        data/derived/font_sheets/glyph_map.json
"""
import json
import os
import re

import pandas as pd
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "data", "raw", "indus-website", "src", "assets", "fonts", "sk_indus_script-webfont.ttf")
SIGNS = os.path.join(ROOT, "data", "processed", "sidecar_induswebsite_signs.csv")
OUT = os.path.join(ROOT, "data", "derived", "font_sheets")
os.makedirs(OUT, exist_ok=True)

CELL, GSIZE, COLS, ROWS = 110, 72, 10, 8

df = pd.read_csv(SIGNS, dtype=str).fillna("")
entries = []
for _, r in df.iterrows():
    m = re.match(r"&#x([0-9A-Fa-f]+);", r["Unicode_Or_Image"])
    if not m:
        continue
    entries.append({"g": r["Sign_ID"], "cp": int(m.group(1), 16), "freq": int(r["Frequency"] or 0)})
entries.sort(key=lambda e: e["g"])

glyph_font = ImageFont.truetype(FONT, GSIZE)
label_font = ImageFont.load_default()

per_sheet = COLS * ROWS
sheets = [entries[i:i + per_sheet] for i in range(0, len(entries), per_sheet)]
for si, chunk in enumerate(sheets):
    img = Image.new("RGB", (COLS * CELL, ROWS * CELL), "white")
    d = ImageDraw.Draw(img)
    for i, e in enumerate(chunk):
        x, y = (i % COLS) * CELL, (i // COLS) * CELL
        d.rectangle([x, y, x + CELL - 1, y + CELL - 1], outline=(200, 200, 200))
        ch = chr(e["cp"])
        try:
            bbox = d.textbbox((0, 0), ch, font=glyph_font)
            w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
            d.text((x + (CELL - w) / 2 - bbox[0], y + 6 + (GSIZE - h) / 2 - bbox[1]), ch,
                   font=glyph_font, fill="black")
        except Exception:
            d.text((x + 30, y + 30), "??", fill="red")
        d.text((x + 6, y + CELL - 16), f"{e['g']} n={e['freq']}", font=label_font, fill=(120, 60, 20))
    img.save(os.path.join(OUT, f"sheet_{si:02d}.png"))

with open(os.path.join(OUT, "glyph_map.json"), "w") as f:
    json.dump(entries, f, indent=1)
print(f"rendered {len(entries)} glyphs onto {len(sheets)} sheets -> {OUT}")
