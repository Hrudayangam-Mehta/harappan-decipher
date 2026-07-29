# Phonotactic Predictions

## Falsifiable signatures for ALPHABET / CV-SYLLABARY / LOGOGRAPHIC readings of the non-numeral frequent core, conditional on a Dravidian-type substrate

**Project Moenjodaro · 2026-07-29 · Pre-registration.**
Author role: Dravidian phonotactics (Krishnamurti, *The Dravidian Languages*, 2003; Proto-Dravidian
reconstruction and DEDR-era comparative grammar).
Tier: **HYPOTHESIS** (predictions) + **EXPERIMENTAL** (calibration instrument). Nothing in this
document asserts a decipherment, a sound value, or a reading. It fixes *thresholds in advance* so
that the hypothesis simulation's decision table cites numbers that were committed to before the
verdict, not after.

Reproduce every number below with:

```
.venv/Scripts/python.exe scripts/phonotactic_calibration.py     # seed 20260729
```

---

## 0. Scope, and what this document is *not* allowed to touch

Fixed by prior project work and treated here as given (not re-litigated):

| Fact | Tier | Used here as |
|---|---|---|
| Reading order = reverse of stored visual order (except `L/R` rows) | [V] | all sequences read in reading order |
| 3,593 working texts, `Sign_System=G` | [V] | the test corpus |
| 651 sign types (650 after the `toks()` filter) | [V] | inventory ceiling |
| 67-sign non-numeral core covers 80% of tokens | [V] | **the object under test** |
| Numerals `G001–G007, G031–G041, G013–G019, G055/G056` + crescents `G890–G909, G798` | [V] | **excluded from every phonographic test** |
| ~95% within-text non-repetition | [V] | a discriminator, quantified in §6 row 12 |
| Terminal concord tracks the preceding class (z=27 vs 12) | [V] | a discriminator, §6 rows 13–14 |
| fish = star refuted | [V] | no rebus anchor is assumed anywhere below |

The corpus **cannot** be a pure 26–40 letter alphabet: 651 types settles that. The live question,
and the only one this document addresses, is whether the **non-numeral frequent core behaves
phonographically** — as an alphabet's letter set, or as a syllabary's syllabogram set — or
**logographically**. All three hypotheses below are stated as claims about the *core*, with a
logographic/ideographic periphery permitted in every case (Linear B itself is syllabary + logograms
+ numerals; that mixture is not evidence against a syllabary).

**Conditional.** Every prediction is conditional on the substrate being Dravidian-type. If the
substrate is Munda, Elamo-Dravidian, or a BMAC-area isolate, the vowel count, the initial-cluster
ban, and the enunciative-vowel prediction change, and the bands below must be re-derived. This
conditionality is the document's principal limitation and is repeated in §9.

---

## 1. What a Dravidian-type substrate forces

These are the constraints from which every quantitative prediction is derived. Each is stated so
that a script can encode it, and each is labelled by how firmly Krishnamurti's reconstruction
supports it.

| ID | Constraint | Firmness | Consequence for a written corpus |
|---|---|---|---|
| **D1** | 5 vowel qualities × phonemic length = **10 vowels**; 18 consonants in Proto-Dravidian | firm | an alphabet has ~28 graphemes; a length-neutralising CV syllabary has 5 vowel columns |
| **D2** | Root canon **(C)V(C)**, plus CVCC and CVCV; roots are monosyllabic or disyllabic | firm | mean word length is short — see D6 |
| **D3** | **No word-initial clusters**, ever | firm | in an alphabet, no two consonant-letters may open a text |
| **D4** | **Word-initial consonant inventory is restricted**: no initial liquids (*l, *ḷ, *r, *ṟ), no initial *ẓ, no initial retroflex or alveolar nasal (*ṇ, *ṉ) | firm | only ~11 of 18 consonants + vowels may begin a word → **the admissible-initial set is ~39% of the alphabet** |
| **D5** | **Word-final = vowel or a single sonorant**; the **enunciative -u** is pervasive | firm | one final grapheme (or one syllabogram column) dominates the terminal slot |
| **D6** | Exclusively **suffixing agglutination**, rigid morpheme order root → derivational → number → case | firm | mean word ≈ 1 root + 0–3 suffixes ≈ 5.5 phonemes ≈ 2.5 open syllables |
| **D7** | **Geminates are structural, not incidental**: -kk-, -tt-, -ṭṭ-, -cc-, -pp- carry morphology (dative *-kku*, oblique *-attu*, causative/transitive gemination) | firm | in an alphabet, adjacent-identical graphemes are **common**, not rare |
| **D8** | Medial clusters restricted to geminates and homorganic nasal+stop | firm | in an alphabet, the CC-adjacency inventory is small and heavily repeated |

**D4 and D7 are the two constraints most people forget, and they are the two sharpest tests
available on a corpus this small.** They are cheap to compute and neither depends on any assumed
sound value.

---

## 2. The calibration instrument

Predictions stated as "high" or "low" are unfalsifiable. So every band below was calibrated by
generating a Proto-Dravidian-type language **once** (600 Zipf-weighted roots under D1–D2/D4,
18 suffixes in Dravidian order under D6, enunciative -u under D5) and then rendering the *same*
language under three writing systems, each matched text-for-text to the real Harappan length
distribution:

| Generator | Inventory realised | signs / word | mean signs / text | mean words / text |
|---|---|---|---|---|
| **ALPHABET** — 10 V + 18 C graphemes | **28** | 5.54 | 6.59 | 1.19 |
| **SYLLABARY** — Linear-B-like CV: length neutralised, C-series merged to ~11, codas unwritten | **55** | 2.47 | 4.57 | 1.85 |
| **LOGO** — one sign per morpheme (root or suffix) | **584** | 2.08 | 4.27 | 2.05 |
| *REAL (all signs)* | *650* | — | *3.52* | — |

