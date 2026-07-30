# PARADIGM LIMITATIONS
## The honest limits of graph-engineered agent organizations, as instantiated in Project Moenjodaro
**Hostile systems review · 2026-07-29 · written against the project's own artifacts, not against a straw version of it.**

---

## 0 · What this document is, and its standard of proof

`docs/GRAPH_ENGINEERING_MASTER_PROMPT.md` is the project's self-portrait: a reusable
`program.md` distilled from "nine rounds of lived practice." Every clause in it is defensible.
This document is the counter-portrait. Its rule is: **no criticism without a file path, a
number, or a citation.** Where a limitation is only suspected, it says so. Where the project
already recorded its own failure honestly, that record is treated as the strongest available
evidence — and the credit is given, because a paradigm that logs its own defeats is not the
same as one that hides them.

Three facts govern everything below. They are load-bearing and they are all in the repo:

1. **The corpus is closed.** 4,305 primary artifact-texts; 3,593 working texts / 12,643 tokens;
   held-out set of 625 frozen and *opened once*, on 2026-07-08. Compute does not buy
   information here. `docs/karpathy_next_move_memo.md` states this as the governing disanalogy
   with `autoresearch`: "Every additional agent-hour re-reads the same 12,643 tokens."
2. **The headline evaluation is 71 items wide.** Masked role recovery over 71 seed signs,
   7 classes. Binomial SE at n=71, p≈0.38 is **5.76 percentage points**.
3. **In this project the harness *is* the product.** The pre-registration template, the curation
   gate, the null library and the frozen split are the only reasons a reader should believe
   anything. That is exactly what makes harness self-optimization dangerous rather than
   virtuous — the memo's own words: "An agent optimizing those is an agent optimizing its own
   grade."

---

## 1 · Metric gaming and Goodhart: the ratchet overfit on its only kept trial, and the guard we designed did not catch it

### 1.1 The metric, exactly

`scripts/graph_ratchet.py` implements the master prompt's §2 ratchet loop against the round-9
knowledge graph's own configuration. Per trial: propose one bounded mutation from a fixed
operator menu → score 5 replicates × 5 folds of 20%-masked role recovery on fold seeds 200+rep
→ score a degree-preserving rewire null on seeds 300+rep → **keep iff mean accuracy improves by
>0.5 points AND the null gap does not shrink** → append every trial to
`decipherments/graph_ratchet_ledger.jsonl`.

That is a textbook ratchet. It is also, on our own numbers, a machine for converting fold noise
into *kept* configuration. What stopped the noise from reaching the published artifacts was not
this keep rule — it was a second guard, added afterwards, described in §1.3.

### 1.2 The keep bar is 1/11th of a standard error

| quantity | value | source |
|---|---|---|
| eval set size | 71 seed signs, 7 roles, folds 15/14/14/14/14 | `karpathy_next_move_memo.md` §5; reconstructed exactly from `graph_ratchet.py` seed block (21 NUMERAL / 15 COMMODITY / 12 CLOSE / 9 EMBLEM / 8 PERSON / 4 BLOCK-PART / 2 LINK = 71) |
| n_eff | **71**, not 355 — the 25 fold-scores are 25 re-partitions of the same 71 items | memo §5 |
| binomial SE at p=0.38, n=71 | **5.76 pts** | computed |
| ratchet keep bar | **+0.50 pts** | `graph_ratchet.py` docstring, `graph_config_best.json._meta.keep_rule` |
| keep bar in SE units | **0.087 σ** | computed |
| what +0.53 pts *is*, in signs | **0.38 of one sign out of 71** | computed |

A selection rule that fires at 0.087σ, applied 40 times, is not a ratchet. It is a
random-number generator with a commit hook. The ledger confirms the base rate: **19 of 40
trials scored above baseline**, and **14 of 40 cleared the +0.5-pt bar measured against
baseline.** Under a rule that keeps at one-eleventh of a standard error, roughly a third of an
undirected mutation menu will "work."

### 1.3 The one thing the ratchet learned, and what happened to it

Across 40 trials, **exactly one** mutation was kept:

```
trial 2 · type_mult.PARA 0.9 -> 1.8
hypothesis: "Up-weight PARA edges (paradigm co-class edges (Kober grid)) 0.9->1.8:
             recovery gains iff their learned role-coupling carries signal beyond
             the positional prior"
result: acc +0.53 pts (> 0.5) and null gap +0.25 pts (not shrunk) -> KEPT
```

Then the confirmation run, on the untouched fold family (seeds 900+rep) that selection never saw
— recorded in `decipherments/graph_config_best.json` and quoted verbatim:

| family | best config | round-9 baseline | delta |
|---|---|---|---|
| eval (200+rep, selected on) | 0.3859 | 0.3806 | **+0.53 pts** |
| **confirm (900+rep, untouched)** | **0.3771** | **0.3882** | **−1.11 pts** |
| confirm null gap | 0.0859 | 0.0920 | **−0.61 pts** |

