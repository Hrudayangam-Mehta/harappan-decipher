# Assumption Manifest for Candidate Readings
Every gloss in this folder traces to one of these assumptions. Change an assumption and the readings change — that is the point: this is a *falsifiable reading system*, not a claimed translation.

| ID | Assumption | Basis | Status |
|---|---|---|---|
| A1 | Reading order = reverse of stored (visual) order for R/L and unknown-direction texts | jar-sign positional test | **VERIFIED** (held-out) |
| A2 | Sign function classes per `reports/sign_function_catalog.md` (position χ²/V + communities + vision) | Phase 3 battery | SUPPORTED |
| A3 | Stroke-group signs are numerals; value = stroke count; short (₁) and long (₂) strokes are DIFFERENT units/denominations; stacked (ₛ) is a third register | font-atlas vision + register co-occurrence (247 texts) + [num][fish] construction | constructions **VERIFIED**; unit-distinction SUPPORTED; stacked values PROVISIONAL |
| A4 | Crescent-family signs are higher denominations; single crescent glossed "TEN?", doubled "TWENTY?", etc. | brief's tens claim + [crescent][jar] closing formula (20:1, VERIFIED); the specific value 10 is UNPROVEN | EXPERIMENTAL |
| A5 | Adjacent different-register numerals compose additively (e.g. 2₁+6ₛ = 8) — explains near-absence of single-sign 8/9 | composite-pair analysis (215 cases; (2,2)×70) | EXPERIMENTAL |
| A6 | Terminal operators: G740 jar = "RECEIVED/DUE" (transaction close), G400 comb = "RECORDED" (tablet close), G520 arrow = "ISSUED?", G390/G405/G407 = closers of unknown flavor, G617 grid = "ALLOTMENT?" | terminal enrichment (VERIFIED), genre split G740-seals vs G400-tablets (SUPPORTED); the specific semantics are EXPERIMENTAL analogies to proto-cuneiform closing entries | EXPERIMENTAL |
| A7 | Fish/leaf/bird/rake/jar-with-content signs are countable NOUNS (commodities or celestial names); subscripts distinguish graphic variants without asserting what they denote | [numeral][noun] direction 5:1 (VERIFIED) | noun-hood SUPPORTED; referents UNKNOWN |
| A8 | Lens/diamond/oval header signs = OFFICE/CATEGORY marks (universal categories with regional preference — NOT site-locked issuer stamps; the strict issuer reading FAILED the H3 site-exclusivity test, `experimental_methods.md` §4) | initial enrichment 8× (VERIFIED); site-exclusivity NEGATIVE | EXPERIMENTAL (weakened) |
| A9 | Anthropomorph signs = roles/titles | position + iconography | EXPERIMENTAL |
| A10 | Frequent unclassified signs glossed as connectives/standards with low confidence | community placement only | WEAK |
| A11 | Lexicalized compounds decomposed per DC-1 table (e.g. G226 → 2₁ FISH₁ 2₁) | vision (M-1118) + decomposition sensitivity (+28% constructions) | SUPPORTED |
| A12 | NO phonetic values are assumed anywhere. Readings are semasiographic. | internal evidence insufficient for phonetics | design principle |
| A13 | Slot-induced glosses (round 2): unread signs glossed by the slot they dominantly occupy inside intent-classified texts | slot shares ≥40–50%, n≥5 | EXPERIMENTAL (weak) |
| A15 | Full-lexicon extrapolation (`lex3_full_glosses.csv`, 645 signs): gloss = shape-FAMILY (vision-read, or extrapolated from the font's contiguous shape-series ordering ±6) × behavioral ROLE (opener/closer/counted-item/close-modifier/payload-item from positional shares). Confidence 20–40, HYPOTHETICAL. Each gloss = a falsifiable prediction of the sign's future positional behavior; 358 rare signs get family-only glosses. Coverage with A1–A15: 99.8% of tokens. | vision taxonomy + corpus positional stats | EXPERIMENTAL (machine-generated, testable) |
| A14 | Round-3 leap ledger (each individually tagged LEAP-2..6 in `round3_long_texts.md`): G921=G920 allograph; G374 office-satellite; post-numeral slot licenses counted-good class; G063 operator-linker; G455 grade mark. **LEAP-1 (rare signs = party signatures) was TESTED AND REJECTED** (tail enrichment 1.24×, p=0.46) and is NOT used. | vision + KWIC + the held-out-verified [num][noun] construction | EXPERIMENTAL (leaps, labeled inline) |

## What would falsify what
- A3 units-distinction dies if short/long strokes freely substitute in doublet pairs (they don't so far: G031↔G032 and G002↔G003 swaps stay *within* register).
- A4 dies if crescent+stroke totals are inconsistent with any denomination system on the 176 co-occurrence texts.
- A5 dies if [2][6ₛ] contexts behave like two separate counted items rather than one quantity.
- A6's semantics die if G740-final texts show no genre/economic correlates distinct from G400-final ones.
- A8 dies if header lens variants are uniformly distributed across sites.
