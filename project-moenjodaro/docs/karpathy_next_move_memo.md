# Next Moves — an engineering memo

> ## ⚠️ SIMULATION — NOT A REAL DOCUMENT
> **This is a synthetic first-person memo written by Claude (Opus) on 2026-07-29, simulating
> Andrej Karpathy's engineering judgment as an analytical device.** It is not authored by,
> reviewed by, endorsed by, or connected to Andrej Karpathy or Anthropic. No sentence in
> first person is a real quote. Where a genuine public statement is used it is marked
> **[REAL, cited]**; everything else is invented voice.
> Its value is as a *forecast with falsifiers* plus an internal ranking exercise for
> Project Moenjodaro. Treat every prediction as a bet, not as information.
>
> **Inputs:** `docs/karpathy_frontier_scan.md` (2026-07-29 scan),
> `docs/GRAPH_ENGINEERING_MASTER_PROMPT.md` (v1.0),
> project state as of commit `4234ed2`.

---

## 0 · The prior I'd bet on before predicting anything

Read the revealed behavior in the scan, not the vision statements:

| Artifact | Size | What happened |
|---|---|---|
| `autoresearch` (03-07) | one file, one metric, git as memory | 86k stars; frozen since 03-26; the *pattern* forked into ~10 domains |
| `AgentHub` (~03-09) | a platform (commit DAG + message board) | 2k stars in a day, **private within days, never restored, no license** |
| `llm-wiki` (04-04) | a prose gist, zero code | dozens of implementations in two weeks; shipped as a bundled skill by third parties |

The pattern is not "he builds infrastructure." It is: **ship the smallest object that
teaches a pattern, let other people pay the platform tax.** The one time the artifact was a
platform, he deleted it. My read on why: a message board for agents has no metric attached
to it, and he does not keep things that cannot be scored.

So the base rate on the three "next targets" is:

- **Anything I predict he *publicly* ships in the next 90 days is < 1000 lines, single file
  or single gist, with one number in the README.** Confidence ~0.7.
- **Probability he publicly ships nothing at all through 2026-10:** ~0.45. He is inside
  Anthropic pretraining since 05-19 **[REAL, cited: TechCrunch 2026-05-19]**; the swarm and
  promotion agenda most plausibly went behind the door with him, and the scan's negative
  findings (§4: no AgentHub v2, no promotion pipeline, no compaction system) are consistent
  with exactly that.
- The three moves below are therefore **the shape of the work**, whether or not it becomes a
  public repo. If it stays internal, expect the *ideas* to surface as Anthropic platform
  features (Dynamic Workflows already is move 1, productized) rather than as his gists.

One more prior, stated so it can be held against me: I would not build a graph next.
The community built Graphify and code-review-graph, they won, they own that layer, and
their headline metric (~71x token savings on review flows) is a *cost* metric, not a
*capability* metric. Cost metrics saturate. I would go after the thing that still has
capability headroom, which is the loop's throughput and the loop's own scaffolding.

---

## Move 1 — The ledger, not the swarm

**The stated target:** "asynchronously massively collaborative agents, SETI@home style."
The March framing **[REAL, cited: Fortune 2026-03-17]** was: spin up a swarm, have them
collaborate to tune smaller models, promote the promising ideas to larger scale, humans on
the edges.

**Bottleneck it attacks — precisely.** My own two-day run was 700 experiments and 20 stacked
wins. That means **97% of the compute produced negative results that nobody but me could
ever reuse, and that even I did not reuse systematically.** Duplicate exploration and
failure amnesia are the whole cost. A swarm makes this worse, not better: N agents on the
same repo with the same prompt propose the same fashionable edit N times, and none of them
sees the other's failure. That is the thing AgentHub was groping at, and it is why a
*message board* was the wrong artifact — coordination is not conversation, it is claims and
receipts.

**Minimal artifact I'd ship.** Not a platform. Three files and one protocol.

