# Round 10 — Pre-Registration (BINDING)

**Project Moenjodaro · written 2026-07-29 · Officer role: pre-registration (Opus).**
Tier: **PRE-REGISTRATION**. This document fixes hypotheses, statistics, controls, thresholds,
kill criteria and posterior consequences for three tests **before any of them is scored**.
Seed **20260729** everywhere. Python: `.venv/Scripts/python.exe`, `PYTHONIOENCODING=utf-8`.

| Test | Object | Question | Roadmap item |
|---|---|---|---|
| **A** | all TAB-genre records, master file, duplicates pooled | is there a phonographic layer in the tablet stratum? | ROADMAP_NEXT §B.1 |
| **B** | crescent+stroke co-occurrence texts | does the crescent have a fixed numeric value, or is the pre-close numeral an appellative? | ROADMAP_NEXT §B.3 |
| **C** | the 45 signs linked by frame alternation | one membership (morphographic) or two cross-cutting memberships (syllabic grid)? | ROADMAP_NEXT §B.4 |

Governing documents, treated as binding and not re-litigated here:
`docs/vc_induction_spec.md` (protocol for Test A), `docs/phonotactic_predictions.md`
(B6/B7 for Test C; F1–F11), `reports/expert_panel_review.md` §3 + `reports/panel_dravidianist.md`
P3 (Test B), `decipherments/approved_findings.json` (curation gate),
`docs/GRAPH_ENGINEERING_MASTER_PROMPT.md` (ratchet).

---

## 0. Anti-HARKing rules, and exactly what was computed before this file was frozen

### 0.1 The rules

1. **Every threshold in this document is derived from control corpora, synthetic generators, or
   theory of writing systems. No threshold is derived from an observed Harappan value of the
   statistic it gates.** Where a prior Harappan number appears below it is labelled *(prior
   observation, not a threshold)* and it may not be cited in any verdict.
2. **No threshold may be edited after any Harappan test statistic has been computed.** If a
   threshold turns out to be wrong, the run is **void**: this file is superseded by
   `round10_preregistration_v2.md` stating the defect and the reason, the void run is reported as
   void, and the data is re-scored only under the new file. Git history keeps both.
3. **Power first.** Each test has a power gate that is evaluated *before* the test statistic is
   computed. A test that fails its gate is reported **NOT SCORED**, and NOT SCORED leaves the
   project posterior unchanged. NOT SCORED is a publishable outcome, not a failure.
4. **No cross-contamination.** Test B's fitted crescent value may not enter Test A or Test C.
   Test C's induced classes may not redefine Test A's core. Test A's induced V/C labels may not
   re-weight Test B's registers. All three read the same frozen corpus and nothing else.
5. **The curation gate is binding**: nothing on the `excluded` list of
   `decipherments/approved_findings.json` may seed, motivate the value of, or be revived by any
   result here. §6 lists the specific prohibitions per test.
6. Statistic code is written and unit-tested against the **controls only**; the Harappan strata are
   passed through the pipeline exactly once per pre-registered leg.

### 0.2 Disclosure — the design census (computed before freezing; contains no test statistic)

To write a power gate you must know *n*. The following were computed on 2026-07-29 before this file
was frozen. They are counts of records, tokens, runs, adjacent pairs, graph nodes and graph edges —
**design quantities**. No estimator (`J`, `hmm_dAlt`, `T7`, coherence, grid-ness) and no value
distribution was computed. The K-ladder and the 1.5×-unicity rule are inherited **verbatim** from
`vc_induction_spec.md` §0.4/§7.1 and were fixed before the census was run.

**Corpus loading (frozen for all three tests).** `scripts/generate_decipherments.py::toks` drops
`/`, `?` and `*000`; `Sign_System == "G"`; sequences are stored in VISUAL order and are **reversed
unless `Reading_Direction == "L/R"`** (`unknown`, `T/B`, `BUS` all reverse). `DECOMP` is **not**
applied in any primary leg.

| | working (primaries) | master, all witnesses | master, TAB only |
|---|---|---|---|
| texts with ≥1 token | 3,593 | 13,279 | **3,099** |
| tokens | 12,643 | — | **9,789** |
| distinct reading sequences | — | — | **917** |
| witnesses inside duplicate groups (size ≥2) | — | — | 2,727 |
| `Is_Primary == False` (G rows) | — | 9,237 of 13,542 | — |
| `Duplicate_Of` non-empty | — | — | 2,415 |
| TAB subtypes (master, G) | — | — | TAB:B 1,564 · TAB:I 1,244 · TAB:C 379 |
| largest duplicate group | — | — | `G033 G700` ×128 |

Numeral-split stream (`NUMSET` = G001–G007, G013–G019, G031–G041, G055–G056, G890–G909, G798;
**split-at-removal**, never delete-and-close):

| stratum | non-num runs | non-num tokens | types |
|---|---|---|---|
| working | 4,697 | 10,029 | 605 |
| TAB pooled (all witnesses) | 3,644 | 8,072 | 308 |
| TAB distinct sequences | 1,107 | 2,509 | — |

Adjacent pairs after restriction to the **frozen corpus-wide core** (top-K non-numeral types by
token frequency on the *working* stream — frozen, so the core is not selected on the test stratum):

| K | N_unicity (§1.3) | 1.5× gate | TAB pooled pairs | ratio | TAB distinct-seq pairs | ratio |
|---|---|---|---|---|---|---|
| 26 | 331 | 496 | 1,648 | 4.98× | **500** | **1.51×** |
| 40 | 516 | 774 | 2,076 | 4.02× | 631 | 1.22× |
| 50 | 648 | 972 | 2,280 | 3.52× | 702 | 1.08× |
| **67** | **873** | **1,310** | **2,637** | **3.02×** | 812 | 0.93× |
| 87 | 1,138 | 1,707 | 3,126 | 2.75× | 946 | 0.83× |

T7 strata (pooled TAB): K=40 → opening 1,266 (2.45×) / interior 810 (1.57×);
K=67 → opening 1,556 (1.78×) / interior **1,081 (1.24×, fails)**.
T7 strata (TAB distinct-seq, K=40): opening 419 (0.81×) / interior 212 (0.41×).
TAB at frozen K=67: 3,770 runs, 2,214 singletons (**58.7%**) — shape-matched to the working
corpus's 58.8%, which is what lets the spec's control machinery transfer.