Two columns are reported for the real corpus throughout: `REAL` (all signs) and **`REAL_NONUM`**
(numerals and crescents stripped). **`REAL_NONUM` is the column the decision table must read**,
because the numeral subsystem is verified and is excluded from phonographic candidacy.

**Honesty about the instrument.** These are synthetic corpora from one parameterisation. Absolute
values shift if the lexicon size, suffix inventory, or C-series merger changes. What is robust is
the **sign and magnitude of the contrast between the three encodings**, because those follow from
D1–D8 rather than from parameter choices. Where a band is parameter-sensitive, it is flagged
*(sensitive)* and the simulation should widen it rather than treat it as sharp.

**Note on the mean-length figure.** `THE_DECIPHERMENT.md` quotes mean 4.4 signs (primaries, master
corpus). The working `Sign_System=G` set in reading order, after the `toks()` filter used by
`generate_decipherments.py`, gives 3.52. Both are correct for their filter; the calibration uses
3.52 because it matches the token stream every test below runs on.

---

## 3. Hypothesis A — the core is an ALPHABET (letters)

*Claim: the 67 non-numeral core signs, or a subset, are segmental graphemes; the 584-sign
periphery is logographic, damaged, allographic, or non-linguistic.*

| ID | Prediction | Calibrated expectation | Derivation |
|---|---|---|---|
| **A1** | **Vowel share** of core tokens ≈ 40–46% | **0.445** | D1; 10 vowel letters carry ~45% of a Dravidian phoneme stream |
| **A2** | Sukhotin's induced vowel class is **small**: `\|V\|` = 5–12 types | **10** | there are only 10 vowels; this is the hardest constraint in the hypothesis |
| **A3** | **Sukhotin J** (fraction of adjacent pairs crossing the induced partition) ≥ **0.78** | **0.795** | D3+D8: CV/VC alternation is 79.5% of all adjacencies in the synthetic alphabet |
| **A4** | z(J) against a **positional-preserving** null ≫ 60 | **94–107** | — |
| **A5** | Induced V-set is **near-perfectly stable** under bootstrap: mass-Jaccard ≥ 0.95 | **1.000** | vowels are frequent; the peel-off order is deterministic |
| **A6** | **CC adjacency ≤ 0.15, VV adjacency ≤ 0.10**, CV/VC ≈ 0.80 | CC **0.126**, VV **0.080**, CV/VC **0.795** | D3, D8 |
| **A7** | **Adjacent-identical (geminate) rate 3.5–5%** of adjacent pairs | **0.0421** | **D7** — this is the single sharpest alphabet test |
| **A8** | **Admissible-initial set ≈ 39% of the inventory**; **~7 graphemes cover 80% of text-initial positions** | ratio **0.39**, cover80 **7** | **D4** — the initial slot of a Dravidian alphabet is severely restricted |
| **A9** | Terminal slot dominated by one grapheme (enunciative -u): **top-1 final ≈ 0.30–0.40**, **~6 graphemes cover 80% of finals** | top1 **0.347**, cover80 **6** | D5 |
| **A10** | Rank-10 grapheme carries ~3% of tokens (a 28-letter inventory has no rare frequent-core members) | **0.032** | flat letter distribution |
| **A11** | Implied semantics: mean text = **0.64 words**; the 630 one-sign texts (17.5% of corpus) are **single letters** | 3.52 signs ÷ 5.54 signs/word | D2+D6 |

**A11 is a reductio and should be stated as such in the decision table.** Under an alphabetic
reading of the core, the *median* Harappan inscription (3 signs) is shorter than a single
Proto-Dravidian word, and 39% of the corpus (texts of ≤2 signs) consists of one- and two-letter
fragments. There is no attested writing culture in which the modal inscription is one letter.
An alphabet hypothesis must therefore additionally claim that short texts are abbreviations or
monograms — which is a *different* hypothesis, and it must then predict that long texts (n≥8,
172 of them) show A1–A9 while short texts do not. **That split is itself testable and should be
run**: compute A1/A3/A7/A8 on the n≥8 subset separately.

**A-hypothesis dies if:** `|V| > 15` (A2), **or** J < 0.72 (A3), **or** geminate rate < 1.5%
(A7), **or** admissible-initial ratio > 0.55 (A8). Any *one* of these is sufficient. A7 and A8
are independent of Sukhotin and independent of each other.

---

## 4. Hypothesis B — the core is a CV SYLLABARY (Linear-B-like)

*Claim: the 67 non-numeral core signs are open-syllable signs (Cᵢ+Vⱼ plus bare V), with the
periphery holding logograms, commodity determinatives and numerals — exactly the Linear B
architecture.*

### 4.1 The inventory argument — and it is a real one

This hypothesis has one genuinely strong prior, and it should be stated at full strength before
the falsifiers:

> Proto-Dravidian has **5 vowel qualities**. Linear B neutralises vowel length and merges
> consonant series (voiced/voiceless, l/r) down to 12–13 rows. Applying the same neutralisations
> to the 18 Proto-Dravidian consonants — collapsing dental/alveolar/retroflex, collapsing the
> liquid set (*l, *ḷ, *r, *ṟ, *ẓ), collapsing the nasal series — yields **12–16 consonant rows**.
>
> Predicted core inventory = 5 × (12…16) + 5 bare-vowel signs = **65–85 signs.**
>
> **The observed non-numeral core is 67.** It sits squarely inside the band, near its lower edge.

This is the strongest single quantitative fact in favour of any phonographic hypothesis in this
project, it is derived from Dravidian phonology rather than fitted, and the decision table must
carry it. My own synthetic Linear-B-like renderer, run at 11 merged C-series, realised **55**
signs — the band is real and 67 is inside it.