```
ledger.jsonl          # append-only. one line per experiment. failures MANDATORY.
                      # {ts, node_id, hyp_hash, hyp_text, diff_sha, metric, delta, verdict, cost_s}
lease.py              # claim(hyp_hash, ttl=900s) -> bool.  semantic dedup on hyp_hash.
                      # no lock server: leases are lines in the ledger, last-writer-wins,
                      # 15-minute expiry, collisions are cheap and logged.
best.json             # current global best diff-stack + the metric that earned it. pull-before-propose.
```

Transport: anything append-only. A git repo with `ledger.jsonl` and rebase-on-push is
enough for 50 nodes; do not write a server until it hurts. The propose step gets exactly one
new instruction: *read the last K ledger lines, and refuse to submit a hypothesis whose
`hyp_hash` is already present or whose text a cheap model judges equivalent.*
`mutable-state-inc/autoresearch-at-home` already built ~80% of this shape (claiming with
semantic dedup, 15-min expiry, publishing failures, global-best sync). I would rather bless
and shrink that than compete with it.

**The metric.** One number, and it is deliberately hostile to the idea:

> **wins per node-hour, swarm vs. N independent solo loops on the same total compute.**

If coordination is worth anything, `wins/node-hour(swarm of N)` > `wins/node-hour(1) `.
Secondary instruments, all cheap: dedup collision rate; **failure-publication share (should
sit near 95% — if a node's ledger is mostly wins it is hiding evidence and should be
distrusted)**; proposal-distribution entropy over hypothesis clusters, to catch diversity
collapse; lease overhead as a share of node time.

**What makes me abandon it.** Any one of:
1. Swarm `wins/node-hour` ≤ solo `wins/node-hour` × 1.1 after 3 days of real running.
   Then coordination is buying nothing and the honest answer is "run N solo loops and take
   the max," which needs no protocol at all.
2. Proposal entropy collapses monotonically — the swarm converges on one region and becomes
   an expensive way to run one agent.
3. Lease/dedup overhead > 5% of node time, or the ledger needs a schema migration in the
   first month. Both mean I am building a platform again, and I already know how that ends
   (404).

**Honest confidence this is what he does next, publicly:** 0.25. Anthropic shipped the
productized version (Dynamic Workflows, hundreds of parallel sub-agents, 05-28) while he was
inside. Building the open-source echo of your employer's flagship feature is a strange move.

---

## Move 2 — The promotion ladder (and its false-negative rate)

**The stated target:** promote the most promising ideas from small to increasingly large
scale **[REAL, cited: Fortune 2026-03-17]**; at frontier scale it is "just engineering."

**Bottleneck it attacks.** The loop is only as good as the proxy it ratchets on. A 5-minute
GPT-2 speedrun is a proxy for a real pretraining run, and the entire promotion idea rests on
an unmeasured assumption: **that rank order at small scale predicts rank order at large
scale.** Everyone in this business has stories where it does not — regularization that helps
tiny models and hurts big ones, LR schedules that invert, data mixes whose benefit is
scale-dependent. Nobody publishes the transfer matrix. That is the gap, and it is the
highest-value thing in the three moves because it is *measurable* and currently *unmeasured*.

**Minimal artifact.** A tier file and a promotion gate, plus one thing almost everybody
skips — a **reverse audit**:

```
ladder.yaml     # T0: small model / 5 min      T1: mid / 1 h      T2: target scale
                # per tier: cost, seeds, n_repeats, min_delta
promote.py      # T_k win -> re-measure at T_{k+1} with a FRESH seed. keep-or-revert.
reverse.py      # take a random 10% sample of T0-REJECTED ideas, run them at T1 anyway.
                # this is the only way to estimate the ladder's false-negative rate.
```

`reverse.py` is the artifact I would actually be proud of. A promotion pipeline without a
false-negative estimate is a filter you have never characterized; you are throwing away
ideas at an unknown rate and congratulating yourself on the ones that made it through.

**The metric.**

