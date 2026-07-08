# Panel Review — Methodological Skeptic (Farmer–Sproat–Witzel School)
**Reviewer persona:** FSW-school skeptic ("The Collapse of the Indus-Script Thesis," EJVS 2004). Target: the round-2 apparatus (intent classes + A13 slot-induced glosses + prose "translations").
**Date:** 2026-07-08
**Files reviewed:** `decipherments/translations_round2.md`, `decipherments/ASSUMPTIONS.md`, `decipherments/round2_stats.json`, `decipherments/round2_induced_lexicon.csv`, `decipherments/round2_intents.csv`, `scripts/decipher_round2.py`, `scripts/generate_decipherments.py`, `reports/decipherment_analysis.md`, `reports/structural_analysis.md`, `reports/experimental_methods.md`, `data/derived/sequence_stats/rebus_stress_test.json`.
**What I re-ran:** the round-2 induction pipeline (exact replica of `decipher_round2.py` step 3) and a 200-permutation identity-shuffle control (seed 20260708). My replica reproduces the project's own outputs exactly: 99 induced glosses (HEADER? 44, MODIF? 24, CLOSER? 17, GOOD? 14), coverage 0.784 → 0.883 (+9.9 pts), 930 full-coverage texts of length ≥ 4 (round 1: 567). All numbers below are from that verified reproduction.

---

## 0. Summary verdict

The **verified core is real and, ironically, largely FSW-compatible** — it describes a formulaic, numerical, non-phonetic recording system, and the project's own scorecard assigns only 0.15 to full linguistic writing. The **round-2 layer, however, is roughly 60–100% packaging**:

1. The intent classes are deterministic Boolean restatements of round-1 categories; the intent census is a partition, not a discovery.
2. The claim that intent classification drove the coverage gain is **contradicted by the project's own code**: the intent labels are computed and then *discarded* inside the induction loop.
3. A majority of the A13 coverage gain (+5.3 of +9.9 points) is **inflation by construction**: my permutation control shows 64% of the gloss count and 53% of the coverage gain survive complete destruction of sign–slot association.
4. The semantic labels (GOOD?, OFFICE, GATE, RECEIVED/DUE) carry **zero bits of information beyond the positional statistics they rename**, and several showcase "translations" rest almost entirely on confidence-≤45 guesses.
5. Specific factual over-claims exist and are quantified below (the "exclusively" gate claim is false by a factor of 3).

None of this destroys the verified structural core. All of it should force a rewrite of `translations_round2.md`.

---

## 1. Circularity audit: the intent classes

### 1.1 Every intent is a deterministic function of round-1 categories

From `decipher_round2.py` (`intent()`, lines 44–68):

| Intent (census incl. ~) | Defining rule | Underlying structure | Information added |
|---|---|---|---|
| RECEIPT_PURE (22) | all tokens ∈ NUM∪JAR, jar-final, len ≥ 3 | A3 numerals + jar terminal (VERIFIED) | none — relabel |
| GATE_FORMULA (20) | G017 ∧ (G575 ∨ G585) ∧ jar-final | template from rebus-test §post_fish | template real; label "GATE" not (see §3) |
| TABLET_RECORD (207) | last token = G400 | terminal enrichment + H4 (round 1) | none — relabel |
| ALLOTMENT (46) | last ∈ {G617, G615} | terminal enrichment | none — relabel |
| LEDGER_MULTI (89) | ≥ 2 [NUM][NOUN] bigrams | 5:1 construction (VERIFIED) | none — relabel |
| ENTITLEMENT (236) | HEAD-initial ∧ has-qty ∧ OPER-final | funnel + A8 (VERIFIED structure, EXPERIMENTAL semantics) | none — conjunction of relabels |
| ENTITLEMENT_NO_QTY (108) | HEAD-initial ∧ OPER-final | same | none |
| RECEIPT (322) | has-qty ∧ jar-final | same | none |
| EMBLEM_SHORT (710) | len ≤ 3 ∧ no qty ∧ no OPER | residual | none — residual class |
| CLOSED_RECORD (746) | ends in any OPER | wastebasket | none — wastebasket |
| UNCLASSIFIED (1,087) | none of the above | — | — |