Test B eligible sets: crescent-bearing texts 367 (working) / 1,198 (master all);
**crescent+stroke co-occurrence 193 (working) / 601 (master all)**; A3-register numeral tokens
immediately preceding `G740`: **101** (working); numeral-or-crescent tokens preceding any CLOSE-class
sign: 429 (working).
*The panel's "176 crescent+stroke texts" and "n=92 pre-jar stroke/grid tokens" do **not** reproduce
under the frozen loader (193 and 101). This is why Test B re-derives from scratch and cites no panel
number as an input.*

Test C graph census (round-7 method, `DECOMP` applied as in `round7_kober_grid.py`, 1,859 unique
texts of length ≥3): multi-filler frames 208; frames with ≥3 fillers 55; with ≥5 fillers 13.
Alternation graph at the gate-approved threshold (≥2 shared frames): **45 nodes, 54 edges**, mean
degree 2.40, max degree 9, **9 nodes of degree ≥4**, 6 of degree ≥6. At ≥1 shared frame: 179 nodes,
673 edges, 92 nodes of degree ≥4.

---

## 1. Shared machinery

### 1.1 Duplicates: the pseudo-replication problem, stated up front

The master file's TAB stratum holds **3,099 witnesses of 917 distinct sequences** (3.38 witnesses per
sequence; 3.25 pairs per distinct-sequence pair). The project's doctrine — duplicates are independent
witnesses of the *writing act* — is accepted for point estimation. It is **not** accepted for
inference: 128 copies of `G033 G700` constrain a 2-colouring of the grapheme set almost exactly as
much as one copy does. Pooling therefore raises the *nominal* pair count without raising the number
of independent writing acts.

Binding consequences, everywhere in this document:

- **Point estimates** are computed on the pooled stratum (all witnesses).
- **Every confidence interval and every p-value is computed by cluster bootstrap / cluster
  permutation, with the cluster = the distinct reading sequence** (917 clusters in TAB), 2,000
  resamples, seeds `20260729 + r`.
- A result that is significant on the pooled stratum but whose **cluster-bootstrap 95% CI includes
  the null value** is reported as **DUPLICATE-DRIVEN → NOT SCORED**, and leaves the posterior
  unchanged. This rule exists specifically to stop a false hybrid claim being manufactured out of
  pseudo-replication, and it is the single most likely way Test A dies quietly.
- Any synthetic control used to threshold a pooled statistic must be **duplicate-matched**:
  generate the control's distinct texts, then replicate them with the observed multiplicity profile
  of the stratum. A control with more effective diversity than the Harappan stratum is invalid.

### 1.2 Reporting

Each test emits JSON to `reports/round10/{A_tab_phonography,B_appellative_arithmetic,C_dual_membership}.json`
plus a markdown result section that quotes this file's decision table verbatim next to the observed
value. Any statistic named in a decision table but missing from the JSON voids that row.

### 1.3 Unicity distance (Test A power arithmetic, frozen)

From `vc_induction_spec.md` §0.4. The unknown is a 2-colouring of K graphemes = **K−1 bits** after
the global label-swap symmetry. Redundancy per adjacent pair is frozen at
**D = 0.0756 bits/pair** — the value the spec computed at J = 0.715 against the degree-preserving
null p₀ = 0.5576. `N_unicity(K) = (K−1)/D`. D is used here as a **fixed constant**, not recomputed
from the TAB stratum, precisely so the gate cannot move with the data.

`D` is optimistic: it assumes an alphabet-strength alternation signal. Pre-registered honesty leg —
also report `N_unicity_syll(K) = (K−1)/D_syll` with **D_syll = 0.01429 bits/pair** (the same KL
formula at the *weakest phonographic control's* J = 0.627, X3 CV-syllabary top-67, against the same
p₀ = 0.5576). At K=67 that is **4,619 pairs** — 1.75× more than the whole pooled TAB stratum
provides. Any stratum below it can resolve an alphabet-strength partition
only, never a syllabary-strength one, and the report must say so in the same sentence as the verdict.

---

## 2. TEST A — TAB-stratum phonography at power

### 2.1 Hypotheses

- **H_A1 (phonographic layer).** The tablet stratum encodes a phonographic layer that the
  seal-dominated corpus does not: its best 2-state description **alternates** (`hmm_dAlt > 0`) and
  its induced 2-colouring is **position-invariant** (T7 in a phonographic band). Under H_A1 the
  script is a hybrid — logographic seals over a phonographic tablet layer, the Linear B shape.
- **H_A0 (no phonographic layer).** The TAB stratum is the same slot-filling formulary as the rest
  of the corpus, at a different genre mixture. `hmm_dAlt ≤ 0` at power, or T7 inside the
  no-phonology control envelope.

*Prior observation, not a threshold:* round 8 reported TAB `dAlt = +0.90` against the corpus's
−0.70, underpowered; `approved_findings.json` carries it as a weight-0.5 watch-list flag.
**Test A re-uses that same data. It is a power upgrade, not an out-of-sample replication**, and the
verdict language must say so. §2.6 adds the only genuinely held-out leg available.

### 2.2 Object under test (frozen)

`data/processed/harappan_corpus_master.csv`, `Sign_System == "G"`,
`Object_Type.str.upper().startswith("TAB")` → TAB:B + TAB:I + TAB:C, **all witnesses including
duplicates** (3,099 texts, 9,789 tokens). Reading order per §0.2. `NUMSET` removed by
**split-at-removal**. Restriction to the **frozen corpus-wide core** at K (top-K non-numeral types by
frequency on the working stream) — frozen so that core membership is not selected on the test
stratum. Sensitivity: TAB-internal top-K (pairs at K=67: 3,325).

**Legs, all reported:** (L1) pooled, all witnesses — primary; (L2) distinct reading sequences —
dedup sensitivity; (L3) `Is_Primary == True` only (684 texts, 524 pairs at K=67) — second dedup
sensitivity; (L4) per-fold replication (§2.6).

### 2.3 Statistics (definitions by reference, no re-definition permitted)

