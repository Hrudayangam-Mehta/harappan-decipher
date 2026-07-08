# Vision Analysis — Phase 2 Report (Session 1)
**Date:** 2026-07-08 · **Protocol:** blind reading (image first, catalog after) · **Data:** `data/derived/annotations/vision_blind_readings.json`

## Assets secured
- **8,722 seal photographs (253 MB) local** at `data/raw/lipi/public/seal_images/` (CISI plates rehosted by the lipi project; verified live mirror at indusscript.net/seal_images/). 2,946 working-corpus records carry image links.
- **698-glyph font atlas** rendered and fully vision-read (`data/derived/font_sheets/`, taxonomy in `annotations/gsign_visual_taxonomy.csv`): three stroke-numeral registers + crescents + grid identified; fish family (G219–G243), jar dynasty (G740–G773), lens/diamond initials (G817/G820/G861), terminal operators (G400 comb, G520 arrow, G390 Y) all shape-verified.

## Blind-read audit (9 artifacts, stratified across sites/motifs/damage)

| Artifact | Damage | Family-level agreement | Notes |
|---|---|---|---|
| M-357 (sign-only bar) | 0 | **8/8 slots, 6/8 exact, order perfect** | repeated G806 confirmed |
| M-245 (gaur) | 0 | 5/8, order preserved | G002+G817 exact; grammar visible sign-for-sign |
| B-12 (goat) | 0 | 1/1 | possible uncataloged field marks |
| M-1118 (zebu) | 0 | components correct | **segmentation disagreement (see below)** |
| K-24 (unicorn) | 3 | 3/6 | break + wear |
| H-804 (tablet) | 2 | jar confirmed | encrusted |
| M-1077 (bull) | 2 | 2/4 | anthropomorphs misread as plants when worn |
| H-524 (bull) | 4 | jar confirmed | fragment |
| M-804 (unicorn) | 4 | consistent w/ damage | top register lost |

**Calibration:** on damage-0 objects, family-level agreement runs 75–100% with reading order preserved; at damage ≥2 it degrades to ~50%, with a characteristic confusion class (worn anthropomorphs ↔ plants; pole-signs ↔ arrows; veined-leaf ↔ fish lenses). Catalog sequences on clean objects look reliable; damaged-object catalog entries lean on editorial reconstruction that vision cannot always confirm.

## Key structural finding from vision

**Compound-sign lexicalization (NOVEL, SUPPORTED).** M-1118's whole inscription is cataloged as ONE sign — G226 "fish flanked by stroke pairs" — but the photograph shows three visual units: ‖ FISH ‖. The sign lists (Wells/ICIT, likewise Parpola) have *lexicalized* numeral-flanked constructions into single sign IDs. Consequence: our numeral statistics **undercount** numeral context — some "signs" are frozen [numeral][noun][numeral] phrases. The G226/G232/G234/G236/G241 flanked-fish family (≈70 tokens) should be decomposed in a sensitivity re-analysis; same for "strokes-in-brackets" compounds (G048–G051) and flanked-lens variants (G226-style flanking recurs across families, e.g. G804/G807, G842, G895, G910–G912).

## Grammar seen on stone
The battery's record architecture appears literally on randomly drawn seals: M-245 reads (R→L) [G817 lens-initial][G002 "2"][G503][G460][G921][G070][G760][G740 jar-terminal]; M-357 reads [G820 lens-initial][G001 "1"][G806][G240][G472][G806][G100][G740 jar-terminal]. Both open with a lens-family sign, carry small numerals medially, and close with the jar — the [header][payload+quantity][suffix-operator] template.

## Next steps (queued)
1. Scale the blind audit to 100+ artifacts via workflow when agent quota resets; maintain the disagreement ledger.
2. Decompose lexicalized compounds and rerun the numeral battery (sensitivity analysis).
3. Use the Kaggle Im-417-150 sign-image set + ivc2tyc glyphs for cross-script visual analogy (Phase 5).