**Quantified:** contentful intents cover 1,050 of 3,593 texts (29.2%). UNCLASSIFIED (30.3%) + EMBLEM_SHORT (19.8%) + CLOSED_RECORD (20.8%) = **70.9% of the corpus sits in residual or wastebasket classes**. The census in `translations_round2.md` silently merges the family-propagated `~` texts into headline numbers (RECEIPT "322" = 311 rule-fired + 11 trigram-vote; ENTITLEMENT "344" = 208+28+93+15 across two classes; GATE_FORMULA "20" = 17 + 3 propagated; **LEDGER_MULTI "89" is 48% propagated** — 43 of 89). The `~` provenance must be reported everywhere.

### 1.2 The smoking gun: intent labels are dead code in the induction

`decipher_round2.py` step 3 builds slot keys as `f"{it}|{f}"` (intent | feature) — and then, in the gloss loop:

```python
_, f = k.split("|")
feats[f] += v          # intent half of the key is DISCARDED
```

The features are re-aggregated **across** intents before thresholding. The intent classification therefore contributes *nothing* to the induced lexicon, and since `LEX2 = LEX ∪ induced` is a per-token lookup, nothing to round-2 coverage either. I verified this empirically: an induction run with intents stripped entirely produces the **identical 99 glosses and identical 0.883 coverage**.

Consequently, the headline claim in `translations_round2.md` §"What round 2 changed" #1 —

> "**Intent-first reading works**: classifying document *type* before glossing raised coverage +10 points and made 363 more long texts fully readable."

— is **false as stated and refutable from the project's own source code**. The +9.9 points come entirely from positional-slot thresholding; intent classification raised coverage by exactly 0.0 points. This sentence must be retracted or the code must be changed to actually condition on intent (and then re-validated).

### 1.3 Where the circularity is NOT

To be precise about what survives: the *features* the classifier reads (terminal operators, numeral presence, header-initial position) are held-out VERIFIED. The partition itself is real structure. Circularity enters only when the partition is (a) presented as a round-2 *finding* ("intent census"), (b) credited with coverage gains it did not produce, or (c) dressed in administrative semantics ("entitlement", "allotment") that were assumed, not derived. The 136 family-propagated texts are the one place intents make a non-definitional claim (a text sharing a trigram with ≥ 3 receipts "is a receipt") — but propagated texts by construction *lack* the defining features, so this claim is currently untested extrapolation.

**Test that would make intents informative** (currently absent): show that intent class predicts an out-of-definition variable — object type, motif, find-site, or the identity of *medial* signs — beyond what the defining features alone predict. Note H4 (comb = tablets, 7.6×) is the only such result, it covers one class, and it is a round-1 finding.

---

## 2. A13 slot-induced glosses: coverage inflation quantified

### 2.1 The mechanism

For each un-lexiconed sign with n ≥ 5 (158 candidates), compute its modal positional feature; if the modal share crosses a threshold (0.4 for after_qty / before_jar / preterminal; 0.5 for initial / final), assign a gloss **whose entire content is the name of that feature**: after_qty → `GOOD?`, initial → `HEADER?`, before_jar/preterminal → `MODIF?`, final → `CLOSER?`. 99 of 158 pass (62.7%). Every token of a glossed sign — **including the 37.8% of its tokens (426 of 1,129) that occur outside the licensing slot** — is then counted as "read". Fourteen signs are glossed from a modal share below 0.5 (e.g., G832 → GOOD? at share 0.40, meaning 60% of its occurrences do *not* follow a quantity).

### 2.2 Permutation control — run, not just proposed

**Null model (Variant A):** shuffle the identities of the 2,508 un-lexiconed tokens (19.5% of 12,841 decomposed tokens; 533 types) across the corpus-wide multiset of un-lexiconed token *positions*. Lexicon tokens stay frozen; text lengths, slot structure, and the unread-type frequency spectrum are all preserved; every genuine sign–slot association is destroyed. Rerun the induction verbatim. N = 200, seed 20260708.

| Metric | Observed | Null mean ± sd | Null max | Verdict |
|---|---|---|---|---|
| Induced glosses | 99 | 63.7 ± 5.4 | 82 | **64% of gloss count arises from thresholding noise alone** |
| Mean-coverage gain | +9.91 pts | +5.26 ± 0.58 | +7.56 | **53% of the headline gain is inflation by construction** |
| Tokens covered by induced glosses | 1,129 | 557 ± 62 | 808 | half the new "read" tokens appear under the null |
| Full-coverage texts (len ≥ 4) | 930 (base 567) | 705 ± 20 | 786 | 38% of the 363 "newly fully readable" texts arise under the null |
| p(null gain ≥ observed) | — | **0.005** (0/200) | — | observed is 8.0 sd above null |

