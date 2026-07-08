# Experimental Methods & Results — Phase 5
**2026-07-08 · ALL FINDINGS IN THIS FILE ARE EXPERIMENTAL TIER unless noted.** Companion: `reports/experimental_results.md` (rebus stress test), `decipherments/` (the reading system built on these results).

## 1. Compound decomposition (DC-1 sensitivity)
Method: re-encode 17 lexicalized flanked/bracketed compounds as component sequences (table in `analysis_phase5.py`), rerun numeral statistics.
Result: numeral tokens +8% (2,597→2,811; **21.9% of all corpus tokens are numerals**); [numeral][fish] constructions +28% (305→391). The catalogs' segmentation choices materially suppress the numeric signal. All downstream Phase-5 analyses use the decomposed corpus.

## 2. Register-order algebra
Method: in texts mixing stroke registers, count pairwise cross-register orderings and adjacency; extract adjacent different-register numeral pairs as composite-number candidates.
Results: 215 adjacent composites; modal composite **(2,2) ×70** (G002+G032); order preference SHORT→LONG at 65% overall rising to **77% when adjacent (H2 SUPPORTED)** — composite quantities have more rigid internal syntax than independent counts, as a denominational notation requires. Crescents predominantly precede strokes in composites (CRESC→stroke 124 vs 115 reverse — weak big-endian tendency).

## 3. Additive-composition hypothesis (H1, novel)
Claim: values 8/9 are normally *spelled* additively ([2][6ₛ], [2][7ₛ]), explaining the near-absence of single-sign 8/9.
Numbers: single-sign 8 (G018): 7 tokens; single-sign 9 (G019): 7; composite [2][6ₛ]: 13; [2][7ₛ]: 7. Composites outnumber single signs 20:14. **SUPPORTED (weakly — small n).** Prediction registered: in any future corpus growth, composite spellings should continue to outnumber single-sign 8/9.

## 4. Office-mark site exclusivity (H3) — NEGATIVE RESULT
Claim tested: header lens/diamond signs are site-locked issuer marks.
Result: per-mille usage varies by site (Chanhu-daro favors G817/G920; Lothal G861; Dholavira G820) but only G861 reaches p<0.05 uncorrected, none survive multiple-test correction. **The strict issuer-mark reading is weakened**: header signs are corpus-universal categories (offices/titles/classes) with regional preferences, not site stamps. `decipherments/ASSUMPTIONS.md` A8 confidence reduced accordingly.

## 5. Terminal-operator genre split (H4)
G740 (jar) closes texts across every genre (18–46%); G400 (comb) is genre-specific: **20.5% of tablet finals vs 2.7% of seal finals (7.6×)**. Reading: jar = universal transaction close; comb = a tablet-specific operator ("recorded/copied"?). SUPPORTED.

## 6. Duplicate geography (H5)
Mass-duplicated formulas (≥3 exact copies, length ≥3) concentrate in tablets (TAB 20 + UC 14 vs SEAL 12), at both Mohenjo-daro and Harappa. Directionally supports tablets-as-production-records; the seal duplicates are worth individual inspection (same seal impressed repeatedly vs genuinely distinct seals).

## 7. MDL compression test
Method: bigram model with Laplace smoothing; bits/token on real corpus vs 20 frequency-preserving shuffles.
Result: real 7.03 bits/token vs null 7.65 — **8.1% compression gain** from sequential structure. Real but modest: consistent with short formulaic records; natural-language corpora of comparable vocabulary typically gain considerably more from bigram structure. Does not discriminate C vs D; excludes only "random emblem heaps" (already dead).

## 8. Administrative-system simulation (P6-lite, qualitative)
The simplest grammar generating the verified patterns:
```
RECORD  := HEADER? BODY OPERATOR
HEADER  := OFFICE_SIGN (lens/diamond family)        # diverse, site-flavored
BODY    := ITEM+                                    # ITEM := QUANTITY? NOUN | QUANTITY
QUANTITY:= composite over registers {short, long, stacked, crescent}, small values, 2-heavy
NOUN    := commodity/celestial logogram (fish family, leaf, bird, containers...)
OPERATOR:= G740 (universal) | G400 (tablets) | G520/G390/G617... (specialized)
```
This 6-line grammar accounts for: the entropy funnel, terminal enrichment, [num][noun] and [crescent][jar] constructions, medial numerals, ledger-style noun repetition, genre splits, and near-duplicate quantity-swap records. What it does NOT explain: the handful of 10+ sign texts with no numerals and rich sign diversity — the strongest remaining evidence for a linguistic layer (Hypothesis A's residual 0.15).

## Files
`data/derived/sequence_stats/phase5_patterns.json` · `experimental_tests.json` · `rebus_stress_test.json` (agent) · `decipherments/readings_all.csv`