But inventory size alone is weak evidence: a mid-sized logographic core of trade commodities,
offices and operators also lands at 40–90. Inventory size must therefore be scored as **one
supporting prior, not as a verdict**, and the discriminating work is done by B2–B9.

### 4.2 Predictions

| ID | Prediction | Calibrated expectation | Derivation |
|---|---|---|---|
| **B1** | Core inventory **40–90** signs (numerals excluded) | 55 synthetic; **band 65–85** from D1 | §4.1 |
| **B2** | **NO letter-level V/C alternation.** Sukhotin J ≈ **0.58–0.66**; `\|V\|` induced is large and meaningless (≈ 0.4 × inventory) | J **0.615**, `\|V\|` **22**, Vmass **0.544** | every sign is CV; there is no segmental alternation to find |
| **B3** | z(J) vs positional null is **moderate (15–35), not extreme** | **26–28** | residual structure from word-boundary effects only |
| **B4** | Induced V-set is **unstable**: bootstrap mass-Jaccard **0.5–0.9** | **0.650** (min 0.329) | the partition is arbitrary, so it wanders |
| **B5** | **A small closed set of word-final signs**: **10–20 signs cover 80% of word-final positions**, top-1 final 0.15–0.25 | cover80 **14**, top1 **0.168** *(sensitive to suffix-inventory size)* | **D5+D6** — the terminal syllabogram set is the phonetic image of the closed suffix set |
| **B6** | **The enunciative-vowel signature**: the frequent terminal signs should form **one large substitution clique of size ≈ #C-rows (12–16)** whose members are **pairwise row-disjoint** — i.e. the terminal set is *one vowel column* (the /u/ column), not one paradigm | — | **D5**: word-final Cu with C varying |
| **B7** | **Vowel-echo / rook's-graph structure**: the frame-substitution graph is a Cartesian product K_row □ K_col. Each sign lies in **exactly 2** maximal cliques (its consonant row and its vowel column); any two cliques intersect in **≤ 1** sign; clique sizes cluster at ~5 (columns) and ~13 (rows) | ideal: cliq/node = 2.00, frac_int≤1 = 1.00 | the defining algebra of a CV syllabary |
| **B8** | **Geminate rate is LOW even though geminates are frequent in the language**: 1.5–2.5% | **0.0221** | D7 written as CV: *-kku* → `ku`, one sign — gemination is largely invisible. **Therefore a low geminate rate does NOT refute a syllabary** |
| **B9** | Admissible-initial set is **large** (~0.70–0.80 of inventory); ~18 signs cover 80% of initials | ratio **0.73**, cover80 **18** | D4 constrains the consonant, but every C-row still has 5 V-columns and any of them may open a word |
| **B10** | Implied semantics: mean text = **1.4 words**; one-sign texts are **single syllables** | 3.52 ÷ 2.47 | D6 |
| **B11** | Terminal-class signs per text should appear **~1.4 times** (one per word) — distribution over {0,1,2,3+} ≈ {.04, .19, .22, .55} | measured | word boundaries are invisible, so every word contributes a terminal syllabogram *inside* the text |

**B6 and B7 are the load-bearing predictions, because they are the only ones that separate a
syllabary from a morphographic paradigm system.** Both the project's verified terminal concord and
the Round-7 Kober-grid classes are equally compatible with (i) a vowel column and (ii) a
suffix-logogram class. The discriminator is **dual membership**:

> **The operational test.** Take the 35+ signs bound by the 6 paradigm classes
> (`round7_kober_grid.py`, 54 linked pairs vs 9 chance, z=12.5). Ask: does each sign belong to
> **exactly one** class, or to **two cross-cutting** classes?
> - **exactly one** → the classes are morphological/functional paradigms → **logographic**;
> - **two, and the two partitions are near-orthogonal (|class_i ∩ class_j| ≤ 1 for all i≠j, and
>   the class sizes bifurcate into a ~5 group and a ~13 group)** → the classes are the rows and
>   columns of a syllabic grid → **syllabary**.
>
> This is a re-analysis of data the project already has, and it costs one script.

**B-hypothesis dies if:** J > 0.75 (that would be alphabet territory, B2), **or** the frequent
terminal signs do **not** form a coherent substitution clique (B6), **or** the paradigm classes
resolve to single-membership partitions with no orthogonal second factor (B7), **or** the core
inventory is shown to exceed ~110 once allographs are split (B1).

**B-hypothesis is NOT refuted by:** a low geminate rate (B8), a diffuse initial slot (B9),
absence of Sukhotin signal (B2 predicts its absence), or the presence of numerals and commodity
logograms in the same texts (Linear B does exactly this).

---

## 5. Hypothesis C — LOGOGRAPHIC / MORPHOGRAPHIC core

*Claim: core signs stand for morphemes, words, commodity classes, offices and operators — with
or without an underlying spoken language being systematically encoded.*

| ID | Prediction | Calibrated expectation | Derivation |
|---|---|---|---|
| **C1** | Core inventory unbounded above; full inventory ≫ 200, with a long hapax tail | 584 synthetic, hapax 11.3% | one sign per morpheme |
| **C2** | **Neither** alternation pattern. Sukhotin J ≈ **0.52–0.61**, the lowest of the three | **0.543** (core) | no phonological alternation exists to be found |
| **C3** | z(J) vs positional null **< 15** | **4.5** | — |
| **C4** | **Class induction is unstable across restarts** — this is the hypothesis's own signature. Bootstrap mass-Jaccard on the induced partition sits **below** the alphabet's near-1.0 and shows no privileged solution | **0.853** | the partition tracks frequency, not phonology |
| **C5** | Word-final set is the **suffix/operator inventory**: 10–20 signs cover 80% of finals, top-1 ≈ 0.17 | cover80 **15**, top1 **0.169** | D6 as morphographic writing |
| **C6** | Admissible-initial set is **very large** (~0.83 of inventory); ~135 signs cover 80% of initials | ratio **0.83**, cover80 **135** | any content morpheme may open a text |
| **C7** | Geminate rate **low** (1.5–2.5%) — repeated morphemes only | **0.0225** | D7 invisible in morphographic writing |
| **C8** | Implied semantics: mean text = **1.7 words / 3.5 morphemes**; one-sign texts are **single words** — the only encoding under which a one-sign inscription is meaningful | 3.52 ÷ 2.08 | — |
| **C9** | Frame-substitution graph shows **single-membership** clusters: cliq/node ≈ 1.6, no orthogonal second factor | **1.64**, frac_nodes_le2 **1.00** | contrast with B7 |

