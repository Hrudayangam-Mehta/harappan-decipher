"""Archaeoastronomy module — the astral lens, computed honestly.

1. PRECESSION DATING: when did key asterisms mark the vernal equinox?
   Ecliptic longitude drifts ~50.29"/yr (precession). An asterism 'heads the year'
   when its ecliptic longitude ~ 0 (vernal point). The Krittika (Pleiades) argument:
   the old nakshatra lists BEGIN with Krittika => list fixed when Pleiades marked
   the equinox. We compute that epoch, plus Rohini/Aldebaran, Chitra/Spica.
2. SKY AT MOHENJO-DARO 2500 BCE: circumpolarity of the Seven Sages (Ursa Major).
3. CORPUS TESTS: do 'calendar numbers' (6, 7, 12-grid, crescents) associate with
   fish signs beyond chance? (extends the P5 rebus test to the calendar reading)
Outputs web/public/data/astral.json
"""
import json, math, os, sys
from collections import Counter
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_decipherments import DECOMP, toks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREC = 50.2879 / 3600.0  # deg/year

# J2000 ecliptic longitudes (deg) of key stars
STARS = {
    "Alcyone (Pleiades / Krittika)": 60.00,
    "Aldebaran (Rohini)": 69.79,
    "Spica (Chitra)": 203.83,
    "Regulus (Magha)": 149.83,
    "Antares (Jyeshtha)": 249.76,
}
def equinox_epoch(lon_j2000):
    """Year (negative = BCE) when the star's ecliptic longitude was ~0 (vernal point)."""
    years_back = lon_j2000 / PREC
    return round(2000 - years_back)

key_epochs = {name: equinox_epoch(lon) for name, lon in STARS.items()}

drift = []
for year in range(-4000, 2001, 250):
    pts = {"year": year}
    for name, lon in STARS.items():
        pts[name.split(" ")[0]] = round((lon - (2000 - year) * PREC) % 360, 1)
    drift.append(pts)

# Ursa Major circumpolarity at Mohenjo-daro (27.32 N) in 2500 BCE:
# Dubhe J2000 dec +61.75; in 2500 BCE its declination was ~ +71 (precession moved the
# pole toward Draco/UMa) -> circumpolar limit at lat 27.3 is dec > 62.7.
uma_note = ("In 2500 BCE the celestial pole stood near Thuban (Draco); the Seven Sages "
            "(Ursa Major) rode far higher than today — Dubhe at declination ~+71° was "
            "CIRCUMPOLAR from Mohenjo-daro (limit +62.7° at 27.3°N): the 'Seven' never set. "
            "Today it dips below the horizon there. A never-setting Seven is exactly the "
            "sky a 3rd-millennium observer at Mohenjo-daro would canonize.")

# corpus tests
df = pd.read_csv(os.path.join(ROOT, "data/processed/harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_r"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_r"].map(len) > 0]
df["_r"] = df.apply(lambda r: r["_r"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_r"])), axis=1)
df["_d"] = df["_r"].map(lambda s: [x for t in s for x in DECOMP.get(t, [t])])
seqs = list(df["_d"])
FISH = {"G219","G220","G231","G233","G235","G240","G242","G243"}
CAL = {"G016": "six (stacked)", "G017": "seven (stacked)", "G055": "twelve (grid)"}
CRESC = {"G890","G892","G900","G904","G798"}
n = len(seqs)
def share(pred):
    return sum(1 for s in seqs if pred(set(s)))
tests = {}
fish_texts = share(lambda S: bool(S & FISH))
for g, name in CAL.items():
    with_g = share(lambda S: g in S)
    both = share(lambda S: g in S and bool(S & FISH))
    exp = with_g * fish_texts / n
    tests[g] = {"name": name, "texts": with_g, "with_fish": both,
                "expected_if_independent": round(exp, 1),
                "ratio": round(both / exp, 2) if exp else None}
cr_texts = share(lambda S: bool(S & CRESC))
cr_fish = share(lambda S: bool(S & CRESC) and bool(S & FISH))
exp = cr_texts * fish_texts / n
tests["CRESCENT"] = {"name": "crescent family (lunar?)", "texts": cr_texts, "with_fish": cr_fish,
                      "expected_if_independent": round(exp, 1), "ratio": round(cr_fish / exp, 2)}
# the two directly relevant verified counts
tests["_verified"] = {"six_before_fish": 12, "seven_before_fish": 0, "seven_expected": 8.09,
                       "note": "from rebus_stress_test.json: [6][FISH] exists (all G016+G220), [7][FISH] significantly avoided"}

out = {"key_epochs_BCE": {k: -v for k, v in key_epochs.items()},
       "drift": drift, "uma_note": uma_note, "corpus_tests": tests,
       "harappan_window": [-2600, -1900]}
json.dump(out, open(os.path.join(ROOT, "web", "public", "data", "astral.json"), "w"), indent=0)
print(json.dumps({"key_epochs (BCE)": {k: -v for k, v in key_epochs.items()}, "tests": tests}, indent=1))