| statistic | definition | source |
|---|---|---|
| `hmm_dAlt` | ½(A₀₁+A₁₀) − ½(A₀₀+A₁₁) from a 2-state HMM over within-run bigrams, **near-symmetric init** (A = [[.5,.5],[.5,.5]] + N(0,.05), B ~ Dir(1)), Laplace floor ε=1e-3, scaled forward–backward, convergence 1e-7 or 300 iters, **20 restarts** (seeds 20260729+r), best `logL` kept. Sign is a first-class result and is reported before purity. | spec §2.2–2.5 |
| `hmm_purity`, `logL_spread` | token-weighted mean posterior confidence; restart spread | spec §2.5 |
| `T7_agree` | induce Sukhotin partition separately on the **opening** stratum (r₀,r₁ of every run of length ≥2) and the **interior** stratum (all (rᵢ,rᵢ₊₁), 1 ≤ i ≤ len−2, runs of length ≥3); token-weighted orientation-free agreement, chance = 0.5 | spec §4.4 |
| `T7_drop` | J(P1, L1) − J(P1, L0) | spec §4.4 |
| `J_sukhotin`, `J_final` | cross-partition adjacency fraction at the Sukhotin labeling; best of 20 SA restarts × 12,000 incremental iterations with T₀ calibrated to 0.8 acceptance and the τ=0.15 mass penalty (`penalty_active` must be false) | spec §1, §3 |
| `J` vs nulls | **N2** within-run permutation (conservative, quoted first), **N3 positional** (initial/medial/final strata shuffled separately — the positional-preserving null), **N4** degree-preserving rewire (reference for z). Each null is **fully re-induced**, never scored with the real labels. | spec §4.3 |
| `nV`, `V_ratio`, `Vmass`, `gem_rate` | Sukhotin partition size/mass; adjacent-identical rate | spec §1.2, §0.3 |
| `unicity_ratio` | pairs / N_unicity(K), and pairs / N_unicity_syll(K) | §1.3 |

### 2.4 Controls — re-derived at TAB shape, duplicate-matched

**Binding.** The decision bands of `vc_induction_spec.md` §6 were anchored on controls
shape-matched to the *working* corpus (3,140 pairs / 4,474 runs). They do **not** transfer to a
2,637-pair stratum by assumption. All five controls are regenerated at **TAB shape**: the TAB
run-length sequence, the TAB token budget (6,407 at K=67), the TAB type count, the same
split-at-removal rule, the same seeds, **and the TAB duplicate-multiplicity profile** (generate 917
distinct texts, then replicate to 3,099 witnesses with the observed multiplicity distribution).

| ID | control | role |
|---|---|---|
| X1 | ENGLISH-26, real alphabet, from this repo's own English prose | upper anchor, gold V/C labels → `VCacc` |
| X2 | ALPHA-ALLO, X1 with N_allo ∈ {3,7} allography, top-K restricted | alphabet + allography; the corpus has 651 types so any phonographic reading must invoke allography |
| X3 | CV-SYLLABARY from X1's letter stream | syllabary anchor |
| X4 | SLOT-TEMPLATE from the project's own verified LEX slot classes — **no phonology at all** — swept over P(keep EMBLEM), P(keep CLOSE) ∈ {0.3,0.55,0.8} × slot-order jitter ∈ {0,0.15,0.3}, 5 reps each; report the **envelope** | the rival explanation for every alternation statistic; **`hmm_dAlt` on X4 is mandatory** — the spec flags it as the one missing row-4 anchor |
| X5 | N1 iid / N2 within-run perm / N3 positional / N4 degree-preserving, each fully re-induced | nulls |

**Control-separation precondition (evaluated before the Harappan value is read).** For each of
`T7_agree`, `T7_drop`, `hmm_dAlt`, compute the 95% bootstrap interval of every control at TAB shape.
If the X3 (syllabary) and X4 (no-phonology) intervals **overlap**, that statistic is declared
**non-diagnostic at TAB shape** and is struck from the verdict for this round. If both T7 rows and
the dAlt row are struck, Test A is **NOT SCORED**.

### 2.5 Power gate (evaluated first, before any statistic)

| gate | rule | status from the §0.2 census |
|---|---|---|
| **G-A1** | pooled pairs ≥ 1.5 × N_unicity(K) at the primary K | K=67: 2,637 ≥ 1,310 ✔ (3.02×) |
| **G-A2** | primary K = the **largest** K in {67, 50, 40, 26} clearing G-A1 → **K = 67**. Full ladder reported. Rule fixed before the census; no post-hoc K selection. | ✔ |
| **G-A3** | T7 requires **both** strata ≥ 1.5 × N_unicity(K). K=67 interior is 1.24× → **fails**; K=40 gives 2.45× / 1.57× → **T7 runs at K=40**, exactly as spec §4.4 mandates. K=26 reported as sensitivity. | ✔ at K=40 |
| **G-A4** | dedup legs L2/L3: report `unicity_ratio` and score **only** legs clearing 1.5×. L2 clears at K=26 only (1.51×); L3 clears nowhere. **T7 on dedup legs cannot be scored at any K** (0.81× / 0.41×). | pre-declared |
| **G-A5** | controls separate (§2.4 precondition) | to be evaluated at run time |

### 2.6 The held-out leg (fold replication)

Because Test A re-uses the data that produced the anomaly, the sign of `dAlt` must replicate across
independent folds. Two fold definitions, both run:

- **F-subtype:** TAB:B (1,564) / TAB:I (1,244) / TAB:C (379).
- **F-site:** the two largest `Find_Spot` values / all remaining sites.

Run at **K = 26** (N_unicity = 331, gate 496) because folds are ~⅓ of the stratum. Report each
fold's `unicity_ratio`; **score only folds clearing 1.5×**. Requirement: **the sign of `dAlt` agrees
in every scored fold.** A sign that flips between folds means the pooled `dAlt` is a mixture
artefact and the outcome is INDETERMINATE regardless of the pooled value.

### 2.7 Decision table (BINDING)

Bands are the re-derived TAB-shape control intervals of §2.4. Where the re-derived controls reproduce
the spec's working-shape values within ±0.02, the spec §6 numbers below are the operative bands.