**Important caveat on C4, and it cuts against the framing in the brief.** "Class induction unstable
across restarts" is a *weaker* discriminator than it sounds. My synthetic logographic corpus gave
bootstrap stability **0.853** — *higher* than my synthetic syllabary's **0.650**. Instability is
driven by inventory size and frequency flatness, not by logography as such. **The simulation must
not use instability as a positive test for logography.** Use C2/C3/C6/C9 instead, and treat
stability as descriptive only.

---

## 6. The decision table

All statistics on **reading-order** sequences. Column `REAL_NONUM` = numerals and crescents
stripped; that is the column to score. "core" = signs with n≥20 (98 signs all-in, 80 non-numeral);
where the brief's 67-sign 80%-coverage core is the more natural restriction it is noted.
`—` means the hypothesis makes no commitment.

| # | Statistic | ALPHABET | SYLLABARY | LOGO | REAL | REAL_NONUM | Discriminates |
|---|---|---|---|---|---|---|---|
| 1 | Core inventory (80% coverage, numerals out) | 26–40 | **40–90** (D1 band 65–85) | >120 | — | **67** | A vs B/C |
| 2 | **Sukhotin J**, core | **≥0.78** | 0.58–0.66 | 0.52–0.61 | 0.669 | **0.667** | **A vs B/C** |
| 3 | `\|V\|` induced, core | **5–12** | ~0.4×inv | ~0.2×inv | 36 | **32** | **A vs B/C** |
| 4 | Vowel mass | **0.38–0.46** | ~0.53 | ~0.55 | 0.490 | 0.513 | weak |
| 5 | z(J) vs positional null | **>60** | 15–35 | <15 | 24.8 | **19.4** | **non-diagnostic alone — see §8.1** |
| 6 | V-set bootstrap stability | **≥0.95** | 0.5–0.9 | 0.7–0.9 | 0.818 | 0.755 | **non-diagnostic — see §5 C4** |
| 7 | Signs per word (implied) | 5.54 | 2.47 | 2.08 | — | — | context for 8 |
| 8 | **Implied words per mean text (3.52 signs)** | **0.64** | 1.43 | 1.69 | — | — | **A reductio** |
| 9 | Admissible-initial ratio (initial types / inventory) | **≈0.39** | ≈0.73 | ≈0.83 | 0.70 | **0.74** | **A vs B/C (D4)** |
| 10 | Initial slot cover80 | **7** | 18 | 135 | 111 | **109** | A vs B/C |
| 11 | Final slot cover80 (full inventory) | **6** | 14 | 15 | 66 | **62** | **all three vs observed — see §8.2** |
| 11b | Final slot cover80 (restricted to the 67 non-numeral core) | 6 | 14 | 15 | — | **13 / 22–25 — definition-dependent, see §8.7** | B/C plausible, A not |
| 12 | Top-1 final share | **0.347** | 0.168 | 0.169 | 0.250 | 0.264 / **0.352** (core) | weak |
| 13 | **Adjacent-identical (geminate) rate** | **0.035–0.046** | 0.020–0.025 | 0.020–0.025 | 0.0051 | **0.0039** | **kills A (D7)** |
| 14 | **Within-text repetition, obs / iid-null** | 0.80–0.90 | 0.80–0.90 | 0.85–0.90 | 0.34 | **0.27** | **strains ALL THREE — see §8.3** |
| 15 | Terminal-class signs per text {0,1,2,3+} | {.00,.00,.15,.84} | {.04,.19,.22,.55} | {.04,.21,.28,.47} | {.24,.35,.26,.15} | **{.25,.41,.23,.11}** | **kills A; strains B** |
| 16 | Terminal-zone order antisymmetry | 0.458 | 0.345 | 0.229 | 0.631 | **0.671** | **see §8.4** |
| 17 | Rank-10 sign token share | 0.032 | 0.034 | — | 0.0165 | — | weak, adverse to A/B |
| 18 | Substitution-graph cliques per node | ~2 (2.56 obs) | **2.00 ideal** (2.11 obs) | ~1.6 (1.64 obs) | 2.50 | **1.93** | **underpowered — §8.5** |
| 19 | Multi-filler frames available | 500 | 1236 | 1346 | 899 | **671** | power, not evidence |

### Scoring rule (pre-registered)

**Alphabet** requires rows 2, 3, 9, 13 to pass *jointly*. Rows 13 (geminates) and 9
(admissible-initial ratio) are independent of Sukhotin and of each other; failing either is fatal.

**Syllabary** requires row 1 to pass (it does) **and** row 11b to fall in 10–20 — which is
**definition-dependent and must not be scored as a single number**: 13 (pass) under the harness's
own ≥3-core-sign restriction, 22–25 (fail) unrestricted. See **§8.7**; the simulation must report
both legs. **and** the B6/B7 dual-membership test in §4.2 to succeed. Rows 2, 3, 5, 6, 13 are
*predicted* to look unremarkable and cannot count in its favour or against it.