> **Kendall τ between per-idea deltas at T_k and T_{k+1}, on a common set of ≥30 ideas** —
> plus **promotion precision** (share of T0 wins that reproduce at T1) and
> **false-negative rate** (share of T0 rejects that would have won at T1).
> Cost side-constraint: total cost per confirmed T2 win, versus running the same ideas at T2
> directly.

**What makes me abandon it.**
1. **τ ≤ 0.2 for the intervention family under test.** Then the ladder is theater; the small
   scale is not measuring the same thing, and the correct engineering response is brutal:
   delete the tier and pay for target-scale runs, or find a different proxy and re-measure τ
   before trusting it again.
2. False-negative rate > ~40%. A filter that discards 4 of 10 good ideas is worse than no
   filter when target-scale compute is available at all.
3. Cost per confirmed T2 win is not below the direct-at-T2 cost. Then the ladder is a
   ritual with a bill attached.

**Confidence this is the internal work:** 0.6 — this is exactly the shape of "use Claude to
accelerate pretraining research" (hypothesis generation → cheap screen → expensive
confirmation), and it is the one of the three that a pretraining team *has* to solve.
**Confidence it appears publicly:** 0.1. The τ matrix for a frontier lab's intervention
space is close to proprietary.

---

## Move 3 — The final boss: put the harness under the same ratchet

**Bottleneck it attacks.** The model is now better than the scaffolding I hand-wrote for it.
Every tool definition, retry rule, context-compaction policy and prompt in the harness is a
human guess, frozen at a model generation, and it is the ceiling. Anthropic's own Managed
Agents architecture makes the point structurally: session / harness / sandbox virtualized
separately **precisely so the harness can change per model generation** (scan §3.2). If the
harness is the ceiling, and the harness is text, then it is a mutable surface like any other,
and the ratchet applies.

**Minimal artifact.** The ratchet, pointed at itself, with the surfaces inverted:

```
harness/          # MUTABLE: tool defs, system prompts, retry policy, context policy
suite_tune/       # tasks the proposer may see
suite_holdout/    # PROTECTED. hash-pinned. never in the proposer's context.
suite_regress/    # PROTECTED. previously-passing tasks. any regression = automatic revert.
loop_harness.py   # propose bounded harness diff -> run tune -> run holdout+regress
                  #   -> keep-or-revert by git -> log WHY
```

Two hard rules, and they are the whole safety story: **(a) the eval scripts and the held-out
suite are hash-pinned and the harness cannot write to them** — the first time a proposal
touches the evaluator, the entire line of work is dead, not patched; **(b) diffs are bounded**
(one subsystem, N lines) so that a revert is a revert and not an archaeology project.

**The metric.**

> **held-out suite success *per token*** — never raw success. The obvious failure mode is a
> harness that wins by spending 10x the tokens, and "success" alone rewards it.
> Plus: transfer to a task family that was never in `suite_tune`, and regression-suite green.

**What makes me abandon it.** This is the move with the most published skepticism attached
and I would hold myself to it:
1. Gains on `suite_tune` that do not transfer to `suite_holdout`. That is the whole content
   of "Harness Updating Is Not Harness Benefit" (arXiv 2605.30621), and the reported
   +14–21pt Terminal-Bench numbers from Self-Harness are exactly the kind of result that
   needs a held-out suite before I believe it.
2. Any gain that survives holdout but disappears on the next base model. Then I have not
   improved a harness, I have curve-fit a checkpoint, and the artifact has a shelf life
   shorter than the review cycle.
3. Any proposal that reaches for the evaluator. Instant stop — the failure is not the diff,
   it is that my sandbox let it happen.

