# Expert Panel Review & Plan Reassessment
**2026-07-08 · Panel:** Dravidian historical linguist (Mahadevan tradition) · FSW-school methodological skeptic · 2024–26 current-theories surveyor. Full individual reports: `panel_dravidian.md`, `panel_fsw_skeptic.md`, `panel_current.md` (agent-authored). This document is the project's official response: what we accept, what we corrected, what we ran, and the reassessed plan.

## 1. What all three panelists endorsed (the project's durable core)
Reading-order correction (G740 gate) · pre-registered held-out protocol (7/7) · the rebus falsification harness and its honest negative · K1 uniqueness correction · the composite closing block discovery · multi-register anti-Benford numerals · [NUM][NOUN] 5:1 and [CRESC][JAR] 20:1 constructions.

## 2. Corrections accepted and applied (effective immediately)
1. **Dead-code bug (skeptic):** `decipher_round2.py` discarded the intent half of the slot key — intents contributed 0 to coverage. The claim "intent-first reading raised coverage +10 pts" is **retracted**; the gain came from slot-induction alone. Skeptic's permutation control further shows ~53% of that gain is inflation by construction; honest net gain ≈ +4.6 pts, and A13 labels carry no information beyond position. **A13 is downgraded to positional bookkeeping, not semantics.**
2. **Gate-formula overclaim (skeptic + Dravidian):** "stacked-7 exclusively in the gate construction" is false (17/51); a minimal pair (G017↔G033 in the same frame) shows the slot is a **quantity**, not a tariff constant. "Fee/tariff/checkpoint" glosses withdrawn to "template T-G17" pending evidence.
3. **Binding-direction inconsistency (Dravidian):** some round-2 prose bound quantities to the *preceding* noun, contradicting our own verified [NUM][NOUN] direction. All future renderings bind rightward; affected showcase texts flagged.
4. **Census transparency (all three):** intent tables must separate firm vs ~propagated counts (LEDGER_MULTI is 46+43~, GATE_FORMULA 17+3~) and always print the 30.3% UNCLASSIFIED denominator.
5. **Priority (surveyor):** the semasiographic administrative reading substantially converges with **B.A. Mukhopadhyay (HSSC 2019, 2023)** — her PF1 jar-terminal class and license/fee framework predate us and are now cited as the nearest published position. Our delta: the held-out validation regime, permutation nulls, reading-order correction, quantified constructions, and the falsification harness. Also: credit Fuls (2015/2020) for anticipating terminal-class and numeral findings; audit whether ICIT documents visual-order storage as convention (may demote our "NOVEL" to "REPLICATION with proof").
6. **Kish text**: single-artifact claim, weak-gloss dependent — downgraded from "international document" to "Indus-grammar text found at Kish."
7. **Weak-gloss prose (skeptic's strike list):** renderings resting on conf≤45 glosses (RAKE-GOOD?, STANDARD, OFFICE-* prose labels, TWENTY? arithmetic) are marked ⚠ in the showcase files rather than deleted — the reader sees exactly which words stand on what.

## 3. The decisive experiment — RUN (both panelists demanded it)
**Concord-vs-genre test** (`concord_vs_genre_test.py`, 1,261 terminal-bearing texts, 500 stratified permutations each way):

| Signal | bits | z | p |
|---|---|---|---|
| I(Terminal; LEFT-class \| Genre) — concord/suffix | **0.274** | **27.3** | <0.002 |
| I(Terminal; Genre \| LEFT-class) — operator/genre | 0.189 | 12.2 | <0.002 |

**Verdict: MIXED, CONCORD-DOMINANT.** Terminal choice is driven more by the preceding sign-class than by object genre (though both are real). Detail: G400 (comb) selects for jar-family predecessors (the JAR→COMB 92:12 chaining = suffix stacking); G520 (arrow) selects counted-noun predecessors; G740 is the unmarked default across all classes. Combined with the Dravidian panelist's new observations (G740 never standalone 0/123; 33% of jar tokens medial; pre-jar numerals enriched at 7 (5.2×) and 12 (8.1×) — the profile of appellative group-titles like *eḻuvar* "the Seven"), the **bound-morphology reading of the terminal system now has positive quantitative support**.

## 4. Reassessed posterior (updated from decipherment_analysis.md §6)
- **D. Mixed logographic-numerical formulary: 0.50** (−0.05) — still leading; the numeric layer and record architecture are untouched.
- **A. Linguistic encoding (Dravidian-type agglutinative): 0.25** (+0.10) — concord dominance, suffix chaining, appellative-numeral profile, and near-absence of quantity-swap doublets (3/120) all move mass here. Note: A and D converge if the "formulary" is *written in* a linguistic register — name+title+suffix strings over a numeric substrate.
- **C. Strict ID-code: 0.20** (−0.05) — quantity-swap scarcity hurts free-quantity receipts.
- **B. Non-linguistic emblems: 0.05** (unchanged).

## 5. Reassessed plan (round 4+, in priority order)
1. **Re-gloss the terminal system neutrally** (T1=G740 unmarked close, T2=G400 post-jar close, T3=G520 post-noun close...) and re-run all showcase renderings under both operator and suffix readings side-by-side.
2. **Appellative-numeral test (Dravidian P3):** on the 176 crescent+stroke texts, test arithmetic consistency (operator reading) vs social-numeral concentration at 7/12 (appellative). The arithmetic half is the operator reading's chance to survive.
3. **Skeptic's N=1000 permutation battery** (variants A/B/C per his spec) formally attached to every future coverage claim.
4. **Provenance audit** of ICIT/Yajnadevam lineage vs Fuls 2023 printed corpus; check ICIT docs for storage-order convention.
5. **Mukhopadhyay convergence section** in the synthesis + citation sweep (also stronger Yajnadevam rebuttals: unicity-distance misuse, chronology).
6. Quantity-swap doublet test with register-matched nulls (Dravidian P1) — pre-register before running.
7. Only after 1–6: resume the reading loop (round 4) under whichever terminal semantics survives.

**Standing conclusion, panel-adjusted:** the corpus is a rigid, numeral-saturated record system whose *closing morphology behaves more like bound suffixes than like genre stamps* — the strongest internal evidence to date that the formulary carries a linguistic layer. That sentence is what three hostile schools of critique left standing.
