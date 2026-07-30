# Round 10 — Results

Pre-registration: `docs/round10_preregistration.md` (BINDING, frozen 2026-07-29, seed 20260729).


---


## TEST A — TAB-stratum phonography at power

*Script `scripts/round10_tab_test.py` · run 2026-07-30 00:08:55 · seed 20260729 · runtime 295.2 s*


### Verdict


> **NOT SCORED** — control-separation precondition failed for hmm_dAlt and both T7 rows at TAB shape (G-A5).
>
> Under a Dravidian-type substrate, and at alphabet-strength power only (at K=67 the pooled TAB stratum provides 2637 pairs = 3.02x the alphabet-strength unicity distance (873 pairs) but only 0.57x the syllabary-strength distance (4619 pairs), so this stratum can resolve an alphabet-strength partition only, never a syllabary-strength one), the pre-registered Round-10 Test A verdict on the TAB stratum is: NOT SCORED. This test is a power upgrade of the round-8 GENRE_ANOMALY flag, not an out-of-sample replication.


**Honesty legs, stated with the verdict (prereg §1.3, §2.1):** at K=67 the pooled TAB stratum provides 2637 pairs = 3.02x the alphabet-strength unicity distance (873 pairs) but only 0.57x the syllabary-strength distance (4619 pairs), so this stratum can resolve an alphabet-strength partition only, never a syllabary-strength one. This run re-uses the data behind the round-8 anomaly; it is a power upgrade, not an out-of-sample replication — §2.6 fold replication is the only held-out leg.


### Power gates (evaluated before any statistic)


| gate | rule | outcome |
|---|---|---|
| G-A1 | pooled pairs ≥ 1.5×N_unicity(K) | **PASS** — 2637 >= 1310 (3.02x) |
| G-A2 | primary K = largest clearing | **K = 67** |
| G-A3 | T7 strata ≥ 1.5× at K=40 | **PASS** — opening 1266, interior 810, gate 774 |
| G-A4 | dedup legs | L2 clears at K=[26], L3 clears at K=[] |
| G-A5 | X3/X4 control separation | struck: ['T7_agree', 'T7_drop', 'hmm_dAlt'] |

K-ladder (pooled): K=26: 1648 pairs (4.98×) · K=40: 2076 pairs (4.02×) · K=50: 2280 pairs (3.52×) · K=67: 2637 pairs (3.02×) · K=87: 3131 pairs (2.75×)


### Controls re-derived at TAB shape, duplicate-matched (mean [95% interval])


| control | T7_agree | T7_drop | hmm_dAlt | J_sukhotin | V_ratio | gem_rate |
|---|---|---|---|---|---|---|
| X1 ENGLISH-26 | 0.754 [0.548, 0.909] | 0.083 [0.008, 0.147] | 0.714 [0.623, 0.852] | 0.710 [0.672, 0.746] | 0.430 [0.299, 0.654] | 0.029 [0.013, 0.056] |
| X2 ALPHA-ALLO ×3 | 0.644 [0.511, 0.836] | 0.212 [0.121, 0.301] | 0.864 [0.749, 1.000] | 0.739 [0.708, 0.777] | 0.463 [0.341, 0.635] | 0.008 [0.002, 0.017] |
| X2 ALPHA-ALLO ×7 | 0.563 [0.506, 0.664] | 0.483 [0.163, 0.742] | 0.937 [0.371, 1.000] | 0.788 [0.756, 0.838] | 0.460 [0.395, 0.546] | 0.006 [0.000, 0.026] |
| X3 CV-SYLL (top-67) | 0.567 [0.502, 0.696] | 0.279 [0.137, 0.421] | 0.373 [-1.000, 1.000] | 0.717 [0.678, 0.749] | 0.517 [0.380, 0.635] | 0.013 [0.004, 0.026] |
| X4 SLOT-TEMPLATE (envelope, 27 params × reps) | 0.643 [0.506, 0.844] | 0.263 [0.074, 0.483] | -0.090 [-0.307, 0.308] | 0.795 [0.686, 0.907] | 0.465 [0.304, 0.678] | 0.001 [0.000, 0.006] |

Control-separation precondition (G-A5): **T7_agree** X3∩X4 OVERLAP → struck; **T7_drop** X3∩X4 OVERLAP → struck; **hmm_dAlt** X3∩X4 OVERLAP → struck.


### Decision table (prereg §2.7, quoted verbatim, with observed values)


