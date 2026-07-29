# V/C Induction Spec — testing the phonographic hypothesis on the non-numeral core

**Project Moenjodaro · 2026-07-29 · Runnable specification.**
Tier: **EXPERIMENTAL** (instrument). Companion to `docs/phonotactic_predictions.md`
(pre-registered predictions) and `THE_DECIPHERMENT.md` §II.2 (boundary theorem).
Target script: `scripts/vc_induction.py`. Seed **20260729** everywhere.

This document specifies four estimators (Sukhotin, 2-state EM HMM, simulated annealing,
positional transfer), five control corpora, the power calculation that says which of them can
decide anything at n = 3,593 texts, and a pre-registered decision table.

**It carries two results from the feasibility pilot that change the design, and both must be read
before the decision table is used:**

1. **Sukhotin J is not identifiable as a script-type statistic on this corpus.** A no-phonology
   slot-template generator built from the project's *own* verified sign classes reaches
   J = 0.717, against the real core's 0.715. J measures class alternation, and class alternation
   is produced by phonotactics *and* by formulary rigidity, in unknown proportion. J is retained
   as a descriptive continuity statistic and is **excluded from the verdict**.
2. **The discriminator that survives is label invariance across positional strata (T7).** Induce
   the partition twice — once on opening pairs, once on interior pairs — and ask whether the two
   partitions agree. A vowel is a vowel at every position; a slot class is not. Real English
   scores 0.992, the slot template 0.517 (chance = 0.5), the real core **0.741**.

Section 8 states the resulting amendments to `phonotactic_predictions.md`. Every re-anchored
threshold in this document was derived **from control corpora only** — never from the observed
Harappan value. That rule is what keeps re-anchoring from being threshold-shopping, and it is
binding on anyone editing this file.

---

## 0. Corpus construction — frozen, and one protocol decision that moves J by 0.05

### 0.1 Loading

Identical to `scripts/generate_decipherments.py`, which is the project's reference reader:

```python
df = pd.read_csv("data/processed/harappan_corpus_working.csv", dtype=str).fillna("")
df = df[df["Sign_System"] == "G"]
df["_raw"] = df["Sign_Sequence_Normalized"].map(toks)      # toks() from generate_decipherments.py
df = df[df["_raw"].map(len) > 0]
df["_read"] = df.apply(lambda r: r["_raw"] if r["Reading_Direction"] == "L/R"
                                 else list(reversed(r["_raw"])), axis=1)
```

`toks()` drops `/`, `?` and any `*000` placeholder. Result: **3,593 texts, 12,643 tokens,
650 types**, all in reading order. `DECOMP` is **not** applied — ligature decomposition changes
the adjacency graph and must be a separate sensitivity run (§7.4).

### 0.2 Numeral exclusion **splits**, it does not close the gap

Numerals are verified and excluded from phonographic candidacy. The canonical set is the ID list,
not a taxonomy lookup:

```python
NUM   = {f"G{n:03d}" for n in list(range(1,8)) + list(range(13,20))
                                + list(range(31,42)) + [55, 56]}
CRES  = {f"G{n:03d}" for n in range(890, 910)} | {"G798"}
NUMSET = NUM | CRES          # 45 types present in the corpus; 2,614 tokens = 20.7% of the stream
```

**A removed sign must break the sequence into two runs.** Deleting a numeral and closing the gap
manufactures an adjacency that was never written:

```python
def block_split(seqs, blockers):
    out = []
    for s in seqs:
        cur = []
        for t in s:
            if t in blockers:
                if cur: out.append(cur)
                cur = []
            else:
                cur.append(t)
        if cur: out.append(cur)
    return out
```

The same rule applies to the sub-core signs removed by the frequency restriction
(`restrict_runs`, §0.3). This is not a detail: **delete-and-close gives J = 0.667, split gives
J = 0.715.** `phonotactic_predictions.md` row 2 reports the delete-and-close figure. The split
figure is the correct one and supersedes it (§8, A1).

After the numeral split: **4,697 runs, 10,029 tokens, 605 types.**

### 0.3 The object under test

```python
def restrict_runs(runs, alpha):     # keep alpha, split at everything else
    ...
CORE = set of top-K non-numeral types by token frequency
HAR  = restrict_runs(block_split(reading_order_texts, NUMSET), CORE)
```

