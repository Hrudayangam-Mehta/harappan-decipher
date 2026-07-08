# The Harappan Script: A Decipherment Analysis
**Project Moenjodaro — Phase 4 synthesis · 2026-07-08**
**Corpus:** 4,305 primary artifact-texts unified from the ICIT/Yajnadevam lineage + Parpola-coded CISI subset; working set 3,680; held-out 618 (opened once, §5). Every claim carries a tier: VERIFIED (held-out + replication) · SUPPORTED (significant on working set) · HYPOTHESIS (coherent, untested) · EXPERIMENTAL.

---

## 1. What is definitively established (hard evidence only)

1. **Right-to-left reading** (~78–83% of direction-determinate texts), with the digital corpora storing sequences in *visual* order — the reverse. Any analysis not correcting for this flips its grammar. [VERIFIED — jar-sign test]
2. **A real numeral system**: stroke groups in at least three graphic registers (short 1–7, long 1–6, stacked ~3–9, a 12-grid) plus a crescent family. Numerals sit medially, attach to countable signs, and violate both Benford and natural-tally distributions. [VERIFIED]
3. **Rigid record architecture**: text-initial slots are *more* diverse than chance (z=+2.7), text-final slots are crushed (z=−12.5); ~25% of all texts end in one sign (G740 "jar"). [VERIFIED]
4. **Extreme brevity** (mean 3.9–4.4 signs), **non-repetition** within texts (95%), **33% hapax** vocabulary of ~600–700 sign types (inventory size is partly a segmentation artifact — see DC-1). [VERIFIED/REPLICATION]
5. **Mass duplication is systemic**: 24% of raw records are exact duplicates (molded tablets), and corpus uniqueness is *at or below* frequency-preserving chance. [VERIFIED — corrects Kriger's K1]
6. **Standardized binary weights** (1:2:4:8:16:32:64) coexist with the script at every major site (literature; not re-derived here).
7. **No Steppe ancestry in Harappan aDNA** (Rakhigarhi) — hard constraint against proto-Sanskrit identifications; silent on Dravidian/isolate.

## 2. What this analysis adds

- **The reading-order correction** (§1.1) — a correctness gate for the whole computational field.
- **Counted-noun constructions, quantified and verified**: stroke-numerals immediately precede fish-family signs 5:1 over the reverse (51:10 held-out). "THREE FISH" is a real syntactic object in this script. [VERIFIED]
- **A closing formula**: crescent-numerals immediately precede the terminal jar 20:1 (held-out). Texts *end* in [QUANTITY][JAR]. [VERIFIED]
- **Registers are not allographs**: short/long/stacked strokes and crescents co-occur and chain ([lens][2-short][2-long][fish] ×5), the signature of multi-denomination notation, directly analogous to proto-Elamite's parallel numeric systems for different commodity classes. [SUPPORTED]
- **The "2-economy"**: value 2 alone is 51% of all numeral tokens (held-out: 51% exactly). Whatever is counted comes overwhelmingly in ones, twos, threes with a minor 6/7/12 regime. [VERIFIED]
- **Unsupervised grammar recovery**: PMI communities split the inventory into header (lens family + G002), two fish-counting payload clusters, and a suffix-operator cluster (jar/comb/man) with no positional supervision. [SUPPORTED]
- **Site protocol**: closing grammar is shared across Mohenjo-daro and Harappa; opening vocabulary is site-specific (JS 0.19 vs 0.26, null p95 0.14). Standardized suffix protocol, local head content. [SUPPORTED]
- **Compound lexicalization (DC-1)**: catalogs freeze [strokes][FISH][strokes] into single sign IDs (G226 etc.) — the numeral system extends *inside* the sign list. [SUPPORTED, vision]

## 3. The numeral-metrology bridge (pushed as far as the data allows)

**Established:** three verified facts triangulate — (i) quantities cluster at 1–3 with 2 dominant; (ii) binary weight system 1:2:4:8…; (iii) two graphic registers chain in sequence.

**The strongest coherent reading** [HYPOTHESIS, high]: the registers encode **different units/denominations** (not digits of one number): short strokes = count of unit A, long strokes = count of unit B, crescents = a larger denomination (classical "tens" reading remains compatible: crescent texts overlap stroke texts 176× as composite quantities). Under a binary-weight economy, "2 of unit n" ≡ "1 of unit n+1", so a mature system would *prefer* writing small multipliers (1–3) of the right denomination over long tallies — **exactly the observed 2-dominant, thin-tailed distribution**. The 6/7/12 bump (G016/G017/G055 stacked+grid forms) then marks a secondary duodecimal-flavored register, plausibly time/calendar or a dozen-based commodity count.
**Test that would confirm:** if registers are denominations, cross-register order should be fixed (larger unit first or last, consistently) — testable on the 247 mixed-register texts; and stacked forms should never co-occur with their own value in another register expressing the same total. Queued (`research_frontiers.md` #2).

**What the jar formula means** [HYPOTHESIS]: [QUANTITY][JAR]-END with jar also standing alone as the modal terminal reads naturally as an **operator: "…delivered/received/allocated: N (units)"** — functionally cognate to proto-cuneiform's account-closing entries and to the ubiquitous Mesopotamian "received" formula, *without* requiring any phonetic value.

## 4. Top 10 sign functional readings

| # | Sign | Shape (vision) | Function reading | Conf. | Strongest alternative | What would change it |
|---|---|---|---|---|---|---|
| 1 | **G740** (n=1,267) | two-handled jar | Terminal transaction/authority operator ("received/due/issued-by") | **80** [VERIFIED position] | Parpola/Mahadevan: suffixal -an/genitive of a title; a phonetic grammatical suffix | doublet analysis showing G740⇄G400 swap correlates with *linguistic* context, not object genre |
| 2 | **G002** (n=583) | 2 short strokes | numeral "2 units-A"; also header multiplier after lens signs | **85** | dual marker on preceding noun | mixed-register order tests |
| 3 | **G220** (n=284) | plain fish | counted commodity/celestial logogram (a *noun*) | 75 | Parpola: mīn "fish/star" rebus for deity names | rebus stress test (Phase 5) producing consistent external correlations |
| 4 | **G240** (n=256) | crossed fish | second countable noun, distinct distribution cluster from G220 | 70 | fish+ligature = compound noun | decomposition analysis |
| 5 | **G520** (n=233) | up-arrow | secondary terminal operator; takes numerals | 60 | lance/spear logogram; syllable | motif/site conditioning of G520-final texts |
| 6 | **G390** (n=200) | Y-branch | terminal operator class member | 55 | plant logogram | community neighborhood shift after compound decomposition |
| 7 | **G400** (n=328) | E-comb | terminal operator dominating *no-motif* records (tablets) — the "working-document" closer vs G740 the "seal" closer | 70 | phonetic suffix variant of jar | genre-controlled swap test |
| 8 | **G820/G817/G861** (n=157/145/169) | spoked lens / notched oval / notched diamond | header/issuer/office markers (the diverse initial class) | 65 | Wells: place-name determinatives; Parpola: celestial body logograms | site-exclusivity analysis: if specific lens variants are site-locked → issuer marks |
| 9 | **G798/G900/G904** (n=138/89/54) | crescent pair / crescent / double crescent | higher-denomination numerals feeding the jar formula | **75** [VERIFIED construction] | moon-deity logogram | composite-quantity consistency test |
| 10 | **G090/G100** (n=109/90) | standing man / dancer-man | animate classifier or title/role sign, terminal-adjacent | 55 | verb "to stand/serve"; syllable | juxtaposition with lens-family in headers |

(Extended catalog: `reports/sign_function_catalog.md`.)

## 5. Held-out test (opened once)

All seven pre-registered claims **VERIFIED** on 618 unseen texts: G740 terminal share 25.1%; lens-family initial enrichment 8×; numeral→fish 51:10; crescent→jar 20:1; entropy funnel intact; non-repetition 95.3%; numeral "2" modal at 51%. Full numbers: `data/derived/sequence_stats/heldout_validation.json`. Nothing was demoted.

## 6. So what IS this script? (direct assessment)

**This is a mixed logographic–numerical record system: a standardized administrative *formulary*, built from (i) a diverse, partly site-specific header vocabulary of identity/office logograms, (ii) a true multi-register numeric notation counting a small set of standardized denominations, and (iii) a closed class of terminal operators marking transaction/authority — with mass-produced duplicates showing the same records were replicated like receipts, not composed like prose.**

It is more than an ID code (it has formulas, counted nouns, and 26-sign texts), and less than demonstrated full writing (nothing yet *requires* phonetics; signs almost never repeat as syllables would). Whether the logograms were read aloud in Dravidian, in something else, or purely semasiographically is **not decidable from internal evidence in this corpus** — that is a statement about the evidence, not a hedge.

**Probability weights:** D (mixed logographic-numerical) **0.55** · C (administrative ID, as strict Kriger-form) **0.25** · A (full Dravidian writing) **0.15** · B (non-linguistic emblems) **0.05**. Reasoning: `hypothesis_scorecard.md`.

## 7. What would crack it

**A single stratified hoard pairing inscribed tablets with weighed/counted goods** (or one bilingual with Akkadian at a Gulf entrepôt — Harappan seals are already known from Mesopotamian contexts) would fix the denominations, and the whole numeric layer would cascade into readings. Short of excavation luck, the highest-leverage computational move is **compound decomposition (DC-1) + doublet-substitution semantics (K5 pairs)**: if the medial swaps behave like denominations, D→C+D consolidates; if they behave like sound alternations in names, A revives sharply.
