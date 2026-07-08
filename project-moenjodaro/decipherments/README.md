# decipherments/ — Candidate Readings of Harappan Inscriptions

**Tier: EXPERIMENTAL.** These are *functional* readings produced by applying the verified
record grammar (header → quantities+nouns → terminal operator) plus the assumption set in
`ASSUMPTIONS.md` to every text in the working corpus. They are NOT phonetic translations
and NOT claimed decipherment of language. They are the strongest reading system the
internal evidence currently supports, published so it can be attacked.

## Files
- `ASSUMPTIONS.md` — the full assumption manifest (A1–A12) with per-assumption status and falsifiers.
- `readings_all.csv` / `.json` — all 3,593 working-corpus texts: reading-order sequence,
  token-by-token gloss, coverage (share of tokens glossed), mean confidence, tier.
- `showcase.md` — curated high-coverage readings with interpretation.

## How to read a gloss
`OFFICE-WHEEL · 2₁ · 2₁ · FISH₃(roofed) · 2₁` means: header sign G820 (an issuer/office
mark under A8), then numeral 2 in unit-A twice, the roofed-fish noun, numeral 2 —
i.e. structurally: *"[office] — 2, 2 FISH₃, 2"*. Subscripts: ₁ = short-stroke unit,
₂ = long-stroke unit, ₛ = stacked register. `⟨G###⟩` = no gloss assigned (sign not yet read).
`?` marks glosses whose *value* (not existence) is assumed (e.g. TEN?).

## Headline numbers
- Mean token coverage: **78.4%** across 3,593 texts; 2,230 texts ≥80%; 567 texts of
  length ≥4 read at full coverage.
- The reading system uses **zero phonetic assumptions** (A12) and 86 sign glosses.

## What the readings collectively show
1. **Ledger-line syntax**: quantity-noun pairs chain ("2 FISH₂ 2 FISH₁ 2") like line-items.
2. **Nearly-pure numeric tablets**: e.g. `2₂ · 1₁ · TWENTY? · 1₂ · RECEIVED/DUE` (Harappa
   tablet LIPI:228.1) — records that are quantities + operator and nothing else.
3. **Office-headed records**: seals open with lens-family marks; the same formula
   (`OFFICE-WHEEL · 2₁ · 2₁ · FISH₃ · 2₁`) recurs at different sites with the office mark
   swapped — consistent with local issuers using a shared protocol.
4. Seals read as *entitlement/identity instruments* (office + commodity + quantity +
   authority close), tablets as *transaction records* (quantities + RECORDED/RECEIVED).
