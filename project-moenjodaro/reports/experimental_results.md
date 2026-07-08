# Phase 5 — Experimental Results

Accumulating file for Phase-5 protocol outputs (P5 rebus falsification, P6 generative
scorecard, ...). Each section is written by its generating script between HTML markers
and is idempotent under re-runs. Statistics follow the methodology controls: permutation
nulls, honest failure reporting, REPLICATION/CONFIRMATION/NOVEL tagging.

<!-- P5-REBUS:BEGIN -->
## P5 — Rebus stress test: fish = *mīn* 'fish/star' (Dravidian, Parpola)

**Run 2026-07-08 · `scripts/rebus_stress_test.py` · working corpus, 3593 G-texts / 12643 tokens (reading order) · 1000-shuffle permutation nulls, seed 42 · full numbers in `data/derived/sequence_stats/rebus_stress_test.json`.**

Hypothesis under test (fixed before counting): fish signs spell celestial/deity names via
the *mīn* 'fish'='star' pun; numeral+fish = asterisms, specifically 6-fish = Pleiades
(*aṟumīn*) and 7-fish = Ursa Major (*eḻumīn*). Predictions: (1) 6 and 7 overrepresented
before fish relative to the 2-dominant corpus numeral distribution; (2) fish phrases behave
name-like (header profile), not commodity-like; (3) 6-fish and 7-fish texts share context
with each other more than with 2-fish texts. The test is built to be able to FAIL.

### 1. Numeral–fish inventory (274 numeral tokens immediately before fish, original corpus)

| v | before-fish | share | elsewhere | share | enrichment |
|---|---|---|---|---|---|
| 1 | 34 | 0.124 | 375 | 0.198 | 0.63 |
| 2 | 203 | 0.741 | 905 | 0.477 | 1.55 |
| 3 | 21 | 0.077 | 395 | 0.208 | 0.37 |
| 4 | 4 | 0.015 | 66 | 0.035 | 0.42 |
| 5 | 0 | 0.000 | 33 | 0.017 | 0.0 |
| 6 | 12 | 0.044 | 52 | 0.027 | 1.6 |
| 7 | 0 | 0.000 | 56 | 0.029 | 0.0 |
| 8 | 0 | 0.000 | 7 | 0.004 | 0.0 |
| 9 | 0 | 0.000 | 7 | 0.004 | 0.0 |

- **Prediction 1 fails.** The 6+7 share before fish is 0.044 vs 0.057 elsewhere
  (binomial one-sided p = 0.860; Fisher p = 0.850; permutation p = 0.861).
  Numerals before fish are 2-dominant exactly like the rest of the corpus — the quantity
  grammar, not a star catalogue.
- **6-fish exists but is not significant:** 12×, all G016(=6)+G220(plain fish) — precisely
  Parpola's *aṟumīn* configuration; enrichment 1.6×, binomial p = 0.077. Suggestive, unproven.
- **7-fish is significantly ABSENT.** [7][FISH] = 0 attestations vs 8.09 expected from the
  baseline rate (depletion p = 0.00027). Value 7 does occur after fish (7×), but in
  every case as G017 inside the known pre-terminal formula G017+G575/G585+G740 — a text-final
  operator slot, not a fish quantifier. The *eḻumīn*/Ursa-Major reading has zero working-corpus
  support in the position where quantities actually attach (numeral precedes fish ≈5:1).
- Decomposed-compound variant (flanked fish read as [2][FISH][2]) strengthens 2-dominance
  further (0.033 6/7-share, p = 0.975).

### 2. Name-like (header) vs commodity profile

Token-weighted feature centroids (G817, G820, G861 = header; empirical counted-commodity
class = G061, G070, G142, G165, G350, G415, G585, G590, G803, G806, G832):

| feature | FISH | HEADER | COMMODITY |
|---|---|---|---|
| p_initial | 0.245 | 0.756 | 0.288 |
| p_final | 0.132 | 0.082 | 0.114 |
| qty_prev_rate | 0.287 | 0.053 | 0.31 |
| phrase_initial_rate | 0.301 | 0.786 | 0.345 |
| right_diversity | 0.271 | 0.121 | 0.277 |
| left_diversity | 0.162 | 0.169 | 0.27 |
| host_uniqueness | 0.666 | 0.681 | 0.656 |

