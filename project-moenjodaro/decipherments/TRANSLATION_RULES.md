# TRANSLATION_RULES — the deterministic rule table
Every translation in `rule_based_translations.csv` is produced ONLY by these rules; each text cites its fired rules. No rule ⇒ token renders untranslated as [G###]. 3,593 texts processed; **1,384 translate fully** (zero untranslated tokens).

| Rule | Pattern → Rendering | Source finding |
|---|---|---|
| R1 | reverse stored order for R/L & unknown texts; decompose lexicalized compounds (DC-1 table) | reading-order proof [V]; vision DC-1 |
| R2a | G760 G740 → CLOSE[T1·authority] (one unit) | bond n=105, cohesion 0.91 |
| R2b | G255 G435 / G435 G690 → «block-1» frozen formula | 18 identical tablets + embedded at 3 sites |
| R2c | G692 G060 → EMBLEM[X-heavy·linked] | bond fixity 1.0 |
| R2d | {G817,G820,G861} G002 → EMBLEM[x-2] (the 2 is frame) | bonds 96–100% fixity, n=102–135 |
| R2e | G001 G840 G001 → STAMP[1·lens·1] | frozen block in ≥3 texts |
| R3 | numeral → value+register (1–9 A/B/S, 12 G) | font-atlas vision + registers [V] |
| R4 | NUM NOUN → "N×noun" | [num][noun] 5:1, held-out [V] |
| R5 | NOUN NUM → "noun:N(enum)" | enumerative order, distinct binding |
| R6 | crescent → CRESC[class] (value unproven) | [cresc][jar] 20:1 [V]; A4 open |
| R7 | commodity sign → «name» (pictographic ID only) | fish-grade communities [S] |
| R8/R8b | header sign text-initial → HOUSE[x]: / medial → mark[x] | initial enrichment 8× [V]; H3: not site-stamps |
| R9 | person-class sign → PERSON[x] | position class [S] |
| R10/R10b | terminal-class sign at end → —CLOSE[Tn] / medial → close·medial | terminal classes [V]; concord z=27 |
| R11 | no terminal at end → "(open-record)" | audit-surviving open-record finding |
| R12 | anything else → [G###] untranslated | honesty rule |

Rule-usage census on the working corpus: R12 fired in 2,209 texts (something untranslated), R11 2,038 (open records), R10 1,465 closes, R4 381 counted-noun phrases, R5 262 enumeratives, R2d 317 bonded emblems, R2a 100 authority closes.