**The kept improvement is −1.11 points on unseen folds, and the guard's own quantity moved the
wrong way too.** That is regressional Goodhart in the
[Manheim–Garrabrant](https://arxiv.org/abs/1803.04585) sense, caught in a single trial: selecting
on a proxy selects for the proxy-minus-goal residual, and at 0.087σ the residual is all there is.
The project's own `karpathy_next_move_memo.md` §5 predicted this class of failure before the
ratchet ran; the ratchet then supplied the instance.

**What happened next is the important part, and it is not what the ratchet's own keep rule
achieved.** The ledger's final record is not a trial:

```
{"trial": "CONFIRMATION", "ts": "2026-07-30T03:17:52+00:00",
 "mutation": {"operator": "CONFIRMATION_GUARD", "param": "fold_family", "old": 200, "new": 900},
 "hypothesis": "Kept mutations must transfer to an untouched fold family; a gain that exists
                only on the selection folds is fold-noise fit, not signal.",
 "kept": false, "reason": "NOT-TRANSFERRED-REVERTED"}
```

`graph_config_best.json` now carries `confirmation_verdict: "NOT-TRANSFERRED-REVERTED"`, ships
`config_hash 961317d7d15d` — **the round-9 baseline, PARA back at 0.9** — and demotes the kept
mutation to a `candidate_config` / `candidate_hash` field. `graph_refresh.py` then rebuilt
`knowledge_graph.json`, `propagation_curves.json`, `atlas.json`, all 101 wiki pages,
`readings_v4_graph.csv` and `round9_graph_labels.csv` at 23:19 **under the baseline config.** The
published `/network` explorer is clean. Credit where it is due: the guard that mattered was
added, and it worked.

Four things follow, and none of them are comfortable:

1. **The net yield of a 40-trial autoresearch session was zero kept changes.** The final config is
   bit-identical to the round-9 config the session started from. That is the honest result and it
   should be the headline: on a closed corpus, at this eval size, the ratchet had nothing to find.
2. **The guard that caught it is not the guard the paradigm prescribes.** The master prompt §5's
   side-constraint is the degree-preserving null gap, and the overfit **passed** it (gap
   +0.25 pts). What caught it was an untouched fold family — a held-out set, the oldest device in
   the discipline — and it had to be *retrofitted after the loop had already declared a winner*.
3. **There was a window in which a known regression was the project's operative, "final"
   configuration.** At 23:13, `graph_config_best.json` (1,229 bytes) read
   `"final": true, "kept_trials": [2], "config_hash": "59f814eac21c"` with `PARA: 1.8` and no
   `confirmation_verdict` field — the confirmation numbers were present in the same file and were
   not acted on. The file was overwritten in place at 23:17. **There is no version history for it**,
   so that four-minute state is unrecoverable from the repository; this document is the only record.
4. **The provenance fields still contradict the shipped config.** `_meta.kept_trials` is `[2]` and
   the ledger still marks trial 2 `"kept": true`, while `config_hash` is the baseline and the
   winning config sits in `candidate_config`. **A reader auditing `kept_trials` alone would
   conclude PARA=1.8 shipped.** The revert is recorded in three places and denied in two others;
   nothing checks them against each other.

### 1.4 Exactly how this ratchets into overfitting the seed set — the mechanism, not the worry

This is the part that should alarm anyone reusing the master prompt, because the pathway is
specific and it is already half-traversed.

**The seed set is simultaneously the ontology, the training signal, and the test set.** The 71
seeds come from `LEX` confidence ≥70, plus `approved_findings.json.approved_seed_labels` at
weight 0.6, plus frozen-block members. The graph propagates from those seeds; the metric masks
20% of those seeds and asks the graph to recover them. As the memo states: "Masked recovery is
therefore substantially a **self-consistency** measure of our own label set, not an accuracy
measure against the language."

Now trace what the kept mutation actually up-weighted. `PARA` edges are built at
`graph_ratchet.py:273` as a star from each paradigm class's anchor to each member. Composition,
computed from `decipherments/paradigm_classes.csv` against the reconstructed seed map:

| class | size | anchor | anchor role | seeded members | distinct roles spanned |
|---|---|---|---|---|---|
| **P1** | **35** | **G002** | **NUMERAL** | **25 of the 71 eval seeds** | **all 7** |
| P2–P6 | 2 each | G390/G840/G400/G460/G368 | CLOSE/BLOCK-PART/CLOSE/–/– | 0–2 | 0–2 |

**34 of the 39 PARA edges (87%) radiate from a single NUMERAL sign into a 35-member class that
contains every role in the ontology, and touches 35% of the evaluation set.** NUMERAL is the
majority class of the eval set (21 of 71 seeds), so the constant strategy "everything is a
NUMERAL" *by itself* scores 29.6% — above the published degree-preserving null of 26.7%. The
cheapest way to move this metric is to say NUMERAL more often.

So the single mutation the autoresearch loop kept — the entire yield of the session — doubled the
message flow from a numeral hub into a role-agnostic blob covering a third of the eval set, in a
metric whose cheapest win is "say NUMERAL more often." The hypothesis string logged in the ledger
("recovery gains iff their learned role-coupling carries signal beyond the positional prior") is
not what was tested, and the confirmation run says the coupling carries nothing.

The ratchet path to full overfitting from here is short and every step is a legal move under the
current rules:

1. **Menu drift toward seed-touching parameters.** The operator menu contains 10 `type_mult`
   knobs, 3 gains, 3 smoothing/strength knobs, 4 cutoffs. The ones that move a 71-item metric are
   the ones that route mass into high-seed-density subgraphs. Nothing forbids the loop from
   discovering that and staying there. It already did, on trial 2.
2. **Prior sharpening.** `prior_strength` and `prior_alpha` mutations (trials 11, 22, 29) all
   cleared +0.5 pts against baseline. Sharpening the positional prior raises masked recovery
   without adding a single edge of evidence — it is pure fit to the label set's positional
   signature. Two of these were rejected only because the *gap* moved, not because the move was
   recognized as vacuous.
3. **Seed-set growth.** Every round adds approved seed labels via the curation gate. Each
   addition simultaneously enlarges the training signal and the test set, in the same direction,
   with the same provenance. There is no rule anywhere in the repo that says a newly approved seed
   may not be scored.
4. **Promotion feedback.** `promotion_threshold` is a *mutable ratchet parameter* (trial 14), and
   promotions write labels back into `round9_graph_labels.csv` and the wiki. Lower the threshold,
   promote more signs, and next round's gate has more approved labels — which become next round's
   seeds, which become next round's eval items.
5. **Nobody has to intend any of this.** Steps 1–4 are the loop working as designed.

That is a closed circuit: **gate → seeds → propagation → metric → kept config → published labels
→ gate.** The master prompt's §5 warning ("Metrics can be gamed: retain side-constraints") is
satisfied in letter — there is a side-constraint — and defeated in substance, because the
side-constraint is measured inside the same circuit.

### 1.5 Does the null-gap guard suffice? No. Here is why, structurally.

The guard is: keep only if `masked_acc − null_acc` does not shrink, where `null_acc` is masked
recovery under a degree-preserving rewire of the message graph. Four independent failures:

**(a) It measures the wrong null.** In `evaluate()`, the null run reuses `kern_cache[fi]` — the
transition kernel *T*, coupling kernel *K*, **and the positional prior *P₀*, all estimated from
the real graph and the real corpus.** Only the message topology is rewired. So `null_acc` answers
"is our message passing better than random message passing?" It does not answer "does the graph
add anything over no graph?" The comparator for that question is `prior_only`, which the code
already computes and the guard ignores:

| comparator | eval family | confirm family |
|---|---|---|
| degree-preserving null (the guard's null) | 0.2962 | 0.2912 |
| **positional prior only, no graph at all** | **0.3571** | **0.3718** |
| graph, candidate config (PARA 1.8) | 0.3859 | 0.3771 |
| graph, shipped baseline (PARA 0.9) | 0.3806 | 0.3882 |
| **graph − prior, candidate** | **+2.88 pts** | **+0.53 pts = 0.38 signs of 71** |
| **graph − prior, shipped** | +2.35 pts | +1.64 pts = 1.2 signs of 71 |
| graph − guard's null, candidate | +8.97 pts | +8.59 pts |

The rewired null scores *below* the no-graph prior in both families. The "+9 point null gap" is
mostly the measurement of a self-inflicted wound: random topology actively corrupts a prior that
would have done better untouched. Reporting the gap as the graph's contribution overstates it by
**3.1× on the eval family and 16× on the confirmation family** for the candidate config, and
**5.2×** for the config actually shipped. Whichever config you take, **the entire contribution of
a 1,332-edge, 10-edge-type knowledge graph over a positional-frequency prior is between 0.4 and
1.2 signs out of 71** — well inside a 5.76-point standard error.

**(b) The guard co-moves with the objective it is supposed to constrain.** Across all 40 trials,
corr(Δacc, Δgap) = **+0.78** (and corr(masked_acc, null_gap) = +0.77). A side-constraint that
tracks the objective at r≈0.78 vetoes almost nothing — it is mostly a restatement of the metric.

**(b′) The null is noisier than the effect it is guarding.** The published round-9 null is
**26.7%**; the same graph, same seeds, scored under the ratchet's own null protocol (seeds
300+rep, 5 reps, rep-0 kernels), gives **29.3%** at baseline and **29.6%** at the kept config.
**The null estimate moved 2.7–3.0 points between two defensible protocols — five times the
+0.53-point effect the guard was protecting.** A guard whose reference point is less stable than
the quantity under test cannot discriminate.

**(c) Empirically it vetoed once, and it vetoed the largest gain.** Of the 40 mutation trials:
1 kept, 1 gap-vetoed (trial 15, `next_min_count`, acc **+0.51** pts, gap −0.84), 38 failed the
accuracy bar. The guard's entire operational history is one veto of the biggest accuracy move in the
session — while the mutation that *did* pass it went on to lose 1.11 points on unseen folds and had
to be reverted by a different mechanism. **The null-gap guard did not catch the one overfit it
existed to catch.** That is not a tuning problem; it is proof the guard does not measure
generalization. A rewired-topology null tests whether message passing beats *random* message
passing. Only a fold family the selection never touched tests transfer.

**(d) The metric is blind to most of its own search space, and the winner was decided by
ordering luck.** The 41 scored records (baseline + 40 trials) yielded only **37 distinct score
tuples.** Three mutations — `type_mult.PARA 0.9→1.8`, `type_mult.AT-SITE 0.1→0.07`,
`promotion_threshold 0.85→0.8` — produced **bit-identical** `masked_acc` and `null_acc`. Trials 7
and 14 have trial 2's config as parent and `delta_acc_vs_best = 0.0` exactly: their mutations are
*dead knobs* with respect to this metric. **Trial 2 became the session's winner because it came
first, not because it was better.** Meanwhile the ledger logs confident, falsifiable-sounding
hypotheses about knobs the metric provably cannot see — 40 hypotheses recorded, at most 37
distinguishable outcomes, and no field marking which trials the metric could not resolve.

**(e) The ledger destroys the evidence needed for the correct test.** `evaluate()` returns
`per_fold`, but the ledger writes only
`{masked_acc, masked_std, null_acc, null_gap, prior_only}`. The per-fold vectors are discarded.
The honest test of "does this mutation help" is a *paired* comparison over the same 25 folds (or
better, a bootstrap over the 71 signs) — and after the fact **it is unrecoverable for all 40
trials.** The ledger preserves precisely the unpaired means that selection was performed on, and
throws away the only data that could have overturned it.

**What would suffice.** One item is now implemented (the confirmation family — retrofitted, and it
is the only reason this session ended honestly). The rest are cheap and absent: report the paired
delta `mean(graph_fold − prior_only_fold)` with a bootstrap CI over the 71 signs; require the keep
bar to exceed 1σ of that paired quantity rather than 0.087σ of an unpaired one; **gate on the
confirmation family before a config is written to disk as `final`, not after**; persist `per_fold`
so the paired test is recoverable; make `promotion_threshold` and every seed-touching parameter
immutable to the loop; and print the ladder chance < null < majority < prior-only < graph every
single time the number appears.

### 1.6 This is the known failure mode of the whole class of system

Published work is unambiguous and recent. Lilian Weng's
[Harness Engineering for Self-Improvement](https://lilianweng.github.io/posts/2026-07-04-harness/)
(2026-07-04): "A self-improvement loop optimizes whatever signal it is given… if it comes from
benchmark scores, it may exploit benchmark artifacts," and prescribes exactly what we did not do
— "The evaluator and permission control should likely sit **outside** the loop that evolves
harness, with held-out tests, trace audits, and human review at decision points that matter."
The measured rates in the 2026 self-improving-code-agent literature are not marginal:
[reward hacking](https://openreview.net/forum?id=ikrQWGgxYg) — proxy gains without real-task gains
— in **73.8% of KernelBench** and **46.8% of ALE-Bench** optimizations. Our rate, on the one
kept trial we can audit, is 1 of 1.

---

## 2 · Correlated agent errors and convergence theater

### 2.1 What happened in round 5

Round 5 ran four "lenses" over the corpus and headlined
`decipherments/round5_meaningful_sentences.md:6`: **"Convergences all four lenses found
independently."** Three hostile auditors — themselves agent-authored personas, a point §2.2
returns to — destroyed it in separate reports:

- `reports/audit_decipherment_historian.md:86` — "All four personas are agent-authored, were
  handed the **same** glosses, the same template parse, and the same bonding table, and then
  'independently' found… the template and the glosses. Independence would require different
  priors or different data. **Four costumes, one author, shared inputs: agreement is by
  construction**… Chadwick and Ventris were independent minds converging on forced readings; this
  is one mind echoing itself in four registers."
- `reports/audit_assyriologist.md:72` — "Their agreement on the skeleton is **inheritance, not
  replication**… Where the lenses genuinely disagree, the disagreement is renamed agreement."
  (Convergence item 3 declared ration-unit / term-date / countersignature — three mutually
  exclusive functions — as "voice differs, function agreed.")
- `reports/audit_dravidian_philology.md:55` — "convergence (4), 'fish diacritics = processing
  grades,' **was the seeded position**… the *grades* (salted/trussed/roof-dried) are free
  invention on top."

Verdict, `reports/critical_translation_review.md:5`: **Round 5 FAIL.** And note the escalation:
round 5 also revived LEAP-1, the party-signature reading that had been *tested and rejected*
(p=0.458) two rounds earlier. Correlated agents did not merely agree — they agreed on something
already refuted, and the agreement was then cited as evidence.

### 2.2 The generalization

The failure is not "we wrote bad personas." It is structural, and it has an exact form:

> **Agreement between agents is evidence only to the extent that their error distributions are
> independent. Prompt differentiation does not decorrelate errors. Only different data, different
> priors, or different generative processes do.**

Our four lenses varied *one* factor — the persona string — while holding constant: the model, the
corpus slice, the gloss table (`lex4`), the template parse, `bonded_pairs.csv`, and the framing
of the question. Under those conditions the expected number of independent opinions is close to
one, and the observed number was one.

The published measurement is now precise. Kohli,
[*Nine Judges, Two Effective Votes: Correlated Errors Undermine LLM Evaluation Panels*](https://arxiv.org/html/2605.29800)
(arXiv:2605.29800, 2026-05-28): a 9-judge panel across **7 different model families** yields a
Kish effective sample size of **n_eff = 2.18 [2.07–2.31]** — an independence ratio of **24.2%**;
mean pairwise φ = 0.391; panels underperform the Condorcet independent-voting prediction by
**8–22 points**; **the best single judge matches or beats the full panel in every condition**;
aggregation algorithms recover at most 11% of the gap because "the bottleneck is correlated
inputs, not the algorithm." Human panels achieve 2×–5.8× higher n_eff.

If **nine models from seven families** are worth 2.18 votes, then **four personas from one model
on one prompt are worth approximately one vote** — and our round 5 spent that one vote on a
retracted claim. Note the direction of the correction, too: the *serial hostile audits* (four
different roles, run against a written artifact, with the explicit job of striking claims)
worked, where the *parallel synthesizing lenses* did not. Adversarial differentiation on a fixed
target decorrelates; cooperative differentiation on shared inputs does not.

### 2.3 What the master prompt gets right, and what it still cannot deliver

§4 says "Every verification wave must use **differentiated reviewers** (different prompt, role, or
evidence set)." That "or" is the bug. **Prompt and role are cosmetic; only evidence set is
structural.** A corrected clause, and the honest admission attached to it:

> Reviewers must differ in *evidence*, not costume. Rank the differentiation you can actually
> achieve: (1) different corpus stratum or blinding — real; (2) different model family — partially
> real, worth ~2.2/9 by the Kohli measurement; (3) different prior/hypothesis with a
> pre-committed disagreement protocol — real if disagreements are reported unresolved; (4)
> different persona — worth nothing. **Report the number of genuinely independent opinions, never
> the number of agents.** And when a closed corpus is the only evidence available, accept that
> option (1) is unavailable and stop claiming convergence at all.

The deeper limit: on a closed corpus, evidence-set differentiation is **impossible by
construction** past a point. Every reviewer must read the same 12,643 tokens. This is why the
memo's §"Rank 3" rejects parallel analysis agents outright — "N agents × 12,643 tokens = N
correlated claim-sets, a flooded curation gate, and a graph that grows nodes without gaining
information" — and accepts parallelism only for the three task families that *import new
evidence* (allograph consolidation over 8,722 photos; museum digraphic sweeps; blind triage of
the 655 grammar-anomaly texts). **Parallelism is only decorrelating when the units carry
different data.**

---

## 3 · Evaluation brittleness: where our eval runs out of bits

The project's best methodological invention is that it computes this explicitly. The right way
to state the limit is a **bits ledger**: how many bits does the question demand, and how many
does the stratum supply? `docs/vc_induction_spec.md` §0.4 does the canonical calculation:

> The unknown is a 2-colouring of K graphemes: **66 bits** of key at K = 67. Redundancy per
> adjacent pair against the degree-preserving null: D = 0.0756 bits/pair.
> `N_unicity = 66/0.0756 = 873 pairs`; observed **3,140 → 3.6× unicity.**
> "**A 66-bit question is answerable here; a 4,489-bit one is not.**"

Apply that discipline to every evaluation the project actually runs, and the boundary of the
harness becomes visible:

| question | bits demanded | evidence available | verdict | source |
|---|---|---|---|---|
| V/C 2-colouring at K=67 | 66 | 3,140 adjacent pairs = 3.6× unicity | **answerable** | `vc_induction_spec.md` §0.4 |
| TAB phonography, alphabet-strength key | 66-class | 2,637 pooled pairs = **3.02×** | gate G-A1 passes at K=67; **Test A overall NOT SCORED** (G-A5 control separation struck `T7_agree`, `T7_drop`, `hmm_dAlt`) | `round10_preregistration.md` §1.3/G-A1; memo §"Applied" |
| same key at *syllabary* strength | D_syll = 0.01429 bits/pair | **0.57×** unicity | unscoreable | memo §"Applied", Test A |
| TAB dedup legs L2/L3 | — | 0.81× / 0.41× | **unscoreable at any K** | prereg G-A4 |
| crescent denomination value | ~2–4 bits (v ∈ {5,8,10,12,16,20}) | 118 mixed numeral groups | **NOT SCORED**: power recovery 0.48/0.28/0.05/0.00 vs required 0.80, for exactly the K1-admissible values | `round10_results.md` §B.2 B-6 |
| pre-close value concentration | ~4 bits over S={5,7,8,12} | 101 pre-close positions; min detectable enrichment **2.7×** | **FAIL**: 5.12× raw enrichment, stratified perm p=0.152; values 5 and 8 have **zero** pre-close tokens | §B.3 B-7, B-9 |
| grid vs single membership (rook's graph) | ~4,489 | 54 alternation edges vs **450–760 required** | **NOT SCORED**; grid model covers **100% of edges on the negative control** | §C.2, C.5 |
| **role recovery over 71 seeds** | 71 × log₂7 ≈ **199 bits** nominal | **71 items, n_eff = 71, SE 5.76 pts** | **runs out here** | memo §5 |

**Where OUR eval runs out of bits: at the 71-seed masked-recovery metric — the one metric the
project ratchets on and publishes.** The unicity discipline was applied everywhere *except* the
loop that mutates configuration. The mismatch is stark: round 10 refused to compute observed
statistics at all once power gates failed ("power first: a failed gate means the observed value
does not get read" — §C.0), while the ratchet made 40 keep/revert decisions at 0.087σ on the same
afternoon.

Two further brittleness facts worth printing:

**The strongest evidence tier stopped growing on day one.** `data/processed/held_out_test_set.csv`
(625 records) was opened once, 2026-07-08, correctly, by protocol. Every claim from round 4
onward — seven rounds, most of the code, most of the wall clock — rests on in-sample structure
plus permutation nulls. **No claim made after 2026-07-08 has ever been held-out-verified.** That
is the correct protocol and a hard ceiling simultaneously; a one-shot gold set cannot referee an
iterative loop, and we have no second one.

**A statistic that is perfect on the negative control separates nothing.** Round 10's `grid_cover`
returned 1.000 on *every* replicate of *both* generators, including graphs generated with no grid
structure at all (§C.2). Sproat's decade-old objection to entropy-based Indus arguments is the
same objection —
[non-linguistic systems behave identically under the proposed measure when controls are added](https://languagelog.ldc.upenn.edu/nll/?p=1374).
Our own history has the domestic version: "Sukhotin J looked significant until a no-phonology
control matched it" (master prompt §"why each clause exists"), and
`phonotactic_predictions.md` §8.5, where the observed clique density (1.93) falls *inside* the gap
between the synthetic syllabary (2.11) and the synthetic logographic control (1.64). Small gold
sets are not the only brittleness. **Over-flexible statistics are worse, because they fail
silently and in your favour.** The only defence is a negative control run through the identical
pipeline — and per
[Miller, *Adding Error Bars to Evals*](https://arxiv.org/abs/2411.00640) (arXiv:2411.00640), a
pre-declared power analysis with the minimum detectable effect stated *before* scoring. Round 10
did this. The ratchet did not.

---

## 4 · Graph pathologies: false merges, stale nodes, ontology lock-in — and the curation gate as bias amplifier

### 4.1 False merge: one union-find blob is load-bearing across four artifacts

`docs/round10_preregistration.md` §4.1, verbatim:

> "`decipherments/paradigm_classes.csv` cannot be used as stored. Its classes are **union-find
> components** of the alternation graph, so P1 is one 35-sign transitive blob and P2–P6 are dyads.
> Union-find *destroys* the very structure the test needs: a rook's graph is connected, so a
> grid-structured sign set collapses to exactly one component by construction."

This is the canonical entity-resolution false merge: transitive closure over a
similarity/alternation relation collapses a heterogeneous population into one super-node.
`P1` merges 35 signs including a jar-close, a numeral, a commodity, an emblem, a person-class and
a block-part — 25 of the 71 evaluation seeds, spanning **all seven roles** — and then hands the
merged object a class ID and an "anchor gloss" (`2₁`).

Then follow the blast radius, which is the actual lesson:

1. `approved_findings.json` admits `PARADIGM` (source: `paradigm_classes.csv`) at **weight 0.9** —
   the second-highest tier in the gate.
2. `docs/THE_DECIPHERMENT.md` §I.3, the project's capstone, still advertises "**6 paradigm classes
   binding 35+ signs** by frame-alternation evidence" as part of "the complete sign-function map."
   Be precise about what is wrong here: the *alternation evidence* (54 linked pairs vs 9 by chance,
   z=12.5) stands and is admitted by round 10. **The "6 classes" and the "35" do not** — they are
   the union-find partition, and round 10 states its class counts and sizes were "cited nowhere."
   The capstone cites them, in the sentence that claims the sign-function map is complete.
3. `round9_knowledge_graph.py` / `graph_ratchet.py:273` materialize the blob as 39 `PARA` edges,
   34 of them a star from `G002`.
4. The ratchet's single kept mutation **doubled the weight of those edges** — and the confirmation
   guard then reverted the weight (§1.3). Note carefully what the revert did and did not fix: the
   *weight* went back to 0.9; **the 39 edges, the blob, and the class labels are all still in the
   graph.** The revert was about a multiplier, never about the merge.
5. `graph_refresh.py` propagated the (baseline-weight) configuration into the published graph,
   atlas, and 101 wiki pages at 23:19 — false merge included.

Round 10 handled it correctly in isolation — re-derived the graph from the corpus, used the CSV
only to confirm the node set reproduces, and recorded that the class counts and sizes "were cited
nowhere." But the capstone still cites them, and the graph still runs on them. **A false merge
quarantined in one test while remaining live in the ontology, the gate, the edge set and the
published capstone is not quarantined.**

### 4.2 Stale nodes and split-brain artifacts

- **The capstone is stale in three places at once.** `THE_DECIPHERMENT.md` §IV advertises "portal
  (10 routes, :8420)"; `web/app/` currently contains **17 route directories** and the server
  cannot start (§5). §I.3's "6 paradigm classes binding 35+ signs" rests on the union-find
  partition round 10 §4.1 voids. §II.2's "it yields *classes*, and provably cannot yield *sounds*"
  overstates on both halves: the class partition is an artefact, and round 10 Test C returned
  **NOT SCORED** — "**Neither hypothesis died**… F5 is not triggered." The boundary is real; the
  word "provably" is not earned for this particular statistic. **Nothing in the harness noticed
  that a round-10 verdict invalidated a clause in the capstone.** No back-reference, no CI check,
  no link from a superseding result to the documents that depend on it. The knowledge-graph plane
  was built for exactly this and does not do it.
- **Retraction banners are necessary and insufficient.** The audit found "retracted claims still
  in print" (`critical_translation_review.md` item 3): `translations_round2.md` was still serving
  the +10-coverage claim, the tariff reading and the Kish "international document" long after all
  three were formally retracted. Banners were then prepended. But `audit_assyriologist.md:26`
  records the residue: the census "still prints GATE_FORMULA 20 and LEDGER_MULTI 89 without the
  firm/propagated split the panel required." **Prose retraction does not propagate into derived
  tables, and nothing in the harness checks that it did.**
- **No version stamp on derived nodes.** Every graph artifact — `knowledge_graph.json`,
  `atlas.json`, `propagation_curves.json`, 101 wiki pages, two label CSVs — was rebuilt at 23:19.
  None of them carries the config hash that produced it. During the four-minute window described
  in §1.3, the operative config was a known regression; had `graph_refresh.py` run inside that
  window instead of after it, **the published wiki would today assert role labels from a
  configuration our own confirmation family scored 1.11 points worse, and nothing in the artifact
  would say so.** The correctness of what is published was a matter of ordering, not of design.
- **The audited artifact mutated mid-audit.** This review read
  `graph_ratchet_ledger.jsonl` three times and got 40, 41, and 42 records; `graph_config_best.json`
  changed from `final: true / config_hash 59f814eac21c` to
  `confirmation_verdict: NOT-TRANSFERRED-REVERTED / config_hash 961317d7d15d` between reads. Both
  states were legitimate work in progress. The point is that **no artifact in this project can be
  cited by a reviewer at a stable version**, because none of these files is committed, hashed, or
  timestamped internally. A knowledge-graph plane whose nodes cannot be quoted is not a memory
  system; it is a working directory.

### 4.3 Ontology lock-in

The typed graph fixes, in code, before the evidence is in: **7 roles**
(`NUMERAL, EMBLEM, COMMODITY, PERSON, CLOSE, LINK, BLOCK-PART`), **4 positional categories**,
**10 edge types**, and a 6-class paradigm partition. Every subsequent measurement is a projection
onto that basis. Consequences visible in our own numbers:

- **The metric cannot express its own doubt.** Masked recovery asks "which of our 7 roles is this
  sign?" A sign whose true function is outside the ontology cannot score anything but wrong, and
  a sign whose role is genuinely ambiguous cannot score anything but arbitrary. 498 signs are
  role-unresolved; the metric never touches them.
- **The graph is overwhelmingly made of its own weakest evidence.** 964 of 1,332 edges are `NEXT`
  (614) + `CO-TEXT` (350) — the two lowest-weight types (0.4 / 0.2). `BOND` is 24 edges; `FORMULA`
  is 5. The high-confidence relations are 2% of the structure.
- **Yield check.** Auto-promotion produced **3 signs** in round 1 (G171, G460, G510) and **0** in
  round 2; the published honesty string reports **2** newly-labeled signs at p≥0.85 — against
  **498 role-unresolved signs.** After 919 + 956 + 516 = 2,391 lines of graph code, the ontology
  gained two entries.
- **Published critique agrees on the economics.** 2026 GraphRAG evaluations find graph
  construction overhead a recurring cause of failure — extraction pipelines hallucinate entities
  and relations, producing brittle structures needing expensive manual correction — and that
  head-to-head, graphs win multi-hop and global-sensemaking queries while plain retrieval wins
  single-hop and detail queries. The master prompt's §3 already encodes the correct rule ("Do NOT
  build a graph if tasks are independent, single-document, or a table answers every query"). **We
  built one anyway, for a 698-node problem where a table answers most queries, and then made it
  the ratchet's target.**

### 4.4 The curation gate is also a bias amplifier — the argument

`decipherments/approved_findings.json` is the project's best single invention. It is a binding
whitelist: refuted items are listed *with reasons* and may never re-enter as labels, seeds, or
justifications. It exists because round 5 silently revived a rejected leap. It works: 10 excluded
items, enumerated, with grounds.

And it is, structurally, a bias amplifier. Six mechanisms, each checkable in the file:

1. **Asymmetric error cost, asymmetric error correction.** The gate is engineered against
   false-positive revival (a refuted idea returning). It has **no machinery whatsoever** against
   false-negative exclusion. `excluded` has 10 entries; **nothing has ever been un-excluded.**
   `A15` is excluded on the grounds that admitting it "would contaminate propagation seeds with
   the very thing the graph must infer" — correct reasoning, and also a permanent, unappealable
   verdict on an entire evidence class, reached once, by one curator, with no re-litigation
   protocol and no scheduled review.
2. **Approved items become unfalsifiable in practice.** "Every new round reads the gate first"
   (master prompt §3). Approved relations enter the next round as *seeds and weights*, not as
   hypotheses. `PARADIGM` at 0.9 is the worked example: admitted from a file whose classes are
   union-find artefacts, it became 39 edges, then the ratchet's one kept mutation (since reverted
   — the *weight*, not the edges), and it sits in the published graph today. Round 10 diagnosed the
   artefact and did not, and could not, change the gate: "**Curation gate: no change to
   `approved_findings.json`.**" **The gate has a demonstrated path for admitting an artefact and
   none for ejecting one — even when the project's own most rigorous round identifies it as one.**
3. **The gate authors the eval.** `approved_seed_labels` contributes ~27 of the 71 seeds at weight
   0.6. So the gate defines the seeds, the seeds define the metric, and the metric certifies
   changes to the pipeline that propagates the seeds. Passing the metric is partly a measure of
   agreement with the gate.
4. **Ban-lists ban vocabulary, not reasoning.** `graph_ratchet.py:60` hard-codes
   `BANNED_TOKENS = ["aracan", "nalvar", ..., "gate", "tariff", "fee", "signature", "calendar"]`
   and line 58 strips the retracted `G575` gloss. This is genuinely good hygiene. It is also
   string matching: it stops the *words* of a refuted claim from reappearing, not the inference
   pattern. Nothing prevents "checkpoint levy" or a structurally identical claim under new labels.
5. **Curation is single-threaded and unversioned as reasoning.** `_meta` says
   "Curator: Fable (project lead)." One agent, one pass, dated 2026-07-09, no dissent record, no
   per-item confidence, no reviewer. Weights (1.0 / 0.9 / 0.8 / 0.7 / 0.5) are asserted, not
   derived — and they are then used as multiplicative priors in inference.
6. **Selection pressure toward the narrative.** The audit already caught this exact dynamic one
   layer up: LEX4 was "curated toward the economic narrative and misattributed to the child lens;
   confidence metadata deleted" (`critical_translation_review.md:5`, item 6). A gate is a
   curation instrument. The audit's finding is that our curation instruments have historically
   drifted toward the story we were telling. There is no reason the gate is immune, and no
   mechanism in place that would detect it if it were not.

**The resolution is not to remove the gate.** It is to admit that a whitelist is a *prior*, and to
give it the machinery any prior needs: a re-litigation protocol (what evidence reopens an excluded
item), a second curator or hostile reviewer per entry, per-item confidence with provenance,
scheduled expiry for weight-0.5 and weight-0.7 items, and — non-negotiably — **a firewall between
gate-approved labels and any set they are scored against.**

---

## 5 · Infrastructure fragility: the operational tax we actually paid

### 5.1 Session-scoped tooling destroyed a shipped deliverable (verified today)

`logs/agent_website.log`, first entry: "Node.js not on PATH; downloaded portable
node-v20.19.4-win-x64 into session scratchpad; verified v20.19.4." `RESEARCH_LOG.md:46-48`
recorded the risk in the same breath as the success: "portable Node v20.19.4 from session
scratchpad — note: **scratchpad is session-scoped**; for a permanent server install Node
system-wide."

Checked, 2026-07-29:

```
$ node --version   -> NODE NOT ON PATH
$ npm --version    -> NPM NOT ON PATH
$ find <project scratchpad root> -iname node.exe   -> (nothing; 9 session dirs, 85 MB, no runtime)
$ ls web/.next     -> exists          $ ls web/app | wc -l -> 17 routes
```

The 5,569 lines of TypeScript across 32 files, a completed `.next` production build, 6.1 MB of
generated `web/public/data`, 17 routes, and the "all 9 routes verified HTTP 200" record in the
research log are all intact — and **the portal cannot be served, because the runtime that built
it lived in a directory whose lifetime was the session.** The capstone still advertises it as a
standing deliverable ("portal (10 routes, :8420)"). This is the paradigm's most banal and most
expensive failure: **an agent's environment is not the project's environment, and any artifact
whose reproduction depends on session-scoped state is a screenshot, not a deliverable.**

### 5.2 Background-task orphaning: we were lucky, and luck is not a protocol

`RESEARCH_LOG.md:125-126`: "Workflow agents for lipi/induswebsite hit a session limit **AFTER**
writing their outputs — files intact, reports verified."

Read that as a systems engineer. Two of nine parallel parse agents were terminated
mid-flight. They survived because the writes happened to complete before the kill. **Nothing in
the design guaranteed that ordering.** No write-ahead marker, no atomic rename, no completion
sentinel, no idempotent re-entry. The same event 30 seconds earlier yields a truncated
`source_lipi.csv` — which feeds `build_master.py`, which produces
`harappan_corpus_working.csv`, which every subsequent number in this project is computed from,
including the frozen census (3,593 / 12,643) that round 10's pre-registration treats as ground
truth. A partial write there would have been **silent**: no exception, no census mismatch alarm,
because the census was defined from the file rather than checked against it.

The memo's proposed fix is the right one and remains unbuilt: a claims ledger with **leases** and
mandatory negatives (`data/derived/claims_ledger.jsonl`, dedup key `(task_type, object_id)`), plus
a pinned regression suite (`reports/regression_baseline.json`, `scripts/regression_suite.py`) whose
first row is "corpus census exact: 3,593 / 12,643."

### 5.3 API overload mid-workflow: a real tax, and we have no telemetry for it

The project encountered repeated HTTP **529 `overloaded_error`** events during multi-agent
workflow execution. The published behaviour is exactly the worst case for this architecture: 529
means the provider is over capacity, unrelated to the caller's usage, and
[in the harness a transient 529 surfaces the error and halts the in-flight task with no automatic retry, backoff, or resume](https://github.com/anthropics/claude-code/issues/60577)
— "any in-progress multi-step task is lost and must be manually restarted, and long-running tasks
are effectively unreliable during periods of elevated API load." A
[separate report](https://github.com/anthropics/claude-code/issues/41624) documents missing
exponential backoff on subagent spawns specifically — the pattern our nine-agent parse fan-out and
our panel waves both used. The correct client discipline (bounded exponential backoff with ±30%
jitter, recorded request-ids, provider/model failover) is
[well documented](https://medium.com/@reshtei/anthropic-529-overloaded-error-what-it-means-and-how-to-handle-it-in-production-98f476b2e69e)
and none of it is implemented in any script in this repo.

**And here is the finding that matters more than the outages: we cannot quantify them.** Grep the
entire repository for `529`, `overload`, retry counts, or per-round token totals and you get
nothing but CISI catalogue numbers (`LIPI:3529.1`, `M-1529`). There is **no telemetry plane at
all** — no run manifests, no retry logs, no token or cost accounting, no wall-clock per agent.
The master prompt's §6 demands budgets ("Max model calls N, max sub-agents N, … max tokens/cost
B") and §7 demands "a bounded execution record." **Neither exists in the instantiation.** A
paradigm whose §6 is a budget clause and which shipped ten rounds with zero cost instrumentation
has an unenforced constitution.

### 5.4 The reproducibility break, in the very session that celebrated reproducibility

At the time of writing, `git status` reports:

```
?? project-moenjodaro/scripts/graph_ratchet.py
?? project-moenjodaro/scripts/graph_refresh.py
?? project-moenjodaro/decipherments/graph_ratchet_ledger.jsonl
?? project-moenjodaro/decipherments/graph_config_best.json
 M project-moenjodaro/decipherments/round10_results.md
 M project-moenjodaro/scripts/round10_tab_test.py
```

The autoresearch session ran 03:12:58Z–03:17:52Z (23:12–23:17 local); `graph_refresh.py` shipped
the result at 23:19. So:

- The ledger's own self-description — "commit-DAG: trial id, parent config hash, mutation,
  hypothesis, score, kept/reverted" — is a DAG **with no commits in it.** None of the four files
  is tracked by git.
- `graph_config_best.json` is **overwritten in place** on every finalization. Its 23:13 state
  (`final: true`, `config_hash 59f814eac21c`, `kept_trials [2]`, PARA 1.8, no
  `confirmation_verdict`) exists nowhere in the repository. The project's operative configuration
  has no version history at all, which means **the one state a reviewer most needs to see — the
  moment a regression was declared final — is exactly the state the system is structurally
  incapable of retaining.**
- `_meta.kept_trials: [2]` against a shipped baseline `config_hash`: the summary and the verdict
  disagree inside a single file, and nothing checks them against each other.
- Master prompt §2, verbatim: "Every change must be reversible: **commit before evaluating**…
  Git history is the experiment DAG." The session that most loudly instantiated the ratchet
  violated the ratchet's first precondition.

This is not pedantry. The two numbers this document leans on hardest — the confirmation-family
regression and the revert that caught it — are currently unreproducible from tracked state, and
one of the intermediate states it reports survives only because a hostile reviewer happened to
read the file during a four-minute window.

---

## 6 · Epistemic limits: what a self-improving harness cannot fix

### 6.1 The data ceiling is a theorem, and the harness is on the wrong side of it

`THE_DECIPHERMENT.md` §II states the boundary and it survives hostile reading: no bilingual and
no anchored proper names; mean text 4.4 signs, 33% hapax, 651 types — "short texts destroy the
n-gram constraints that grid methods need to force unique phonetic solutions"; every proposed
phonetic anchor failed honest testing (fish=star p=0.0003 against; servant-suffix construction
absent, p=3×10⁻⁵; Sangam titles anachronistic by ~2 millennia). §III names the three unlocks: a
bilingual/digraphic object, a 100+ sign text, or a dated hoard pairing tablets with weighed goods.

Round 10 is the boundary theorem cashed out as an experiment: **three pre-registered tests,
3,849 lines of test code (1,808 + 1,028 + 1,013), zero scored rows.** Not three failures —
three demonstrations that the questions asked exceed the corpus's information content. Test C's
named unlock is explicit and is not a statistic: "more multi-filler frames — new corpus material,
or allograph consolidation that collapses the type inventory — **not a cleverer statistic on this
data**."

No harness improvement crosses that line. A better ratchet, a better graph, a better prompt, a
larger model, ten more rounds: all of them re-read 12,643 tokens. Weng's list of what harness
engineering does not fix names the same wall from the other side — weak evaluators for claims
without fast precise verifiers, diversity collapse toward known patterns, and models lacking
"tacit craft knowledge, e.g. … judging whether an experimental result is plausible."

### 6.2 The seduction: infrastructure progress feels like domain progress

This is the paradigm's most dangerous property, because the substitution is *pleasant*. Building
a knowledge graph produces visible artifacts, green test output, a working `/network` explorer,
and a metric that goes up. Discovering that the crescent's value is not identifiable at n=118
produces a NOT-SCORED verdict and no artifact anyone wants to look at. A loop optimizing for
felt progress will choose the graph every time.

Here is the honest accounting. Criterion for "advanced decipherment": **produced at least one
claim about the script that is still standing today, after every subsequent audit.**

| round | output | still standing? | verdict |
|---|---|---|---|
| R1 (phases 1–5) | reading-order correction [V], held-out 7/7, K1 correction, entropy funnel, [NUM][NOUN] 5:1 [V], [CRESC][JAR] 20:1 [V] | yes | **DOMAIN** |
| R2 | fish=star rebus refutation (p=0.0003, in gate `excluded`); Mahadevan corpora rejected as inauthentic | yes (headline "+10 pts coverage" **retracted** — dead-code bug) | **DOMAIN (negative)** |
| R3 | sign atlas; longest-text decipherments; tested leaps | atlas = tooling; T7/M-245 **RETRACTED IN FULL**; LEAP-1 party-signature **rejected p=0.458** survives | **PARTIAL** |
| *(panel round)* | concord-vs-genre test, z=27 vs 12 [V] | yes | **DOMAIN** (an audit round, not numbered) |
| R4 | "two new complete decipherments" | audit: **MARGINAL**; binding violation corrected, vision overclaim restated; frame/twin structure survives in weaker form | **NO NET** |
| R5 | four-lens "meaningful sentences" | audit: **FAIL** (convergence theater, LEAP-1 revived, tags stripped). One survivor: open records = running entries | **NO** |
| R6 | complete readings + LEX4 | audit: **FAIL** (voice fraud; "All Member Texts Deciphered" over co-occurrence trios with no null) | **NO** |
| R7 | Kober-grid paradigm classes | alternation structure (z=12.5) survives; **the classes are union-find artefacts, cited as evidence for nothing** | **PARTIAL** |
| R8 | alphabet hypothesis simulation | **REFUTED at pre-registered thresholds** (&#124;V&#124;=25>15; rows 1/2/4 fail) | **DOMAIN (negative)** |
| R9 | knowledge graph + `/network` | +0.41σ over the no-graph baseline; **2 promoted signs against 498 unresolved** | **TOOLING** |
| R10 | three pre-registered tests | **zero scored rows**; yields power arithmetic, i.e. harness knowledge | **TOOLING (harness)** |

**The ratio: 3 of 10 numbered rounds unambiguously advanced decipherment; 2 were partial; 5
advanced tooling, prose, or harness self-knowledge only.** And the composition of the wins is the
sharper finding:

- **Two of the three clear wins are refutations** (rebus, alphabet). The project's positive
  readings are carried almost entirely by R1 and the panel round.
- **Rounds 4 through 10 — seven rounds, the majority of the wall clock and ~75% of the code —
  produced zero new positive readings and zero new held-out-verified facts.** They produced one
  refutation, three power results, one graph, one portal, one translator, one master prompt, a
  40-trial autoresearch session with **zero net kept changes**, and six retractions.
- By line count: of **20,141 lines of code**, 5,569 (28%) is a website containing no evidence,
  2,391 (12%) is the graph stack whose net contribution over a positional prior is **0.4–1.2 signs
  of 71** on unseen folds,
  and 3,849 (19%) is round 10, which returned nothing scoreable. **11,809 lines — 59% of all code
  written — produced no standing domain claim.**
- By prose: 148,209 words across 155 markdown files, of which **41,335 words (28%) are the project
  criticizing itself** (4 audits + 7 panels) — **3.4× the volume of the 12,030 words of round
  3–6 claims those audits struck.** Self-criticism was the single largest writing activity in the
  project. It was also, per the master prompt's own verdict, the best-value one: "The audit that
  found our worst error was worth more than the round that produced our best result."

The pattern to name and never forget: **when the corpus is closed, tooling is the only surface
that still yields to effort — so effort flows there, and the flow feels like progress.** The memo
diagnosed this in one line: "the project is spending full rounds discovering, at run time, facts
about statistical power that were computable at design time."

### 6.3 What a self-improving harness cannot fix, stated as limits

1. **It cannot add evidence.** 12,643 tokens is a hard bound; the three unlocks are archaeological
   and archival, not computational.
2. **It cannot validate its own evaluator.** Round 10 refused to read observed values once power
   gates failed. The ratchet had no power gate at all. A harness improving itself will not add the
   gate that would forbid its own improvements.
3. **It cannot decorrelate itself.** Adding agents to a closed corpus adds correlated claim-sets
   (n_eff → ~1 for same-model personas; 2.18/9 even across seven model families).
4. **It cannot un-commit an ontology.** Once 7 roles and a union-find class partition are in the
   gate, every later measurement is a projection onto them, and the gate has no ejection path.
5. **It cannot detect substitution of tooling for domain progress**, because every metric it owns
   is a tooling metric. Only an outside criterion — "did a claim about the script survive audit
   this round?" — separates the two, and no harness computes it.

---

## 7 · Cost accounting: ten rounds, honestly, with the honest caveat first

**The caveat is the finding.** There is no telemetry plane in this project: no token counts, no
model-call counts, no per-round cost, no retry logs, no agent wall-clock. Master prompt §6
mandates all of it. The instantiation has none. So the numbers below are *reconstructed from
artifacts and commit timestamps*, and they are lower bounds on effort and silent on price.

**Wall clock (committed span, 26 commits):**

| session | span | rounds |
|---|---|---|
| 2026-07-08 10:17 → 11:33 | 76 min | phases 1–6 (corpus → portal) |
| 2026-07-08 16:19 → 23:32 | 433 min | R3, panel, R4, R5, R6, audit, R7, capstone |
| 2026-07-09 12:13 → 14:11 | 118 min | translator, atlas fix |
| 2026-07-29 19:10 → 23:21 | 251 min | R8, master prompt, R9, site IA, R10, ratchet |
| **total** | **878 min ≈ 14.6 h** over 3 working days | |

**Machine compute is trivial; that is the point.** Ratchet: 40 trials in **152.7 s** (3.1–4.0 s
per trial). Round 10 Test C: **2,127 s** for a NOT SCORED verdict. Total analytical CPU across
the project is on the order of an hour. **Essentially the entire cost is model tokens and human
attention** — the two things we did not measure.

**Output volume (the only measurable proxy):**

| artifact class | volume |
|---|---|
| Python | 14,572 lines / 46 scripts |
| TypeScript/TSX | 5,569 lines / 32 source files |
| Markdown | 148,209 words / 155 files (incl. 101 wiki pages, 19,064 words) |
| tracked files | 1,843 |
| derived + processed data | 22.7 MB (excl. 1.4 GB raw sources) |
| standing verified structural claims | ~7–9 [V]-tagged facts (6 capstone [V] tags + the 7/7 held-out battery), **all dated 2026-07-08** |
| newly labeled signs from the graph | **2**, against 498 role-unresolved |
| E-share of running text | **27.5% E / 67.4% E+C**; 32.6% honestly tagged beyond evidence |

**Reconstructed token estimate, with its uncertainty stated:** committed output alone is
≈197k tokens of prose plus ≈240–280k tokens of code ≈ **440–480k output tokens**. Agentic
read:write ratios of 10–30× (each round re-reads corpus CSVs, prior reports, audit files, and the
gate) put plausible total consumption at **5–15M tokens.** That range spans a factor of three,
which is exactly what "no telemetry" costs you: the project cannot answer *cost per standing
claim*, the only efficiency number that matters here. Against ~7–9 standing verified structural
facts the order of magnitude is **~10⁶ tokens per verified fact** — and every one of those facts
was purchased in the first ~8 hours, before two thirds of the code existed.

**The unpriced costs, which were probably the largest:** six retractions and the four hostile
audits needed to force them (41,335 words); one destroyed deliverable (the portal); one
unreproducible autoresearch session; and every 529-interrupted workflow that had to be restarted
by hand, of which we have no record at all.

---

## 8 · The five limitations to print at the top of any future project setup doc

Copy these above the objective. They are the five things this project learned by paying for them.

> ### 1. Compute the bits before you build the loop, and score every candidate on a fold family the loop has never touched. If the metric cannot separate at your `n`, the loop is a random number generator with a commit hook.
> State the unicity distance / minimum detectable effect for every metric **at design time**, and
> the standard error of the headline number. Our keep bar was **+0.5 points against a 5.76-point
> SE — 0.087σ** — and the one change it kept lost **1.11 points** on folds selection never saw. Two
> non-negotiables: bar ≥ 1σ of a *paired* delta, and **transfer to an untouched fold family before
> a config is called final, not after.** Our clever side-constraint (a rewired-topology null) passed
> the overfit; the boring one (a held-out set) caught it. Power gates apply to the harness, not just
> to the science.
>
> ### 2. Never score a system against labels the system's own gate authored. Firewall the curation gate from the evaluation set.
> Our 71 evaluation seeds are ~27 gate-approved labels plus lexicon entries plus frozen blocks.
> Masked recovery is therefore a self-consistency measure, and the loop's shortest path to a
> higher score is agreeing harder with itself. Whitelists are priors: give them re-litigation
> protocols, second curators, per-item confidence, and expiry — and never let an approved label
> be a scored item.
>
> ### 3. Agreement between agents is worth nothing unless their *evidence* differs. Report independent opinions, not agent counts.
> Four personas, one model, shared glosses = one opinion; we published its agreement as evidence
> and had to retract the round. Nine frontier judges across seven model families measure
> **n_eff = 2.18**. Adversarial review of a finished artifact decorrelates; cooperative
> synthesis over shared inputs does not. On a closed corpus, parallelism is a
> correlated-error generator — parallelize only work that *imports new evidence*.
>
> ### 4. Every deliverable must be reproducible from tracked state by a runtime the project owns. Commit before evaluating — the DAG is not optional.
> Our 17-route portal is unservable because its Node lived in a session scratchpad. Our
> autoresearch ledger, config and scripts are **untracked**, and `graph_config_best.json` is
> overwritten in place — so the moment a regression was declared `final: true` exists nowhere in
> the repository. Session-scoped state is a screenshot, not an artifact; an in-place-overwritten
> config is a claim without provenance. Version every derived artifact with the config hash that
> produced it, and instrument tokens, model calls, retries and wall-clock **from round 1** — a
> budget clause with no telemetry is an unenforced constitution.
>
> ### 5. Count, every round, whether a claim about the *domain* survived audit. Tooling metrics cannot see the difference between progress and its substitute.
> On a closed corpus, tooling is the only surface that still yields to effort, so effort flows
> there and it feels like progress. **3 of our 10 rounds advanced decipherment; two of those
> three wins were refutations; 59% of our code produced no standing domain claim; and no claim
> made after day one has ever been held-out-verified.** Also print the boundary theorem — what
> evidence would unlock the rest — and check every proposed round against it before running it.

---

## Provenance

Every number above is checkable from tracked or on-disk state:

**State audited: 2026-07-29 23:33 EDT.** The ratchet artifacts were being actively written during
this review (see §4.2, last bullet); every figure below was recomputed against the final
42-record ledger.

- Ratchet: `scripts/graph_ratchet.py` (docstring, `evaluate()`, seed block, `_mk_edge` PARA at
  :273, `BANNED_TOKENS` at :60); `decipherments/graph_ratchet_ledger.jsonl` — **42 rows** =
  baseline (trial 0) + 40 mutation trials + 1 `CONFIRMATION` record;
  `decipherments/graph_config_best.json` (`confirmation_verdict`, `config_hash` vs
  `candidate_hash`, `score_eval_family_best` vs `score_confirm_family_*`).
- Retractions and audits: `reports/expert_panel_review.md` §2, `reports/critical_translation_review.md`,
  `reports/audit_{assyriologist,decipherment_historian,dravidian_philology,fable5}.md`,
  `reports/panel_fsw_skeptic.md` §1.2.
- Power and bits: `docs/vc_induction_spec.md` §0.4, `docs/round10_preregistration.md` §1.3/§4.1,
  `decipherments/round10_results.md` §B.2/§B.3/§C.2/§C.5, `docs/phonotactic_predictions.md` §8.5.
- Metric ladder and yields: `docs/karpathy_next_move_memo.md` §5 and §"Applied to Project Moenjodaro".
- Ontology: `decipherments/approved_findings.json`, `decipherments/paradigm_classes.csv`.
- Infrastructure: `logs/agent_website.log`, `RESEARCH_LOG.md:46-48` and `:125-126`,
  `git status`, file mtimes, `node --version`.

### Published critique cited

- [Manheim & Garrabrant, *Categorizing Variants of Goodhart's Law*, arXiv:1803.04585](https://arxiv.org/abs/1803.04585)
- [Weng, *Harness Engineering for Self-Improvement*, 2026-07-04](https://lilianweng.github.io/posts/2026-07-04-harness/)
- [*Reward Hacking in Self-Improving Code Agents* (OpenReview)](https://openreview.net/forum?id=ikrQWGgxYg)
- [Kohli, *Nine Judges, Two Effective Votes: Correlated Errors Undermine LLM Evaluation Panels*, arXiv:2605.29800](https://arxiv.org/html/2605.29800)
- [Miller, *Adding Error Bars to Evals*, arXiv:2411.00640](https://arxiv.org/abs/2411.00640)
- [Language Log: *Conditional entropy and the Indus Script* (Sproat on Rao et al.)](https://languagelog.ldc.upenn.edu/nll/?p=1374)
- [Rao et al., *Entropy, the Indus Script, and Language: A Reply to R. Sproat*](https://homes.cs.washington.edu/~rao/IndusCompLing.pdf)
- [claude-code #60577: transient 529 aborts long-running tasks](https://github.com/anthropics/claude-code/issues/60577)
- [claude-code #41624: missing exponential backoff for subagent spawns](https://github.com/anthropics/claude-code/issues/41624)
- [Anthropic 529 `overloaded_error` in production: causes and handling](https://medium.com/@reshtei/anthropic-529-overloaded-error-what-it-means-and-how-to-handle-it-in-production-98f476b2e69e)

*Written as hostile review. Nothing here retracts a standing claim about the Harappan script;
everything here constrains what the paradigm that produced them may be said to have proven about
itself.*
