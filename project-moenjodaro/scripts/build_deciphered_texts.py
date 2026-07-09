"""Build the 'Texts Deciphered' dataset for the website + markdown mirror.

Selects fully-glossed texts (every sign has a LEX gloss), tiers every token
  CONFIRMED   conf >= 70  (held-out-verified constructions/positions, core numerals)
  SUPPORTED   conf 50-69
  HYPOTHETICAL conf <= 49 (weak/slot-induced)
groups texts by template family, assembles per-sign translation rows and a
functional sentence translation in BOTH voices (operator || suffix), copies the
seal photos into web/public/seals/, and emits:
  web/public/data/deciphered_texts.json
  decipherments/texts_deciphered_catalog.md
"""
from __future__ import annotations
import json, os, re, shutil, sys
from collections import defaultdict
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_decipherments import LEX, DECOMP, toks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEALS = os.path.join(ROOT, "web", "public", "seals")
os.makedirs(SEALS, exist_ok=True)

def tier(conf):
    return "CONFIRMED" if conf >= 70 else ("SUPPORTED" if conf >= 50 else "HYPOTHETICAL")

NUM = {g for g, (t, a, c) in LEX.items() if a in ("A3",)}
CRESC = {g for g, (t, a, c) in LEX.items() if a == "A4"}
FISH = {"G219","G220","G231","G233","G235","G240","G242","G243"}
JAR = {"G740","G741","G742","G760"}
HEAD = {"G817","G820","G861","G920","G550","G692","G503","G790","G850"}

