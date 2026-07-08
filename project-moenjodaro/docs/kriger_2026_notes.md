# Kriger 2026 — "The Indus Script: How AI Helped to Understand..." (Medium)

Source: https://medium.com/@krigerbruce/the-indus-script-2f584ed9e2f8 (Boris "Bruce" Kriger, Toronto, ~March 2026).
Basis of the K1–K5 discriminators used in our hypothesis scorecard. Fetched 2026-07-08.

## Corpus he used
- Mahadevan 1977 digitized as machine-readable JSON on GitHub (very likely the
  `mayig/indus-valley-script-corpus` repo in our data/raw/ — verify sign numbering).
- **Subset only**: 179 Mohenjo-daro *unicorn* seals; 1,003 tokens; 182 sign types;
  mean length 5.6; median 5. (NB: much smaller and more homogeneous than our full corpus.)

## His exact findings (to replicate & extend on the full corpus)
- Uniqueness: 98.3% of inscriptions unique vs ~91% under 10,000 frequency-preserving
  shuffles (p<0.001). → K1.
- Positional entropy (5-sign texts, n=35): pos1=3.13 bits (top-3 signs 60%), pos2=4.44,
  pos3=4.45, pos4=3.77 (numeral-rich), pos5=3.98. Friedman χ²=14.7 p=0.005, Kendall W=0.105. → K3.
- Stroke numerals concentrate in penultimate position. → K4 context.
- Bigram fill rate: 1.66% of possible two-sign combinations attested. → sparsity context.
- Near-duplicates: 8 pairs differing by exactly one sign, variation ONLY in middle
  positions, never edges. → K5.
- Conclusion he draws: "positionally constrained, combinatorially powerful registration
  code" — administrative registry, "barcode" framing (= our Hypothesis C).

## Cautions for our use
- All of the above is from a 179-seal homogeneous subset. Our job: recompute K1–K5 on the
  full multi-site corpus and per-site/per-motif strata, with the same null-model discipline.
- His n=35 positional table is fragile; our corpus should give far tighter bootstrap CIs.
- Note also: Tamil Nadu government created the $1M Iravatham Mahadevan Prize for
  decipherment (Jan 2025) — context for the field's current activity level.