Primary analysis at **K = 67** (the project's verified core). Report the full sweep
K ∈ {40, 50, 60, **67**, 80, 87, 100, 120} — J is flat across it (0.706–0.725), so no result may
be attributed to the choice of K.

**Measurement note, not a re-litigation.** The verified fact is "67-sign core covers 80% of
tokens", measured on the undivided token stream. On the *numeral-split non-numeral* stream the 80%
point falls at **87** types, and the 67-sign core covers **75.9%** (7,614 / 10,029). Both figures
are correct for their filter. K = 67 is retained as primary because it is the project's verified
object; K = 87 is carried through the sweep as the exact 80% point under this spec's protocol, and
every headline statistic is reported at both.

| quantity | value at K = 67 |
|---|---|
| runs | 4,474 |
| … of which singletons (contribute no pair) | 2,629 (58.8%) |
| … with length ≥ 2 | 1,845 |
| tokens | 7,614 |
| **adjacent pairs (the entire evidence base)** | **3,140** |
| adjacent-identical pairs | 13 (0.41%) |
| run-length distribution | 1:2629, 2:1027, 3:507, 4:204, 5:68, 6:32, 7+:7 |

Every statistic below is computed on within-run adjacencies only. **Never concatenate across text
or run boundaries.**

### 0.4 Power: unicity distance for a binary partition

The unknown is a 2-colouring of K graphemes: **66 bits** of key at K = 67 (67 minus the global
label-swap symmetry). The evidence is 3,140 Bernoulli trials (cross / non-cross). Redundancy per
pair, against the degree-preserving null (§4.3, p₀ = 0.5576):

```
D = J·log2(J/p0) + (1-J)·log2((1-J)/(1-p0))
  = 0.715·log2(1.2823) + 0.285·log2(0.6440)  =  0.0756 bits/pair
N_unicity = 66 / 0.0756 = 873 pairs        observed 3,140  →  3.6 × unicity
```

**The partition is identifiable at this corpus size** — 3.6× redundancy, consistent with the
pilot's 0.94 bootstrap stability. This is *not* in tension with the underpowered rook's-graph test
in `phonotactic_predictions.md` §8.5: that test estimates a K×K clique structure (thousands of
bits) from 671 multi-filler frames. A 66-bit question is answerable here; a 4,489-bit one is not.

Recompute `N_unicity` for every stratified or reduced-K run and **refuse to report any statistic
whose stratum falls below 1.5× unicity.** At K = 40 (39 bits, D ≈ 0.076) the floor is ~516 pairs;
the interior stratum used by T7 has 1,295 (2.5×), the opening stratum 1,845 (3.6×).

---

## 1. Sukhotin's vowel–consonant algorithm

Sukhotin (1962), as implemented in `scripts/phonotactic_calibration.py::sukhotin` and reproduced
here with one required change (deterministic tie-breaking).

### 1.1 Algorithm

Input: a list of runs over grapheme alphabet Σ, |Σ| = K.

1. **Adjacency matrix.** `A[i][j] += 1` and `A[j][i] += 1` for every within-run adjacent pair
   (σᵢ, σⱼ) with i ≠ j. Self-adjacencies are excluded (zero diagonal) — this is Sukhotin's own
   convention and it matters here, since the observed geminate rate is 0.41%.
2. **Row sums.** ρᵢ ← Σⱼ A[i][j]. ρᵢ is σᵢ's total adjacency mass.
3. **Select.** i\* ← argmaxᵢ∈alive ρᵢ. **Tie-break on the sign ID ascending** — `max()` over a
   Python `set` is not order-stable across builds and the pilot found ties at low frequency.
4. **Stop** if ρᵢ\* ≤ 0.
5. **Assign** σᵢ\* to class **V**; remove it from `alive`.
6. **Discount.** For every still-alive j: ρⱼ ← ρⱼ − 2·A[j][i\*].
7. Goto 3.

Everything not assigned to V is class **C**. The names are conventional: the algorithm finds *the
two-colouring under which adjacency mass is maximally cross-class*, and calls the greedily-peeled
side "vowels". On a non-alphabetic corpus the labels mean nothing beyond "class 1 / class 0", and
this spec never asserts otherwise.

The factor 2 in step 6 is the whole algorithm: after σᵢ\* is declared a vowel, a sign's remaining
claim to vowel status must be discounted by its affinity for a known vowel, twice over (once for
each direction of adjacency).

### 1.2 Outputs

```
sukhotin(runs) -> (syms: list[str], lab: dict[str,int])       # lab[s] ∈ {0,1}, 1 = induced V
```

Report: `|V|`, `|V|/K` (**V-ratio**), `Vmass` (token share of class 1), and J (§3.1).
Orientation is fixed by convention `Vmass ≤ 0.5` (flip both labels if not), so that "V" is the
smaller class by token mass and restarts are comparable.

### 1.3 Pilot values (K = 67, seed 20260729 — indicative, not binding)

`|V| = 25`, V-ratio **0.373**, Vmass 0.474, J 0.7150.

V-ratio is the statistic with real discriminating power here, because it is fixed by phonology and
not by formulary: a Dravidian-type alphabet must land near 10/28 = 0.36, a CV syllabary near
0.40–0.46 (every sign contains a vowel, so the partition is arbitrary and drifts to ~half the
inventory).

---

## 2. Two-state EM HMM over bigrams

A generative alternative to Sukhotin's greedy peel: fit a 2-state HMM and read the state-emission
matrix as a soft V/C assignment. Reference implementation: `pilot_lib.py::hmm2`.

### 2.1 Model

States z ∈ {0,1}; observations σ ∈ Σ, |Σ| = K.
Parameters θ = (π ∈ Δ¹, A ∈ ℝ²ˣ², B ∈ ℝ²ˣᴷ), all rows simplex-constrained.
One HMM sequence per **run** of length ≥ 2 (runs of length 1 carry no transition and are dropped
from the likelihood; they are still counted in token frequencies for reporting).

Free parameters: 2K + 4 + 1 = **139** at K = 67, against 7,614 tokens / 3,140 transitions.
55 tokens per parameter — thin but workable; §5.3's restart stability is what detects overfitting.

### 2.2 Initialisation

```python
rng = np.random.default_rng(seed)
B  = rng.dirichlet(np.ones(K), 2)                    # emissions: symmetric Dirichlet(1)
A  = np.clip([[.5,.5],[.5,.5]] + rng.normal(0,.05,(2,2)), .01, None); A /= A.sum(1,keepdims=True)
pi = np.array([0.5, 0.5])
```

A is initialised **near-symmetric on purpose**. Seeding A toward the off-diagonal would inject the
alternation hypothesis into the prior; the model must discover persistence or alternation from the
data. The sign of `dAlt` (§2.5) is only interpretable under a symmetric init.

### 2.3 E-step (scaled forward–backward)

For each run o = (o₁…o_T):

```
α₁ = π ⊙ B[:,o₁];                 c₁ = Σα₁;  α₁ /= c₁
αₜ = (αₜ₋₁ᵀA) ⊙ B[:,oₜ];          cₜ = Σαₜ;  αₜ /= cₜ            t = 2..T
β_T = 1
βₜ = A (B[:,oₜ₊₁] ⊙ βₜ₊₁) / cₜ₊₁                                 t = T-1..1
log L(o) = Σₜ log cₜ
γₜ = αₜ ⊙ βₜ,  normalised over states
ξₜ(i,j) = αₜ(i)·A(i,j)·B(j,oₜ₊₁)·βₜ₊₁(j) / cₜ₊₁
```

Scaling is mandatory; unscaled α underflows at T ≥ 12 in float64 with K = 67 emissions.

### 2.4 M-step and convergence

```
π  ← Σ_runs γ₁                 / normalise
A  ← Σ_runs Σₜ ξₜ              / row-normalise
B  ← (Σ_runs Σₜ γₜ·1[oₜ=σ] + ε) / row-normalise,      ε = 1e-3   (Laplace floor)
```

The ε floor is required: with 67 emissions and 3,140 transitions, unsmoothed EM drives rare signs
to B = 0 and the state assignment becomes an artefact of which state first captured them.

**Convergence:** stop when `|logL − logL_prev| / max(1, |logL|) < 1e-7`, or at 300 iterations.
Report `iters_to_converge` and flag any run that hits the cap.

**Restarts:** 20 random restarts (seeds `20260729 + r`), keep the highest final `logL`. Report the
logL spread across restarts — a wide spread with similar J means the likelihood surface is flat and
the state assignment is not determined by the data.

### 2.5 State assignment and scoring quality

The emission matrix is P(σ|z), not P(z|σ). Invert through the stationary distribution:

```
w  = stationary(A)              # row of A^200, numerically adequate for a 2-state chain
q(z|σ) ∝ w_z · B[z,σ]           # normalise over z
lab[σ]  = argmax_z q(z|σ)
conf[σ] = max_z q(z|σ)          # ∈ [0.5, 1]
```

Two scores, both reported:

- **HMM state purity** = Σ_σ f(σ)·conf(σ) / Σ_σ f(σ) — token-weighted mean posterior confidence.
  Purity is bounded below by 0.5 (undecided) and reaches 1.0 when every sign is emitted by exactly
  one state. **Purity is a sharpness measure, not an accuracy measure**: a confidently wrong
  partition scores high. It is only interpretable against the controls in §4.
- **dAlt** = ½(A₀₁ + A₁₀) − ½(A₀₀ + A₁₁) ∈ [−1, 1]. **Positive = the fitted chain alternates
  states** (the phonographic signature). Negative = the chain prefers to persist, i.e. the best
  2-state description of the corpus is a block/segment structure, not an alternating one.
  **The sign of dAlt is a first-class result and must be reported before purity.** The pilot's
  87-type run returned dAlt = **−0.69** for Harappan against **+0.63** for English and **+0.55**
  for the CV syllabary — the only corpus in the battery whose best-likelihood 2-state fit is
  *anti*-alternating. Recompute at K = 67 under this spec; if the sign holds it is a stronger
  negative result for phonography than anything J produces.
- **HMM↔Sukhotin agreement**, token-weighted, orientation-aligned (§5.2). Two independent
  estimators of the same partition; disagreement bounds how much either can be trusted.

Where gold labels exist (English, ALPHA_ALLO — §4.1), also report **VCacc** = token-weighted
accuracy against true vowel/consonant. VCacc is the only *validity* check in the whole battery, and
it can only ever be computed on controls. That asymmetry is the reason §4 is not optional.

---

## 3. Simulated-annealing auto-loop

Sukhotin is greedy and the HMM is a local optimum of a different objective. SA directly maximises
the alternation objective, giving (i) an upper bound on achievable J, (ii) the per-iteration trace
that feeds the learning curve, and (iii) the restart ensemble for per-sign confidence.

### 3.1 Objective

```
alt(L)  = |{(a,b) ∈ P : L[a] ≠ L[b]}| / |P|                     P = within-run adjacent pairs
ρ(L)    = Σ_{σ: L[σ]=1} f(σ) / Σ_σ f(σ)                          token mass of class 1
J(L)    = alt(L) − λ · max(0, τ − min(ρ, 1−ρ)) / τ               τ = 0.15,  λ = 1.0
```

The penalty is the reason this is not trivially gamed. Without it the maximiser drifts toward
tiny-but-dense classes; with τ = 0.15 any labeling that puts less than 15% of token mass in either
class is penalised linearly to zero at ρ = 0. τ = 0.15 is chosen because the sparsest defensible
real vowel mass in the battery is English's 0.49 and the sparsest *plausible* target — a 5-vowel
syllabary's bare-vowel column — is ~0.20; 0.15 sits below both and so never binds on a genuine
solution. Report `rho_final` and confirm the penalty was inactive (`min(ρ,1−ρ) > τ`) at the
reported optimum; if it was active, the run is invalid and τ must be re-derived, not nudged.

Degenerate all-one-class labelings score alt = 0 and are killed by the penalty as well.

### 3.2 Moves and cooling

- **Move:** pick one grapheme uniformly, flip its label. Single-flip only — a pair-swap move set
  was tried in the pilot and changed J_best by < 0.002 while tripling runtime.
- **Incremental ΔJ:** maintain an incidence list σ → pair indices and a running cross-count.
  A flip touches only deg(σ) pairs, so a proposal is O(deg) not O(|P|). Mandatory: the full-
  recompute version is ~200× slower and makes the 20-restart ensemble impractical.
- **T₀ calibration** (do not hard-code a temperature): sample 300 random single flips from the
  initial labeling, take `d̄ = mean |ΔJ|`, set `T₀ = −d̄ / ln(0.8)` so a mean-magnitude *worsening*
  move is accepted with probability 0.8 at iteration 0.
- **Schedule:** geometric, `T_it = T₀ · 0.9997^it`, **12,000 iterations** (T_final ≈ 0.027·T₀).
- **Acceptance:** accept if ΔJ ≥ 0, else with probability exp(ΔJ/T).
- **Restarts:** 20, from independent uniform-random labelings, seeds `20260729 + r`.
  `J_final` = best J over all restarts and iterations. Also report `J_mean`, `J_sd` across
  restarts — the pilot's J_sd of 0.0017 (Harappan) vs 0.0286 (syllabary) is itself a signal about
  how peaked the objective is.

### 3.3 Logging — the learning curve

Every 200 iterations, and at iteration 0 and the last iteration, append:

```
[iter, T, J_current, J_best]
```

to `reports/vc_induction/curves/{corpus}_{restart}.json`. This is the Karpathy-style learning
curve: J_best is monotone by construction, J_current shows the annealing doing its job (it should
rise, dip on accepted worsening moves early, and converge onto J_best as T → 0). A J_current trace
that never dips means T₀ was set too low and the run is a hill-climb, not an anneal — flag and
re-run. Existing pilot traces (5 corpora × 1 restart) are in
`scratchpad/harappan_curves.json` in exactly this schema.

Plot: x = iteration, y = J, one faint line per restart plus the J_best envelope, with horizontal
reference bands for the control values from §4. If the dataviz skill is used for the figure, the
band colours must survive both themes.

---

## 4. Controls — the decisive part

No number in §§1–3 means anything on its own. Every statistic is run through the **identical
pipeline** on five controls, all **shape-matched** to Harappan: the same run-length sequence
(`LEN`), the same token budget (`NTOK` = 7,614), the same top-K restriction with the same
split-not-close rule, the same seeds.

Shape-matching is not a nicety. English at native volume (10 k contiguous characters, 26 letters,
no gaps) is a different estimation problem from 3,140 pairs spread over 4,474 runs of mean length
1.7 with 58.8% singletons. A pipeline that separates script types at full volume and fails at
Harappan shape has told you about your instrument, not about the Indus script. **Run both regimes
and report both; the matched regime is the one the decision table reads.**

### 4.1 The five controls

| ID | Corpus | Construction | Gold labels? |
|---|---|---|---|
| **X1** | **ENGLISH-26** — real alphabet | letters `[a-z]` extracted from this repo's own English prose (`reports/*.md`, `docs/*.md`, README; strip code spans, `\bG\d{3}\b`, URLs; keep words of ≥ 2 letters, lowercase, drop spaces). 281,661 letters available — no network needed. Chunk to `LEN`. | **yes** (aeiou) |
| **X2** | **ALPHA-ALLO** — real alphabet **with allography** | X1's letter stream, each token rewritten `c + str(randrange(N_allo))`, N_allo ∈ {3, 7}; restrict to top-67. | **yes** (base letter) |
| **X3** | **CV-SYLLABARY** — kana-like | X1's letter stream re-chunked into strict CV/V graphemes: emit `V` alone, else `C+V` when a vowel follows, else drop the consonant. Real-language phonotactics, syllabic encoding. Report both the full 99-type version and the top-67 restriction. | no (by design) |
| **X4** | **SLOT-TEMPLATE** — no phonology at all | the project's own verified sign classes — EMBLEM (A8), ROLE (A9), COMMODITY (A7), LINK (A10), CLOSE (A6) from `generate_decipherments.py::LEX` — emitted in canonical order, one Zipf-weighted draw per occupied slot, slot subset chosen to hit each target length. | no |
| **X5** | **NULLS** — frequency-matched shuffles of the real corpus | four variants, §4.3 | no |

X2 and X4 are the controls `phonotactic_predictions.md` lacked, and they are the two that decide
the outcome. X2 exists because the corpus has 651 types and any phonographic reading must invoke
allography; the question is whether allography alone reproduces the observed signature. X4 exists
because the project has *already verified* a positional formulary
(`RECORD := EMBLEM? BODY CLOSE?`), and a verified formulary is a rival explanation for every
alternation statistic in §§1–3.

`phonotactic_calibration.py`'s Dravidian generators (`enc_alpha`, `enc_syll`, `enc_logo`) remain
valid as **X6 (optional)**: they test the same hypotheses against a synthetic *language* rather
than re-encoded English. Where X1/X3 and X6 disagree, X1/X3 win — they are real text.

### 4.2 Pilot control values (seed 20260729, shape-matched, K = 67 unless noted)

**Indicative. The frozen run under this spec supersedes them.**

| corpus | inv | pairs | \|V\| | V-ratio | Vmass | **J** | gem rate | VCacc |
|---|---|---|---|---|---|---|---|---|
| **HARAPPAN core** | 67 | 3,140 | 25 | **0.373** | 0.474 | **0.7150** | **0.0041** | — |
| X1 ENGLISH-26 | 26 | 3,140 | 8 | 0.308 | 0.490 | 0.6904 | 0.0232 | 0.885 |
| X2 ALPHA-ALLO ×3 | 67 | 3,092 | 24 | 0.358 | 0.468 | 0.6940 | 0.0097 | 0.866 |
| X2 ALPHA-ALLO ×7 † | 78 | 2,270 | — | — | — | 0.689 | **0.0044** | 0.910 |
| X3 CV-SYLL (full) | 99 | 3,140 | 40 | 0.404 | 0.533 | 0.6290 | 0.0137 | — |
| X3 CV-SYLL (top-67) | 67 | 2,871 | 31 | **0.463** | 0.527 | **0.6266** | 0.0150 | — |
| X4 SLOT-TEMPLATE (3 reps) | 67 | ~3,06x | 22–26 | 0.328–0.388 | 0.51–0.63 | **0.555 / 0.624 / 0.717** | **0.0000** | — |

† from the earlier pilot at cov-0.80 restriction; re-run under this spec.

**Read the J column.** Harappan (0.715) sits *above* both real-alphabet controls (0.690, 0.694),
far above the syllabary controls (0.627, 0.629) — and inside the slot-template range, whose top
rep (0.717) matches it to three decimal places. X4 contains no phonology whatsoever. Therefore:

> **J alone cannot distinguish a phonographic core from a rigid administrative formulary.**
> Report it; do not decide on it. This supersedes `phonotactic_predictions.md` rows 2 and A3.

X4's three reps span 0.555–0.717 because slot rigidity is a free parameter of that generator. The
frozen run must sweep it (P(keep EMBLEM), P(keep CLOSE) ∈ {0.3, 0.55, 0.8} × slot-order jitter
∈ {0, 0.15, 0.3}, 5 reps each) and report the **envelope**, not a point value. A statistic whose
Harappan value lies inside the X4 envelope is non-diagnostic by construction.

Note also the geminate column: allography drives the adjacent-identical rate from 0.023 (X1) to
0.0097 (×3) to **0.0044** (×7) — the observed 0.0041. **The geminate falsifier F2 in
`phonotactic_predictions.md` does not survive allography** and cannot be used to kill the alphabet
hypothesis on its own (§8, A2).

### 4.3 Nulls (X5), and pilot values at K = 67

All four preserve the unigram frequency distribution; they differ in what order information they
destroy.

| null | preserves | J | sd | z | ΔJ |
|---|---|---|---|---|---|
| **N1 iid** — resample each run i.i.d. from the unigram distribution | frequencies, run lengths | 0.5493 | 0.0055 | 30.3 | +0.166 |
| **N2 within-run permutation** — shuffle each run in place | exact run composition | **0.6500** | 0.0069 | **9.4** | **+0.065** |
| **N3 positional** — shuffle initial/medial/final strata separately | positional grammar | 0.5550 | 0.0068 | 23.7 | +0.160 |
| **N4 degree-preserving rewire** — swap pair endpoints, 20 sweeps | every sign's total adjacency mass | 0.5576 | 0.0081 | 19.5 | +0.157 |

Each null is re-run through **the full induction** (Sukhotin on the null, J from the null's own
induced labels), never scored with the real corpus's labels — otherwise ΔJ measures the labeling's
overfit, not the corpus's structure.

**N4 is the reference null** for the unicity calculation (§0.4) and for z, because Sukhotin uses
only adjacency mass and N4 is the maximum-entropy corpus with that mass fixed. **N2 is the
conservative null** and the honest one to quote: it preserves each run's exact multiset, so
ΔJ = +0.065 (z = 9.4) is the alternation signal attributable to *order within a run*, which is
all a phonotactic hypothesis actually claims. Quote both; lead with N2.

z is reported for completeness and is **not** a hypothesis test (`phonotactic_predictions.md` §8.1
is right about this, and X4 now demonstrates it: a no-phonology slot template reaches z = 11.4).

### 4.4 T7 — positional transfer, the primary discriminator

The one statistic in this battery that is orthogonal to formulary rigidity. Phonographic classes
are position-independent: a vowel is a vowel whether it is written second or fifth. Slot classes
are position-*defined*. So induce the partition twice on disjoint positional strata and compare.

```python
P0 = [(r[0], r[1]) for r in runs if len(r) >= 2]                       # opening stratum
P1 = [(r[i], r[i+1]) for r in runs if len(r) >= 3 for i in 1..len(r)-2]  # interior stratum
L0 = sukhotin_from_pairs(P0, syms);  L1 = sukhotin_from_pairs(P1, syms)
agree(L0, L1) = token-weighted max(match, 1-match)      # orientation-free, chance = 0.5
transfer_drop = J(P1, L1) - J(P1, L0)                   # 0 = labels transfer perfectly
```

Run at **K = 40** (39 bits; both strata clear 1.5× unicity — the opening stratum has 1,845 pairs
= 3.6×, the interior 1,295 = 2.5×) and report K = 26 as a sensitivity. Subsample every control's
strata to Harappan's (1,845 / 1,295) so agreement is not a function of stratum size. 200 bootstrap
resamples over runs; report the 95% CI.

Pilot values, K = 40:

| corpus | agree(L0,L1) | transfer_drop |
|---|---|---|
| X1 ENGLISH-26 (real alphabet) | **0.992** | +0.008 |
| X2 ALPHA-ALLO ×7 | 0.887 | −0.005 |
| **HARAPPAN core** | **0.741** | **+0.100** |
| X3 CV-SYLLABARY | 0.739 | +0.025 |
| X4 SLOT-TEMPLATE (no phonology) | 0.517 | +0.330 |

The controls separate across a 0.48 range on a statistic where chance is 0.5, and — unlike J — the
real corpus does **not** land on the alphabet controls. It lands 0.15–0.25 below them, on the
syllabary value, well above the pure formulary. The `transfer_drop` column then splits the tie with
the syllabary: 0.100 vs 0.025.

Caveats, binding: ALPHA-ALLO's interior stratum was thin (487 pairs, ~0.9× unicity at K = 40) so
its 0.887 is the least reliable row in the table and **must** be recomputed with strata subsampled
to the Harappan sizes. X4 is one parameterisation. Both are why the frozen run needs the X4 sweep
and the bootstrap CIs before T7 is quoted as a verdict.

---

## 5. Metrics to report

Emit one JSON per corpus to `reports/vc_induction/{corpus}.json`, plus a combined
`reports/vc_induction/summary.csv` with one row per corpus and the columns below in this order.

### 5.1 Primary

| metric | definition | source |
|---|---|---|
| `J_final` | best J over 20 SA restarts × 12,000 iters | §3.2 |
| `J_mean`, `J_sd` | across restarts | §3.2 |
| `J_sukhotin` | J at the Sukhotin labeling | §1.2 |
| `J_null_{N1..N4}`, `dJ_{N1..N4}`, `z_{N4}` | four nulls, each fully re-induced | §4.3 |
| `nV`, `V_ratio`, `Vmass` | Sukhotin partition | §1.2 |
| `gem_rate` | adjacent-identical pairs / pairs | §0.3 |
| `hmm_dAlt` | **signed**; report before purity | §2.5 |
| `hmm_purity` | token-weighted mean posterior confidence | §2.5 |
| `hmm_logL`, `logL_spread`, `iters` | best-restart likelihood and restart spread | §2.4 |
| `agree_suk_hmm`, `agree_suk_sa`, `agree_hmm_sa` | token-weighted, orientation-aligned | §5.2 |
| **`T7_agree`, `T7_drop`** + 95% CI | **the discriminator** | §4.4 |
| `VCacc_{suk,hmm,sa}` | controls only | §2.5 |
| `unicity_ratio` | pairs / N_unicity | §0.4 |
| `penalty_active` | must be `false` | §3.1 |

### 5.2 Orientation alignment (needed by every agreement metric)

Labels are defined up to a global swap. Before comparing any two labelings, align: compute
token-weighted agreement; if < 0.5, flip one of them. All agreement figures are therefore in
[0.5, 1.0] and 0.5 is chance. State this on every plot axis — an unlabelled 0.5 floor reads as
"50% accuracy" and it is not.

### 5.3 Per-sign class stability across 20 random restarts — the per-sign confidence

For each estimator independently (SA, HMM; Sukhotin is deterministic so its stability comes from
the 200-run bootstrap instead):

1. Collect 20 labelings from 20 restarts (seeds `20260729 + r`).
2. Align each to the **majority labeling** (mode across restarts) by §5.2.
3. `p1(σ)` = fraction of restarts assigning σ to class 1.
4. **`stability(σ) = max(p1, 1 − p1)` ∈ [0.5, 1.0]** — the per-sign confidence.

Report:

- `reports/vc_induction/per_sign_{corpus}.csv`:
  `Sign_ID, freq, sukhotin_lab, hmm_lab, sa_majority_lab, stability_sa, stability_hmm, hmm_conf, agree_all3`
- `stab_type_mean`, `stab_token_mean` (token-weighted), `frac_ge_090`, `frac_ge_095`.

Interpretation is bounded, and this is where the pilot's numbers most need re-reading: the earlier
run's `stab_type_mean` of 0.94 (Harappan) vs 0.84 (syllabary) invites the reading "Harappan is more
alphabet-like". It does not license that. `phonotactic_predictions.md` §5 C4 already established
that stability tracks inventory size and frequency flatness rather than script type, and its
synthetic logographic corpus was *more* stable than its synthetic syllabary. **Stability is
per-sign confidence for downstream use — which signs can be trusted in any later class-based
argument — and is descriptive at corpus level. It is not a script-type test.**

The genuine use: signs with `stability ≥ 0.95` **and** three-way estimator agreement are the only
ones eligible to enter any subsequent class-based claim (e.g. the B6/B7 dual-membership test in
`phonotactic_predictions.md` §4.2). Everything below 0.90 is noise and must be excluded there.

---

## 6. Decision table (pre-registered)

Bands are anchored on the §4.2/§4.4 **control** values, widened by the larger of ±0.02 or the
observed control spread. Anchoring is to controls only, never to the Harappan value.

| # | Statistic | ALPHABET-like | SYLLABARY-like | LOGOGRAPHIC / formulary | Anchored on | Diagnostic? |
|---|---|---|---|---|---|---|
| 1 | **T7_agree** (K=40) | **≥ 0.87** | 0.70–0.82 | ≤ 0.60 | X1 0.992, X2 0.887, X3 0.739, X4 0.517 | **YES — primary** |
| 2 | **T7_drop** | ≤ 0.02 | 0.02–0.06 | ≥ 0.15 | X1 +0.008, X2 −0.005, X3 +0.025, X4 +0.330 | **YES — primary** |
| 3 | **V_ratio** | 0.29–0.38 | 0.40–0.48 | X4 envelope 0.328–0.388 | X1 0.308, X2 0.358 (spread 0.05, ±0.02) vs X3 0.404/0.463 | **YES vs X3; NO vs X4** — the X4 envelope covers the alphabet band |
| 4 | **hmm_dAlt sign** | **+**, ≥ 0.55 | **+**, 0.45–0.60 | may be **negative** | X1 +0.63, X2 +0.68, X3 +0.55; **X4 not yet measured** | **YES (sign)**, pending X4 |
| 5 | hmm_purity | ≥ 0.88 | 0.76–0.83 | — | X1 0.895, X2 0.883, X3 0.807/0.768 | weak — sharpness only |
| 6 | `gem_rate` | 0.020–0.030 **without allography**; **0.004–0.010 with** | 0.013–0.016 | ≈ 0.000 | X1 0.023, X2 0.0097/0.0044, X3 0.015, X4 0.000 | **only against X4** |
| 7 | **J_final / J_sukhotin** | 0.68–0.70 | 0.62–0.64 | **0.55–0.72** | X1 0.690, X2 0.694, X3 0.627, X4 0.555–0.717 | **NO — X4 envelope covers all** |
| 8 | dJ vs N2, z vs N4 | — | — | — | X4 reaches z = 11.4 | **NO** |
| 9 | stability, `frac_ge_095` | — | — | — | confounded (§5.3) | **NO** |
| 10 | core inventory 67 | 26–40 → fails | 65–85 (D1 band) → passes | 40–90 → passes | `phonotactic_predictions.md` §4.1 | supporting prior |

### Scoring rule

- **A verdict may be declared only on rows 1–4, jointly.** Rows 7–9 are pre-registered as
  non-diagnostic and may not be cited in a verdict in either direction. Row 6 may be used only to
  separate a *live* encoding from X4, never to kill the alphabet (allography confound).
- **Only rows 1, 2, 4 and 6 separate anything from X4.** Row 3's X4 envelope (0.328–0.388) swallows
  the whole alphabet band, and row 7's swallows every band. The frozen run **must** compute
  `hmm_dAlt` on X4 — it is the one row 1–4 anchor still missing, and if X4 also returns a negative
  dAlt then row 4 collapses too and the verdict rests on T7 alone.
- **ALPHABET-like** requires rows 1 **and** 2 **and** 3 **and** 4 in the alphabet column.
- **SYLLABARY-like** requires rows 1–3 in the syllabary column; row 4 must at minimum be
  **positive**.
- **LOGOGRAPHIC / formulary** is declared when rows 1–2 fall in the X4 column, **or** when the
  Harappan value on every one of rows 1–4 lies inside the X4 sweep envelope (§4.2) — i.e. when a
  no-phonology template reproduces the whole signature.
- **INDETERMINATE** — and this must be reported as a real outcome, not a failure — when rows 1–4
  split across columns. Given the pilot (row 1: 0.741 → syllabary band; row 2: +0.100 → outside all
  three; row 3: 0.373 → alphabet band; row 4: sign negative → formulary), **INDETERMINATE-leaning-
  non-alphabetic is the most likely frozen-run outcome, and the spec is written so that this
  outcome is publishable.** An instrument that reports "the corpus does not decide" while showing
  exactly which controls it cannot be separated from is worth more than a forced verdict.

### What would move it

- A **negative** `hmm_dAlt` confirmed at K = 67 with 20 restarts is the strongest single result
  available from this battery: the best 2-state description of the non-numeral core would be
  *persistence*, i.e. blocks, not alternation. No phonographic hypothesis predicts that.
- `T7_agree ≥ 0.87` with `T7_drop ≤ 0.02` would be a genuine phonographic result and would
  overturn this project's 0.50 posterior on mixed logographic-numerical.
- Allograph consolidation (651 → base graphemes) before induction is the highest-value follow-up:
  X2 shows allography degrades T7_agree from 0.992 to 0.887 and gem_rate from 0.023 to 0.0044, so
  consolidation should *raise* Harappan's T7_agree if the core is phonographic, and leave it flat
  if it is not. That is a directional prediction, and it is cheap.

---

## 7. Sensitivity runs (all required, all reported)

1. **K sweep** {40, 50, 60, 67, 80, 87, 100, 120} and coverage sweep {0.70, 0.75, 0.80, 0.85, 0.90}.
   Pilot: J flat at 0.706–0.725, `|V|` 12→45. No conclusion may depend on K.
2. **Numeral-set variant:** add `NUM_DIAG` and `NUM_ENCLOSED` from
   `data/derived/annotations/gsign_visual_taxonomy.csv` (10 further types) to `NUMSET`.
3. **Protocol variant:** delete-and-close instead of split, to quantify the 0.048 J gap and keep
   comparability with `phonotactic_predictions.md`.
4. **`DECOMP` variant:** apply `generate_decipherments.py::DECOMP` ligature decomposition.
5. **Length subsets:** runs of length ≥ 3 and ≥ 4 separately; and the n ≥ 8 long-text subset that
   `phonotactic_predictions.md` A11 demands.
6. **Reading-direction stress:** re-run with the reversal rule inverted. A phonographic signal must
   survive direction reversal in magnitude (Sukhotin's matrix is symmetric, so J is
   reversal-invariant by construction — but T7's strata are not, and T7 is the discriminator).
   This is the sharpest available check that T7 is measuring phonotactics and not stratum
   composition.
7. **Duplicate handling:** with and without `Duplicate_Of` / `Is_Primary` collapsing.

---

## 8. Amendments to `phonotactic_predictions.md`

Corrections to the **instrument**, all derived from control corpora, none from the Harappan value.
The pre-registered *predictions* stand; three of the *calibrations* do not.

| ID | Amended | Was | Now | Why |
|---|---|---|---|---|
| **A1** | row 2, A3 (J thresholds) | alphabet ≥ 0.78, from a synthetic Dravidian generator | alphabet ≈ 0.68–0.70; **J non-diagnostic** | real English at Harappan shape reaches only 0.690; X4 (no phonology) reaches 0.717. The synthetic generator overstated the achievable ceiling. |
| **A2** | F2, row 13 (geminates) | gem < 1.5% kills ALPHABET | **F2 void as a standalone falsifier** | X2 at N_allo = 7 gives 0.0044 ≈ observed 0.0041. Allography, which 651 types force anyone to assume, erases the geminate signal. |
| **A3** | row 6, C4 (stability) | reported as a discriminator with caveats | **excluded from all verdicts** | confounded by inventory size; the doc's own §5 says so. Retained as per-sign confidence only. |
| **A4** | row 2 value | J(REAL_NONUM) = 0.667 | **0.715** | delete-and-close vs split-at-removal (§0.2). 0.667 is an artefact of manufactured adjacencies. |
| **A5** | new | — | **T7 added as primary discriminator** | it is the only statistic in the battery orthogonal to formulary rigidity. |
| **A6** | new | — | **X2, X4 added as required controls** | without them the battery cannot tell phonography from allography or from the project's own verified formulary. |

`phonotactic_predictions.md` §8.1 (z is not a test), §8.3 (non-repetition is about genre),
§8.5 (rook's graph underpowered) and §5 C4 are all **confirmed** by this spec's controls and
strengthened by X4.

---

## 9. Reproduction

| Artifact | Path |
|---|---|
| Script (to write) | `scripts/vc_induction.py` |
| Corpus | `data/processed/harappan_corpus_working.csv`, `Sign_System=G` |
| Reader (`toks`, `DECOMP`, `LEX` slot classes for X4) | `scripts/generate_decipherments.py` |
| Existing estimators to reuse | `scripts/phonotactic_calibration.py` — `sukhotin`, `J_cross`, `shuffle_positional`, `geminate_rate`, `core_min`, `restrict` |
| Pre-registered predictions | `docs/phonotactic_predictions.md` |
| Boundary theorem | `docs/THE_DECIPHERMENT.md` §II.2 |
| Outputs | `reports/vc_induction/{summary.csv, {corpus}.json, per_sign_{corpus}.csv, curves/}` |
| Seed | **20260729** |
| Python | `project-moenjodaro/.venv/Scripts/python.exe` (pandas, numpy, scipy, matplotlib, networkx; **no** hmmlearn/nltk — §2 is hand-rolled by necessity) |

Runtime budget, measured in the pilot: Sukhotin < 1 s per corpus; HMM 20 restarts ≈ 40 s at
K = 67; SA 20 restarts × 12,000 incremental iters ≈ 25 s; T7 with 200 bootstraps ≈ 90 s.
Full battery over 5 controls + 4 nulls + 7 sensitivity runs ≈ 25 min single-core.

**Standing limitation, inherited and unwaived.** Every phonographic band is conditional on a
Dravidian-type substrate. The verdict must be stated as "under a Dravidian-type substrate,
hypothesis X is refuted / not separable at threshold Y" — never as an unconditional statement
about the script. And per §6, "not separable" is a permitted verdict.

*Spec frozen 2026-07-29. Pilot values herein are indicative and are superseded by the first
`scripts/vc_induction.py` run under this spec.*