CURATED_AUDITED = {  # POST-AUDIT canonical renderings (critical_translation_review.md): E+C only
 "LIPI:3633.1": ("Fixed 8-sign formula: [«fish»? damaged zone] · [«vessel» 3(B) — binding uncertain, NOUN-NUM order] · [1(A) «leaf»] · [1(A) «pipal»] · [close T1]. Recurs verbatim on a second object; head slot paradigmatic. No commodity identity or transaction verb is licensed.",
                  "Audit: 'Marked-fish consignment... received/due' RETRACTED — head sign in photo damage; leftward binding violation corrected."),
 "LIPI:3561.1": ("One frame, two fillings: [G817+2 bonded emblem — the 2 is frame, not a count] · [«fish»-a «fish»-b, paradigmatic slots] · [«vessel» 3(B)] · [arrow-close, concord-selected]. What the fish diacritics distinguish is unknown.",
                  "Audit: 'certified by the bison corporation and released for dispatch' RETRACTED — nothing ties the motif to certification; 'issued' is analogy only."),
 "LIPI:3278.1": ("Twin of M-1226: identical frame, fish slots refilled («fish» + «dotted fish»). The frame is proven by replication; its meaning is not.",
                  "Audit: corporation/dispatch prose RETRACTED as for its twin."),
 "LIPI:1020.1": ("[G921 header (LEAP-2)] [G690] [2(A) 2(B)] [«fish» «roofed-fish» «leaf»] [3(A) CRESC? 2(B) — composite values unproven] [⟨G590⟩ unread] [rake-close][T1]. A multi-commodity, multi-register record shape.",
                  "Audit: 'pole-crates', 'crescent-term' RETRACTED (G590 unread; no distributional support for calendar reading)."),
 "LIPI:228.1": ("2(B) · 1(A) · CRESC-2 · 1(B) — T1-close. A pure quantity docket in three registers; if A4/A5 hold, one composite total. The commodity was carried by context, not written.",
                 "Audit: 'settled at the double-crescent term' RETRACTED — the quantity reading is canonical, the calendar reading retired."),
 "LIPI:2768.1": ("[G817+2 bonded emblem] [⟨G503⟩⟨G460⟩⟨G921⟩⟨G070⟩ — four unread medial signs] [G760+G740 bonded compound close]. No quantities, no counted nouns: the emblem/authority end of the genre. Its value: the compound close attaches to non-commodity texts — evidence FOR bound morphology.",
                  "Audit: the entire import itinerary ('striped-cone goods from the three-peaks country...') RETRACTED IN FULL — the project's clearest overreach."),
 "LIPI:2853.1": ("[G820 header] [1(A) «leaf»] [«fish-x»] [⟨G472⟩ unread] [«leaf»] [G100 person-class] [T1]. Honest news: the rare LEAF repetition against a 95% non-repetition baseline — real, unexplained structure.",
                  "Audit: 'processed at the rake-frame, certified by the dancer-official' RETRACTED (G472 unread; G100 conf 45)."),
 "LIPI:2832.1": ("13 of 17 signs read (audit reverted the silent 17/17 inflation): Block A [G820+2][«fish»×3][arrow][⟨G466⟩][«vessel₂»][G760+G740]; Block B [3(B)][⟨G809⟩⟨G308⟩][G125][branch-close][G817][⟨G953⟩].",
                  "Audit: 'attested by the lens-in-lens, the claw and the Archer' RETRACTED — hapax + n≤5 signs cannot carry witness prose."),
 "LIPI:3077.1": ("[G692+G060 bonded] [FROZEN-BLOCK (bird-hook-X): a closing formula, NOT goods] [T1] ‖ [G692+G060] [«leaf»] [T1] ‖ [G125] [⟨G374⟩] [1 «double-lens» 1 — frozen stamp, function unknown]. Two parallel closed clauses + annex.",
                  "Audit: 'the heavy-X linkman books the bird-and-hook goods' RETRACTED — contradicted our own frozen-block discovery."),
 "LIPI:2551.1": ("Shared 9-sign frame [G920 header][1(A)][«fish»×2][arrow][G692+G060][⟨G482⟩][T1] + divergent tail of rare signs ending in the [1 «double-lens» 1] stamp. The tails distinguish the two objects; what they encode is UNDETERMINED (party-reading rejected, p=0.458).",
                  "Audit: 'sealed by the officer of the three emblems' RETRACTED — revived the rejected LEAP-1."),
 "LIPI:2757.1": ("Twin of LIPI:2551.1: same frame, different rare-sign tail, same closing stamp. Tail meaning undetermined; G004 is the numeral four (conf 85), not 'the Four'.",
                  "Audit: 'the Four of the bowtie-hook house' RETRACTED — a conf-85 numeral was read as a Sangam-era social title."),
 "LIPI:3150.1": ("[G820+2 emblem] [«leaf» 2(B)] [«fish» 2(A)] [«roofed-fish» 2(A)] [G140 person-class] [⟨G850⟩] [1(B)] — NO terminal: an OPEN record. (The one round-5 insight that survived audit intact.)",
                  "Audit: multi-party ledger prose trimmed to evidenced structure."),
}