**Logographic** is the residual: it wins by rows 2/3/9 failing the alphabet and B6/B7 failing the
syllabary, plus row 8 (only encoding under which the 630 one-sign texts are meaningful) and
row 15 (one terminal per text, not one per word).

**No hypothesis may be declared on rows 5, 6, or 16 alone.** They are calibrated here precisely to
be excluded.

---

## 7. What the Dholavira signboard predicts under each hypothesis

**The object.** The corpus's match for the Dholavira gate signboard is a **9-sign** `MISC` record
from Dholavira, `R/L`, attested in two independent digitisations. It is the only Dholavira record
in the corpus that is both non-seal and 9+ signs with a repeated sign, so the identification is
near-certain but is **not** independently verified here — the simulation should treat the
identification itself as an assumption and say so:

- `IWDB:144` reading order: **G820 G611 G388 G820 G850 G480 G001 G821 G798**
- `LIPI:144.1` reading order: **G820 G611 G388 G820 G850 G645 G031 G821 G798**

The two sources agree on 7 of 9 positions and disagree at positions 6 and 7
(`G480/G645`, `G001/G031` — and note `G001` vs `G031` is a short-stroke/long-stroke numeral
register disagreement, not a semantic one). The published figure for the signboard is **10 signs**;
our corpus records 9. **The simulation must state which count it uses and must not silently treat
the 9-sign record as the complete monument.**

**The repeated sign is `G820`** at reading positions **1 and 4**. Its corpus profile:

| | value |
|---|---|
| tokens | 208 (rank **10** of 650; 1.65% of the token stream) |
| positional | **70% text-initial**, 18% medial, 10% final, 1% solo |
| initial bias | 2.52× base rate (2.21× in the non-numeral stream) |
| dominant follower | `G002` (85/208 = 41%) — **not** its follower at either board position |
| texts anywhere in the corpus containing `G820` twice | **5** |
| project gloss | `OFFICE-WHEEL`, assumption A8, emblem/issuer class |

**Two of the nine board signs are in the verified numeral inventory** — `G001` (or `G031`) and
`G798` (crescent). This is a hard constraint on every reading below.

### Under ALPHABET

- The board is 9–10 letters = **1.6–1.8 Dravidian words**. A monumental gate inscription of one
  or two words (a name, a title) is culturally plausible; length alone does not discriminate.
- **Predicted:** 4 of 9 signs (40–46%) fall in the induced vowel class; **≥6 of the 8 adjacent
  pairs** cross the V/C partition (J=0.795 → 6.4 expected); **no VV or CC run longer than 2**;
  the initial sign is an admissible D4 onset; the final sign is a vowel or sonorant (D5).
- **Predicted about the repeat:** a repeated letter in 9 positions is *expected*, not remarkable
  (P(repeat) ≥ 0.76 for a uniform 28-letter alphabet; higher with realistic skew). **The repeat
  carries no information under this hypothesis.** But the repeated letter should be a *frequent*
  one: rank-10 in a 28-letter Dravidian alphabet carries ~3.2% of tokens. `G820` carries 1.65%.
  *Adverse, weakly.*
- **Fatal difficulty:** positions 7 and 9 are numeral-inventory signs. Under an alphabetic reading
  the board would have to spell a word containing two graphemes that the verified numeral analysis
  assigns to the counting subsystem. The only escape is to declare the board a *mixed* text — at
  which point it is no longer a word, and the alphabet hypothesis has lost its best exhibit.
- **Falsifier:** if fewer than 3 or more than 5 board signs land in the induced V class, or if
  ≤4 of 8 adjacencies cross the partition, the alphabetic reading of the board fails.

### Under CV SYLLABARY

- 9 syllabograms ÷ 2.47 signs/word = **~3.6 words**. A gate board reading as a 3–4 word phrase
  (title + place, or office + patronymic) is exactly what Linear B–style monumental usage predicts.
  **This is the hypothesis under which the board's length is most natural.**