**Interpretation, stated carefully.** The observed gain is significantly above the null (p = 0.005), so the induction does detect *real positional consistency* — but that consistency is precisely the entropy funnel that was already VERIFIED in Phase 3. The A13 step rediscovers the funnel sign-by-sign and books it as reading progress. The honest coverage claim is the **excess over null: ≈ +4.6 points, not +9.9**, and even the excess licenses only the statement "this sign is positionally regular", never "this sign means GOOD".

**Invariance theorem (semantic content = 0 bits).** The induction output is a deterministic function of each sign's slot-feature histogram. Any transformation of the corpus that preserves those histograms — including arbitrary relabeling of which actual sign carries which histogram — produces a byte-identical induced lexicon. The glosses therefore encode nothing beyond position. `GOOD?[G832]` is not a reading of G832; it is the string "modal slot = after_qty, share 0.40" wearing a costume.

Composition check on the 930 full-coverage texts: 363 (39%) contain ≥ 1 A13 placeholder; A13 tokens are 8.9% and A10 ("WEAK" tier) tokens another 8.2% of their tokens — i.e., **17.1% of the tokens in the project's best-covered texts are glossed at the two lowest evidence tiers.**

### 2.3 Pre-registered permutation-control specification (for the project to run)

```text
PERMUTATION CONTROL FOR A13 SLOT-INDUCTION  (pre-register before running)

INPUT
  corpus  : working set, Sign_System==G, decomposed (DC-1), reading order
            (exactly the df["_d"] of decipher_round2.py)
  LEX     : round-1 lexicon (generate_decipherments.LEX), frozen
  induce(): decipher_round2.py step 3, verbatim (n>=5; thresholds
            after_qty>=0.4, initial>=0.5, before_jar|preterminal>=0.4, final>=0.5)

DEFINE
  UNREAD_POS = [(t,i) for each text t, position i where token not in LEX]
  UNREAD_TOK = multiset of tokens at UNREAD_POS          # 2,508 tokens, 533 types
  metrics(seqs, induced):
      G  = |induced|                                     # induced gloss count
      Ct = mean over texts of per-text coverage with LEX ∪ induced
      Tk = # tokens covered only by induced glosses
      F4 = # texts len>=4 with coverage == 1.0

OBSERVED
  run induce() on real corpus -> (G_obs=99, gain_obs=+0.0991, Tk_obs=1129, F4_obs=930)

NULL (Variant A — corpus-wide identity shuffle; the primary control)
  for r in 1..1000:
      perm = random_shuffle(UNREAD_TOK)                  # fixed seed list, published
      seqs_r = corpus with UNREAD_POS re-filled by perm  # LEX tokens untouched
      run induce() on seqs_r; record metrics
  p = (1 + #{r : gain_r >= gain_obs}) / 1001

Variant B (stricter; secondary)
  shuffle unread tokens only WITHIN each text (preserves every text's unread
  composition and length; destroys only cross-text positional consistency).
  Expect null gain HIGHER than Variant A; the observed excess over Variant B
  is the only defensible "new information" figure.

Variant C (label-content demonstration; zero-cost)
  keep the corpus fixed; randomly permute the gloss STRINGS among the 99
  passing signs (a GOOD? sign gets HEADER?, etc.). Coverage, full-coverage
  counts, and every table in round2_stats.json are UNCHANGED by construction.
  This proves the coverage metric is blind to gloss content, i.e. the labels
  do no explanatory work in any reported statistic.

DECISION RULE (pre-registered, no post-hoc adjustment)
  if gain_obs <= P95(null gains):        A13 coverage claim is VOID; retract.
  if gain_obs  > P95(null gains):        report honest gain = gain_obs - mean(null)
                                         and rename all glosses to slot tags
                                         (POST-NUM / INIT / PRE-TERM / FINAL),
                                         because the control cannot and does not
                                         test semantic labels (see Variant C).
  Additionally report, per label class, the null pass-rate at each n bin
  (n=5-9, 10-19, 20+): small-n glosses are expected to be dominated by noise.

REFERENCE RESULT (this review, N=200, seed 20260708, Variant A):
  null glosses 63.7±5.4 (max 82); null gain +0.0526±0.0058 (max +0.0756);
  null induced-tokens 557±62; null F4 705±20; p(gain>=obs)=0.005.
```