| # | statistic | PHONOGRAPHIC-LAYER column | NO-LAYER column | anchored on |
|---|---|---|---|---|
| A-1 | `hmm_dAlt` sign & magnitude | **> 0**, and > q97.5 of the X4 envelope, and > q97.5 of N2 and N4 | ≤ 0, **or** inside the X4 envelope | X1 +0.63, X2 +0.68, X3 +0.55 (spec §4.2); X4 to be measured — **mandatory** |
| A-2 | `hmm_dAlt` cluster-bootstrap 95% CI (917 clusters) | lower bound **> 0** | includes 0 → DUPLICATE-DRIVEN | §1.1 |
| A-3 | `T7_agree` (K=40) | ≥ q2.5(X3) **and** > q97.5(X4) | ≤ q97.5(X4) | X1 0.992, X2 0.887, X3 0.739, X4 0.517 (spec §4.4) |
| A-4 | `T7_drop` (K=40) | ≤ q97.5(X3) | ≥ q2.5(X4) | X1 +0.008, X2 −0.005, X3 +0.025, X4 +0.330 |
| A-5 | fold sign agreement (§2.6) | all scored folds share the sign of `dAlt` | any disagreement | design |
| A-6 | `V_ratio` | reported | reported | **non-diagnostic**: X4's envelope 0.328–0.388 swallows the alphabet band (spec §6 row 3) |
| A-7 | `J_final`, `J_sukhotin`, `dJ` vs nulls, `z` | reported | reported | **non-diagnostic**: X4 reaches J = 0.717 and z = 11.4 with zero phonology (spec §6 rows 7–8) |
| A-8 | `gem_rate` | reported | reported | separates a live encoding from X4 (0.000) **only**; may never kill an alphabet — allography erases the geminate signal (spec A2) |
| A-9 | stability, `frac_ge_095` | reported as per-sign confidence | — | **excluded from all verdicts** (spec A3). Only signs with stability ≥0.95 **and** three-way estimator agreement may be quoted downstream. |

**Scoring rule.**

- **PHONOGRAPHIC LAYER CONFIRMED** requires **A-1 AND A-2 AND A-3 AND A-4 AND A-5**, all in the
  left column, with G-A1…G-A5 all passed.
- **KILLED (H_A0)** is declared when `hmm_dAlt ≤ 0` at power (G-A1 passed) — the pre-registered kill
  criterion of ROADMAP item 1 — **or** when A-3 and A-4 both fall inside the X4 envelope.
- **INDETERMINATE** when A-1…A-5 split across columns (e.g. dAlt > 0 but T7 inside X4; or pooled
  significance with a cluster CI including 0; or fold signs disagreeing). Reported as a real
  outcome.
- **NOT SCORED** when a power gate or the control-separation precondition fails.
- Rows A-6…A-9 **may not be cited in any verdict, in either direction.**

**Prohibited inferences.** A confirmed phonographic layer licenses only a *stratum-local phonographic
layer of unspecified type*. It does **not** revive "alphabet letter hypothesis for the core", which is
on the gate's `excluded` list (refuted at pre-registered thresholds: |V|=25 > 15). Re-opening that
item requires a separate, explicit gate amendment demonstrating the alphabet column of spec §6 at TAB
power, including `nV ≤ 15` — which this test does not attempt.

### 2.8 Posterior consequence

Current: mixed **0.50** / linguistic **0.25** / ID **0.20** / emblems **0.05**.

| outcome | mixed | linguistic | ID | emblems | Bayes multipliers (mixed, ling, ID, emb) |
|---|---|---|---|---|---|
| CONFIRMED | 0.40 | **0.45** | 0.12 | 0.03 | 0.80, 1.80, 0.60, 0.60 |
| KILLED | **0.56** | 0.18 | 0.22 | 0.04 | 1.12, 0.72, 1.10, 0.80 |
| INDETERMINATE | 0.50 | 0.25 | 0.20 | 0.05 | 1, 1, 1, 1 |
| NOT SCORED | 0.50 | 0.25 | 0.20 | 0.05 | 1, 1, 1, 1 |

Gate actions: **CONFIRMED** → the `GENRE_ANOMALY` relation is upgraded from weight 0.5 to a
verified stratum finding, and `THE_DECIPHERMENT.md` §II.2's boundary statement is amended to
"phonographic layer present in TAB, values still unrecoverable without external evidence".
**KILLED** → `GENRE_ANOMALY` is deleted from `approved_relations` and moved to `excluded` with
reason "round-10: dAlt ≤ 0 at 3.0× unicity". **INDETERMINATE / NOT SCORED** → the flag stays at
weight 0.5 and the named unlock is ROADMAP item 2 (allograph consolidation; directional prediction:
T7 rises if phonographic, flat if not).

---

## 3. TEST B — appellative vs arithmetic on crescent+stroke texts

### 3.1 Hypotheses

- **H_op (operator / denominational).** The crescent is a numeral of fixed value **v**, and composite
  quantities are arithmetically coherent: sub-crescent quantities are bounded below v, and mixed
  groups are written in descending denomination order. Under H_op some single v in
  **{5, 8, 10, 12, 16, 20}** fits the corpus better than every other and better than no cap at all.
- **H_app (appellative).** The pre-close numeral is a pronominalised group title ("the N"), so
  pre-close values do **not** arithmetically relate to payload quantities and instead concentrate on
  socially salient group numerals.
- The two are **not exclusive**: H_op may hold in payload position while H_app holds in pre-close
  position. That stratified outcome is pre-registered as B-3.

### 3.2 Value assignment (frozen, shape-derived, not fitted)

From the frozen A3 table in `generate_decipherments.py::LEX` — stroke counts read off the glyphs,
assigned long before this test:

- SHORT G001–G007 = 1…7 (conf 85).
- LONG G031=1, G032=2, G033=3, G034=2, G035=6, G036=3, G041=3 (conf 80).
- STACKED G013=3, G015=5, G016=6, G017=7, G018=8, G019=9 (conf 55).
- GRID G055 = G056 = 12 (conf 60).
- **Any NUMSET token without a frozen value (e.g. G037–G040, G014) is UNVALUED; its group is
  excluded from the arithmetic and the excluded fraction is reported as a coverage figure.**
- Crescents carry **no** value in the appellative half (that is the thing under test — using one
  would be circular). In the operator half their value is the parameter v.

Two crescent models, one free parameter each:

- **M1 (primary):** every crescent type has value v.
- **M2 (secondary):** value = v × a frozen multiplicity read from the A4 gloss table, itself derived
  from arc count, not from arithmetic: G900/G890/G892/G893/G905/G906 = 1v; G798, G904 = 2v;
  G909 = 3v; G908 = 4v. Reported with the standing caveat that A4 confidences are 35–55.

