# Structural Analysis of the Harappan Corpus — Phase 3 Report
**Date:** 2026-07-08 · **Corpus:** working set (3,680 primary texts; held-out untouched) · **Scripts:** `analysis_baselines.py`, `analysis_battery.py`, `replicate_arxiv_subset.py`, `entropy_variant_check.py`

Every finding is tagged: **REPLICATION** (known result reproduced), **CONFIRMATION** (known hypothesis newly supported), **NOVEL** (not in the literature to our knowledge), with confidence tier.

---

## 0. A methodological discovery that changes everything downstream

**NOVEL (VERIFIED at pipeline level).** The ICIT-lineage digital corpora (lipi / SSC / indus-website; and mayig per its own README) store sign sequences in **visual left-to-right order of the impression**, which for this right-to-left script is the **reverse of reading order**. Proof: G740 (the "jar" sign, unanimously terminal in 50 years of literature) sits at stored-position-0; after reversal, all positional statistics snap into agreement with Mahadevan/Wells. Consequence: any analysis (including some published ones) that used stored order without reversal has initial/terminal semantics flipped. Kriger 2026's "position 1" is actually the reading-FINAL slot. Our battery canonizes reading order corpus-wide (explicit L/R texts exempted).

## 1. Replication gate (PASSED)

| Statistic | Published | Ours | Tag |
|---|---|---|---|
| Raw N / tokens / types (ICIT extraction) | 2,511 / 11,110 / 584 | 2,536 / 11,135 / 591 | REPLICATION |
| Zipf slope | −1.492 | −1.489 | REPLICATION |
| Mean length | 4.42 | 4.39 | REPLICATION |
| Hapax rate | 33.2% | 33.7% | REPLICATION |
| Conditional entropy | 3.232 | 3.324 (block-entropy-difference estimator; plain-bigram 3.727) | REPLICATION (estimator identified) |
| Exact-duplicate share | 24% | 24.5% | REPLICATION |
| Uniqueness (Kriger, MD-unicorn) | 98.3% | 98.5% (stratum), 98.9% (complete+unique view) | REPLICATION |

## 2. Positional grammar (reading order)

**REPLICATION+, SUPPORTED.** 651 sign types; 337 signs with ≥5 occurrences tested (χ² vs corpus marginals, BH-FDR 5%).

- **Terminal class** (final-enriched >1.5×, BH-significant, by frequency): G740 (jar), G400 (comb), G390 (Y-branch), G520 (arrow), G090 (man), G700 (U+stroke), G405/G407 (rakes), G151/G154 (robed figures), G617 (grid), G527 (flag-E). The famous "7 terminal signs" generalize to a graded terminal system with G740 alone taking ~25% of all text-final slots.
- **Initial class**: G820 (spoked lens), G861 (notched diamond), G817 (notched oval), G920 (lens-on-curve), G140 (whisk-bearer), G550 (bowtie), G692 (X), G575, G055 (12-stroke grid), G503 (cone), G790 (ellipse). The lens/diamond family owns the opening slot.
- **Entropy funnel (NOVEL quantification):** positional entropy for length-3 texts: initial 6.65 bits (z=+2.7 ABOVE permutation null), medial 6.32 (z=−1.8), final 5.54 (z=−12.5). The initial slot is *more diverse than chance*, the final slot is crushed. Same shape at all lengths 3–8. This is a **header (diverse) → payload → closing formula (rigid)** record architecture — the profile a form/ledger produces, not the flat profile of free prose and not the front-loaded rigidity of heraldic blazons.

## 3. The numeral subsystem (deepest push)

Sign-shape ground truth from direct vision reading of all 698 font glyphs (`data/derived/annotations/gsign_visual_taxonomy.csv`): three stroke registers — SHORT (G001–G007 = 1–7), LONG (G031–G041 = 1–6), STACKED (G013–G019 ≈ 3–9) — plus a 12-stroke GRID (G055) and the CRESCENT family (G890–G909).