---

## 3. Semantic label triage: content-free relabels vs genuine constraints

**Content-free relabels** (the statistic is real; the word is decoration):

| Label | Actual content | Verdict |
|---|---|---|
| `GOOD?[G*]` (14 signs) | "follows a numeral in ≥ 40% of tokens" | rename POST-NUM; "good/commodity" unsupported |
| `HEADER?[G*]` (44) | "text-initial ≥ 50%" | rename INIT; adds nothing to the funnel |
| `MODIF?[G*]` (24) | "pre-jar or preterminal ≥ 40%" | rename PRE-TERM |
| `CLOSER?[G*]` (17) | "text-final ≥ 50%" | rename FINAL |
| `OFFICE-*` (A8, 13 signs) | initial-enriched 8× (VERIFIED) — but the issuer/office reading **failed H3 site-exclusivity** (`experimental_methods.md` §4) | "office" imports a bureaucracy that was assumed; honest label: "recurrent initial sign, category unknown" |
| `GATE-MARK` (G575, conf 35) | iconographic guess; G575 occurs in **61 texts, only 12 with G017** — the "gate" overwhelmingly occurs without its alleged "fee" | strike "gate/checkpoint" |
| `STANDARD` (G590, A10 conf 35) | "community placement only" per ASSUMPTIONS; yet it carries prose weight in 4 showcase translations | strike from prose |
| `WHISK-BEARER`, `DIGNITARY` (A9) | iconography only | strike from prose |
| `RECEIVED/DUE`, `ISSUED?`, `ALLOTMENT?` (A6) | terminal position VERIFIED; the *semantics* are proto-cuneiform analogies, EXPERIMENTAL by the project's own manifest | acceptable only with the "?" and only as analogy |

**Genuine constraints** (endorse as structure): jar = 25.1% of terminals (held-out); crescent→jar 20:1; numeral→fish 5:1 (51:10 held-out); register chaining; the entropy funnel; comb/tablet genre split 7.6×; the [G017][G575/G585][JAR] template itself (21 adjacent instances).

**A checked factual over-claim.** `translations_round2.md` §2: "The stacked-7 **exclusively** in this construction (never [7][FISH])". The never-[7][FISH] half is true (0 attested vs 8.09 expected — a good result). The "exclusively" half is **false by a factor of 3**: G017 occurs in **51 texts; only 17 match the gate rule**. G017's right neighbours: G585 (11), G740 directly (10), G575 (10), text-final (5), G390 (4), others (11). A "fee" that attaches directly to the jar 10 times without any "gate" is not a gate fee; it is a sign that likes the pre-terminal zone — which the funnel already predicted.

---

## 4. Round-2 "translations": strike list

**Strike entirely:**

1. **LIPI:1971.1 (Kish), §5 "International document."** Five of eight tokens are conf ≤ 45 glosses (RAKE-GOOD?(dbl) 30, DOUBLE-LENS-GOOD? 35, (link) 30, STANDARD 35, CLOSED? 45). The prose "Indus-grammar commercial document that traveled to Mesopotamia" adds nothing testable to the 90-year-old fact that Indus seals occur in Mesopotamian contexts (already conceded in `decipherment_analysis.md` §7). This is the round-2 item most likely to be quoted by journalists and least supported by evidence.
2. **§2 gate semantics** — "a *fee, standard measure, or tariff unit* tied to a gate/checkpoint operation": three alternative meanings offered at once is an admission that none is constrained; plus the false "exclusively" claim (17/51). Keep the template, strike the customs house.
3. **LIPI:99.1 (§3)** — "*whisk-bearer's allotment, [under the] standard*": every content word is A9/A6/A10 at conf ≤ 45.
4. **§6 "by authority" double-jar close** (G760, conf 45, gloss RECEIVED-BY-AUTHORITY? — the gloss name presupposes the conclusion) and every "twenty(?)"/"PAIRED-TEN?" rendering: A4 says the value 10 is UNPROVEN; A5 additive composition is EXPERIMENTAL at n = 20 vs 14. The "~24 base units" arithmetic in LIPI:228.1 (§1) stacks two unproven assumptions and should not appear even with a tilde.