CURATED = {  # flagship sentences: (panel-synthesis voice / Dravidian-lens voice) — round 5
 "LIPI:3633.1": ("Office of the marked-fish jar-store: the standard lot — three great measures, one small of veined leaf, one of pipal leaf — booked in. (duplicate proves an office title, not a person)",
                  "Dravidian lens: three great vessels of scored fish and a measure of veined leaf — goods of the King's house (pipal+jar = aracan, SPECULATIVE) — sealed complete."),
 "LIPI:3561.1": ("From the [Two-Oval] house: cured fish of two grades with three great jar-measures — certified by the bison corporation and released for dispatch. (HEADER+2 = fused emblem, bonding 100% fixity)",
                  "Dravidian lens: from the notched-Oval house, two small measures each of scored and thatch-cured fish — three great vessels in all — and so the lot is delivered (neuter arrow close)."),
 "LIPI:3278.1": ("From the [Two-Oval] house: fish of the plain and dotted grades with three great jar-measures — certified by the unicorn corporation and released for dispatch. (same form as M-1226, slots refilled)",
                  "Dravidian lens: two small measures each of plain and spotted fish (pulli-min, SPECULATIVE) — three great vessels — delivered."),
 "LIPI:1020.1": ("Lens-house consignment: two small and two great measures of fish, roofed-fish and leaf; three small at the crescent-term; two great of pole-crates — raked in, all received.",
                  "Dravidian lens: the Boat-house account of the X-clan — received under the Ploughman's seal (uzhavan, SPECULATIVE)."),
 "LIPI:228.1": ("Received: two great, one small; one great more at the double-crescent term — settled. (numbers-only chit; context supplied the commodity, as in Uruk numerical tablets)",
                 "Dravidian lens: a bare tally — the total stands to his account."),
 "LIPI:2768.1": ("The Oval house takes in two lots of striped-cone goods from the three-peaks country via the lens-house station, under the four-branch standard — jarred, pronged shut, and booked.",
                  "Dravidian lens: down from the Mountain (malai, SPEC) — booked to the Jar-steward (kalam-an = pronged-jar+jar read as one agglutinated word, SPECULATIVE)."),
 "LIPI:2853.1": ("Spoked-lens establishment: one leaf-lot of crossed fish, processed at the rake-frame and re-packed in leaf — certified by the dancer-official, booked in. (the LEAF repetition brackets two packing stages)",
                  "Dravidian lens: the Wheel-house issues one leaf-wrapped bundle of split fish; the Leaf-man takes it as his own (SPECULATIVE)."),
 "LIPI:2832.1": ("Spoked-lens establishment: two units — roofed, crossed and dotted fish grades — cleared for dispatch; the Y-jars pronged shut and booked; annex: three great measures attested by the lens-in-lens, the claw, and the Archer of the Y-branch, for the Oval house.",
                  "Dravidian lens: three-clause booking — Wheel-house, Jar-steward, Bowman of the Branch (villavan, SPECULATIVE)."),
 "LIPI:3077.1": ("The heavy-X linkman books the bird-and-hook goods, and likewise the veined leaf — he being the Archer of the Bud-Standard — one double-measure, one single (the frozen standard-issue stamp).",
                  "Dravidian lens: two shares entered; the Bowman under the Bud-standard draws the standard issue."),
 "LIPI:2551.1": ("Double-gable bureau standing order — one measure of roofed and plain fish, dispatched under the heavy-X hook and booked — sealed by the officer of the hatched-pennant, rayed-circle and notched-diamond emblems — one double-measure, one single, first grade.",
                  "Dravidian lens: the individual counterfoil of one disbursement round (singular person, three-emblem signature)."),
 "LIPI:2757.1": ("Double-gable bureau standing order — same issue as its twin — sealed by the Four of the bowtie-hook house — one double-measure, one single, first grade. (bureau formula outranks the clan animal)",
                  "Dravidian lens: nalvar 'the Four' — the personal-collective numeral; singular-vs-collective is itself a Dravidian grammatical contrast (SPECULATIVE)."),
 "LIPI:3150.1": ("Spoked-lens establishment, two units: two great of Y-leaf, two of fish, two small of roofed-fish — the whisk-bearer attending — one great lot to the diamond-house; ledger line left OPEN (no closing sign = running entry).",
                  "Dravidian lens: an open ledger line, left without a closing suffix."),
}

df = pd.read_csv(os.path.join(ROOT, "data/processed/harappan_corpus_working.csv"), dtype=str).fillna("")
df = df[df["Sign_System"] == "G"].copy()
df["_r"] = df["Sign_Sequence_Normalized"].map(toks)
df = df[df["_r"].map(len) > 0]
df["_r"] = df.apply(lambda r: r["_r"] if r["Reading_Direction"] == "L/R" else list(reversed(r["_r"])), axis=1)
df["_d"] = df["_r"].map(lambda s: [x for t in s for x in DECOMP.get(t, [t])])

def group_of(seq):
    S = set(seq)
    if all(t in NUM or t in CRESC or t in JAR for t in seq) and seq[-1] in JAR and len(seq) >= 3:
        return "G1_QUANTITY_DOCKETS"
    if "G017" in S and ("G575" in S or "G585" in S):
        return "G2_T17_TEMPLATE"
    if "G255" in S and "G435" in S and "G690" in S:
        return "G3_TABLET_FORMULA_BLOCK"
    if seq[-1] == "G520" and ("G705" in S or "G706" in S):
        return "G4_MEASURED_ISSUE_FORMS"
    if len(S & FISH) >= 2 or sum(1 for a, b in zip(seq, seq[1:]) if (a in NUM or a in CRESC) and b in FISH) >= 1:
        return "G5_FISH_LEDGERS"
    if seq[0] in HEAD and seq[-1] in JAR:
        return "G6_OFFICE_ENTITLEMENTS"
    return None