- **K4 / value distribution (REPLICATION + NOVEL sharpening):** counts by value: 1→406, 2→**1,064**, 3→387, 4→68, 5→33, 6→58, 7→55, 8→6, 9→7, 12→55. Massively non-Benford (obs share of "2" = 51% vs Benford 17.6%): confirms these are not leading digits of naturally distributed magnitudes. But **NOVEL**: the distribution is also *not* a natural tally decay (2 ≫ 1). "Two" is the system's workhorse value. Local bumps at 6–7 and 12 (the grid sign). Whatever is being recorded is dominated by twos and threes with a secondary 6/7/12 regime — more consistent with *standardized denominations or grades* than with free quantities.
- **Registers are functionally distinct, not allographs (NOVEL, SUPPORTED):** short- and long-stroke registers co-occur within the same text 247 times; crescents co-occur with strokes 176 times. Repeated template `G820 G002 G032 G220` ([lens][2-short][2-long][fish]) chains registers *in sequence* — behavior expected of a **mixed-radix or multi-denomination notation** (cf. proto-Elamite's parallel numerical systems for different commodity classes), not of stylistic variants.
- **What numerals attach to (NOVEL, SUPPORTED):** in reading order, stroke numerals immediately *precede* the fish signs: G032→G220 (66×, PMI 2.3), G002→G240 (41×), G002→G235 (38×), G016→G220 (12×, PMI 3.3), G003→G220 (13×) — the classic **counted-noun pattern** ("3 FISH"), long noted anecdotally, here quantified corpus-wide. Numerals also feed G520 (arrow) and G415 (rake). Meanwhile **crescents immediately precede the terminal jar**: G798→G740 (47×), G900→G740 (24×), G904→G740 (23×) — i.e., texts close with [CRESCENT-quantity][JAR]. If the jar is a receipt/allocation operator (see §5), this is a **quantity-then-operator closing formula**, the shape of a ration or delivery record.
- **Position:** all numeral registers are predominantly MEDIAL (short: 850 medial / 164 initial / 113 final) — numbers sit in the payload, not the edges. Crescents lean initial-ward (94 initial). Kriger's "numerals in penultimate position" is the visual-order artifact of the crescent+jar closing formula.

## 4. Network structure

**NOVEL (SUPPORTED).** Louvain on the PMI-positive bigram graph (651 nodes, 2,919 count≥2 edges) yields 17 communities whose top members recover the positional grammar *unsupervised*:
- C0 = terminal cluster: G740, G400, G090, G760, G176, G100…
- C4 = initial cluster: G002, G820, G861, G817, G368…
- C1 & C3 = **two distinct fish-counting clusters**: {G240, G033, G520, G235, G705, G233…} and {G220, G032, G798, G415, G840, G226…} — fish variants partition by which numeral register and which operators they take. Fish-with-modifier signs are not interchangeable decorations; they select different numeric/operator company.
- Remaining communities: rake/branch cluster (C5), U-cup/robed-figure cluster (C6), single-stroke+geometric cluster (C7)…

## 5. Motif conditioning

**CONFIRMATION.** Unicorn seals (n=865): terminal G740 at 36%, initials dominated by lens family. Bovine seals (n=198): same terminal system, but initials shift toward fish signs. No-motif objects (n=744, mostly tablets/pottery): terminal comb G400 rises to 2nd (82×), initial numerals (G032/G033/G002) far more common — **the no-motif corpus is the most "numerical" stratum**, consistent with tablets being the working records while seals are identity instruments.

## 6. Cross-site grammar

**NOVEL (SUPPORTED).** Mohenjo-daro (n≈1,289) vs Harappa (n≈1,154): unigram JS divergence 0.112; terminal-slot JS 0.190; initial-slot JS 0.257 — all exceed the random-split null (p95 = 0.137). The **closing grammar is more shared than the opening vocabulary**: sites agree most on how texts end and least on how they begin. Under a record-keeping reading: standardized suffix formulae, locally varying head content (offices? issuers? clan emblems?). Per-site tables in `cross_site.json` (49 sites total, incl. Dholavira 278, Lothal 135, Kalibangan 132).

## 7. Kriger discriminators, re-audited

| | Kriger 2026 (179 MD-unicorn) | Ours (full working, 3,593) | Ours (MD-unicorn stratum, 528) |
|---|---|---|---|
| K1 uniqueness | 98.3% vs null 91% → "above chance" | 69.4% vs null 85.3% → **below** | 98.5% vs null 99.3% → **below** |
| K2 non-repetition | (assumed high) | 95.3% | 94.9% |
| K3 edge entropy | pos-1 constrained (visual order) | reading-final constrained (H 5.61 vs initial 7.14) | final 4.41 vs initial 6.55 |
| K5 near-dup substitution | middle-only (8 pairs) | middle-dominant: 100 medial / 50 initial / 15 final (len≥4) | **21 medial / 2 initial / 0 final — replicates** |

**Major correction (NOVEL, SUPPORTED):** K1 as operationalized by frequency-preserving shuffles does **not** show super-chance uniqueness. On every stratum we tested, observed uniqueness is *at or below* the shuffle null, because the corpus contains systematic repeated formulas (mass-produced duplicate tablets, e.g. `G255 G435 G690 G740` ×18) that random shuffles destroy. The "98.3% unique → ID codes" argument therefore cannot rest on K1 alone; uniqueness is high in absolute terms but *sub-random* given the sign-frequency skew. The ID-code hypothesis must instead lean on K3/K5 (rigid suffix, protected edges) — which do hold.

## 8. Template families

599 repeated 3-grams, 228 4-grams, 73 5-grams, 32 6-grams across *unique* texts (dedup applied). Top formula `G255 G435 G690 G740` (bird-hook-X-jar) recurs in 18 distinct texts. The length-5/6 repeats confirm arXiv:2604.17828's counter-evidence to FSW's "no long formulae" claim. REPLICATION+.

## 9. What this run adds to the field (summary)

1. Reading-order canonization with hard evidence (G740 test) — a correctness gate future work should adopt.
2. First corpus-wide quantification of the **[numeral][fish]** and **[crescent][jar]** constructions.
3. Register co-occurrence proof that short/long/stacked strokes + crescents form a **multi-register numeric notation**, not allography.
4. The **anti-Benford, 2-dominant** value distribution — denominations/grades, not free counts.
5. Unsupervised community structure recovering header/payload/suffix grammar + two fish-counting subsystems.
6. Cross-site: shared closing grammar, divergent opening vocabulary.
7. K1 correction: uniqueness is sub-null; the ID-code case must rest on positional rigidity, not uniqueness.

## 10. Files
`data/derived/sequence_stats/`: positional_signs.csv · positional_entropy.json · numeral_subsystem.json · numeral_neighbors.csv · templates.json · cross_site.json · kriger_discriminators.json · baseline_replication.{json,md} · arxiv_replication_check.json
`data/derived/networks/`: bigraph.json · communities.json · motif_conditioned.json