- **Predicted:** **3–4 of the 9 signs belong to the closed terminal set** (B5's 10–20 sign group),
  spaced 2–3 apart, marking the invisible word boundaries; the last sign must be one of them.
  *Measured:* on the 66-sign terminal-class list, board members are `G820, G820, G001, G798` — the
  board's final sign `G798` **is** terminal-class, and the spacing (positions 1, 4, 7, 9) is
  consistent with word ends at 3 / 6 / 9. **This prediction currently passes and the simulation
  should say so.** It is weakened by the terminal class being 66 signs wide rather than the
  predicted 10–20.
- **Predicted about the repeat:** P(repeat) = 0.42 at 9 signs and 0.49 at 10 drawing *uniformly*
  from a 70-sign syllabary; drawing from the **observed** 67-core frequency distribution the same
  probabilities are **0.74 and 0.81** — skew does not merely "raise both", it raises them to near
  the alphabet's level. **A repeat in a 9-sign text is therefore uninformative under B as well as
  under A**, and only logography (§below) makes it diagnostic. The two tokens must belong to
  *different words*, hence must show
  **different right-neighbours** — *measured:* `G820→G611` and `G820→G850`, and neither is `G820`'s
  dominant successor `G002` (41%). **Passes.**
- **Predicted (sharp):** the two `G820` tokens, being the same syllable in two different words,
  should have **no** systematic relationship to the sign 3 positions later. If instead positions
  1–3 and 4–6 turn out to be structurally parallel (same class in each slot), that is block
  repetition, not syllabic recurrence, and it kills the syllabic reading of this object.
- Numerals on the board are **not** a problem: Linear B tablets combine syllabograms, logograms and
  numerals routinely.
- **Falsifier:** if the board's final sign were *not* in the closed terminal set, or if 0–1 of 9
  signs were terminal-class, the syllabary reading of the board fails.

### Under LOGOGRAPHIC

- 9 morphemes ≈ **4–5 words**: a full formulaic statement, or — the specific prediction —
  **two concatenated records**.
- **The repeat is the diagnostic, and only here.** Corpus-wide, only **3.8%** of texts repeat any
  sign, and only **5 texts in 3,593** contain `G820` twice. Under logography a within-text repeat
  is a *structural* event: the sign is an operator (numeral, classifier, separator) or a **block
  header**. `G820` is 70% text-initial and glossed `OFFICE-WHEEL` (emblem class, A8).
- **Predicted parse**, directly from the project's verified grammar
  `RECORD := EMBLEM? BODY CLOSE? ( ‖ RECORD )*`:

  ```
  ‖ G820  G611 G388            ‖ G820  G850 G480 G001  G821 G798 ‖
    EMBLEM ─ BODY                 EMBLEM ─ BODY ─ QTY ─ ─ CLOSE?
  ```

  i.e. the board is a **two-block public display**, each block headed by the same office emblem —
  a gate placard naming one authority over two entries, not one sentence.
- **Three checkable sub-predictions of that parse:**
  1. Block 2 contains a **quantity** — `G001`/`G031` is a verified numeral. **Passes.**
  2. The board **ends** in a denomination/closing sign rather than a content sign — `G798` is a
     crescent-denomination sign. **Passes.**
  3. Neither `G820` is followed by its dominant partner `G002`; a *bonded* emblem `[G820 G002]`
     would indicate the emblem is being used as a fixed unit, whereas a *bare* `G820` at a block
     head indicates the header function. **Both are bare. Passes.**
- **Independent corroboration, not fitted to the board.** The block-header reading makes a
  prediction *away* from Dholavira: if `G820` heads blocks, then other long texts containing it
  repeatedly should show it at **regularly spaced, non-final** positions. There are only 5 texts in
  3,593 with `G820` twice or more, and the longest is
  **`LIPI:3084.1`** (Mohenjo-daro, `SEAL:S`, 10 signs, reading order):

  ```
  G820 G140 | G820 G812 | G820 G001 G415 G220 G740 G679
   ^1         ^3          ^5
  ```

  `G820` occurs **three** times, at positions **1, 3, 5** — evenly spaced, all non-final, each
  followed by a different sign, and the text closes with `G740` (the dominant CLOSE sign) after a
  numeral `G001`. This is the block-header pattern replicated at a different site, on a different
  object type, in a text that is *the published signboard's own length* (10 signs). It was not used
  to construct the parse above.

  **F11 was then run, and the spacing does *not* reach significance — reported here as a negative
  result.** Conditioning on a 10-sign text containing three `G820` tokens, the probability that they
  fall in an arithmetic progression is **0.167** under a uniform null and **0.141** under a null
  weighted by `G820`'s observed 70%-initial profile; requiring all three non-final gives 0.133 /
  0.138. Only the *exact* pattern `(1,3,5)` is rare (0.008 / 0.029), and testing an exact pattern
  chosen after seeing it is illegitimate. **So the even spacing is decoration, not evidence.** What
  survives is the weaker but still real observation that all three tokens are non-final and
  differently-followed, in one of only 5 repeat-bearing texts in 3,593 — consistent with the header
  reading, insufficient to support it alone. **The board parse therefore continues to rest on
  `G820`'s 70%-initial profile over 208 independent tokens (F9), not on this text.**
- **Falsifier (the strong one):** if the doubled sign in the board were **not** positionally biased
  toward initial position, and **not** a member of the emblem/operator class, the two-block reading
  collapses and logography loses its explanation for the repeat. `G820`'s 70%-initial profile is
  what makes this survivable — and that profile was established before this document, on 208
  independent tokens, so it is not fitted to the board.

### Board summary for the decision table

| | ALPHABET | SYLLABARY | LOGOGRAPHIC |
|---|---|---|---|
| board = | 1.6–1.8 words | ~3.6 words | 2 records / 4–5 words |
| repeat of `G820` is | uninformative (expected) | uninformative (expected) | **diagnostic: block header** |
| numerals at positions 7, 9 | **contradiction** | fine (Linear B mixture) | **predicted** (QUANTITY, denomination) |
| final `G798` | must be V or sonorant | must be terminal-class ✓ | must be CLOSE/denomination ✓ |
| currently | strained | consistent, untested on B6/B7 | consistent, three sub-predictions pass |

---

## 8. Where the corpus cannot decide, and why

These are stated so that the simulation does not over-read its own outputs.

**8.1 Sukhotin z is not a hypothesis test on this corpus.** The Harappan corpus has strong
positional grammar (emblem-initial, close-final). That alone manufactures apparent alternation.
My synthetic **logographic** corpus — which contains no phonology whatsoever — scores z = 4.5 to
13.2 against a within-text shuffle null, and the real corpus scores z = 19.4. A significant z
therefore proves only that sign order is non-random, which is already known. **Use the value of
J (row 2) and the size of the induced V class (row 3), both against the positional-preserving
null, and never the z alone.**

**8.2 The final slot is more diffuse than *any* linguistic encoding predicts.** cover80 = 62 signs
observed vs 6 / 14 / 15 predicted. The resolution is almost certainly the project's own finding
that "open records (no CLOSE) exist and read as running entries" — roughly 71% of texts end in a
non-numeral core sign and only ~35% of *those* end in `G740`. *(Both figures are on the **REAL**
base of 3,593 texts: 0.711 of texts end in a 67-core sign, and `G740` is 0.352 of those. On the
NONUM base the same quantities are 0.793 and 0.332 — the simulation must state which base it uses,
because the two differ by 8 points.)* **The correct protocol is to run row 11 on the subset of texts
that end in a CLOSE-class sign, not on the whole corpus**, and to report both. Row 11b is the fairer
figure and is a clear fail for A either way — but its value for B/C swings with the restriction, so
see §8.7 before scoring it.

**8.3 Non-repetition strains all three linguistic hypotheses equally, and this is the most
important single number in the table.** Against a length-matched iid-unigram null, observed
within-text repetition is **0.27** of expectation. All three synthetic language corpora sit at
**0.84–0.87** — natural language written any way you like repeats signs at nearly the chance rate
for its inventory. The Harappan corpus actively *suppresses* repetition by a factor of ~3–4.
That is the signature of a **slot-filling instrument** (a form whose fields take distinct values:
one emblem, one quantity, one commodity, one close), not of running text in any script type.
This does not by itself select among A/B/C — it argues against *all three* being a straightforward
rendering of connected language, and it is consistent with the project's existing 0.50 posterior
on mixed logographic-numerical and 0.20 on strict ID. **Row 14 should be scored as evidence about
text *genre*, not about script type**, and the simulation should say so explicitly rather than
banking it for logography.

**8.4 High terminal antisymmetry is not evidence for morphology.** Observed 0.671 exceeds all
three synthetic corpora (0.229–0.458). Dravidian morpheme order is rigid, so a language reading
predicts *high* antisymmetry — but an administrative template with fixed slots predicts *higher*.
The observed value is above the natural-language range. Row 16 therefore supports "rigid formulary"
over "free text" and is silent on script type.

**8.5 The rook's-graph test (B7) is underpowered on this corpus, and that is a result.** The real
corpus yields 3,668 distinct frames but only **899** with ≥2 distinct fillers; strip the numerals
and it is **671** multi-filler frames, of which only **176** have ≥5 fillers. The mutual-top-k
substitution graph on the real non-numeral core has **34 nodes, 42 edges**,
mean degree 2.47 — too sparse for clique structure to be resolved. My synthetic syllabary at the
*same* corpus size gave cliques/node = 2.11 against the logographic 1.64, a gap of 0.47 that the
real data (1.93) sits inside. **B7 as a standalone graph statistic cannot decide at n = 3,593 texts
of mean 3.5 signs.** This is a quantitative restatement of the boundary theorem in
`THE_DECIPHERMENT.md` §II.2, and it means the *only* tractable route to B7 is the targeted
re-analysis of the existing 6 paradigm classes described in §4.2 — a membership question, not a
graph-density question.

**8.6 What would change the verdict.** Row 19 says it: grid methods need multi-filler frames.
A single 100-sign text would add on the order of 100 interior frames with known neighbours — more
constraint than several hundred 3-sign seals. This is the same unlock condition
`THE_DECIPHERMENT.md` §III.2 already names, now with a number attached.

**8.7 Row 11b is definition-sensitive, and the syllabary's marginal pass rests on that choice.**
This is the one place where the pre-registered scoring rule was not robust, and it is recorded here
rather than quietly resolved. "cover80 of the final slot restricted to the 67-sign non-numeral core"
admits four defensible readings, and they do not agree:

| Restriction | cover80 | top-1 | n texts | vs the 10–20 band |
|---|---|---|---|---|
| last 67-core sign, texts with **≥3** core signs (the harness's own `restrict(…, minlen=3)`) | **13** | 0.420 | 1,244 | **pass** |
| last 67-core sign, texts with ≥1 core sign | **25** | 0.314 | 3,115 | fail |
| text-final sign, counted only when it is in the 67-core | **22** | 0.332 | 2,744 | fail |
| last core sign under the n≥20 core (80 signs), ≥3 core signs | **15** | 0.420 | 1,323 | pass |

The band is passed exactly when the corpus is restricted to texts long enough to *have* a terminal
zone (≥3 core signs), and failed when 1–2 sign texts are admitted. That is not a neutral
tie-breaker: restricting to ≥3 core signs discards 1,871 of 3,115 texts, i.e. **the restriction that
rescues B5 is the same restriction that removes the short texts A11 identifies as the alphabet's
reductio**. The honest statement is therefore:

> **Row 11b does not discriminate B from C, and cannot be cited as syllabary support without
> declaring the restriction.** It discriminates *both* from **A** under every reading (6 predicted
> vs 13–25 observed). The simulation should report the pair "13 (≥3-core) / 22 (unrestricted)" and
> score row 11b as *A-refuting only*.

An earlier draft of this table carried a single value of 21 for row 11b. That figure is **not
reproducible under any of the four definitions above** and has been withdrawn; it should not be
cited. Every other number in this document was re-derived independently and reproduces exactly
(see §11).

---

## 9. Pre-registered falsifiers

Committed in advance. Each is a single computation; none requires an assumed sound value.

| ID | If this is observed … | … then this dies |
|---|---|---|
| **F1** | `\|V\|` induced on the non-numeral core > 15, or Sukhotin J < 0.72 | **ALPHABET** |
| **F2** | Adjacent-identical rate < 1.5% | **ALPHABET** (D7 geminates) |
| **F3** | Admissible-initial ratio > 0.55 | **ALPHABET** (D4) |
| **F4** | Terminal-class signs per text concentrated at 0–1 rather than 2+ | **ALPHABET**, and strains **SYLLABARY** |
| **F5** | The 6 paradigm classes resolve to single-membership partitions with no orthogonal second factor | **SYLLABARY** (B7) |
| **F6** | Frequent terminal signs do not form a coherent substitution clique | **SYLLABARY** (B6) |
| **F7** | Core inventory exceeds ~110 after allograph splitting | **SYLLABARY** (B1) |
| **F8** | Sukhotin J ≥ 0.78 with `\|V\|` ≤ 12 and geminate rate ≥ 3.5% | **SYLLABARY and LOGOGRAPHIC** both |
| **F9** | The Dholavira board's doubled sign turns out to be positionally unbiased and non-emblem | **LOGOGRAPHIC** two-block reading |
| **F10** | Within-text repetition ratio rises to ≥ 0.7 of the iid null once duplicates/frozen blocks are handled | the §8.3 "slot-filling instrument" reading |
| **F11** | `G820`'s period-2 spacing in `LIPI:3084.1` (positions 1/3/5) is not significant against a length-matched null conditioning on three `G820` tokens | the §7 spacing corroboration only (**not** the board parse, which stands on F9). **Already run: P=0.167 uniform / 0.141 positional — F11 TRIGGERED, the spacing claim is withdrawn; see §7.** |

**Standing limitation.** All of the above is conditional on a Dravidian-type substrate. F2, F3 and
F4 in particular are Dravidian-specific: a substrate with initial clusters, without geminate
morphology, or without an enunciative vowel would void them. The simulation must report its verdict
as *conditional*, in the form "under a Dravidian-type substrate, hypothesis X is refuted at
threshold Y" — never as an unconditional statement about the script.

---

## 10. Reproduction

| Artifact | Path |
|---|---|
| Calibration harness (this document's numbers) | `scripts/phonotactic_calibration.py` |
| Corpus | `data/processed/harappan_corpus_working.csv`, `Sign_System=G` |
| Reading-order helper | `scripts/generate_decipherments.py` → `toks()`, `DECOMP` |
| Paradigm classes for the §4.2 dual-membership test | `scripts/round7_kober_grid.py` |
| Seed | 20260729 |

**Provenance gotcha for §7.** Site is carried in **`Find_Spot`**, *not* `Site_Region` (which holds
coarse zones like `Gujarat/Kutch` and is empty for 973 rows). Filtering `Site_Region` for
"Dholavira" returns **0 rows**; filtering `Find_Spot` returns **225** `Sign_System=G` rows, 10 of
them ≥8 signs. Any re-run of the board analysis that uses the wrong column will silently conclude
the signboard is absent from the corpus.

Statistics implemented in the harness, all available as functions:
`sukhotin`, `J_cross`, `shuffle_positional` (the positional-preserving null),
`vset_stability`, `repetition`, `geminate_rate`, `slot_profile`, `suffix_ladder`,
`rook_graph`, `frame_power`.

---

## 11. Verification record

The harness was re-run from a clean interpreter and every synthetic and real figure in §§2–6
reproduced **exactly** at seed 20260729 (deterministic: `random.seed` is set once at import). The
corpus-specific figures in §7 and §8 — which are *not* harness outputs and were therefore the ones
most at risk — were re-derived by an independent script that reloads the CSV and recomputes from
scratch. Results:

| Claim | Location | Status |
|---|---|---|
| 3,593 texts, 650 types, mean 3.52 signs | §2 | ✅ exact |
| Full A–H discriminator vector (all three synthetics + REAL + REAL_NONUM) | §6 | ✅ exact, all ~60 cells |
| 67 non-numeral signs inside the top-85 covering 80% of the full stream | row 1 | ✅ exact |
| 630 one-sign texts (17.5%), 1,413 ≤2 signs (39.3%), 172 ≥8 signs, median 3 | §3 A11 | ✅ exact |
| `G820`: 208 tokens, rank 10, share 0.0165, 70/18/10/1 positional split, 2.52× / 2.21× initial bias, `G002` 41% of followers, 5 texts with a repeat | §7 | ✅ exact, every field |
| Board `IWDB:144` / `LIPI:144.1`, 9 signs, `R/L`, agree 7/9, differ at positions 6–7 | §7 | ✅ exact |
| Board is the **only** non-seal Dholavira record ≥9 signs with a repeat | §7 | ✅ confirmed (10 Dholavira rows ≥8 signs; the other repeat, `IWDB:4194`, is an 8-sign `SEAL:R`) |
| 66-sign terminal class; board members `G820, G820, G001, G798` | §7 | ✅ exact |
| 0.711 of texts end in a 67-core sign; `G740` = 0.352 of those | §8.2 | ✅ exact on the REAL base (base now stated) |
| Uniform P(repeat) 0.42 / 0.49 at n=9 / 10 | §7 | ✅ exact — but skew-corrected values (0.74/0.81) added, changing the conclusion |
| **Row 11b = 21** | row 11b | ❌ **not reproducible under any definition; withdrawn, see §8.7** |

Three substantive changes followed from verification rather than from new theory, and **all three
weaken a previously favourable reading**:

1. **Row 11b withdrawn** and replaced by the explicit definition fork in §8.7. It can no longer be
   cited as syllabary support; it is now scored as *A-refuting only*.
2. **Skew-corrected repeat probability** in §7 (0.74/0.81, not 0.42/0.49) removes the last
   asymmetry that made the board's repeat look mildly informative under the syllabary.
3. **The `LIPI:3084.1` spacing claim was raised and then withdrawn in the same pass.** The
   triple-`G820` text was found during verification and looked like independent corroboration of the
   block-header parse; pre-registering it as F11 and immediately running the null showed the even
   spacing is not significant (P=0.167 / 0.141). It is retained in §7 only as a negative result,
   because the sequence "found a pattern → registered a falsifier → ran it → it failed → kept the
   record" is the behaviour this document is meant to enforce.

Net effect on the decision table: the syllabary loses one marginal supporting row (11b) and one
weak board argument; logography gains nothing it did not already have from `G820`'s 70%-initial
profile. No verdict changes, and the **§8.5 conclusion that B7 is underpowered at n=3,593 stands as
the binding constraint** — none of these amendments moves that boundary.

*Pre-registered 2026-07-29, before the hypothesis simulation was scored. Tier: HYPOTHESIS.
Verified and amended the same day; amendments are recorded above rather than silently applied.*
