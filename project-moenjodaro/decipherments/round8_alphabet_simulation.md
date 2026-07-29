# Round 8 — Alphabet simulation: V/C induction on the non-numeral core

**Project Moenjodaro · 2026-07-29 · Tier: EXPERIMENTAL (instrument run, not a decipherment claim).**
Script: `scripts/round8_alphabet_sim.py` · Spec implemented: `docs/vc_induction_spec.md`
(companion pre-registration: `docs/phonotactic_predictions.md`) · Seed **20260729** everywhere.
Outputs: `data/derived/simulation/{results.json, learning_curve.png, alphabet_table.csv, context_network.json}`.

**Question.** Does the non-numeral frequent core behave phonographically (alphabet or
syllabary) or logographically/formulaically? The 651-type inventory already excludes a pure
alphabet for the *whole* script; this run tests the **core**.

**Verdict (pre-registered scoring rule, decision-table rows 1–4 only):
INDETERMINATE — leaning non-phonographic.** The alphabet hypothesis is refuted at the
pre-registered thresholds; the CV-syllabary hypothesis fails three of its four required
rows; the no-phonology slot template cannot be declared either. Per the spec, this
split outcome is a legal, publishable result, and it is conditional throughout on a
Dravidian-type substrate.

---

## 1. Protocol (Round-8 deltas, stated up front)