z-scored distance of the fish centroid: **to header 4.76, to commodity 1.04** — fish sits
with the counted commodities. 6 of 7 fish signs are individually closer to the
commodity profile (commodity-dist vs header-dist: G219 5.91 vs 5.78, G220 1.59 vs 5.38, G231 0.96 vs 4.8, G233 1.89 vs 5.04, G235 1.22 vs 4.18, G240 1.5 vs 4.56, G243 3.53 vs 5.67);
the sole exception is G219 (n=5, near-equidistant).
Fish is essentially never text-initial (p_initial = 0.245) while headers are (0.756);
fish takes a quantity immediately before it 29% of the time, headers 5%.
**Prediction 2 fails**: on positional grammar the fish family behaves like a counted payload
noun, not like a name/title element. (Host-text uniqueness is high everywhere — a corpus
property, 53% of texts are unique — so uniqueness does not discriminate here.)

### 3. Context consistency of 6-fish vs 7-fish vs 2-fish

Group sizes (texts): 1-fish = 34, 2-fish = 201, 3-fish = 21, 6-fish = 12, 7-fish = 0, 7-post-fish = 7.
**The comparison Parpola's reading requires cannot be run: there are no [7][FISH] texts.**
Using the post-fish-7 proxy group instead: cos(6-fish, 7-proxy) = 0.519, cos(6-fish, 2-fish) = 0.632,
cos(7-proxy, 2-fish) = 0.721; permutation p (6&7 more alike than either is to 2) = 0.8691.
6-fish and the 7-proxy do NOT form a distinct name-class against 2-fish.
All groups share the same terminal grammar (G740-dominant) and motif spread — downstream
context is genre-driven, not asterism-driven. Low power (n = 12 and 7 texts) — reported for
completeness, not weight-bearing.

### 4. The same rebus logic on three other transparent signs

| Sign | Rebus (Dravidian) | Internal profile (this corpus) | External correlate that WOULD validate it |
|---|---|---|---|
| **G255** bird (91×) | *puḷ* 'bird' ~ 'omen' → omen/augur name-element | qty-prev 0.13, p_initial 0.33, closer to commodity; lives in fixed tablet formula G255-G435-G690-G740 | bird-motif co-occurrence on the same artifacts above chance; skew to amulet/tablet genres rather than quantity-string sealings |
| **G388** pipal leaf (51×) | *aracu* 'pipal' ≈ *aracan* 'king' → royal title | qty-prev 0.18, p_initial 0.26, closer to commodity | enrichment on high-status objects (large unicorn seals, citadel find-spots) + site-exclusive header pairing, as for G817/G820/G861 |
| **G090** man (148×) | *āḷ* 'man/servant' → '-servant-of' suffix after god/star names | terminal-adjacent, qty-prev 0.03; **after-fish adjacency: 0 observed vs 10.5 expected (avoidance p = 0.00003)** | should follow the same name-slot signs across sites and pair with rank-marking motifs — but the internal prerequisite (following putative theonyms) already fails |

The G090 result doubles as an independent check on the fish-as-theonym reading: if fish
phrases were god/star names, the 'servant-of' man-sign should sometimes follow them; it
never does (0/893 opportunities).

### Verdict

| Prediction | Result |
|---|---|
| 6/7 enriched before fish | **FAIL** (share 0.044 vs 0.057 baseline, p ≈ 0.86) |
| 6-fish attested | weak pass (12×, enrichment 1.6×, p = 0.08) |
| 7-fish attested | **FAIL — significantly depleted** (0 obs vs 8.09 exp, p = 0.00027) |
| fish name-like (header profile) | **FAIL** (commodity-profile fit, dist 1.04 vs 4.76) |
| 6/7-fish form a context class vs 2-fish | not runnable as specified (no 7-fish); proxy version p = 0.8691 |
| man-sign follows star-names (*āḷ* corollary) | **FAIL** (0/893, avoidance p = 0.00003) |

**The celestial-name reading of the fish family fails its corpus-wide statistical
predictions in the working corpus**; the one supportive datum is the bare existence of the
6-fish construction (12×, exactly G016+G220). Internal evidence fits the counted-commodity
reading (P3/P4 findings) much better. Tag per methodology F2: this is a **failed
CONFIRMATION** of a 60-year-old published hypothesis — not a novel claim of disproof;
absence in ~3.6k working texts (held-out 15% untouched) is not absence in all Indus writing,
and seal-text brevity limits power. Confidence tier: SUPPORTED (statistics significant,
not yet held-out-tested).
<!-- P5-REBUS:END -->
