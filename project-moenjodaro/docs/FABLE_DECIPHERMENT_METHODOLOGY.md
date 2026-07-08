# Using Fable Directly as a Decipherment Engine
## Methodology for the Harappan Script Project — v1.0 (2026-07-08)

This document answers one question: **how can a frontier reasoning model (Claude Fable 5) be
applied *directly* to an undeciphered script, rather than merely orchestrating classical
statistics?** It is the design contract for Phases 2–5.

---

## 1. What the model actually brings

Classical Indus computational work (Yadav/Vahia n-grams, Rao Markov models, Sproat's critiques)
treats signs as opaque integers. A reasoning model with vision changes the inventory of possible
operations:

| Capability | Classical methods | Fable |
|---|---|---|
| Sequence statistics | yes | yes (must replicate first, then interpret) |
| Sign **shape** semantics | no | yes — vision on seal photos + sign glyphs |
| Cross-script structural priors | hand-coded features | internalized: proto-cuneiform numeration, proto-Elamite account texts, Linear B ideograms, Egyptian determinatives, Luwian heraldic seals, Chinese oracle-bone rebus, Mayan decipherment history |
| Hypothesis generation | one per paper | hundreds, cheap, testable in-loop |
| Constraint propagation | rare | native: hold 50 sign-function constraints simultaneously and check global consistency |
| Rebus candidate evaluation | one language, one sign | systematic: sign shape → object → word in candidate substrate (Proto-Dravidian per DEDR, Munda, BMAC residue) → does the phonetic value produce sane readings elsewhere? |
| Reading seal images against catalogs | never done at scale | direct: catch digitization errors, damaged-sign misreads, direction mistakes |

The model is the **inference layer**, not the counting layer. Counting is done by scripts
(reproducible, exact); the model consumes distributions, adjacency structures, images, and
archaeological context, and produces *functional hypotheses with falsifiable predictions*.

## 2. Failure modes and controls (this section is load-bearing)

An LLM applied to a famous undeciphered script has four characteristic failure modes.
Every protocol below is built around them.

**F1 — Hallucinated readings.** The model can produce a fluent "translation" of anything.
*Control:* no reading is ever admitted from fluency. Every sign-function claim must cite a
distributional signature (position stats, co-occurrence, motif conditioning) that a script can
recompute, and must survive the held-out set (15%, quarantined before hypothesis formation).

**F2 — Literature contamination.** Fable has read Parpola, Mahadevan, Farmer–Sproat–Witzel,
Rao, Yajnadevam, Kriger. A "discovery" may be memory. *Control:* every finding is tagged
REPLICATION (known result reproduced), CONFIRMATION (known hypothesis newly supported by our
corpus), or NOVEL (not in literature — must name the nearest prior work and state the delta).
The write-up defends the tag.

**F3 — Confirmation bias toward charismatic hypotheses.** fish=mīn is 60 years old and still
unproven. *Control:* the rebus stress test (§4.P5) is run as *falsification*: the hypothesis
must make wrong predictions somewhere in the corpus for us to even trust the test's power;
where it fails is reported with the same prominence as where it works.

**F4 — Over-reading a tiny corpus.** ~5k inscriptions, mean length 4.4 — many patterns arise
by chance. *Control:* permutation nulls (1,000 shuffles) for every statistic; report percentile
against null, not raw value. Multiple-comparison discipline (Benjamini–Hochberg on the sign-level
χ² sweep). Nothing with n<5 gets an individual claim.

## 3. The central strategic judgment

With no bilingual text, no proper names anchored by external record, and 4–5-sign average
length, a **full phonetic decipherment is not on the table with public evidence** — anyone
claiming otherwise is over-fitting (this includes published "complete decipherments" in every
direction: Sanskrit, Dravidian, and others). What *is* achievable, and would be genuine progress:

1. **Functional decipherment** — a validated grammar of what each frequent sign *does*
   (quantifier, commodity/logogram, title/office marker, terminal formula, issuer mark),
   even without phonetic values. Proto-Elamite is ~"read" this way today.
2. **Closure of the numeral-metrology subsystem** — numerals are confirmed; binary weights are
   confirmed; if stroke counts correlate with commodity signs or weight-grade contexts, we get
   the first *semantically grounded* sign readings in the script's history.
3. **Decisive hypothesis discrimination** — driving the A/B/C/D posterior far from uniform with
   pre-registered discriminators (Kriger K1–K5 + our own).

The project's honest ceiling is: *"we can tell you what kind of system this is, how its
grammar works, and what a tractable subsystem means — with quantified confidence."*

## 4. Protocols (P1–P8)

**P1. Statistics before semantics.** Replicate published baselines (Zipf −1.49, cond. entropy
3.23 bits, mean length 4.4, hapax ~33%) on OUR merged corpus before any interpretation. If we
can't reproduce them, our dataset is wrong, and everything downstream is void.

**P2. Vision cross-examination.** Sample inscriptions with images; Fable reads the seal *blind*
(sequence not shown), then compares with catalog. Output: per-artifact agreement score, a
disagreement ledger, and a corrected-reading candidate list. This has never been done at scale
and is pure added value — even 5% catalog error materially changes bigram statistics.

**P3. Distributional sign classification.** From positional χ², PMI graph communities, motif
conditioning and site conditioning, assign each frequent sign to a functional class
(INITIAL/MEDIAL/TERMINAL × content/operator × motif-linked/site-linked). Only *after* the class
is fixed by numbers does Fable interpret what the class means, using cross-script analogy as
prior, never as proof.

**P4. The metrology bridge (highest expected value).** Join three confirmed subsystems:
stroke numerals ⟂ binary weight ratios ⟂ object types. Test concrete hypotheses: are stroke
counts distributed like quantities (heaped at 1–4, thin tail) or like an index set (uniform)?
Do specific signs co-vary with stroke magnitude (commodity hypothesis)? Does any sign behave
like a "unit marker" appearing iff strokes present? Each is a clean statistical test.

**P5. Rebus falsification harness.** For fish=mīn and 5 other pictographically transparent
signs: fix the phonetic value, propagate through every inscription containing the sign, and
check whether the resulting partial readings correlate with *anything* external (motif, site,
object type) better than permuted assignments. Report likelihood ratios, not vibes.

**P6. Generative adversarial reading.** For each hypothesis A–D, have Fable *write the
generator* (a probabilistic grammar that would produce corpora under that hypothesis), fit its
few parameters, generate 1,000 synthetic corpora, and score which generator's statistic vector
(K1–K5 + entropy profile + repeat structure) sits closest to the real corpus. This extends
arXiv:2604.17828's synthetic-baseline method from 2 baselines to 4 *fitted* ones and is our
main quantitative engine for the hypothesis scorecard.

**P7. Constraint-satisfaction decipherment.** Maintain an explicit constraint ledger
(e.g. "sign 342 terminal in 87% of occurrences", "signs X,Y never co-occur", "doublet pairs
substitute only in slot 2"). Any proposed reading system must satisfy the whole ledger.
Fable's job is to search reading-system space under these constraints and report where the
space is empty (that itself is a result: e.g. "no single-language phonetic system satisfies
the non-repetition + uniqueness constraints simultaneously").

**P8. Adversarial multi-agent verification.** Every finding that will be published passes
through independent Fable instances prompted to *refute* it (fresh context, no investment in
the claim), with majority-refutation killing the claim. Run via the Workflow harness.
This is the direct analog of peer review inside the machine.

## 5. Practical harness notes

- Corpus into context: the merged corpus (~5k rows) fits in one context as CSV for holistic
  pattern passes; sign-level deep dives get per-sign dossiers (all attestations + stats + images).
- Vision: batch seal images through the Read tool (local) at native resolution; one artifact
  per reasoning block; record structured JSON per artifact (signs seen, order, confidence,
  motif, strokes).
- Structured outputs: all agent findings return JSON against fixed schemas → machine-checkable,
  diffable, and feed the website directly.
- Held-out protocol: split ONCE (seeded RNG, stratified by site & object type), stored at
  `data/processed/held_out_test_set.csv`, never opened until Phase 4 step 5. The split script
  refuses to re-run if the file exists.
- Confidence tiers: VERIFIED (survived held-out + adversarial review) / SUPPORTED (statistics
  significant, not yet held-out-tested) / HYPOTHESIS (coherent, untested) / EXPERIMENTAL
  (exploratory, may be wrong). Every public claim carries exactly one tier.

## 6. Order of battle

1. Corpus build (running) → 2. Baseline replication (P1) → 3. Vision pass (P2) →
4. Structure battery (P3, feeds P7 ledger) → 5. Metrology bridge (P4) →
6. Rebus falsification (P5) → 7. Generative scorecard (P6) → 8. Synthesis under constraint
ledger (P7) → 9. Adversarial verification (P8) → 10. Held-out judgment → 11. Publish.