| # | statistic | PHONOGRAPHIC-LAYER column | NO-LAYER column | observed | falls in |
|---|---|---|---|---|---|
| A-1 | `hmm_dAlt` sign & magnitude | **> 0**, and > q97.5 of the X4 envelope, and > q97.5 of N2 and N4 | ≤ 0, **or** inside the X4 envelope | dAlt = +0.8567 (X4 q97.5 = +0.308, N2 q97.5 = +0.818, N4 q97.5 = +0.959) | STRUCK (G-A5) |
| A-2 | `hmm_dAlt` cluster-bootstrap 95% CI (917 clusters) | lower bound **> 0** | includes 0 → DUPLICATE-DRIVEN | [-0.704, +0.972], P(>0) = 0.941 | includes 0 → DUPLICATE-DRIVEN |
| A-3 | `T7_agree` (K=40) | ≥ q2.5(X3) **and** > q97.5(X4) | ≤ q97.5(X4) | 0.734 (X3 q2.5 = 0.502, X4 q97.5 = 0.844) | STRUCK (G-A5) |
| A-4 | `T7_drop` (K=40) | ≤ q97.5(X3) | ≥ q2.5(X4) | +0.117 (X3 q97.5 = +0.421, X4 q2.5 = +0.074) | STRUCK (G-A5) |
| A-5 | fold sign agreement (§2.6) | all scored folds share the sign of `dAlt` | any disagreement | scored folds: TAB:B, TAB:I, site:Harappa; signs [1.0, 1.0, 1.0] | LEFT (agree) |
| A-6 | `V_ratio` | reported | reported — **non-diagnostic** | 0.552 | reported only (may not be cited in any verdict) |
| A-7 | `J_final`, `J_sukhotin`, `dJ` vs nulls, `z` | reported | reported — **non-diagnostic** | J_final = 0.8419, J_suk = 0.8176, z(N4) = 32.3, dJ(N2) = +0.0733 | reported only (may not be cited in any verdict) |
| A-8 | `gem_rate` | reported | reported — X4-separator only | 0.0004 | reported only (may not be cited in any verdict) |
| A-9 | stability, `frac_ge_095` | reported as per-sign confidence | **excluded from all verdicts** | frac≥0.95 (SA) = 0.51, (HMM) = 0.31; 8 signs eligible downstream | reported only (may not be cited in any verdict) |

### Legs


- **L1 pooled (primary):** dAlt = +0.8567 (purity 0.919, logL spread 145.06, 300 EM iters — hit cap, flagged, 2637 weighted transitions); T7 K=40 agree = 0.734 [0.556, 0.909], drop = +0.117; Sukhotin nV = 37, V_ratio = 0.552, J = 0.8176; gem = 0.0004.
- **dAlt sensitivity:** K=40 +0.863, K=26 +0.856, TAB-internal core-67 +0.822 (3325 pairs). T7 K=26 sensitivity: agree 0.755, drop +0.159.
- **L2 distinct sequences (K26, scored — 500 pairs):** dAlt = +0.919, J = 0.7700, V_ratio = 0.654.
- **L3 primaries:** clears 1.5× at no K (K=67: 524 pairs = 0.60×) → NOT SCORED; descriptive dAlt +0.923 reported for transparency only.

### Fold replication (§2.6, K=26, gate 496 pairs)


| fold | texts | pairs | ratio | scored | dAlt |
|---|---|---|---|---|---|
| TAB:B | 1534 | 996 | 3.01× | YES | +0.860 |
| TAB:I | 1186 | 530 | 1.60× | YES | +0.955 |
| TAB:C | 379 | 122 | 0.37× | no | +0.000 |
| site:Harappa | 2450 | 1338 | 4.05× | YES | +0.923 |
| site:Mohenjo-daro | 590 | 295 | 0.89× | no | -0.191 |
| site:rest | 59 | 15 | 0.05× | no | +1.000 |

Sign agreement across scored folds: **YES**.


### Posterior consequence (prereg §2.8)


Outcome **NOT SCORED** → posterior (mixed 0.5, linguistic 0.25, ID 0.2, emblems 0.05); Bayes multipliers (1, 1, 1, 1). Gate action: flag stays at weight 0.5; unlock = allograph consolidation (ROADMAP item 2)


**Prohibited inferences:** A confirmed layer licenses only a stratum-local phonographic layer of unspecified type; it does NOT revive the excluded 'alphabet letter hypothesis for the core' (would need a separate gate amendment incl. nV <= 15, not attempted here).


**Standing limitation:** All bands conditional on a Dravidian-type substrate; this is a statement about separability at threshold, never an unconditional claim about the script.


*Full statistics: `data/derived/sequence_stats/round10_tab.json` (mirrored to `reports/round10/A_tab_phonography.json`).*