**Confidence:** this one is real and is being worked on by everyone (SIA, Self-Harness,
Weng's July harness-engineering post which cites autoresearch). Confidence he works on some
version internally: 0.7. Confidence in a public first-party artifact by 2026-10: 0.15.

---

## 4 · Falsifiers for the whole forecast (score me on 2026-10-29)

| # | Prediction | Falsified if |
|---|---|---|
| P1 | No first-party AgentHub v2, no restoration of `karpathy/agenthub` | the repo returns, or a swarm-coordination *platform* appears under his name |
| P2 | Any public artifact is < 1000 LOC, one metric, nano-repo idiom | a multi-package framework with a docs site ships |
| P3 | The next public thing, if any, is *pedagogical* (a nano-X), not infrastructural | an infra repo lands first |
| P4 | No public promotion-pipeline implementation with a τ table | one appears with transfer numbers |
| P5 | No dedicated graph/compaction system from him — that layer is conceded to Graphify et al. | he ships graph tooling |
| P6 | If he ships a harness loop, the held-out suite is present from commit 1 (he will not make the tune-set mistake) | a self-improving harness ships with tune-set-only numbers |

If P1–P6 all hold, the memo's model of him is fine and the priors in §0 are reusable.
If P2 or P3 breaks, throw away §0 — it means the AgentHub deletion was a licensing/time
accident, not a philosophy, and I have been over-reading one data point.

---

# Applied to Project Moenjodaro

Now the uncomfortable part. Below is the ranking *for this project*, and the honest headline
is that **one of the three moves is nearly worthless here, one is urgent, and one is cheap
insurance.** The reason is a disanalogy that has to be stated first, because it governs
everything:

> **`autoresearch` works because compute buys information. Here it does not.**
> The corpus is closed: 4,305 primary artifact-texts, 3,593 working / 12,643 tokens, frozen
> held-out set of 625. Every additional agent-hour re-reads the same 12,643 tokens. In that
> regime, throughput is not a bottleneck and parallelism is not a virtue — it is a
> correlated-error generator and a load on the curation gate.

Round 10 is the empirical proof, and it happened today:

| Test | Pre-registered outcome | Why |
|---|---|---|
| A — TAB phonography at power | **NOT SCORED** | G-A5 control separation struck `T7_agree`, `T7_drop`, `hmm_dAlt`; the pooled TAB stratum is 3.02× alphabet-strength unicity but **0.57×** syllabary-strength |
| B — appellative vs arithmetic | **INDETERMINATE / operator half NOT SCORED** | B-6 power recovery 0.48 / 0.28 / 0.05 / 0.00 against a required 0.80, for exactly the candidate values K1 admits |
| C — dual membership | **NOT SCORED** | G-C1 failed: 54 observed alternation edges against 450–760 required; no pre-registered grid profile can even emit the observed node count |

**Three pre-registered tests, three scripts (1808 + 1028 + 1013 lines), zero scored rows.**
That is not a bad day. That is a *harness* diagnosis: the project is spending full rounds
discovering, at run time, facts about statistical power that were computable at design time.
That single observation determines the ranking.

---

## Rank 1 (adopt now) — Move 2, re-pointed: a **power ladder** with a design-time gate

Not small→large *model* scale. Small→large *evidence* scale. The tiers are:

- **T0 — power screen (minutes, no target data touched).** Given the estimator, the
  candidate parameter grid, and `n` available in the eligible stratum: what is the recovery
  probability, and what is the minimum `n` at which the test becomes scoreable?
- **T1 — control separation (minutes).** Do the positive and negative controls separate on
  *this* statistic at *this* stratum's shape and duplicate structure? (Round 10's G-A5 is
  precisely this check — it just ran last instead of first.)
- **T2 — the pre-registered test.** Only reached if T0 and T1 pass.

**Minimal artifact.** A library, because 26 of 43 scripts currently load the corpus
independently and there is no `scripts/lib/`:

```
scripts/lib/loader.py       # the frozen §0.2 corpus loader, ONE copy, imported by all rounds
scripts/lib/power_gate.py   # unicity_distance(K, ...), recovery_curve(estimator, n, grid),
                            # control_separation(stat, controls, shape_matched=True),
                            # min_n_for_power(estimator, grid, target=0.80)
scripts/lib/nulls.py        # degree-preserving rewire, shape-matched null, permutation families
reports/power/<test>.json   # the T0/T1 report — REQUIRED ATTACHMENT before a prereg freezes
```