**Demote to structure-only statements:**

5. **LIPI:3150.1 (§3)** — "a five-entry account with two responsible parties": the [SIGN][2][SIGN][2]... alternation is real and interesting; "account" and "responsible parties" are free. Render as: "alternating noun-quantity pairs, 11 signs, funnel-conformant."
6. **§7 "issued" reading of G520** and the claim that arrow-terminal texts "systematically carry container/measure vocabulary" — no count, no baseline, no test is cited in round 2. Quantify (G520-final texts vs jar-final texts, container-sign rate, with a permutation null) or strike.

**Keep (the defensible round-2 material):**

7. **§4 composite closing block**: `G255 G435 G690 G740` as a mass-produced detached formula (18 identical tablets) that also terminates long seal texts at three sites (LIPI:1073.1 Harappa, LIPI:1885.1 Kalibangan). This is a genuine, checkable distributional discovery about modularity — and note it is equally at home in a non-linguistic emblem/formula system, which is why I can endorse it.
8. **LIPI:228.1 as "a numeric record closed by the jar terminal"** — minus the arithmetic.

---

## 5. Steel-man: what I concede is real progress beyond FSW 2004

1. **The reading-order correction.** Storing visual order and analyzing it as reading order flips positional grammar; the G740 test is decisive; published results on both sides (including Kriger's "position 1") are affected. This is a real correctness gate for the field.
2. **Pre-registered held-out validation, opened once, 7/7 claims passed.** No computational Indus study I know of — pro-script or anti-script — has imposed this discipline on itself. The 5:1 (51:10 held-out) and 20:1 constructions, the funnel z-scores (+2.7 / −12.5), the 25.1% jar terminal, and the 51% modal "2" are corpus facts any future theory must accommodate.
3. **The rebus stress test is exactly what FSW demanded in 2004 and Parpola never supplied.** [7][FISH]: 0 attested vs 8.09 expected (p = 0.00027); fish profile 4.6× closer to counted-commodity than to name-like header; G090 "servant-of-god-name" construction: 0 observed vs 10.5 expected (p = 2.7e-05). The project ran the test with power (the 6-fish signal shows the harness could detect success) and published the failure. Likewise H3 (office site-exclusivity) reported NEGATIVE, and the K1 re-audit *corrected an allied result* (uniqueness is sub-null, weakening the ID-code argument the project itself leans toward). This is adversarial self-testing, and I acknowledge it.
4. **Long repeated formulae** (73 five-grams, 32 six-grams across unique texts) force a qualification of our "no long formulae" claim — though I note frozen formulae are precisely what non-linguistic administrative/emblematic systems produce.
5. **The bottom line concession:** the project's verified core — numerals, denominations, rigid closes, no required phonetics, extreme brevity, 95% non-repetition — describes a *recording system, not demonstrated writing*, and the project says so itself (P(full writing) = 0.15; "not decidable from internal evidence" is the correct epistemic stance). My dispute is not with the verified core; it is with round-2's costume department.

---

## 6. Required actions, in order

1. Run the permutation control (spec §2.3) at N = 1000, pre-registered; restate the A13 coverage claim as excess-over-null (≈ +4.6 pts).
2. Retract or rewrite `translations_round2.md` claim #1 ("intent-first reading … raised coverage +10 points") — contradicted by `decipher_round2.py` (intent key discarded at `_, f = k.split("|")`). Either make the induction actually intent-conditional and re-validate, or stop crediting intents.
3. Rename A13 glosses to slot tags (POST-NUM / INIT / PRE-TERM / FINAL); reserve "GOOD?/HEADER?" wording for signs with out-of-slot corroboration.
4. Correct the "exclusively" gate claim; publish the G017 context census (51 texts; 17 gate-rule; right-neighbour table).
5. Report two coverage numbers everywhere: VERIFIED/SUPPORTED-tier coverage, and any-gloss coverage. A "fully read" text whose tokens are 17% A10+A13 placeholders is not fully read.
6. Mark family-propagated (~) counts in every census table; LEDGER_MULTI is 48% propagated.
7. Add one out-of-definition prediction test per intent class (object type / motif / site / medial content, conditional on defining features).
8. Strike the Kish "translation" (§4 item 1 above) before anyone quotes it.

*— FSW-school panel reviewer*
