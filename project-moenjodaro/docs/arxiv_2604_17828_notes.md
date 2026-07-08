# Notes: arXiv:2604.17828 — "How Non-Linguistic Is the Indus Sign System? A Synthetic-Baseline Scorecard"

- **Author:** Ashish Nair (Independent Researcher, ashishn@alumni.cmu.edu)
- **Version read:** arXiv:2604.17828v1 [cs.CL], 20 Apr 2026 (13 pp.)
- **Local copy:** `docs/papers/2604.17828.pdf`
- **Role for this project:** THE reference for our replication targets. All numbers below are quoted from the PDF.

## 1. Corpus used

- Source: ICIT (Interactive Corpus of Indus Texts) database "as extracted from the Yajnadevam digital corpus".
- Raw corpus: **2,511 inscriptions**; **595 (24%) exact duplicates removed** → **1,916 deduplicated inscriptions** analyzed.
- **11,110 sign tokens**, **584 unique sign types** (ICIT G### glyph codes — explicitly NOT comparable to Mahadevan's 417 M-codes or Parpola's ~398 P-codes without a validated concordance).
- 52 archaeological sites; Mohenjo-daro (1,188) and Harappa (957) dominate.
- Inscription length: range 2–17 signs, **mean 4.4 (4.42), median 4.0, σ = 2.0**.

## 2. Exact corpus statistics reported (replication targets)

| Statistic | Value reported |
|---|---|
| Zipf slope (OLS on log-log rank-frequency) | **−1.492 (R² = 0.956)** (abstract: −1.49) |
| Conditional entropy (bigram) | **3.232 bits** |
| Shuffle null for conditional entropy | mean **4.613 ± 0.015 bits** (1,000 within-inscription permutations, fixed seed); observed value below ALL nulls → **percentile 0.000** |
| Hapax legomenon rate | **33.2%** (194 hapax signs / 584 types) |
| Text brevity (mean length) | **4.42 signs** |
| Positional rigidity (mean Cramér's V, top-10 signs) | **0.15 (0.149)** |
| Formulaic repetition — distinct phrases in ≥2 different inscriptions | len ≥3: **565**; len ≥4: **187**; len ≥5: **43**; len ≥6: **11** |
| Terminal sign classes | **7 signs** (Bonferroni-corrected, V > 0.1; vs Mahadevan ~23) |
| Initial sign classes | **3 signs** |
| Content-class signs | 215 |
| Template families (avg-linkage clustering on edit distance) | 219 families (min size 2), mean cluster diameter 2.9 edits; 393 singleton inscriptions |
| Bigram graph | 584 nodes, 2,988 edges; Louvain → **12 communities** |
| Candidate segmentation units | 2,032 unique (mean 1.2 candidate segments/inscription) |
| Cross-site positional Cramér's V | Mohenjo-daro 0.160 vs Harappa 0.153 (mean length 4.9 vs 3.9) |

Allograph sensitivity sweep (progressive merging of most distributionally similar sign pairs): hapax fraction 33.2% at 0 merges → 33.6% (10) → 32.9% (25) → 31.8% (50) → 27.9% (100) → 26.0% (150) → **21.1% at 200 merges (584 → 384 signs)** — still discriminates from the administrative baseline (~44%).

## 3. The four scorecard metrics (definitions)

Operationalizes the four pillars of Farmer, Sproat & Witzel (FSW 2004):

1. **Text brevity** — mean inscription length in signs.
2. **Formulaic repetition** — count of distinct phrases of length L that appear in ≥2 *different* inscriptions (after deduplication); tested at L = 3, 4, 5, 6 to avoid a single arbitrary threshold.
3. **Hapax legomenon rate** — number of single-occurrence signs ÷ total vocabulary size.
4. **Positional rigidity** — mean Cramér's V over the 10 most frequent signs, each sign's start/middle/end distribution tested against corpus-wide positional marginals via χ² contingency tables. (Section 5.6 positional-class extraction uses a stricter criterion: all signs with ≥5 occurrences + Bonferroni.)

Discrimination rule: 100 synthetic corpora per baseline class; a metric "discriminates" if the observed Indus value falls outside the baseline's 2.5th–97.5th percentile interval.

## 4. Synthetic baseline construction

Two generator families, both parameterized to match the observed corpus in inscription count, mean length, and vocabulary size:

- **Heraldic baseline** — structured non-linguistic emblem system: Zipfian frequencies (exponent 1.46 = empirical median), opener/closer sign classes with 15% position preference, bigram dependencies (60% preferred-successor rate, empirical median).
- **Administrative baseline** — template-based notation: 5–10 templates, Zipfian vocabulary selection, fixed/variable position slots, 10% random noise.

**Calibration:** parameters span the empirical range of six attested non-linguistic corpora (Sproat 2014's kudurrus, totem poles, barn stars, Pictish stones; SCA heraldic blazons; CDLI proto-cuneiform). Empirical ranges: Zipf −0.89 to −1.89; positional V 0.022–0.160; bigram top-3 successor coverage 0.319–0.884. Defaults = empirical medians (Zipf −1.46, V 0.099, coverage 0.594). Parameter sweeps verify robustness.

**Generator validation caveat (Table 2):** measured generator output does not perfectly hit calibration targets — heraldic output: Zipf −0.97, V 0.061, bigram coverage 0.866; administrative output: Zipf −1.45, V 0.168, coverage 0.932. Authors therefore also compare directly against **seven real-world attested non-linguistic corpora** (kudurrus, totem poles, barn stars, Pictish stones, SCA blazons n=51,999, CDLI proto-cuneiform n=6,304, weather-forecast icons n=10,142) — Table 8.

## 5. Scorecard results (Table 4)

| FSW objection | Indus | Heraldic | Admin | vs Heraldic | vs Admin |
|---|---|---|---|---|---|
| Text brevity | 4.42 | 4.01 ± 0.03 | 4.02 ± 0.48 | DISC | NOT |
| Repeated phrases (≥3) | 565 | 310.28 ± 20.94 | 339.12 ± 127.38 | DISC | NOT |
| Repeated phrases (≥4) | 187 | 105.64 ± 9.32 | 100.61 ± 66.43 | DISC | NOT |
| Repeated phrases (≥5) | 43 | 25.69 ± 4.95 | 8.99 ± 14.89 | DISC | NOT |
| Repeated phrases (≥6) | 11 | 2.30 ± 1.86 | 0.18 ± 1.22 | DISC | DISC |
| Hapax rate | 0.33 | 0.10 ± 0.01 | 0.44 ± 0.04 | DISC | DISC |
| Positional rigidity | 0.15 | 0.08 ± 0.01 | 0.23 ± 0.04 | DISC | DISC |

Sensitivity sweeps (Table 5): discrimination vs heraldic robust in 16/16 settings on all metrics; vs administrative, hapax is the most robust discriminator (10/11); positional rigidity (5/11) and formulaic repetition (8/11) are parameter-sensitive.

## 6. Conclusions

- The Indus corpus **matches neither non-linguistic model cleanly**: it discriminates from the heraldic baseline on ALL metrics and from the administrative baseline on 2 of 4 (hapax rate, positional rigidity), occupying an intermediate position.
- No single attested real-world non-linguistic system reproduces the full Indus profile either (SCA blazons match mean length and positional V but have 0% hapax and 7,439 repeated phrases; Pictish matches hapax but not repetition; kudurrus match conditional entropy but are much longer).
- Sign ordering is far more structured than chance (conditional entropy percentile 0.000 vs 1,000 shuffles) — but, following Sproat, this does not prove language.
- The 43 cross-text length-5 repeated phrases partially counter FSW's "no long repeated formulae" claim.
- Explicitly does NOT claim to settle the linguistic/non-linguistic debate; contributes a reproducible, extensible scorecard that any proposed non-linguistic explanation must pass on all four dimensions at once.
- Notes the 24% exact-duplication rate in the raw ICIT/Yajnadevam extraction as materially affecting formulaic-repetition metrics — important for OUR pipeline: deduplicate before computing repetition stats.

## 7. Code/data availability — DISCREPANCY CONFIRMED

- **Abstract claims:** "All code and data are publicly available."
- **"Data and Code Availability" section actually says:** "available from the corresponding author (ashishn@alumni.cmu.edu) **upon request** and will be released as a public repository **upon acceptance**."
- **No URL, no repository link, no DOI is named anywhere in the PDF.** Pipeline invocation is described as `python -m src.main pipeline --phase 1|2|3`.
- Action item: to replicate exactly, either email the author or rebuild from the ICIT/Yajnadevam extraction ourselves (corpus targets in Section 1 above give the acceptance tests: 2,511 raw / 1,916 dedup / 11,110 tokens / 584 types).

## 8. Misc

- AI Assistance Disclosure: pipeline developed with substantial assistance from Claude (Anthropic); all reported statistics computed by deterministic Python code.
- Limitations acknowledged: G### coding granularity (allograph inflation), corpus is a subset of ~4,000+ known inscriptions, no conditioning on artifact type, short-text n-gram boundary effects, synthetic baselines are heuristic ("a more sophisticated non-linguistic generator might match the Indus profile").