### 3.3 Eligible sets and group definition

Primary corpus for Test B is the **working set (primaries)**, not the master: arithmetic coherence is
a property of a writing act, and 128 witnesses of one tablet replicate one equation without adding a
constraint. Master-witness weighting is a sensitivity leg (601 co-occurrence texts).

- **NUMERAL GROUP** = maximal contiguous run of NUMSET tokens in reading order.
- **CRESCENT GROUP** = a group containing ≥1 crescent. **REMAINDER** `S(g)` = sum of frozen A3
  values in the group (additivity is part of H_op; the no-composition alternative is model M0, §3.4).
- **Eligible texts:** the 193 crescent+stroke co-occurrence texts (working). `DECOMP` off in the
  primary leg; on in a sensitivity leg (G910/G912/G907/G842/G804/G807 decompose into
  stroke-flanked forms and are themselves compositional assumptions).
- **Reference population for the truncation contrast:** all **crescent-free** numeral groups in the
  same corpus.

### 3.4 The operator half — statistics

Constraints, each drawn from the cross-cultural theory of denominational notation (cuneiform,
Egyptian, Linear B, Roman, proto-Elamite all obey them) and **not** from any Harappan observation:

- **K1 canonicity.** In a crescent group, `S(g) ≤ v − 1`. A scribe possessing a v-sign does not write
  v or more sub-units. Violation iff `S(g) ≥ v`.
- **K1′ strong canonicity.** `S(g) ≤ v − 1` for **every** group, crescent-bearing or not. Larger n,
  sharper test.
- **K2 descending order (v-free).** Within a mixed group all crescents precede all sub-crescent
  tokens in reading order. **K2 does not depend on v**, so it is an independent test of
  *denominationality itself*, scored separately.
- **K3 register monotonicity (sensitivity only).** Long strokes precede short strokes within a group.
  The audit records long = greater unit as [speculation]; therefore sensitivity only.

**Coherence statistic.** Let `q(r)` be the empirical remainder distribution of **crescent-free**
groups (a nuisance shape estimated from data — permitted; it gates nothing), `Q(m) = Σ_{r≤m} q(r)`,
and ε = 0.02 the pre-registered leakage allowance for damage and scribal error (sensitivity
ε ∈ {0.01, 0.05}). For n_in crescent-group remainders ≤ v−1 and n_out ≥ v:

```
score(v) = n_in · [log(1−ε) − log Q(v−1)]  +  n_out · [log ε − log(1−Q(v−1))]
```

This is a truncation likelihood with the shape nuisance removed; `score(∞) = 0` is exactly the
**no-cap null model M0**. It rewards a cap only when the data respect it, and rewards a *tighter*
cap more — the German-tank/Laplace logic with a non-uniform digit law, which the corpus's known
2-dominance requires (a truncated-uniform model would be misspecified).

- `v* = argmax_v score(v)` over {5, 8, 10, 12, 16, 20}; `Δ₁ = score(v*) − score(v₂)`.
- `v̂_ML = 1 + max_g S(g)` over crescent groups, with its cluster-bootstrap CI; **v\* must fall
  inside that CI** or the fit is declared unstable.
- **Truncation contrast `TC(v)`** = P(S ≥ v | crescent group) − P(S ≥ v | crescent-free group), by
  Fisher exact test.
- **Order coherence** `OC` = fraction of mixed groups satisfying K2.

**The decisive confound, pre-registered.** The largest single-sign value in the inventory is 12
(GRID) and the modal registers top out at 7–9, so *any* v ≥ 10 may be "satisfied" purely because the
sign inventory cannot express more — an **inventory-ceiling artefact**, not arithmetic. Therefore:

> **A crescent value may be declared fixed only if the crescent-bearing remainder distribution is
> more sharply truncated than the crescent-free one — `TC(v*) < 0` at p < 0.01.** If crescent-free
> groups also never reach v*, the cap is a property of the sign list, and the outcome is
> **INDETERMINATE (inventory-ceiling confound)** no matter how large `score(v*)` is.

**Nulls.** (i) *Crescent-presence permutation*: permute the crescent indicator across numeral groups
within strata matched on group length, register composition and Object_Type; 5,000 draws; recompute
`max_v score(v)` in each draw so the null already contains the 6-way search over v. (ii)
*Remainder-resample*: redraw each crescent group's remainder from `q`, 5,000 draws. Both cluster-aware
per §1.1.

**Power precondition (run before the Harappan score).** Simulate 500 denominational corpora per
candidate v at the observed n, register mix, group-length profile and 2% damage, and run the identical
estimator. **The procedure must recover the true v in ≥ 80% of simulations, and the mean |v̂ − v| must
be < 2, for at least the candidate values that survive K1.** If recovery < 0.80, the operator half is
**NOT SCORED (underpowered)** and no v may be quoted, favourably or unfavourably.

### 3.5 The appellative half — statistics