And one line added to `GRAPH_ENGINEERING_MASTER_PROMPT.md` §5:

> *No pre-registration may be frozen without an attached T0/T1 power report. A test whose
> T0 fails is not run — it is converted into a data-acquisition specification stating the
> minimum n and which stratum must grow.*

That last clause is the real prize. It turns every dead test into an entry on the boundary
theorem's shopping list. Round 10 already produced three such specs implicitly (Test C's
"more multi-filler frames, or allograph consolidation"; Test A's syllabary-strength pair
requirement of 4,619 pairs vs 2,637 available; Test B's admissible-values-vs-identifiable-
values gap). Those should be a machine-readable file, not prose buried in results sections.

**Metric.**
> **NOT-SCORED rate per round.** Baseline: **3/3 = 100%** (round 10). Target ≤ 1/3 by round
> 12, achieved by *not running* unscoreable tests rather than by loosening thresholds.
> Secondary: analyst-hours and script-lines spent per scored decision row; count of
> data-acquisition specs emitted per dead test (should be exactly 1, never 0).

**Kill criterion.** If T0/T1 cost approaches the cost of the test itself, delete the gate and
just run tests — the gate only earns its keep on tests that are expensive to write.
If two consecutive T0-passing tests still come back indeterminate for reasons power does not
predict, the gate is not the binding constraint and I am optimizing the wrong stage.

**Why this is rank 1:** it is the only move that changes the project's burn rate on its
actual failure mode, it requires no new evidence, and it is a refactor of code that already
exists inside the round-10 scripts. Highest ratio of leverage to novelty.

---

## Rank 2 (adopt now, cheap) — Move 3, bounded to a **reproducibility regression suite**

Full harness self-improvement is wrong for this project, and I want to be explicit about
why: **here the harness *is* the credibility.** The pre-registration template, the curation
gate, the null library and the held-out split are the only reasons anyone should believe a
word of this. An agent optimizing those is an agent optimizing its own grade. Move 3's rule
(a) — the evaluator is hash-pinned and untouchable — is not a safety nicety here, it is the
entire product.

But the *substrate* Move 3 needs, this project should build immediately, because it has value
on its own: **a pinned regression suite.** The numbers already exist and are scattered across
prose:

```
reports/regression_baseline.json      # pinned values + tolerances
scripts/regression_suite.py           # re-derives them; exits nonzero on drift
```

| Pinned check | Baseline | Tolerance |
|---|---|---|
| Kriger uniqueness (complete+unique view) | 0.989 | ±0.005 |
| arXiv:2604.17828 replication battery (N, tokens, types, Zipf, mean, hapax) | within 1% | ±1% |
| Conditional entropy, block-entropy-difference estimator | 3.324 | ±0.02 |
| Round-8 alphabet refutation | still refuted at pre-registered thresholds | boolean |
| Round-9 masked recovery / null / prior-only | 0.3806 / 0.2667 / 0.3571 | ±0.01 |
| Corpus census (working texts / tokens) | 3,593 / 12,643 | exact |
| Curation-gate `excluded` list membership | 10 items, verbatim | exact |

Run it as a background workflow on every commit that touches `scripts/` or `data/processed/`.
That is one machine, one cron, no swarm. *Then* — and only then — allow agent-proposed diffs
to a strictly bounded surface: `scripts/lib/nulls.py` and `scripts/lib/power_gate.py`, never
prereg documents, never `approved_findings.json`, never `held_out_test_set.csv`.

**Metric.** (a) suite green-rate and time-to-detect a silent numerical drift (inject one
deliberately to measure it); (b) tokens per round, since the suite lets a round start from
pinned numbers instead of re-deriving context; (c) count of harness diffs kept vs reverted.

