# MASTER SETUP DOC v2 — Graph-Engineered Autonomous Research System
### Paste-in `program.md` for any new project · 2026-07-09
*v2 = v1 + the ROL improvement survey (docs/ROL_improvement_survey.md, ~60 sources) + the hostile paradigm audit (docs/paradigm_limitations.md) + two live rounds of graph-autoresearch calibration. v1 remains at GRAPH_ENGINEERING_MASTER_PROMPT.md. Fill `{{…}}`, delete unused modules.*

---

## ⚠ THE FIVE RULES — printed first because every one was learned by failing it
1. **Compute the bits before you build the loop.** Derive the metric's noise floor (binomial SE at your n) and the unicity/power requirement BEFORE any iteration; a keep-threshold below the noise floor is a random-walk ratchet. Score every kept change on a **confirmation fold family the loop has never touched** — side-constraint nulls are not a substitute (ours passed an overfit that plain held-out folds caught).
2. **Never score a system against labels its own curation gate authored.** If gate-admitted findings become eval seeds, the gate certifies itself. Keep an eval slice whose provenance is independent of the gate, and give the gate an **ejection path** exercised at least once (an un-ejectable whitelist is a bias amplifier).
3. **Agreement is worth nothing unless the EVIDENCE differs.** N personas of one model over shared inputs ≈ 2 effective judges (measured n_eff 2.18/9). Differentiate evidence sets, not just roles; on a closed corpus, stop parallelizing once no new evidence can be imported. Prefer one hostile auditor with strike authority over consensus voting (debate ≯ self-consistency; self-refine unverified degrades — 64.5% of self-errors survive self-checking).
4. **Every deliverable must be reproducible from tracked state by a runtime the project owns.** No session-scoped tooling on the critical path (our web server died with a temp folder). Commit artifacts BEFORE evaluating them; ledgers append-only; configs versioned, never overwritten in place. Telemetry (tokens, calls, wall-clock, retries) is recorded per round or the budget clause is a dead letter.
5. **Count, every round, whether a DOMAIN claim survived audit — tooling metrics cannot see the difference between progress and its substitute.** Our honest ratio: 3 of 10 rounds advanced the domain (two of those by refutation); 59% of code produced no standing domain claim. Keep a two-column round ledger: `domain_claims_survived | tooling_only`. If the right column wins three rounds straight, stop building and go get data.

## 0 · Objective & verification
Project: **{{one testable sentence}}**. Verified by: **{{metric + direction + noise floor at current n}}**. No metric → build the harness first. Declare the **data ceiling** up front: what question is this corpus/dataset provably too small to answer (state it as a theorem with unlock conditions)?

## 1 · Surfaces, gates, and reversibility
- Protected: {{eval scripts, gold/held-out sets (opened once, pre-registered), raw sources}}. Mutable: {{pipeline, prompts, ontology, site}}.
- **Curation gate** `approved_findings.json`: whitelist WITH weights + excluded list WITH reasons + **ejection protocol** (who/what can void an entry; log ejections).
- **Power gate (mandatory, from round 10):** a pre-registered test that fails its power/design gate is NOT RUN — it is converted to a machine-readable **data-acquisition spec** (min n, which stratum must grow). NOT-SCORED is a publishable outcome; thresholds are never loosened to make a test scoreable.

## 2 · The ratchet loop (calibrated form)
As v1, plus: keep-threshold ≥ 2× metric noise floor; every candidate re-scored on untouched confirmation folds; side-constraints (null-gap etc.) are additional, never sufficient; per-fold vectors persisted so paired tests remain computable; dead knobs (mutations provably score-identical) pruned from the operator menu; ledger closes each session with a CONFIRMATION record.

## 3 · Memory planes
As v1 (artifact plane, typed KG with 4 write-invariants, wiki/backlinks, commit-DAG lineage) plus: **graph refresh artery** — one idempotent command rebuilding graph/wiki/derived views from the gate + layers, printing a diff; run after every gate change (a voided finding must propagate to every downstream artifact the same day — capstone docs included).

## 4 · Orchestration
As v1 (cheapest structure that fits; pipeline default) plus routing economics: **cheap model proposes, expensive model verifies; escalate on disagreement, never on self-reported confidence.** Prompt caching on; batch where latency allows. Panels: assign disjoint evidence slices; report effective independence, not agent counts.

## 5 · Evaluation plane
As v1 (pre-registration on controls; E/C/I tagging; hostile audits applied in place) plus ROL modules to adopt when relevant:
- **Regression harness first** (mutation-tested evals over every pipeline output; CI-style) — the prerequisite multiplier for all other levers.
- **Masked-restoration metric** (Aeneas/Ithaca pattern): a held-out-scoreable capability measure that requires no semantic commitments; must beat the strongest structural null, not zero.
- **Prompt/pipeline optimizers** (GEPA/MIPROv2-class) only AFTER the regression harness exists — gold-set contamination is the known failure.
- **EIG-ranked experiment selection**: rank the roadmap by expected information gain computed from data statistics, not from model-stated confidence.
- **Entity resolution** (allograph/alias merging): blocking → matching → **reversible** merges with per-merge evidence; false merges contaminate every traversal (our P1 blob spanned 7 roles from one hub before round 10 caught it).

## 6 · Budgets & telemetry
Declare max calls/sub-agents/concurrency/wall-clock/tokens/retries/graph-writes + min evidence to finalize. **Record actuals per round** in `telemetry.jsonl`. On exhaustion: best artifact + unresolved issues + reason. Never hide partial failure behind fluency.