**Positions.** `PRE-CLOSE` = the token immediately preceding a CLOSE-class sign. Close sets, in
order: **primary {G740}** (the verified jar close, and the panel's object); secondary jar family
{G740, G741, G742, G760}; tertiary the full A6 close set {+G400, G520, G390, G405, G407, G700, G617,
G615, G527}. `PAYLOAD` = every A3-register numeral token **not** in a pre-close position.

**Statistics.**

- `E(x) = p_pre(x) / p_payload(x)` for every frozen value x, with cluster-bootstrap CIs.
- **Global heterogeneity:** G² likelihood-ratio test of `p_pre` vs `p_payload`, calibrated by
  permuting the pre-close indicator across numeral tokens within (register × text-length) strata,
  5,000 draws.
- **Targeted contrast (the one pre-registered primary):** `M_S = Σ_{x∈S} p_pre(x)` with
  **S = {5, 7, 8, 12}** — the Dravidianist's a-priori institutional numerals, fixed *before* the run.
  One-sided permutation p.
- **The panel's {7, 12} is a post-hoc subset chosen after seeing the data and is therefore not a
  valid pre-registration.** It is reported as *replication-of-a-post-hoc-claim* only, and may never
  be quoted as the pre-registered result. The panel's 5.2× / 8.1× on n=92 are inputs to nothing.

**Confound controls, all binding, all reported:**

1. **Register decomposition.** Recompute within SHORT / LONG / STACKED / GRID separately. Value 7 is
   realised by G007 and G017; value 12 **only** by G055/G056.
2. **Sign decomposition — the decisive one.** If a value's enrichment is carried by a **single sign**,
   the finding is about a sign, not a value. **A value-level appellative claim requires ≥ 2 distinct
   sign realisations of that value, each individually enriched with a cluster-bootstrap CI excluding
   1.0.** Under this rule "the Twelve" cannot be claimed from G055 alone.
3. **Composition.** Primary = single-sign realisations only (non-circular). Additive multi-token
   realisations are a sensitivity leg and are **circular with respect to §3.4's additivity
   assumption** — flagged as such wherever printed.
4. **Genre.** Stratify by Object_Type (SEAL / TAB / other).
5. **Duplicates.** Working-set primaries in the primary leg; master-witness leg as sensitivity.
6. **Multiplicity.** One primary test only (`M_S`, primary close set, single-sign realisations,
   working set). Every other cell is secondary under Holm correction.

**Two-stage blinding (procedural, binding).** Stage 1 computes only the payload reference distribution
`p_payload`, the register/sign census of pre-close *positions* (counts, not values), and the power
curve: the minimum detectable `M_S` enrichment at 80% power for the observed n (101 tokens on the
primary close set). Stage 1 is written to the report **before** `p_pre` is computed. Stage 2 unblinds.
If Stage 1's minimum detectable enrichment exceeds the effect the appellative reading predicts, the
appellative half is **NOT SCORED (underpowered)** and Stage 2 is not run.

### 3.6 Decision table (BINDING)

| # | statistic | reading | threshold |
|---|---|---|---|
| B-1 | `score(v*)` vs permutation null | crescent behaves as a denomination | p < 0.01 against **both** nulls of §3.4 |
| B-2 | `Δ₁ = score(v*) − score(v₂)` | v is *identified*, not merely admissible | **≥ 2.0** (odds ≈ 7.4:1; conventional, theory-anchored) |
| B-3 | `v* ∈ CI(v̂_ML)` | the fit is stable | required |
| B-4 | `TC(v*)` | the cap is denominational, not inventorial | **< 0 at p < 0.01** (Fisher) |
| B-5 | `OC` (K2, v-free) | descending-denomination order | > q97.5 of the order-permutation null |
| B-6 | power recovery | the estimator can find v at this n | **≥ 0.80** |
| B-7 | `M_S` (S = {5,7,8,12}) | pre-close concentration on social numerals | one-sided permutation p < 0.01 |
| B-8 | G² heterogeneity | pre-close profile ≠ payload profile | p < 0.01 |
| B-9 | ≥2 sign realisations per claimed value | value-level, not sign-level | required (§3.5 control 2) |
| B-10 | register/genre/duplicate legs | effect is not a stratum artefact | sign of the effect stable across all legs |

**Outcomes.**

- **B-1 CRESCENT VALUE FIXED** — B-1…B-6 all pass. `A4` moves from UNPROVEN to SUPPORTED at value
  v*; composite totals may be printed for the first time, tagged with v* and its CI.
- **B-2 APPELLATIVE WINS** — B-7 AND B-8 AND B-9 AND B-10 pass, and (B-2 or B-4 or B-6 fails).
  `A4` is retired: crescent values are removed from every rendering, all "TWENTY?"-style arithmetic
  prose is struck, and the appellative result is stated **distributionally** ("pre-close numeral
  values concentrate on {5,7,8,12} at p<…, on ≥2 sign realisations per value").
- **B-3 STRATIFIED (both)** — the operator half passes *and* the appellative half passes on
  pre-close position only. This is the "identity strings on seals, quantity records on tablets"
  model and the strongest available support for the panel's note that A and D converge.
- **B-4 INDETERMINATE** — everything else, including the inventory-ceiling confound (B-4 fails) and
  either half being underpowered. `A4` stays UNPROVEN; **no crescent total may be printed anywhere
  in the project**, and the rule-translator's crescent handling stays value-free.

**Prohibited inferences.** A winning v = 12 may **not** be read as calendrical: "crescent = calendar
term" is on the gate's `excluded` list. Sangam-era institutional titles (*eḻuvar*, *paṉṉiruvar*,
*aim-perum-kuḻu*, *nālvar*) are also excluded (≈2 millennia anachronistic) and may not be cited as
evidence for, or as the meaning of, an appellative result; the appellative outcome is a statement
about a value distribution and about Proto-Dravidian numeral+human-classifier **formation type**,
nothing more.

### 3.7 Posterior consequence

| outcome | mixed | linguistic | ID | emblems | multipliers |
|---|---|---|---|---|---|
| B-1 value fixed | **0.60** | 0.20 | 0.16 | 0.04 | 1.20, 0.80, 0.80, 0.80 |
| B-2 appellative | 0.45 | **0.35** | 0.16 | 0.04 | 0.90, 1.40, 0.80, 0.80 |
| B-3 stratified | 0.52 | 0.30 | 0.14 | 0.04 | 1.04, 1.20, 0.70, 0.80 |
| B-4 indeterminate | 0.50 | 0.25 | 0.20 | 0.05 | 1, 1, 1, 1 |

Rationale: a working denominational arithmetic is what a ledger is (mixed ↑) and is what a pure
ID-code is not (ID ↓ — identity glyphs do not compose numerically). A pre-close appellative slot is
bound morphology in a numeral phrase (linguistic ↑).

---

## 4. TEST C — dual membership (B6/B7) on the paradigm classes

### 4.1 A blocking defect in the stored artefact, and the fix

`decipherments/paradigm_classes.csv` cannot be used as stored. Its classes are **union-find
components** of the alternation graph, so P1 is one 35-sign transitive blob and P2–P6 are dyads.
Union-find *destroys* the very structure the test needs: a rook's graph is connected, so a
grid-structured sign set collapses to exactly one component by construction, and "does each sign
belong to one class or two" is unanswerable from the CSV.

**Test C therefore re-derives the frame-alternation graph from the corpus with the round-7 method and
operates on the graph, not on the CSV.** The CSV is used only to confirm the node set reproduces.

### 4.2 Object under test

`round7_kober_grid.py` method exactly: working corpus, reading order, `DECOMP` applied, unique texts
of length ≥ 3 (1,859), frames = (length, position, left-context, right-context), an edge between two
signs for each frame in which they alternate.

| graph | edge rule | nodes | edges | mean deg | nodes deg ≥4 | role |
|---|---|---|---|---|---|---|
| **G2** | ≥ 2 shared frames | 45 | 54 | 2.40 | 9 | **primary** — the gate-approved PARADIGM object (z = 12.5 vs token-bag null) |
| G1f | ≥ 1 shared frame, edge-level filtered against a re-derived token-bag null at FDR 0.05 | — | — | — | — | secondary; the null at ≥1 frame must be re-estimated, it is *not* the round-7 null |
| G1 | ≥ 1 shared frame, raw | 179 | 673 | 7.52 | 92 | sensitivity only — chance-edge rate unquantified |

### 4.3 Hypotheses, stated as graph models

- **H_grid (syllabic).** Signs are cells of a grid: each sign has a **row** (consonant) and a
  **column** (vowel), and two signs alternate in a frame iff they share a row or share a column. The
  graph is then a partially observed rook's graph `K_r □ K_c`, with the pre-registered size profile
  **r ≈ 5 columns and c ≈ 12–16 rows** (from D1: 5 Proto-Dravidian vowel qualities × 12–16 merged
  consonant series) and pairwise class intersections ≤ 1.
- **H_morph (morphographic).** Signs belong to **one** functional/morphological paradigm each. The
  link relation is a single equivalence relation, so the graph is a disjoint union of cliques and is
  transitively closed.

The observable that separates them is local: under H_morph a node's neighbourhood is **one** clique;
under H_grid it is **two** cliques (row-mates and column-mates) with **no edges between them**.

### 4.4 Statistics

Primary (all computed on G2, then on G1f):

1. **`nbhd_components`** — for every node of degree ≥ 2, the number of connected components of the
   induced neighbourhood subgraph. Report the mean and the distribution. H_morph → 1; H_grid → 2.
2. **`frac_2comp`** — fraction of degree-≥4 nodes whose neighbourhood has exactly 2 components, each
   a clique. The purest form of "belongs to two cross-cutting classes".
3. **`open_triple_rate`** — induced paths a–b–c with a ≁ c, divided by connected triples. H_morph
   forbids these (up to missing-edge noise); H_grid produces them systematically (row-mate × col-mate
   pairs).
4. **`grid_fit`** — by simulated annealing (20 restarts, 12 000 iterations, seeds 20260729+r, T₀
   calibrated to 0.8 acceptance), assign every node a pair (row, col) with r ∈ {4,5,6},
   c ∈ {12,…,16} and maximise the fraction of observed edges that are within-row or within-col.
   Report `grid_cover` = that fraction, plus `max_intersection` = max |row_i ∩ col_j| (must be ≤ 1)
   and the realised size profile.
5. **`single_fit`** — the **slot-matched** single-membership comparator: partition the nodes into
   classes whose total number of within-class edge slots equals the grid model's
   `r·C(c,2) + c·C(r,2)`, and maximise covered edges by the same annealer. Slot matching is what
   makes the comparison fair: without it the grid model wins by having more parameters.
6. **`ΔMDL = MDL(single) − MDL(grid)`** — two-part description length: model cost (node→class or
   node→(row,col) assignments, plus the size profile) + data cost (uncovered edges as exceptions).
   Positive → grid preferred. `ΔMDL` is the headline statistic; 1–5 are its diagnostics.

**Prohibited inputs.** The A16 `~class-of[...]` glosses are derived from these very classes and may
not enter the test (circular). The excluded A13 and A15 gloss families may not enter either. Sign
identity, frequency and frame membership are the only inputs.

### 4.5 Controls and null

- **N-rewire:** degree-preserving double-edge-swap rewiring of the observed graph, 20 sweeps,
  1,000 draws. Gives the chance level of every statistic in §4.4 at the observed degree sequence.
- **C-GRID (positive control):** generate a corpus whose paradigm signs really are grid cells
  (r × c per the pre-registered profile), with the observed unique-text length distribution, the
  observed sign-frequency distribution, and the frame-recurrence rate tuned so that the extracted
  G2 graph is **sparsity-matched: 45 ± 10 nodes and 54 ± 15 edges at the ≥2-frame threshold**.
  A control failing sparsity matching is invalid and must be re-tuned, not reported.
- **C-MORPH (negative control):** the same generator with single-membership paradigm classes
  (6 classes, size profile matched to the observed component sizes), same sparsity matching.
- 200 replicates of each control; the identical extraction and estimation pipeline.

### 4.6 Power gate — Test C is presumed underpowered until the controls prove otherwise

The arithmetic is unforgiving and is stated before the test runs:

| requirement | value |
|---|---|
| edges in a complete `K_5 □ K_12` | 450 |
| `K_5 □ K_13` | 520 |
| `K_5 □ K_16` | 760 |
| a 5 × 7 grid over just the 35-sign component | 175 |
| **observed (G2)** | **54** |
| observed / required | **7–12%** of edge mass; 45 of the 60–80 cells the size profile demands |
| nodes with degree ≥ 4 (any resolution at all) | **9** |

**Gate G-C1 (binding).** Test C is scored **only** if the C-GRID and C-MORPH replicate distributions
of the headline statistic `ΔMDL` — and of at least one of `frac_2comp` / `open_triple_rate` — have
**non-overlapping 95% intervals** at matched sparsity. If they overlap, the pre-registered outcome is
**NOT SCORED (underpowered at the observed sparsity)**, which is the direct quantitative confirmation
of `phonotactic_predictions.md` §8.5 and of the boundary theorem, and it is to be reported as a
result with the numbers above attached.

**Gate G-C2.** If G2 fails G-C1 but G1f passes it, G1f becomes the scoring graph — provided its
edge-level null has been re-estimated (the round-7 null covers ≥2 frames only) and its FDR is
reported. G1 (raw) may never be scored.

### 4.7 Decision table (BINDING)

| # | statistic | GRID (syllabic) | SINGLE-MEMBERSHIP (morphographic) |
|---|---|---|---|
| C-1 | `ΔMDL` | > q97.5(C-MORPH) | < q2.5(C-GRID) |
| C-2 | `frac_2comp` | ≥ q2.5(C-GRID) | ≤ q97.5(C-MORPH) |
| C-3 | `open_triple_rate` | ≥ q2.5(C-GRID) | ≤ q97.5(C-MORPH) |
| C-4 | `grid_cover` − `single_fit` (slot-matched) | > q97.5(N-rewire) **and** > q97.5(C-MORPH) | ≤ q97.5(C-MORPH) |
| C-5 | `max_intersection` | ≤ 1 | > 1 |
| C-6 | realised size profile | one group ≈ 5 (4–6), one ≈ 12–16 | no bifurcation |
| C-7 | `nbhd_components` mean | ≥ q2.5(C-GRID) | ≤ q97.5(C-MORPH) |

- **GRID declared** iff C-1 **and** C-4 **and** C-5 **and** C-6, with at least one of C-2/C-3/C-7
  in the grid column. This is a pass of **B6/B7** and refutes **F5**.
- **SINGLE-MEMBERSHIP declared** iff C-1 and C-4 fall in the right column. This **triggers F5** and
  kills the syllabary hypothesis's load-bearing prediction.
- **NOT SCORED** if G-C1 (and G-C2) fail. No verdict either way; F5 stays untriggered.
- Class **counts** and class **sizes** from `paradigm_classes.csv` may not be quoted as evidence for
  either column (§4.1: they are union-find artefacts).

### 4.8 Posterior consequence

| outcome | mixed | linguistic | ID | emblems | multipliers |
|---|---|---|---|---|---|
| GRID | 0.42 | **0.40** | 0.15 | 0.03 | 0.84, 1.60, 0.75, 0.60 |
| SINGLE-MEMBERSHIP | **0.56** | 0.23 | 0.17 | 0.04 | 1.12, 0.92, 0.85, 0.80 |
| NOT SCORED | 0.50 | 0.25 | 0.20 | 0.05 | 1, 1, 1, 1 |

Note on SINGLE-MEMBERSHIP: it refutes the **syllabary** sub-hypothesis of the linguistic column, not
the linguistic column itself — morphographic paradigms are exactly what the verified concord result
predicts. Hence the small multiplier on linguistic (0.92) and the modest gain for mixed. The report
must say which sub-hypothesis died.

---

## 5. Combining the three tests

Outcomes are combined by multiplying the pre-registered Bayes multipliers and renormalising:

```
p_final(h) ∝ p_current(h) · m_A(h) · m_B(h) · m_C(h)
```

with `p_current` = (mixed 0.50, linguistic 0.25, ID 0.20, emblems 0.05). Multiplication is
order-independent, so no test's result may be presented as having "moved" a number that a later test
then re-moves. NOT SCORED and INDETERMINATE contribute the identity vector (1,1,1,1) by construction.

**Cap.** No single round of this project may move any hypothesis by more than 0.20 in absolute
probability. If the combined shift exceeds that, the shift is truncated at 0.20 and the excess is
recorded as "pending an independent replication leg" — the ratchet exists to stop one round's
arithmetic from swamping four rounds of accumulated evidence.

**Joint kill.** If Test A returns KILLED **and** Test C returns SINGLE-MEMBERSHIP, the phonographic
family (alphabet and syllabary alike) is refuted at every level this corpus can address, and
`THE_DECIPHERMENT.md` §II.2 must be amended to state that: the boundary is not "we lack the data",
it is "the data we have say no", conditional as always on a Dravidian-type substrate.

---

## 6. Curation-gate compliance (per test)

`decipherments/approved_findings.json` is binding; its `excluded` list may not seed anything.

| test | may use (approved) | may NOT use / may NOT revive |
|---|---|---|
| A | `GENRE_ANOMALY` TAB dAlt flag (weight 0.5) as *motivation only*, never as a threshold | "alphabet letter hypothesis for the core" (excluded, refuted at pre-registered thresholds). A positive result licenses a stratum-local phonographic layer only; the alphabet column of spec §6 is unavailable without a separate gate amendment including `nV ≤ 15` |
| B | verified `[NUM][COMMODITY]` 5:1 direction; verified `[CRESCENT][G740]` 20:1 formula; frozen A3 stroke values | "crescent = calendar-term" (excluded) as an interpretation of v=12; Sangam-era titles (excluded) as evidence or meaning for the appellative outcome; "gate/checkpoint fee-tariff" semantics (retracted); the panel's post-hoc {7,12} as a pre-registered set; panel n=92 / n=176 as inputs |
| C | `PARADIGM` from the alternation data (weight 0.9); `TWIN_FRAMES` | A16 `~class-of[]` glosses (circular — derived from the classes under test); A13 slot glosses and A15 role-extrapolated glosses (both excluded); `paradigm_classes.csv` class counts/sizes as evidence (union-find artefact, §4.1) |

Standing limitation, inherited and unwaived: every phonographic band in Tests A and C, and the
appellative half of Test B, is conditional on a **Dravidian-type substrate**. Verdicts must read
"under a Dravidian-type substrate, hypothesis X is refuted / not separable at threshold Y" — never as
an unconditional claim about the script.

---

## 7. Freeze block

| | |
|---|---|
| Frozen | 2026-07-29, before any Round-10 Harappan statistic was computed |
| Seed | 20260729 (all restarts `20260729 + r`) |
| Corpus (A) | `data/processed/harappan_corpus_master.csv`, `Sign_System=G`, `Object_Type` starts `TAB`, all witnesses |
| Corpus (B, C) | `data/processed/harappan_corpus_working.csv`, `Sign_System=G` (master as sensitivity for B) |
| Reader | `scripts/generate_decipherments.py::toks` (+`DECOMP` where stated) |
| Protocol | `docs/vc_induction_spec.md` (A) · `docs/phonotactic_predictions.md` §4.2 B6/B7 (C) · `reports/panel_dravidianist.md` P3 (B) |
| Scripts to write | `scripts/round10_tab_phonography.py` · `scripts/round10_appellative_arithmetic.py` · `scripts/round10_dual_membership.py` |
| Outputs | `reports/round10/{A,B,C}*.json`, `reports/round10/round10_results.md` |
| Amendment protocol | §0.1 rule 2: any threshold change voids the run and requires `round10_preregistration_v2.md` |

*Nothing in this document asserts a decipherment, a sound value, or a reading.*