**Kill criterion.** **Flakiness above roughly one false alarm per ten runs.** A flaky suite
trains everyone to ignore red, which is strictly worse than no suite. If it flakes, delete it
rather than "look into it." Also kill if a single agent-proposed diff to the bounded surface
ever produces a change in a *reported* number without a corresponding scored justification —
that is contamination, and the bounded surface was not bounded.

---

## Rank 3 (mostly NO) — Move 1, SETI@home: reject for computation, accept for evidence

**Reject:** parallel agents doing analysis on this corpus. N agents × 12,643 tokens = N
correlated claim-sets, a flooded curation gate, and a graph that grows nodes without gaining
information. The master prompt's own §3 rule already forbids it ("do NOT build a graph if a
table answers every query"); the same logic forbids a swarm when the corpus is closed. There
is no `wins/node-hour` to improve because there are no wins to be had from re-reading.

**Accept, narrowly:** the three genuinely *information-adding* task families are
embarrassingly parallel and each unit brings in evidence that does not currently exist:

| Parallel work | Units | Information added | Roadmap |
|---|---|---|---|
| Allograph consolidation over the sign-image sets (8,722 local photos, ivc2tyc, Im-417-150) | per sign type | collapses an inflated 633–651-type inventory → directly raises `n` per frame, which is the **named unlock** for Test C and the T7 re-run | item 2 |
| Museum digraphic sweep (Kish / Susa / Ur / Dilmun catalogs) | per catalog / per object | candidate bilinguals — the only thing that breaks the phonetic boundary theorem | item 7b |
| Triage of the 655 grammar-anomaly texts | per text, blind, differentiated readers | catalog errors vs genuinely different documents; cheapest route to E-share | item 5 |

For these, adopt the *ledger*, not the swarm:

```
data/derived/claims_ledger.jsonl
# {ts, agent, task_type, object_id, lease_expiry, verdict, evidence_path, negative:true|false}
# dedup key = (task_type, object_id).  NEGATIVE RESULTS MANDATORY.
```

One machine with background workflows is enough: leases stop two background runs from
re-reading the same 400 photos, and mandatory negatives stop round 12 from re-triaging what
round 11 already found empty. This is the 60-line version of AgentHub that actually earns
its keep, and note that it earns it as **bookkeeping**, not as coordination.

**Metric.** New **E-grade tokens per agent-hour** (the only currency that matters here);
allograph merger rate; candidate-bilingual objects inventoried per catalog-hour; ledger
duplicate-work rate.