GROUP_META = {
 "G1_QUANTITY_DOCKETS": ("Quantity dockets", "Pure numeric records closed by the jar sign: quantities in one or more registers, nothing else. The receipt backbone of the corpus.", "CONFIRMED structure (numerals + close position held-out verified); crescent VALUES hypothetical"),
 "G2_T17_TEMPLATE": ("The T-17 template", "Texts carrying the bound [7-stacked][G575][close] block. Formerly over-read as a 'gate fee'; panel-corrected to a neutral template whose 7s-slot is a quantity.", "Template CONFIRMED as structure; all semantics hypothetical"),
 "G3_TABLET_FORMULA_BLOCK": ("The mass-formula block", "Texts containing the [bird][hook][X][close] block — mass-produced alone on tablets, embedded as terminator in long seal texts at 3+ sites.", "Block replication CONFIRMED; meaning unknown"),
 "G4_MEASURED_ISSUE_FORMS": ("Measured-issue forms", "Texts closed by the arrow after a [container][numeral] phrase — the [G705 3(B) arrow] block is among the most strongly bound formulas (PMI 4.0). Twins M-1226/M-868 prove the two-commodity frame.", "Frame CONFIRMED by twin replication; 'issue' voice vs arrow-class-suffix voice both open"),
 "G5_FISH_LEDGERS": ("Fish ledgers", "Texts with counted fish-family commodities — the [numeral][fish] construction is held-out verified 5:1. Fish grades partition into distinct numeric company (two network communities).", "Construction CONFIRMED; fish referent (commodity grade) SUPPORTED; species/goods identity unknown"),
 "G6_OFFICE_ENTITLEMENTS": ("Office-headed records", "Header-class opening (lens/diamond family, 8x initial enrichment) with payload and jar close. Headers are universal category marks, NOT site stamps (H3 negative).", "Structure CONFIRMED; 'office' label hypothetical"),
 "G7_FRONTIER": ("Frontier: longest compound documents", "The longest texts: multi-block documents with annex slots; includes signs still unread (marked). Read at 76-100%.", "Mixed; unread slots explicit"),
}

FRONTIER = ["LIPI:2832.1", "LIPI:3077.1", "LIPI:2551.1", "LIPI:2757.1", "LIPI:3150.1"]
PIN = ["LIPI:3633.1", "LIPI:3561.1", "LIPI:3278.1", "LIPI:1020.1", "LIPI:228.1", "LIPI:2853.1", "LIPI:2768.1"]

def render(seq):
    rows, worst = [], "CONFIRMED"
    order = {"CONFIRMED": 0, "SUPPORTED": 1, "HYPOTHETICAL": 2, "UNREAD": 3}
    for t in seq:
        if t in LEX:
            g, aid, c = LEX[t]
            tt = tier(c)
        else:
            g, aid, c, tt = "(unread)", "", 0, "UNREAD"
        if order[tt] > order[worst]:
            worst = tt
        rows.append({"sign": t, "gloss": g, "assumption": aid, "conf": c, "tier": tt})
    return rows, worst

def sentence(seq):
    parts = []
    for t in seq:
        parts.append(LEX[t][0] if t in LEX else f"({t}?)")
    return " · ".join(parts)

