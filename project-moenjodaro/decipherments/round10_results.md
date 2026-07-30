# Round 10 — Results

Pre-registration: `docs/round10_preregistration.md` (BINDING, frozen 2026-07-29, seed 20260729).
Sections are appended by each test runner. Corpus loader per §0.2 (frozen); curation gate
`decipherments/approved_findings.json` binding.

---

## TEST B — appellative vs arithmetic on crescent+stroke texts

**Runner:** `scripts/round10_arith_test.py` · run 2026-07-29 · seed 20260729
**JSON:** `data/derived/sequence_stats/round10_arith.json` (copy at `reports/round10/B_appellative_arithmetic.json`); appellative Stage 1 written blind to `data/derived/sequence_stats/round10_arith_stage1.json` before any pre-close value was computed.

### B.0 Verdict

> **OUTCOME: B-4 INDETERMINATE.** The operator half is **NOT SCORED (underpowered)** — the
> pre-registered power gate B-6 fails for every K1-admissible candidate value, so **no crescent
> value may be quoted, favourably or unfavourably**. The appellative half fails its pre-registered
> primary (B-7) and the sign-decomposition requirement (B-9), while its heterogeneity row (B-8) and
> stability row (B-10) pass. **`A4` stays UNPROVEN; no crescent total may be printed anywhere in
> the project; the rule-translator's crescent handling stays value-free.** Posterior multipliers:
> identity (1, 1, 1, 1) — the project posterior is unchanged at mixed 0.50 / linguistic 0.25 /
> ID 0.20 / emblems 0.05. All statements conditional on a Dravidian-type substrate.

The crescent value did **not** resolve. The inventory-ceiling confound of §3.4 is now
**quantified**, not just suspected: the only candidate values the data admit under K1
({10, 12, 16, 20}) are exactly the values the corpus's remainder tail cannot identify
(power recovery 0.48 / 0.28 / 0.05 / 0.00 against the required 0.80), while the values the
estimator *can* identify (5 at 100%, 8 at 98% recovery) are rejected by the observed violation
rates (19.5%, 4.2% ≫ ε = 2%). Any apparent "cap" at 10–12 is a property of the sign list.

### B.1 Eligible sets (frozen census reproduced exactly)

| quantity | prereg §0.2 | observed |
|---|---|---|
| working texts / tokens | 3,593 / 12,643 | 3,593 / 12,643 |
| crescent-bearing (working / master) | 367 / 1,198 | 367 / 1,198 |
| **crescent+stroke co-occurrence (working / master)** | **193 / 601** | **193 / 601** |
| A3-register numerals immediately before G740 | 101 | 101 |
| distinct-sequence clusters (working) | — | 2,493 |

Numeral groups (working, pooled): 2,156 total; 6 excluded for unvalued signs (G014/G037–G040;
coverage loss 0.28%). Crescent groups 381, of which 263 are crescent-only (S = 0, outside the
support of the crescent-free remainder law q — OP1) and **118 are mixed** (the arithmetic
population); crescent-free reference groups 1,769. Dedup (cluster = distinct reading sequence,
§1.1): 104 mixed / 1,421 free.

### B.2 Operator half — decision rows (§3.6 quoted verbatim, observed value alongside)