**Kill criterion.** Allograph merger rate < 15% → the inventory was already clean, stop
(this is already the roadmap's pre-registered kill). Digraphic sweep: zero candidate objects
after ~20 catalogs → the boundary is real and this becomes a human-timescale letter-writing
task, not an agent task. Anomaly triage: if blind readers' inter-rater agreement is very
high, suspect differentiation failure (the master prompt's §4 warning) before celebrating.

---

## 5 · The metric problem: 38.1% vs 26.7% is the wrong headline

This is the most important paragraph in the memo, and it is a criticism of the *headline*,
not of the code — the code is honest and already computes what I am about to ask for.
`web/public/data/propagation_curves.json` reports the full baseline ladder. The project's
prose and `docs/ROADMAP_NEXT.md` ("+11 pts over null") promote the weakest comparator in it.

Reconstructed from `scripts/round9_knowledge_graph.py`: the seed set is **71 signs**
(fold sizes 15/14/14/14/14). So:

| Comparator | Accuracy | Note |
|---|---|---|
| Chance (7 roles) | 14.3% | |
| Degree-preserving null | **26.7%** | per-rep 0.225 / 0.295 / 0.280 |
| **Majority class ("everything is a NUMERAL")** | **29.6%** | **beats the null** — 21 of 71 seeds are numerals |
| Identity-kernel ablation | 32.5% | the naive "neighbors share roles" model |
| **Positional prior only** | **35.7%** | no graph at all |
| **Graph (masked recovery)** | **38.1% ± 13.5%** | |

Binomial SE at n=71, p=0.38 is **5.8 pp**. Therefore:

- Graph vs null: +11.4 pp ≈ **1.97σ**. Real but marginal — and the null is a *weaker
  baseline than predicting "NUMERAL" for every sign.*
- Graph vs positional-prior-only: **+2.4 pp ≈ 0.41σ**. In signs: **27.0 correct vs 25.3.
  The entire "the graph knows something" claim is 1.7 signs out of 71.**
- The 5 replicates × 5 folds are 25 numbers over **the same 71 items**. `n_eff = 71`, not 355.
  Reporting `±0.135` invites reading fold noise as sampling error.
- The seeds are not independent ground truth: 21 are numerals, and roughly 27 enter at
  w=0.6 from `approved_findings.json` and the frozen blocks. Masked recovery is therefore
  substantially a **self-consistency** measure of our own label set, not an accuracy measure
  against the language.
- Yield check: the auto-promotion loop promoted **3 signs** (G171, G460, G510) in round 1 and
  0 in round 2; the published honesty string reports **2** previously-unlabeled signs at
  p≥0.85 — against **498 role-unresolved signs.**
- Structural check: 964 of 1,332 edges are `NEXT` (614) + `CO-TEXT` (350), the two lowest
  `TYPE_MULT` types (0.4 / 0.2). `BOND` is 24 edges, `FORMULA` is 5. The graph is
  overwhelmingly made of its own weakest evidence.

**What to do about it (concrete, one afternoon):**

1. **Change the headline to the paired delta.** Same folds already run both arms, so pair
   them: report `mean(graph_fold − prior_only_fold)` with a bootstrap CI over the 71 seeds.
   Paired is far tighter than comparing two independent means and it is the honest test of
   "does topology add anything." Publish whatever it says, including if it straddles zero.
2. **Report per-role recovery.** If accuracy is carried by NUMERAL — 30% of the label set and
   the class with the strongest positional signature — say so on the page. Suspected, unproven,
   and cheap to check.
3. **Keep the null, demote it.** State the ladder as chance < null < majority < prior-only <
   graph, in that order, every time the number appears. Beating a rewired-topology null shows
   the message passing is not random; it does not show the graph knows more than sign position.
4. **Give the graph a metric it can actually win.** Its plausible value here is not role
   prediction at +1.7 signs; it is **context economy and contamination prevention** — the
   Graphify/llm-wiki framing. Instrument two numbers instead: *tokens per round* with the
   graph as retrieval substrate vs. re-reading source CSVs, and *gate violations caught*
   (attempts to re-seed a refuted item, blocked by provenance). Both are measurable this
   week, both are things the graph is genuinely good at, and neither requires the graph to
   be a decipherment engine.

The pattern to internalize: **when a system's headline metric is 0.4σ over the
no-system baseline, the system is not necessarily bad — but the metric is definitely
wrong, and you will keep making decisions on it until you change it.**

---

## 6 · Standing recommendation, one line each

1. Build `scripts/lib/{loader,power_gate,nulls}.py`; require a T0/T1 power report before any
   prereg freezes. **Attacks the 3/3 NOT-SCORED rate.**
2. Pin `reports/regression_baseline.json` + `scripts/regression_suite.py`; run it in a
   background workflow. **Cheap insurance; prerequisite for any bounded self-improvement.**
3. Ledger (not swarm) for allograph consolidation, digraphic sweep, anomaly triage.
   **The only three task families where an extra agent-hour adds bits.**
4. Re-headline the round-9 metric as a paired delta vs positional-prior-only, with per-role
   recovery, and give the graph a token-economy metric it can win.
5. Do not adopt: parallel analysis agents on the closed corpus; harness self-modification
   touching prereg docs, the gate, or the held-out set; any new statistic on the round-10
   strata (all three verdicts say the constraint is `n`, not cleverness).

*— end of simulated memo. Everything above in first person is synthetic. Score §4 on 2026-10-29.*