| item | value |
|---|---|
| texts | reading order; **length ≥ 3 only** → 2,180 of 3,593 |
| numerals/crescents (45 types) | excluded with the **split-not-close** rule (a removed sign breaks the run) |
| `/` `?` `*000` | dropped by `toks()` |
| candidate set | top-67 non-numeral core (project's verified object; covers 77.1% of the length≥3 non-numeral stream; the exact 80% point here is K=81, run as sensitivity) |
| object under test | 3,480 runs · 6,355 tokens · **2,875 adjacent pairs** · geminate rate 0.0017 |
| power | 3.6 × unicity (2,875 pairs vs N_unicity ≈ 799 for a 66-bit partition) — identifiable |
| estimators | Sukhotin (deterministic tie-break); 2-state EM HMM, 20 restarts, Laplace floor; SA auto-loop, **12,000 iterations, J logged every iteration, 20 restarts**, T₀ auto-calibrated, penalty inactive at all reported optima |
| controls (shape-matched to the Harappan run-length sequence) | X1 English letters (inline ~10k-char text; 4,745 letters, tiled to the 6,355-token budget), X3 CV-syllabary re-encoding, X4 slot template from the project's own verified sign classes (27-cell rigidity sweep → envelope), X5 nulls N1–N4, each fully re-induced |

**Implementation validation.** Re-running the same code under the spec's own protocol
(all text lengths) reproduces the frozen pilot **exactly**: J = 0.715, |V| = 25, 3,140
pairs; delete-and-close gives 0.669 vs the spec's 0.667. The instrument is the spec's.

## 2. Headline numbers

| corpus | J_SA | J_Sukhotin | V_ratio | hmm_dAlt | T7_agree | T7_drop | gem |
|---|---|---|---|---|---|---|---|
| **HARAPPAN core (K=67)** | **0.7357** | 0.7179 | **0.373** | **−0.702** | **0.783** | **+0.168** | 0.0017 |
| X1 ENGLISH-26 (real alphabet) | 0.6713 | 0.6713 | 0.320 | **+0.600** | 0.903 | +0.009 | 0.0317 |
| X3 CV-SYLLABARY | 0.6538 | 0.6276 | 0.627 | **+0.797** | 0.787 | +0.006 | 0.0107 |
| N2 shuffled null (freq-matched) | 0.6654 | 0.6504 | 0.403 | −0.961 | 0.740 | +0.063 | 0.0045 |
| X4 SLOT-TEMPLATE (no phonology), central | 0.7579 | 0.7579 | 0.427 | −0.186 | 0.624 | +0.066 | 0.0010 |
| X4 sweep envelope (27 cells × 3 reps) | — | 0.622–0.885 | 0.309–0.691 | −0.294–0.0 | 0.500–0.900 | 0.057–0.348 | 0–0.004 |
| HARAPPAN K=81 (80%-coverage sensitivity) | 0.7351 | 0.7132 | 0.370 | −0.677 | — | — | 0.0016 |

Nulls at K=67 (each re-induced, 25 reps): N2 within-run permutation J = 0.6436
(**dJ = +0.074, z = 11.6** — the conservative, order-within-run signal); N4
degree-preserving J = 0.5534 (z = 22.1). K-sweep J is flat (0.708–0.736 across
K = 40…120): no result depends on K.

**Read the J column honestly:** the no-phonology slot template *beats* the real
corpus (0.758 > 0.736), and its sweep envelope (0.622–0.885) swallows every band.
J is confirmed non-diagnostic exactly as pre-registered (spec §6 row 7). It is
reported; it decides nothing.

## 3. Decision table (pre-registered bands, anchored on controls)

| row | statistic | Harappan | ALPHABET band | SYLLABARY band | LOGO/formulary | falls in | inside X4 envelope? |
|---|---|---|---|---|---|---|---|
| 1 | **T7_agree** (K=40) | 0.783 · CI [0.553, 0.848] | ≥ 0.87 | 0.70–0.82 | ≤ 0.60 | **SYLLABARY** | yes (0.500–0.900) |
| 2 | **T7_drop** | +0.168 · CI [0.079, 0.247] | ≤ 0.02 | 0.02–0.06 | ≥ 0.15 | **LOGO/FORMULARY** | yes (0.057–0.348) |
| 3 | V_ratio | 0.373 | 0.29–0.38 | 0.40–0.48 | X4 covers | **ALPHABET** | yes (0.309–0.691) |
| 4 | **hmm_dAlt** | **−0.702** | +, ≥ 0.55 | +, 0.45–0.60 | may be negative | **LOGO/FORMULARY** | **no — below it** (−0.294 floor) |

Scoring rule: ALPHABET needs rows 1–4 jointly (fails 1, 2, 4). SYLLABARY needs rows 1–3
plus a positive row 4 (fails 2, 3, 4). LOGO/FORMULARY needs rows 1–2 in its column
(row 1 is not) or all four rows inside the X4 envelope (row 4 is outside it — on the
*more* block-like side). **→ INDETERMINATE.** Rows 7–9 (J, z, stability) are
pre-registered non-diagnostic and were not consulted.

## 4. What the numbers actually say

1. **The alphabet reading of the core is dead at the pre-registered thresholds.**
   Falsifier F1 (`docs/phonotactic_predictions.md` §9) triggers: |V| induced = 25 > 15.
   Row 1 misses the alphabet band by 0.09 with the CI upper edge at 0.848 < 0.87; row 2's
   CI [0.079, 0.247] excludes the entire alphabet band (≤ 0.02); row 4 has the wrong sign.
   The one alphabet-band hit (V-ratio 0.373) sits inside the slot-template envelope and
   cannot be cited (spec row 3: "NO vs X4"). Stated conditionally, as required: *under a
   Dravidian-type substrate, the hypothesis that the 67-sign core is a segmental alphabet
   is refuted.* The geminate falsifier F2 was not used (void under allography, amendment A2).

2. **The negative dAlt is the strongest single result, and it replicated.** The spec
   flagged this in advance ("no phonographic hypothesis predicts that"). At K=67 the
   best-likelihood 2-state HMM is **anti-alternating** (dAlt = −0.702; the modal restart
   value, not an outlier), again at K=81 (−0.677), and again in the only statistically
   powered context group (SEAL, −0.706). Both real-language controls come out strongly
   positive at the same corpus shape (English +0.600, CV-syllabary +0.797), so the shape
   of the corpus does not produce this. The X4 anchor the spec asked for was computed:
   the slot template is also negative (envelope −0.294…0.0) — row 4's positive/negative
   sign therefore separates phonography from formulary but not formulary from Harappan.
   Harappan is *more* persistence-structured than every slot-template parameterisation
   tested: the best 2-state description of the core is blocks, not alternation.

3. **T7, the primary discriminator, splits against phonography.** Agreement between the
   opening-stratum and interior-stratum inductions is 0.783 — syllabary band, far from
   English's 0.903 — but the transfer *drop* (+0.168) is 27× the syllabary control's
   (+0.006) and lands in the formulary column: labels induced on openings lose 0.168 of J
   when transported to interiors. A vowel is a vowel at every position; these classes are
   not. The wide bootstrap CI ([0.553, 0.848] over runs) and the fact that the X4 sweep
   envelope covers row 1 keep this from being a clean formulary verdict — hence
   INDETERMINATE rather than a declaration.

4. **The estimators disagree with each other, and that is informative.** Token-weighted
   agreement: Sukhotin↔SA 0.789, Sukhotin↔HMM 0.607, HMM↔SA 0.524 (chance = 0.5). The
   alternation-maximising objectives (Sukhotin, SA) find one partition; the generative
   model prefers a nearly orthogonal block partition. On English the same three estimators
   agree on the vowel class (VCacc 0.87/0.87/0.82). A corpus on which the two objectives
   pull apart is a corpus whose "V/C structure" is objective-dependent — not a property of
   the writing system.

5. **Per-sign confidence is thin.** Only **19 of 67** signs earn a stable class call
   (stability ≥ 0.90 across 20 restarts *and* three-way estimator agreement); the rest are
   UNSTABLE in `alphabet_table.csv`. Per spec §5.3 and prediction C4, stability is
   per-sign confidence for downstream use only — it is not evidence for any script type,
   and only these 19 signs are eligible for later class-based arguments.

6. **Context groups.** Only SEAL clears the 1.5× unicity floor (1.59×): J = 0.702,
   V-ratio 0.373, dAlt = −0.706 — the global signature, reproduced. Mohenjo-daro (1.28×),
   Harappa (0.74×) and OTHER_SITE (0.64×) show the same negative-dAlt profile but are
   below the floor and are reported flagged, not scored. **TAB is the one anomaly:**
   J = 0.816, dAlt = **+0.90** — the only group whose best 2-state fit alternates — at
   0.74× unicity. Underpowered, therefore a Round-9 lead (tablets as the one genre worth
   re-testing for phonography), not a result. The group↔sign structure is exported as
   `context_network.json` (48 nodes = 8 groups + top-40 core signs; 315 group→sign
   token/share links + 28 group–group cosine-similarity links; D3-ready).

## 5. Instrument caveats (recorded, not hidden)

- The English control was tiled from 4,745 inline letters to fill the 6,355-token budget;
  this repeats text and if anything *helps* the alphabet control look regular — the
  Harappan–English contrasts above are therefore conservative.
- X3's V-ratio (0.627) is inflated relative to the spec pilot (0.463): the small inline
  stream yields an 84-type CV inventory before restriction. Row 3's "YES vs X3" verdict
  is unaffected (0.373 vs 0.627 separates cleanly).
- The length ≥ 3 filter (Round-8 requirement) shrinks the evidence base from 3,140 to
  2,875 pairs and shifts J by +0.003 vs the spec protocol; the spec-exact run is reported
  alongside and agrees to the third decimal.
- All bands are conditional on a Dravidian-type substrate (Krishnamurti reconstruction).
  A Munda or isolate substrate voids the specific thresholds, not the control contrasts.

## 6. Bottom line

Under a Dravidian-type substrate: the **alphabet hypothesis is refuted** (F1 triggered;
decision rows 1, 2, 4 all fail its column); the **CV-syllabary hypothesis is not
supported** (3 of its 4 required rows fail, including a transfer drop 27× its calibrated
control); the **formulary/logographic reading is the only one no row contradicts**, but
it cannot be *declared* under the pre-registered rule because T7_agree sits above the
slot-template column. The formal outcome is **INDETERMINATE — leaning non-phonographic**,
exactly the outcome the spec identified as most likely and wrote the scoring rule to
permit. What is new and solid: **dAlt < 0 confirmed at K=67 with 20 restarts, replicated
at K=81 and in the powered SEAL group** — the non-numeral core is best described by a
2-state model as *blocks that persist*, not classes that alternate, which is the signature
of a slot-structured record, and which no phonographic reading predicts. This strengthens,
and does not overturn, the project's standing 0.50 posterior on mixed
logographic-numerical content with a verified numeral subsystem and formulary grammar.

*Numbers in this file are generated by `scripts/round8_alphabet_sim.py` at seed 20260729;
the full metric set, decision-table JSON, X4 sweep rows, null distributions, per-sign
stability table and learning-curve traces are in `data/derived/simulation/results.json`.*
