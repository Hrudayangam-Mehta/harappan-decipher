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

---

## TEST C — dual membership (B6/B7) on the paradigm-linked signs

**Runner:** `scripts/round10_dual_test.py` · run 2026-07-29 · seed 20260729 · runtime 2,127 s
**JSON:** `data/derived/sequence_stats/round10_dual.json` (copy at
`reports/round10/C_dual_membership.json`).

**Question (§4, ROADMAP §B.4):** do the 45 signs linked by frame alternation carry **one**
membership each (morphographic paradigms → graph of cliques) or **two cross-cutting** memberships
(rows × columns of a syllabic grid → partially observed rook's graph)?

### C.0 Verdict

> **OUTCOME: NOT SCORED (underpowered at the observed sparsity).** Gate G-C1 failed on the
> primary graph G2 *and* on the pre-registered G-C2 fallback G1f, so per §0.1 rule 3 the Harappan
> test statistics were **never computed** — power first: a failed gate means the observed value
> does not get read. Neither GRID nor SINGLE-MEMBERSHIP was declared; **F5 stays untriggered**.
> Posterior multipliers: identity (1, 1, 1, 1) — the project posterior is unchanged at
> mixed 0.50 / linguistic 0.25 / ID 0.20 / emblems 0.05. This is the outcome §4.6 pre-registered
> as most likely, and it is the **direct quantitative confirmation of
> `phonotactic_predictions.md` §8.5** ("the rook's-graph test is underpowered on this corpus, and
> that is a result") and of the boundary theorem in `THE_DECIPHERMENT.md` §II.2. All statements
> conditional on a Dravidian-type substrate.

### C.1 Object under test — reproduction check

Round-7 extraction reproduced exactly (working corpus, reading order, DECOMP applied, 1,859
unique texts of length ≥3; frames = (length, position, left-context, right-context)):
**G2 = 45 nodes / 54 edges** at ≥2 shared frames — mean degree 2.40, max degree 9, 9 nodes of
degree ≥4, 6 of degree ≥6, components 35+2+2+2+2+2 — matching the §0.2 census cell for cell.
Node set **identical** to the union of `paradigm_classes.csv` members (the only permitted use of
that file; its class counts/sizes are union-find artefacts per §4.1 and were cited nowhere).
Raw ≥1-frame graph G1: 179 nodes / 673 edges (sensitivity only, never scored).

### C.2 Gate G-C1 on G2 (primary leg) — FAILED

Controls per §4.5, 200 replicates each, identical extraction + estimation pipeline (SA 20
restarts × 12,000 iters, seeds 20260729+r, T₀ calibrated to 0.8 acceptance), both tuned into the
binding 45±10-node / 54±15-edge band:

- **C-GRID** (signs really are cells of the pre-registered 5-column × 13-row grid; F = 97 frame
  templates, within-class spread β = 0.58): mean 42.1 nodes / 53.1 edges — **sparsity-matched**.
- **C-MORPH** (single-membership classes at the observed component profile 35+2+2+2+2+2; F = 87,
  β = 0.25): mean 37.8 nodes / 59.9 edges — **sparsity-matched**.

| statistic | C-GRID 95% interval | C-MORPH 95% interval | separated? |
|---|---|---|---|
| `ΔMDL` (headline) | [−51.1, +138.7] | [−89.6, +99.1] | **no — overlap** |
| `frac_2comp` | [0.000, 0.376] | [0.000, 0.182] | **no — overlap** |
| `open_triple_rate` | [0.600, 0.904] | [0.649, 0.920] | **no — overlap (and inverted)** |
| `grid_cover` | [1.000, 1.000] | [1.000, 1.000] | degenerate |

The `grid_cover` row is the whole story in one number: **at 54 edges the annealed rows×columns
model covers 100% of edges on every replicate of both generators** — including graphs generated
with no grid structure whatsoever. A statistic that is perfect on the negative control separates
nothing. G-C1 requires non-overlapping 95% intervals on `ΔMDL` plus one of
`frac_2comp`/`open_triple_rate`; every row overlaps → **fail**.

### C.3 Gate G-C2 fallback G1f — FAILED

G1f re-derived per §4.2: ≥1 shared frame, edge-level filtered against the re-derived token-bag
null (B = 199 permutations, per-pair p-values, BH-FDR 0.05) → **555 of 673 raw pairs kept, 177
nodes** (FDR threshold p ≤ 0.04). Controls re-tuned at G1f sparsity (tolerance ±20%: nodes ±35,
edges ±111 — a documented implementation choice; the pre-registration fixes bands only for G2),
identical FDR-in-the-loop extraction:

- **C-GRID cannot be sparsity-matched, structurally.** Even the strongest pre-registered profile
  (6 columns × 16 rows = 96 cells) with the within-class spread forced to its floor (β = 0.05)
  saturates at ≈ 114 nodes (mean 113.6, 95% interval [105, 122]) against the required 177 ± 35.
  A 4–6-vowel × 12–16-consonant grid **cannot emit a 177-node alternation graph**. Invalid per
  §4.5 ("a control failing sparsity matching is invalid").
- **C-MORPH** matched nodes (mean 164.3) but overshot edges (mean 784.6 vs 555 ± 111) — also
  out of band.
- Independently: where intervals *did* separate (`ΔMDL`: C-MORPH [6,873, 10,097] **above**
  C-GRID [3,916, 5,654]; `open_triple_rate` [0.708, 0.780] vs [0.621, 0.702] — likewise
  inverted), the separation runs **opposite** to the direction decision table §4.7 presupposes
  (C-GRID above C-MORPH). The runner therefore implements G-C1 direction-aware (documented in
  script + JSON): a wrong-direction separation is non-diagnostic. This addition is strictly
  conservative — it can only turn a would-be pass into NOT SCORED, never the reverse — and it is
  moot here because the sparsity requirement already fails on both controls.

G1 (raw) may never be scored (§4.2). No scoring graph exists → **NOT SCORED**.

### C.4 Decision table §4.7, quoted verbatim — no row scored

Per §0.1 rule 3 the observed Harappan values were not computed once the gates failed.

| # | statistic | GRID (syllabic) | SINGLE-MEMBERSHIP (morphographic) | observed |
|---|---|---|---|---|
| C-1 | `ΔMDL` | > q97.5(C-MORPH) | < q2.5(C-GRID) | *not computed — gate failed* |
| C-2 | `frac_2comp` | ≥ q2.5(C-GRID) | ≤ q97.5(C-MORPH) | *not computed — gate failed* |
| C-3 | `open_triple_rate` | ≥ q2.5(C-GRID) | ≤ q97.5(C-MORPH) | *not computed — gate failed* |
| C-4 | `grid_cover` − `single_fit` (slot-matched) | > q97.5(N-rewire) **and** > q97.5(C-MORPH) | ≤ q97.5(C-MORPH) | *not computed — gate failed* |
| C-5 | `max_intersection` | ≤ 1 | > 1 | *not computed — gate failed* |
| C-6 | realised size profile | one group ≈ 5 (4–6), one ≈ 12–16 | no bifurcation | *not computed — gate failed* |
| C-7 | `nbhd_components` mean | ≥ q2.5(C-GRID) | ≤ q97.5(C-MORPH) | *not computed — gate failed* |

Implementation note (disclosed): the slot-match target for `single_fit` is the fitted grid's
*realized* within-row/column pair-slot count, which equals the pre-registration's
`r·C(c,2) + c·C(r,2)` exactly when the grid is complete with ≤1 sign per cell (the intended
G2 regime) and generalizes it fairly when n ≠ r·c (the G1f regime, where the literal formula
would have handicapped the single-membership comparator). Recorded per-replicate in the JSON.

### C.5 The §4.6 power arithmetic, now measured rather than presumed

| requirement | value |
|---|---|
| edges in a complete K₅□K₁₂ / K₅□K₁₃ / K₅□K₁₆ | 450 / 520 / 760 |
| observed (G2) | **54** — 7–12% of required edge mass |
| nodes of degree ≥4 (any local resolution at all) | **9** |
| grid-model edge coverage on the **negative** control at G2 sparsity | **100%** |
| max nodes any pre-registered grid profile can emit (G1f leg, β at floor) | **≈114** vs 177 observed |

### C.6 Consequences

- **Neither hypothesis died.** This outcome does **not** say the paradigm classes are
  morphographic, and does **not** say they are a syllabic grid: neither column was scored, and
  **F5 is not triggered** (the syllabary sub-hypothesis keeps its load-bearing prediction
  untested, not refuted). Class counts/sizes from `paradigm_classes.csv` were cited as evidence
  for nothing.
- **What is now quantified:** at 54 confirmed alternation edges over 45 signs — and even at 555
  FDR-filtered edges over 177 signs — no statistic in the pre-registered family separates the two
  hypotheses, because (i) a two-membership grid model is flexible enough to cover *any* graph
  this sparse, and (ii) no pre-registered grid profile (≤ 96 cells) can even reproduce the node
  count of the wider alternation graph.
- **Curation gate:** no change to `approved_findings.json`. `PARADIGM` (weight 0.9) stands as an
  alternation-structure finding; `TWIN_FRAMES` untouched; no A16 `~class-of[]`, A13 or A15 gloss
  was used or revived.
- **The named unlock** is unchanged from `phonotactic_predictions.md` §8.5/row 19: more
  multi-filler frames — new corpus material, or allograph consolidation that collapses the type
  inventory — not a cleverer statistic on this data.
- **Posterior:** identity multipliers (1, 1, 1, 1); combined-round arithmetic per §5 receives
  the identity vector from Test C.
- **Conditionality:** underpowering is itself conditional on the Dravidian-type substrate profile
  (5 vowel qualities × 12–16 consonant series) that fixes the grid sizes under test; the verdict
  reads "under a Dravidian-type substrate, grid vs single membership is not separable at this
  corpus's sparsity," never as an unconditional claim about the script.


---


## TEST A — TAB-stratum phonography at power

*Script `scripts/round10_tab_test.py` · run 2026-07-30 00:08:55 · seed 20260729 · runtime 295.2 s*


### Verdict


> **NOT SCORED** — control-separation precondition failed for hmm_dAlt and both T7 rows at TAB shape (G-A5).
>
> Under a Dravidian-type substrate, and at alphabet-strength power only (at K=67 the pooled TAB stratum provides 2637 pairs = 3.02x the alphabet-strength unicity distance (873 pairs) but only 0.57x the syllabary-strength distance (4619 pairs), so this stratum can resolve an alphabet-strength partition only, never a syllabary-strength one), the pre-registered Round-10 Test A verdict on the TAB stratum is: NOT SCORED. This test is a power upgrade of the round-8 GENRE_ANOMALY flag, not an out-of-sample replication.


**Honesty legs, stated with the verdict (prereg §1.3, §2.1):** at K=67 the pooled TAB stratum provides 2637 pairs = 3.02x the alphabet-strength unicity distance (873 pairs) but only 0.57x the syllabary-strength distance (4619 pairs), so this stratum can resolve an alphabet-strength partition only, never a syllabary-strength one. This run re-uses the data behind the round-8 anomaly; it is a power upgrade, not an out-of-sample replication — §2.6 fold replication is the only held-out leg.


### Power gates (evaluated before any statistic)


| gate | rule | outcome |
|---|---|---|
| G-A1 | pooled pairs ≥ 1.5×N_unicity(K) | **PASS** — 2637 >= 1310 (3.02x) |
| G-A2 | primary K = largest clearing | **K = 67** |
| G-A3 | T7 strata ≥ 1.5× at K=40 | **PASS** — opening 1266, interior 810, gate 774 |
| G-A4 | dedup legs | L2 clears at K=[26], L3 clears at K=[] |
| G-A5 | X3/X4 control separation | struck: ['T7_agree', 'T7_drop', 'hmm_dAlt'] |

K-ladder (pooled): K=26: 1648 pairs (4.98×) · K=40: 2076 pairs (4.02×) · K=50: 2280 pairs (3.52×) · K=67: 2637 pairs (3.02×) · K=87: 3131 pairs (2.75×)


### Controls re-derived at TAB shape, duplicate-matched (mean [95% interval])


| control | T7_agree | T7_drop | hmm_dAlt | J_sukhotin | V_ratio | gem_rate |
|---|---|---|---|---|---|---|
| X1 ENGLISH-26 | 0.754 [0.548, 0.909] | 0.083 [0.008, 0.147] | 0.714 [0.623, 0.852] | 0.710 [0.672, 0.746] | 0.430 [0.299, 0.654] | 0.029 [0.013, 0.056] |
| X2 ALPHA-ALLO ×3 | 0.644 [0.511, 0.836] | 0.212 [0.121, 0.301] | 0.864 [0.749, 1.000] | 0.739 [0.708, 0.777] | 0.463 [0.341, 0.635] | 0.008 [0.002, 0.017] |
| X2 ALPHA-ALLO ×7 | 0.563 [0.506, 0.664] | 0.483 [0.163, 0.742] | 0.937 [0.371, 1.000] | 0.788 [0.756, 0.838] | 0.460 [0.395, 0.546] | 0.006 [0.000, 0.026] |
| X3 CV-SYLL (top-67) | 0.567 [0.502, 0.696] | 0.279 [0.137, 0.421] | 0.373 [-1.000, 1.000] | 0.717 [0.678, 0.749] | 0.517 [0.380, 0.635] | 0.013 [0.004, 0.026] |
| X4 SLOT-TEMPLATE (envelope, 27 params × reps) | 0.643 [0.506, 0.844] | 0.263 [0.074, 0.483] | -0.090 [-0.307, 0.308] | 0.795 [0.686, 0.907] | 0.465 [0.304, 0.678] | 0.001 [0.000, 0.006] |

Control-separation precondition (G-A5): **T7_agree** X3∩X4 OVERLAP → struck; **T7_drop** X3∩X4 OVERLAP → struck; **hmm_dAlt** X3∩X4 OVERLAP → struck.


### Decision table (prereg §2.7, quoted verbatim, with observed values)


| # | statistic | PHONOGRAPHIC-LAYER column | NO-LAYER column | observed | falls in |
|---|---|---|---|---|---|
| A-1 | `hmm_dAlt` sign & magnitude | **> 0**, and > q97.5 of the X4 envelope, and > q97.5 of N2 and N4 | ≤ 0, **or** inside the X4 envelope | dAlt = +0.8567 (X4 q97.5 = +0.308, N2 q97.5 = +0.818, N4 q97.5 = +0.959) | STRUCK (G-A5) |
| A-2 | `hmm_dAlt` cluster-bootstrap 95% CI (917 clusters) | lower bound **> 0** | includes 0 → DUPLICATE-DRIVEN | [-0.704, +0.972], P(>0) = 0.941 | includes 0 → DUPLICATE-DRIVEN |
| A-3 | `T7_agree` (K=40) | ≥ q2.5(X3) **and** > q97.5(X4) | ≤ q97.5(X4) | 0.734 (X3 q2.5 = 0.502, X4 q97.5 = 0.844) | STRUCK (G-A5) |
| A-4 | `T7_drop` (K=40) | ≤ q97.5(X3) | ≥ q2.5(X4) | +0.117 (X3 q97.5 = +0.421, X4 q2.5 = +0.074) | STRUCK (G-A5) |
| A-5 | fold sign agreement (§2.6) | all scored folds share the sign of `dAlt` | any disagreement | scored folds: TAB:B, TAB:I, site:Harappa; signs [1.0, 1.0, 1.0] | LEFT (agree) |
| A-6 | `V_ratio` | reported | reported — **non-diagnostic** | 0.552 | reported only (may not be cited in any verdict) |
| A-7 | `J_final`, `J_sukhotin`, `dJ` vs nulls, `z` | reported | reported — **non-diagnostic** | J_final = 0.8419, J_suk = 0.8176, z(N4) = 32.3, dJ(N2) = +0.0733 | reported only (may not be cited in any verdict) |
| A-8 | `gem_rate` | reported | reported — X4-separator only | 0.0004 | reported only (may not be cited in any verdict) |
| A-9 | stability, `frac_ge_095` | reported as per-sign confidence | **excluded from all verdicts** | frac≥0.95 (SA) = 0.51, (HMM) = 0.31; 8 signs eligible downstream | reported only (may not be cited in any verdict) |

### Legs


- **L1 pooled (primary):** dAlt = +0.8567 (purity 0.919, logL spread 145.06, 300 EM iters — hit cap, flagged, 2637 weighted transitions); T7 K=40 agree = 0.734 [0.556, 0.909], drop = +0.117; Sukhotin nV = 37, V_ratio = 0.552, J = 0.8176; gem = 0.0004.
- **dAlt sensitivity:** K=40 +0.863, K=26 +0.856, TAB-internal core-67 +0.822 (3325 pairs). T7 K=26 sensitivity: agree 0.755, drop +0.159.
- **L2 distinct sequences (K26, scored — 500 pairs):** dAlt = +0.919, J = 0.7700, V_ratio = 0.654.
- **L3 primaries:** clears 1.5× at no K (K=67: 524 pairs = 0.60×) → NOT SCORED; descriptive dAlt +0.923 reported for transparency only.

### Fold replication (§2.6, K=26, gate 496 pairs)


| fold | texts | pairs | ratio | scored | dAlt |
|---|---|---|---|---|---|
| TAB:B | 1534 | 996 | 3.01× | YES | +0.860 |
| TAB:I | 1186 | 530 | 1.60× | YES | +0.955 |
| TAB:C | 379 | 122 | 0.37× | no | +0.000 |
| site:Harappa | 2450 | 1338 | 4.05× | YES | +0.923 |
| site:Mohenjo-daro | 590 | 295 | 0.89× | no | -0.191 |
| site:rest | 59 | 15 | 0.05× | no | +1.000 |

Sign agreement across scored folds: **YES**.


### Posterior consequence (prereg §2.8)


Outcome **NOT SCORED** → posterior (mixed 0.5, linguistic 0.25, ID 0.2, emblems 0.05); Bayes multipliers (1, 1, 1, 1). Gate action: flag stays at weight 0.5; unlock = allograph consolidation (ROADMAP item 2)


**Prohibited inferences:** A confirmed layer licenses only a stratum-local phonographic layer of unspecified type; it does NOT revive the excluded 'alphabet letter hypothesis for the core' (would need a separate gate amendment incl. nV <= 15, not attempted here).


**Standing limitation:** All bands conditional on a Dravidian-type substrate; this is a statement about separability at threshold, never an unconditional claim about the script.


*Full statistics: `data/derived/sequence_stats/round10_tab.json` (mirrored to `reports/round10/A_tab_phonography.json`).*