records = []
seen = set()
def add(row, gid, pinned=False):
    aid = row["Artifact_ID"]
    if aid in seen:
        return
    seq = row["_d"]
    rows, worst = render(seq)
    img = ""
    src = row["Image_URL"].replace("/", os.sep)
    if src and os.path.exists(os.path.join(ROOT, src)):
        safe = re.sub(r"[^A-Za-z0-9._-]", "_", aid) + ".jpg"
        shutil.copyfile(os.path.join(ROOT, src), os.path.join(SEALS, safe))
        img = f"/seals/{safe}"
    op, sx = CURATED_AUDITED.get(aid, CURATED.get(aid, ("", "")))
    records.append({
        "id": aid, "site": row["Find_Spot"], "motif": row["Motif_Class"],
        "object": row["Object_Type"], "group": gid, "pinned": pinned,
        "image": img, "sequence": seq, "tokens": rows,
        "text_tier": worst,
        "reading_auto": sentence(seq),
        "translation_operator": op, "translation_suffix": sx,
        "length": len(seq),
    })
    seen.add(aid)

by_id = {r["Artifact_ID"]: r for _, r in df.iterrows()}
for aid in PIN:
    if aid in by_id:
        r = by_id[aid]
        add(r, group_of(r["_d"]) or "G6_OFFICE_ENTITLEMENTS", pinned=True)
for aid in FRONTIER:
    if aid in by_id:
        add(by_id[aid], "G7_FRONTIER", pinned=True)

# systematic expansion: fully-glossed texts len>=5, image preferred
pool = []
for _, r in df.iterrows():
    seq = r["_d"]
    if len(seq) < 5 or r["Artifact_ID"] in seen:
        continue
    if not all(t in LEX for t in seq):
        continue
    g = group_of(seq)
    if not g:
        continue
    minc = min(LEX[t][2] for t in seq)
    pool.append((g, -len(seq), -minc, 0 if r["Image_URL"] else 1, r["Artifact_ID"]))
pool.sort()
cap = defaultdict(int)
for g, negl, negc, noimg, aid in pool:
    if cap[g] >= 8:
        continue
    add(by_id[aid], g)
    cap[g] += 1

out = {"groups": [{"id": k, "title": v[0], "description": v[1], "evidence_status": v[2]} for k, v in GROUP_META.items()],
       "texts": records}
json.dump(out, open(os.path.join(ROOT, "web", "public", "data", "deciphered_texts.json"), "w", encoding="utf8"),
          ensure_ascii=False, indent=0)

# markdown mirror
lines = ["# Texts Deciphered — Catalog\n",
         "Per-text: seal image, symbol-by-symbol translation, sentence rendering in both voices.",
         "Tiers: CONFIRMED (≥70, held-out-verified structure) · SUPPORTED (50–69) · HYPOTHETICAL (≤49) · UNREAD.\n"]
for k, v in GROUP_META.items():
    grp = [t for t in records if t["group"] == k]
    if not grp:
        continue
    lines.append(f"\n## {v[0]} ({len(grp)} texts)\n{v[1]}\n*Evidence status: {v[2]}*\n")
    for t in grp:
        lines.append(f"\n### {t['id']} — {t['site'] or 'unprovenanced'} · {t['motif'] or 'no motif'} · {t['object']} [{t['text_tier']}]")
        if t["image"]:
            lines.append(f"![seal](../web/public{t['image']})")
        lines.append("| " + " | ".join(f"![{x['sign']}](../web/public/signs/{x['sign']}.png)" for x in t["tokens"]) + " |")
        lines.append("|" + "---|" * len(t["tokens"]))
        lines.append("| " + " | ".join(x["sign"] for x in t["tokens"]) + " |")
        lines.append("| " + " | ".join(x["gloss"] for x in t["tokens"]) + " |")
        lines.append("| " + " | ".join(x["tier"][:4] for x in t["tokens"]) + " |")
        if t["translation_operator"]:
            lines.append(f"\n**Operator voice:** {t['translation_operator']}")
            lines.append(f"**Suffix voice:** {t['translation_suffix']}")
        else:
            lines.append(f"\n**Functional reading:** {t['reading_auto']}")
with open(os.path.join(ROOT, "decipherments", "texts_deciphered_catalog.md"), "w", encoding="utf8") as f:
    f.write("\n".join(lines) + "\n")

from collections import Counter
print(json.dumps({"texts": len(records), "by_group": dict(Counter(r['group'] for r in records)),
                  "with_image": sum(1 for r in records if r["image"]),
                  "by_tier": dict(Counter(r['text_tier'] for r in records))}, indent=1))