## 7 · Reporting & cadence
Traceability contract as v1 (objective→plan→artifact→source→graph path→evaluator→bounded run). Each round = pre-register → power-gate → run → keep-or-kill → audit if synthesis → gate update → **refresh artery** → two-column round ledger → commit+push. Retraction banners on superseded files; corrections propagate to capstones the same day.

## 8 · Stop conditions
{{K}} rounds without a surviving domain claim → stop iterating, acquire data. Data-ceiling theorem triggered → publish the boundary + acquisition specs. Any proposal that reaches for the evaluator → instant stop; the sandbox failed, not the proposal.

---
### Module picker (from the ROL top-10, by expected gain here)
1. Regression harness + mutation-tested evals · 2. ER-grade alias/allograph consolidation · 3. Masked-restoration metric · 4. Cheap→expensive promotion routing · 5. EIG experiment ranking · 6. Prompt optimizers (gated) · 7. Evidence-differentiated panels · 8. Failure-ledger swarm coordination · 9. Power-ladder design gates · 10. Harness-under-ratchet with hash-pinned holdouts.

### v2.1 AMENDMENTS (2026-07-30, from the implementation loop itself)
- **A. Expect metrics to fall when contamination is removed — budget for it.** Decontamination dropped our masked recovery 38.1→35.8 and fully-translated 1384→1359. A metric that only ever rises is being gamed; put "honest drops applied" in every round report.
- **B. Enforce exclusions at GENERATION, not post-hoc scan.** Banned semantics leaked through two generators (translator, atlas) that predated the gate. Every artifact generator imports the gate and strips at write time; the scan is the backstop, not the mechanism.
- **C. The stop condition must be machine-printed, not remembered.** Ours triggered only because the round ledger computes it. Wire stop conditions into the ledger generator.
- **D. Self-analysis is a deliverable** (docs/SELF_ANALYSIS.md pattern): the operator writes their own flaw list in first person, separate from agent audits — the failure modes the operator caused are invisible to panels the operator designed.
- **E. Numbers cited from memory are hearsay.** Any figure not re-derived by a script in the current round is marked (unverified) in prose. Two of ours didn't reproduce.

### One-line credo
**From implicit state to explicit state, from volatile memory to durable memory, from estimation to evidence — and from tooling progress to domain progress, counted honestly.**

---

## IMPLEMENTATION STATUS — Project Moenjodaro (2026-07-09)
*Checklist of v2 mandates against the live repo. DONE = implemented and exercised; QUEUED = specified but not yet built.*

| v2 mandate | Status | Evidence |
|---|---|---|
| **Graph refresh artery** (§3): one idempotent command rebuilds graph/wiki/derived views from the gate + layers, prints a diff; run after every gate change | **DONE** | `scripts/graph_refresh.py` — run after the PARADIGM ejection; propagated the voided class partition to `web/public/data/knowledge_graph.json` (`ejected_relations: ["PARADIGM"]`, 0 paradigm-class nodes, 54 pairwise PARA links), `decipherments/wiki/*`, atlas, and rule translations in the same session |
| **Regression harness first** (§5): mutation-tested evals over pipeline outputs, CI-style | **DONE** | `scripts/regression_suite.py` + committed baseline `reports/regression_baseline.json` |
| **Telemetry** (§6): actuals per round in `telemetry.jsonl`; budget clause live | **DONE** | `telemetry.jsonl` at project root — per-round records backfilled from `RESEARCH_LOG.md`/`logs/` with explicit nulls where no accounting existed (per `docs/paradigm_limitations.md` §5.3); forward rounds record actuals |
| **Ratchet fixes** (§2): keep-threshold ≥ 2× noise floor; untouched confirmation folds; per-fold vectors persisted; dead knobs pruned; CONFIRMATION record per session | **DONE** | `scripts/graph_ratchet.py` (calibrated form) + `decipherments/graph_ratchet_ledger.jsonl`; round-10 re-scoring exercised the ejection path (first curation ejection: PARADIGM voided per Test C, `reports/round10/C_dual_membership.json`) |
| **Repo-owned runtime** (Rule 4): no session-scoped tooling on the critical path; deliverables reproducible from tracked state | **DONE** | `scripts/serve.ps1` (tracked) — fetches repo-local Node v20.19.4 into gitignored `tools/`, `npm ci` from tracked lockfile, rebuilds `web/.next` when stale or `-Rebuild`, kills stale server, serves port 8420, health-checks to 200; verified idempotent |
| **Eval-seed independence** (Rule 2): eval slice whose provenance is independent of the curation gate — gate-admitted findings must not be the eval seeds | **QUEUED** | Defect documented at `docs/paradigm_limitations.md` §1.4 (seed-set overfit mechanism; P1 blob = 25 of 71 eval seeds) and §4.4 (gate as bias amplifier). Spec pointer: `docs/vc_induction_spec.md` holdout design + a gate-independent seed slice to be drawn from source-corpus provenance (ICIT/Mahadevan concordance labels never routed through `approved_findings.json`) |
| **EIG-ranked experiment selection** (§5): roadmap ranked by expected information gain computed from data statistics, not model-stated confidence | **QUEUED** | Candidate list exists (`docs/ROADMAP_NEXT.md`, `docs/ROL_improvement_survey.md` top-10); EIG computation over corpus statistics not yet implemented |

*Status date: first serve.ps1 run completed and verified (/, /network, /appendix all 200; network view serves the pairwise-PARA graph with the class partition ejected).*