| # | statistic (verbatim) | threshold (verbatim) | observed | pass |
|---|---|---|---|---|
| B-1 | `score(v*)` vs permutation null — crescent behaves as a denomination | p < 0.01 against **both** nulls of §3.4 | crescent-presence perm p = **0.837** (pooled) / **1.000** (dedup); remainder-resample p = **0.114** / **0.135** | **FAIL** |
| B-2 | `Δ₁ = score(v*) − score(v₂)` — v is *identified*, not merely admissible | **≥ 2.0** | Δ₁ = **0.314** (pooled), 0.295 (dedup); v* unstable: 10 (pooled) / 16 (dedup) / 8 (ε = 0.05) | **FAIL** |
| B-3 | `v* ∈ CI(v̂_ML)` — the fit is stable | required | v* = 10 ∈ CI₉₅(v̂_ML = 17) = [9, 17] (cluster bootstrap, 2,000) | pass (vacuously wide CI) |
| B-4 | `TC(v*)` — the cap is denominational, not inventorial | **< 0 at p < 0.01** (Fisher) | TC(10) = **−0.028**, Fisher one-sided p = **0.073** (pooled); −0.026, p = 0.125 (dedup) | **FAIL → inventory-ceiling confound not excluded** |
| B-5 | `OC` (K2, v-free) — descending-denomination order | > q97.5 of the order-permutation null | OC = **0.353** vs null mean 0.457, q97.5 = 0.546 (pooled; dedup 0.381 vs 0.543) | **FAIL** (numerically *below* chance: crescents tend to FOLLOW strokes) |
| B-6 | power recovery — the estimator can find v at this n | **≥ 0.80** | K1-surviving candidates {10, 12, 16, 20}: recovery **0.482 / 0.282 / 0.050 / 0.000** (mean&#124;v̂−v&#124; 1.07 / 2.23 / 4.95 / 8.51) | **FAIL → operator half NOT SCORED (underpowered)** |

Diagnostics (reported under a not-scored half; no value asserted or denied):
score curve at ε = 0.02 (pooled, n = 118): v=5 → −33.2, v=8 → −0.83, **v=10 → +1.41**,
v=12 → +1.09, v=16 → +0.64, v=20 → −2.38 (score(∞) = 0 is the no-cap null M0). Mixed-group
remainders: {1:7, 2:53, 3:19, 4:16, 5:12, 7:6, 8:1, 9:3, 16:1}. K1 violation fractions:
v=5 → 19.5%, v=8 → 4.2%, v=10/12/16 → 0.85%, v=20 → 0%. K1′ (all 1,887 stroke-bearing valued
groups): 3.5% ≥ 10, 3.2% ≥ 12. K3 sensitivity: long-before-short only 19.7% (n = 132) —
the speculative register hierarchy also runs the "wrong" way. M2 (A4 multiplicities, conf 35–55):
coverage 95.5% of crescent groups; only 4 multi-crescent groups (descending-multiplicity 2/4).
Sensitivity legs: S0-included leg flips v* to 8 (an artefact of rewarding 263 uninformative S=0
groups — why OP1 excludes them); master-witness and DECOMP-on legs do not change any row's side.

**Reading.** Where the denominational hypothesis is testable it is *disfavoured*, not merely
unresolved: crescent-bearing groups are **not** more truncated than shape-matched crescent-free
groups (B-1 p ≈ 0.84–1.00 — the strata already reproduce the observed remainder profile), there is
**no descending-denomination order** (B-5 below chance), and the truncation contrast is a
non-significant −2.8 pp (B-4). But because B-6 fails, the pre-registered outcome for the half is
NOT SCORED, which leaves the posterior untouched and forbids quoting any v.

### B.3 Appellative half

**Stage 1 (blinded; written to disk before p_pre was computed).** Payload reference distribution
(n = 2,120): value 2 carries 50.0%, 1 → 19.0%, 3 → 19.2%; payload mass on S = {5,7,8,12} is
**M₀ = 0.0580**. Pre-close position census (counts, not values): 101 positions; registers
LONG 52 / SHORT 14 / STACKED 17 / GRID 18; genres SEAL 52 / OTHER 30 / TAB 19. Power curve
(binomial, α = 0.01 one-sided, n = 101): critical count 13; **minimum detectable M_S enrichment =
2.7×**.

**Stage-1 gate and runner amendment RA-1 (disclosed in full).** The runner's pre-declared
operationalization OP5 set the "effect the appellative reading predicts" at ≥ 2.0× — under which
the gate **fails** (2.7 > 2.0) and the half is NOT SCORED. After seeing the power curve and before
computing any pre-close value distribution, the runner amended this to OP5v2: H_app as written in
§3.1 predicts *concentration* on group numerals (≥ 4.0× under a dilution-tolerant reading; ~8.6×
literal), so the gate passes (2.7 ≤ 4.0). As the amendment post-dates the power curve, B-7 was
given an **additional** robustness bar (observed M_S ≥ 0.157, the 80%-power detectable level, in
both legs). No §3.6 threshold was touched. **Both gate readings lead to the same overall outcome
(B-4 INDETERMINATE), so nothing downstream depends on RA-1.**

**Stage 2 (unblinded) — decision rows (§3.6 verbatim, observed alongside):**

| # | statistic (verbatim) | threshold (verbatim) | observed | pass |
|---|---|---|---|---|
| B-7 | `M_S` (S = {5,7,8,12}) — pre-close concentration on social numerals | one-sided permutation p < 0.01 | M_S = **0.297** (pooled, n = 101; raw enrichment 5.12×, cluster CI [3.17, 7.68]) but stratified permutation p = **0.152** (pooled) / **0.072** (dedup); RA-1 bar 0.157 cleared | **FAIL** |
| B-8 | G² heterogeneity — pre-close profile ≠ payload profile | p < 0.01 | G² = 99.3, p = **0.0006** (pooled); 68.0, p = **0.0022** (dedup) | **PASS** |
| B-9 | ≥2 sign realisations per claimed value | required (§3.5 control 2) | value 7: only **G017** enriched (E = 5.1, CI [1.6, 10.6]); G007 n_pre = 2, CI incl. 0. value 12: only **G055** (E = 10.5, CI [4.4, 20.5]); G056 n_pre = 0. values 5, 8: **zero** pre-close tokens | **FAIL** |
| B-10 | register/genre/duplicate legs — effect not a stratum artefact | sign of the effect stable across all legs | enrichment > 1 in **all 9 scored legs** (SHORT 6.7, STACKED 1.4, SEAL 4.9, TAB 2.3, OTHER 6.0, master 3.3, master-dedup 3.4, pooled 5.1, dedup 4.6) | **PASS** |

**Why B-7 fails despite a 5.1× raw enrichment:** the permutation null is stratified by
(register × text-length) as pre-registered, and the Stage-1 census already shows the *registers*
of pre-close slots are skewed (GRID = 18/101 vs 1.8% of payload). Given that register mix, a random
within-stratum assignment already yields null-mean M_S = 0.273 against the observed 0.297. The
"value concentration" is therefore almost entirely a **register/sign selection**, not a value
selection — exactly the confound §3.5 controls 1–2 were built to catch.

**E(x) table (pooled, cluster-bootstrap CIs, 2,000 resamples):**

| value x | pre n | E(x) = p_pre/p_payload | CI95 |
|---|---|---|---|
| 1 | 6 | 0.31 | [0.07, 0.62] — depleted |
| 2 | 47 | 0.93 | [0.66, 1.18] |
| 3 | 7 | 0.36 | [0.10, 0.70] — depleted |
| 4 | 2 | 0.67 | [0.00, 2.29] |
| **5** | **0** | 0.00 | [0, 0] |
| 6 | 7 | 2.58 | [0.75, 5.78] |
| **7** | **12** | **5.72** | **[2.24, 10.81]** |
| **8** | **0** | 0.00 | [0, 0] |
| 9 | 2 | 8.40 | [0.00, 58.6] |
| **12** | **18** | **9.69** | **[4.40, 18.10]** |

Half of the pre-registered a-priori set S = {5, 7, 8, 12} is simply **empty** pre-close (5 and 8:
zero tokens). What is enriched is the pair {7, 12} — and at sign level it is **G017**
(stacked-seven) and **G055** (grid-twelve), not the values: the plain-stroke seven G007 and the
alternative grid G056 show nothing. Under §3.5 control 2 the finding is **about two signs, not
about numbers** ("the Twelve" may not be claimed from G055 alone).

**Panel post-hoc {7,12} (replication-of-a-post-hoc-claim ONLY, never the pre-registered result):**
the Dravidianist's preliminary numbers reproduce almost exactly under the frozen loader —
7 enriched 5.7× (panel: 5.2×), 12 enriched 9.7× (panel: 8.1×), values 1/3 depleted to 0.31/0.36
(panel: 0.3/0.4). M_{7,12} = 0.297, one-sided permutation p = **0.0024** (dedup) / 0.0080 (pooled);
Holm-adjusted within the 14-cell secondary family: **0.026**. A register-stratified, value-level,
pre-registered version of this claim remains unestablished (B-7, B-9).

Other secondary cells (Holm within family): master-witness M_S p_holm = 0.0056; full-A6 close set
M_S p_holm = 0.0104; G² dedup p_holm = 0.026; all register/genre cells n.s. Additive-composition
leg (flagged **circular** w.r.t. §3.4 additivity): pre-close group-sum enrichment 4.05×.

### B.4 Consequences

- **`A4` (crescent denominations) stays UNPROVEN — unchanged.** The arithmetic test that was
  supposed to decide the crescent's value cannot decide it at this corpus size, and every
  testable denominational signature came back null or reversed. Per §3.6 B-4: **no crescent total
  may be printed anywhere in the project**, and the rule-translator's crescent handling stays
  value-free. Implication for A4 in one sentence: *A4's "TEN?/TWENTY?" glosses remain unprintable
  as arithmetic — the corpus can neither fix nor refute a crescent value (all K1-admissible values
  are beyond the inventory ceiling), while the pre-close slot's real signal is sign-level
  (G017, G055), not a numeric denomination.*
- **Posterior:** identity multipliers (1, 1, 1, 1); mixed 0.50 / linguistic 0.25 / ID 0.20 /
  emblems 0.05 unchanged.
- **What survives for future rounds (reported, not scored):** (i) the pre-close slot is genuinely
  selective (B-8, p < 0.01 both legs, duplicate-robust); (ii) the selection is carried by G055 and
  G017; (iii) the direction is stable in all nine legs (B-10). A future pre-registration could
  promote a *sign-level* pre-close hypothesis with {G055, G017} fixed a-priori — a different claim
  than the value-level appellative one, and one this round may not retroactively claim.
- **Prohibited inferences honoured:** no calendrical reading of 12; no Sangam-era titles; the
  panel's {7,12} used only as a labelled post-hoc replication; panel n = 92 / n = 176 used as
  inputs to nothing (frozen loader gives 101 / 193).
- **Conditionality:** all of the above holds under a Dravidian-type substrate; the appellative
  outcome is a statement about a value distribution and Proto-Dravidian numeral+human-classifier
  formation type, nothing more.
