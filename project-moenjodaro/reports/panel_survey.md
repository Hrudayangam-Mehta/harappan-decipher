# Panel Review — Field-Survey Position (2024–2026 State of Indus Decipherment Claims)
**Reviewer role:** survey researcher mapping current published claims against Project Moenjodaro's verified core and Round-2 experimental layer.
**Date:** 2026-07-08
**Files reviewed:** `decipherments/translations_round2.md`, `decipherments/ASSUMPTIONS.md`, `reports/decipherment_analysis.md`, `reports/structural_analysis.md`, `reports/experimental_methods.md`, `data/derived/sequence_stats/rebus_stress_test.json`, `decipherments/round2_stats.json`.

---

## 0. Summary verdict

The project's VERIFIED core (reading-order correction; header/payload/suffix entropy funnel; [numeral][fish] 5:1; [crescent][jar] 20:1; multi-register numerals; jar = 25.1% of terminals; 2-dominant at 51%) is, to my knowledge, the only held-out, pre-registered validation protocol in the entire 2024–2026 Indus literature — nobody else (Mukhopadhyay, Yajnadevam, Fuls, Rao's lineage, the 2026 preprints) tests on unseen texts. That is a genuine field-level contribution.

However, the Round-2 layer lands the project **squarely on territory Bahata Ansumali Mukhopadhyay has occupied in peer-reviewed print since 2019**, and the current documents cite her nowhere. The single largest revision needed before any external release is a priority-honest related-work treatment: the project's "administrative documentary system" conclusion (decipherment_analysis.md §6) is a quantitative strengthening of her published position, not a new discovery. Second, several Round-2 glosses are typeset with more semantic confidence than their own ASSUMPTIONS tier warrants. Third, the rejection of Yajnadevam is correct, but the project leans on its weakest argument (aDNA) when far stronger, published statistical refutations exist — and the project owes its corpus lineage a provenance audit precisely because that lineage runs through Yajnadevam's digitization.

---

## 1. Bahata Ansumali Mukhopadhyay (2019–2026) — the closest published position

### What she published, in order
- **2018/2019 — "Interrogating Indus inscriptions to unravel their mechanisms of meaning conveyance"** (Palgrave Communications / Humanities & Social Sciences Communications 5:73): Indus seals/tablets are **"formalized data-carriers"** like proto-cuneiform administrative tablets, fiscal stamps, and ration tokens; the script is predominantly **logographic/semasiographic**; she builds a functional sign taxonomy — **phrase-final signs (PF1/PF2)**, **pre-phrase-final signs**, **connective morphemes**, **lexemes**, **crop signs**, **numerical signs (22 stroke-signs + 6 non-stroke)**, **metrological signs** — deduplicates via "Distinct Inscription-Lines," normalizes right-to-left, and reads the jar sign as a PF1 with ~90.8% terminal preference. She explicitly assigns **no sound values** and rejects rebus spelling.
  - https://www.nature.com/articles/s41599-019-0274-1 · earlier SSRN version: https://www.ssrn.com/abstract=3184583
- **2021 — "Ancestral Dravidian languages in Indus Civilization: ultraconserved Dravidian tooth-word..."** (HSSC 8): the *pīlu*/elephant/*pal*-tooth etymological chain arguing ancestral Dravidian was spoken in the IVC — her language-identity argument runs through loanwords + archaeogenetics, **not** through sign readings. https://www.nature.com/articles/s41599-021-00868-w
- **2022 — SSRN: gold-assaying needles and "ratti" signs; fish-sign inscriptions concentrated near lapidaries** — fish signs as taxed **gemstone/shiny-commodity** logograms. https://doi.org/10.2139/ssrn.4110151
- **2023 — "Semantic scope of Indus inscriptions comprising taxation, trade and craft licensing, commodity control and access control"** (HSSC 10): inscriptions enforce **tax and licensing rules**; seals are guild/authority-issued **licenses**, not name-stamps; tablet reverse-side numerical-metrological phrases are **"license-fees for certain fixed license slabs"**; sealings encode commodity-control on packages; and she argues at length that inscriptions encode **no proper nouns**, explicitly refuting Parpola's numerical-fish = astral-theophoric-name reading on combinatorial grounds. https://www.nature.com/articles/s41599-023-02320-7
- **2023–2025 — SSRN mani/gemstone series**, presented at the Chennai centenary conference (Jan 2025): fish-like logograms = apotropaic "fish-eye" gemstone beads; Indus gemstone-word *maṇi*; ancestral-Dravidian symbolism. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4412558 · https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5079207
- Popular statements: The Wire, "Decoding the Indus Script: My Findings and What They Challenge" (https://thewire.in/history/decoding-the-indus-script-my-findings-and-what-they-challenge); profile with her welcome of the TN prize: https://theprint.in/feature/here-are-two-indians-whove-tried-to-crack-the-indus-script-in-last-10-years/2452190/

### Convergence (she has priority)
| Claim | Her publication | This project's version |
|---|---|---|
| Inscriptions are formalized administrative/commercial data-carriers, not prose or name-spellings | 2019 | decipherment_analysis §6 ("standardized administrative formulary") |
| Logographic/semasiographic; no phonetic values assigned; rebus rejected as method | 2019 | ASSUMPTIONS A12 |
| Jar sign = phrase-final operator class, not a phonetic suffix | 2019 (PF1, 90.8% terminal) | A6 / G740 25.1% terminal (VERIFIED) |
| Functional classes: numerals + metrological units + connectives + terminals | 2019 | A2/A3/A6/A10 |
| Fee/tariff semantics for numerical-metrological phrases ("license-fee slabs") | 2023 | Round-2 "stacked-7 gate fee/tariff" re-reading (translations_round2.md §2) |
| Parpola's fish=star/theophoric-name reading is wrong | 2023 (combinatorial argument) | rebus_stress_test.json verdict (quantitative FAIL) |
| Fish signs = commodities (specifically gemstones), not names | 2022/2023/2025 | A7 counted-commodity reading post-P5 |

### What this project genuinely adds beyond her
1. **The digital-corpus reading-order correction** (stored visual order ≠ reading order; G740 at stored position 0) — she normalized direction philologically; nobody published the *machine-corpus storage* artifact. This is new and field-critical.
2. **Held-out validation**: all seven pre-registered claims verified on 618 unseen texts. She has no equivalent; her arguments are qualitative-combinatorial on the full corpus.
3. **Quantified constructions with nulls**: [numeral][fish] 5:1 (51:10 held-out), [crescent][jar] 20:1, permutation-tested entropy funnel (z = +2.7 / −12.5). Her 2019 figures are descriptive.
4. **The 2-dominant anti-Benford value distribution (51%)** and register co-occurrence (247 mixed-register texts) as evidence for **multi-denomination notation** — sharper than her NUM/MET split.
5. **Formal falsification harness for the Parpola rebus** ([7][FISH] = 0 vs 8.09 expected, p = 0.00027 depletion; fish z-distance to commodity centroid 1.04 vs header 4.76) — she asserted; this project *tested*.
6. **K1 correction of Kriger** (uniqueness at/below shuffle null), cross-site JS divergence (shared closing grammar, divergent openings), unsupervised community recovery, and the Round-2 intent-classification coverage metrics (78.4%→88.3%).

### Divergence — and where she may be right
- **Proper nouns**: she claims *no* proper nouns anywhere; the project's site-specific header vocabulary (initial-slot JS 0.257 > null 0.137) keeps an office/issuer-identity reading alive (A8, weakened but not dead). This is a real, testable disagreement — currently the project's H3 negative result (no site-locked lens variants) actually *supports her*, and A8's "office/category" retreat converges toward her "license-category" reading.
- **Jar semantics**: project glosses "RECEIVED/DUE" (proto-cuneiform receipt analogy); she reads the terminal system within tax/license enforcement (closer to "licensed/authorized/tax-paid"). Internal evidence cannot yet separate these. **Every Round-2 translation prints "RECEIVED/DUE" as if settled — it is not**, and her alternative deserves co-billing in A6.
- **Tablets**: project = "working records/receipts" (most numerical stratum); she = "licenses with fee slabs." The project's own GATE_FORMULA (fee/tariff at a checkpoint) is closer to her reading than to a receipt.
- **Fish referent**: project says "referents UNKNOWN" (A7, correctly); she commits to gemstones/beads with archaeological find-context evidence (lapidaries, bead factories). Her claim is **directly testable with the project's find_spot metadata** and should be Phase-6 work.

**Priority bottom line:** the *framework* (semasiographic administrative formulary, functional sign classes, fee semantics, anti-Parpola, anti-name) is hers, 2019–2023, peer-reviewed. The *proof machinery* (reading-order gate, held-out tests, permutation nulls, falsification harness) is this project's. Write the related-work section exactly that way.

---

## 2. Yajnadevam (Bharath Rao) — cryptanalytic Sanskrit claim, 2024–2026

**The claim:** "A cryptanalytic decipherment of the Indus script" (99-pp. paper, latest major version posted to Academia.edu Nov 13, 2024; ongoing revisions), treating the corpus as a cryptogram over Sanskrit, claiming the corpus length exceeds unicity distance so his key is provably unique; readings come out as grammatically correct (post-)Vedic Sanskrit; ~76 allograph groups; claims 500+ inscriptions translated; interactive site at https://indusscript.net/ and repo at https://github.com/yajnadevam. He publicly asked TN how to claim the $1M prize (Jan 2025), and continues rebutting critics on Substack (Nov 17, 2025: https://yajnadevam.substack.com/p/refuting-the-falsifications-of-my).
- Paper: https://www.academia.edu/78867798/A_cryptanalytic_decipherment_of_the_Indus_Script

**Published rebuttals (2025):**
- **The Pāṇini Protocol** (pseudonymous "Ugraśravas," mid-2025, https://ugrashravas.github.io/paniniprotocol/): accepted his challenge and "deciphered" the **U.S. Constitution as Sanskrit** using his own unicity-distance logic ("Jefferson's Key"), demonstrating that unicity distance is a threshold, not a correctness metric, when the key-space is inflated by free allography, arbitrary consonant doubling/visarga insertion, and flexible word segmentation. His response was to raise the threshold and block them.
- **Nityanand Mishra** and others: outputs are not natural Vedic/post-Vedic Sanskrit; sandhi/grammar is retro-fitted. Summary: http://kyabaat.blogspot.com/2025/03/yajnadevams-indus-valley-script.html
- "A short, definitive flaw..." (Academia.edu, 2025): the many-symbols-per-syllable mapping has no precedent in real scripts. https://www.academia.edu/128566898/A_short_definitive_flaw_in_the_research_work_of_Yajnadevam_on_deciphering_Indus_script
- Also: https://indus-script.com/yajnadevams-false-claim-refuted/ . Not peer-reviewed anywhere as of July 2026.

**Is this project's rejection sound?** The conclusion is sound; the stated ground is the weakest available. `decipherment_analysis.md` §1.7 leads with "No Steppe ancestry in Harappan aDNA (Rakhigarhi) — hard constraint against proto-Sanskrit identifications." Three problems: (i) it rests on essentially **one published genome (I6113)**; (ii) language shift without detectable gene flow is attested (aDNA constrains demography, not phonology); (iii) Yajnadevam claims *post-Vedic* Sanskrit, so the decisive argument is **chronological anachronism** (post-Vedic Sanskrit is ~1,000+ years younger than the 2600–1900 BCE corpus) plus the project's **own statistics**: 95% within-text non-repetition, 51% modal numeral "2," rigid terminal funnel, and mass duplication are collectively incompatible with an abugida spelling connected prose. The project already owns the data to run a formal kill-test (see §7 below) and should demote aDNA to supporting-context.

**Provenance obligation:** `decipherment_analysis.md` describes the corpus as "ICIT/Yajnadevam lineage." The project is *statistically refuting the man whose digitization it ingests*. That requires (a) explicit provenance documentation, (b) an audit of transcription fidelity against Fuls' 2023 printed corpus, since any systematic transcription choice of his (segmentation, allograph merging) could propagate into the project's sign statistics.

---

## 3. Rajesh Rao / ASR-lineage computational work, 2024–2026

Rao (UW; https://www.rajeshpnrao.com/) remains the reference point for the entropy-based "language-like" argument (Science 2009, https://www.science.org/doi/10.1126/science.1170391 — the project's conditional-entropy replication, 3.324 vs 3.232, correctly identifies the block-entropy-difference estimator) and the deep-learning grapheme OCR pipeline (arXiv:1702.00523, https://arxiv.org/abs/1702.00523; 92% jar-sign detection). **No major new Rao-lab Indus paper surfaced in 2024–2026 searches**; his public activity is talks and media (Rest of World 2022 overview: https://restofworld.org/2022/indus-translation-ai-code-script/; his standing FSW rebuttal: https://homes.cs.washington.edu/~rao/IndusResponse.html). The most relevant 2026 computational item is **arXiv:2604.17828, "How Non-Linguistic Is the Indus Sign System? A Synthetic-Baseline Scorecard" (Ashish Nair, April 2026)** — the project already cites it for long-formulae counter-evidence; its finding that the corpus sits *between* heraldic-emblem and administrative-coding synthetic baselines matches the project's D-0.55/C-0.25 weighting almost exactly. Also note a fringe-adjacent item: arXiv:2503.21074 (Tibetan-Yi corridor visual-similarity claims, March 2025) and an unreviewed May 2026 preprint claiming **"185 Proto-Dravidian readings validated across two corpora"** (Tristen K. Pierson, https://www.researchgate.net/publication/405297740_A_Computational_Decipherment_Hypothesis_for_the_Indus_Script_185_Proto-Dravidian_Readings_Validated_Across_Two_Independent_Corpora) — DEDR-based simulated annealing; methodologically it is the *phonetic* overfitting failure mode the P5 harness exists to catch, and it would be a high-value external target for the project's falsification machinery.

**Change for next iteration:** benchmark Round-2 outputs against Nair's scorecard as an external referee; consider adapting Rao's OCR pipeline for corpus expansion (the ~700 CISI photographs not yet coded); send Rao's group the reading-order-storage finding — their published analyses inherit the same digital-corpus conventions the project shows are visually ordered.

---

## 4. Andreas Fuls / ICIT positional work

Fuls (TU Berlin) maintains ICIT (~5,509 texts / 19,616 sign occurrences historically; interactive at indus.epigraphica.de) and published the **Corpus of Indus Inscriptions, 2nd ed. (Mathematica Epigraphica vol. 3, 2023)** and **A Catalog of Indus Signs (vol. 4, 2023)** — the current authority for the very G-codes (G740, G400, G820…) this project uses. His positional-analysis appendix in Wells' *Archaeology and Epigraphy of Indus Writing* (2015) and "Structural Analysis of Numerical Indus Inscriptions" (2020, https://www.academia.edu/41952485/Ancient_Writing_and_Modern_Technologies_Structural_Analysis_of_Numerical_Indus_Inscriptions) anticipate parts of the project's terminal-class and numeral findings — the graded terminal system and stroke-numeral identification are Wells–Fuls results the project extends rather than originates (structural_analysis.md's "REPLICATION+" tagging is honest here; keep it). **No new 2024–2026 Fuls publication found.**
- https://www.epigraphica.de/indus/menueindus.htm · https://tuberlin.academia.edu/AndreasFuls

**Change for next iteration:** (1) reconcile the project's 651-type inventory against the 2023 Catalog (segmentation deltas will move the hapax and DC-1 numbers); (2) contact Fuls to confirm ICIT's storage convention — if his documentation states visual-order storage, the "NOVEL (VERIFIED at pipeline level)" reading-order discovery should be re-labeled "documented convention, first corrected in analysis"; if not, the finding is stronger and he is the right first witness.

---

## 5. Tamil Nadu $1M prize — status mid-2026

Announced by CM M.K. Stalin on Jan 5, 2025 at the Chennai IVC-centenary conference: $1M "for individuals or organisations that decipher the script to the satisfaction of archaeological experts." As of July 2026: **no published evaluation committee, no submission protocol, no award, and no shortlist**; the only public claimant activity is Yajnadevam's X post asking how to claim, and conference-adjacent presentations (incl. Mukhopadhyay's mani paper, Jan 2025). The prize sits inside a Tamil-vs-Sanskrit political frame (Rajan & Sivananthan's 60% graffiti-match claim motivated it) that any submitter should navigate carefully.
- https://archaeologymag.com/2025/01/prize-offered-to-decipher-indus-valley-script/ · https://www.smithsonianmag.com/smart-news/officials-are-offering-1-million-to-anyone-who-can-decode-this-ancient-script-180985922/ · https://www.business-standard.com/india-news/tamil-nadu-cm-announces-1-million-for-deciphering-indus-valley-script-nc-125020400475_1.html · https://news.artnet.com/art-world/ancient-indus-valley-civilization-script-1-million-reward-2602431 · Language Log discussion (Mair, Mar 6, 2025): https://languagelog.ldc.upenn.edu/nll/?p=68508

**Change for next iteration:** do **not** frame this project as a prize submission — by its own A12 it is not a decipherment (no phonetics). Its correct role is *infrastructure*: the held-out protocol and falsification harness are exactly what an evaluation committee lacks, and publishing them as a preprint positions the project as referee rather than claimant.

---

## 6. Steve Farmer / FSW — recent responses

**None found.** safarmer.com says "currently being revised, December 2025" but contains no Indus response to Yajnadevam, the TN prize, or 2025–26 computational work; his recent activity is comparative-mythology conferences (Tokyo 2024, Seoul 2025) and non-Indus projects. The 2004 FSW thesis (https://safarmer.com/fsw2.pdf) remains the anchor position. The project is in the interesting position of *partially vindicating* FSW (no demonstrated phonetics; non-repetition; brevity) while *refuting* their strongest empirical planks (the project's 73 repeated 5-grams / 32 6-grams and Nair 2026 both kill "no long formulae"; the entropy funnel and counted-noun constructions kill "random emblem heaps"). Farmer's old $10,000 challenge (a >50-sign inscription) is orthogonal to the project's claims and should be cited as such rather than engaged.

**Change for next iteration:** add a short "FSW scorecard" subsection to decipherment_analysis.md — which FSW claims survive (no phonetics proven), which die (no long formulae, nonlinguistic-emblem model at 0.05) — with the exact template counts. It will be the most-read paragraph of the report.

---

## 7. Specific Round-2 readings: endorse / reject

**Endorse (as EXPERIMENTAL, correctly tiered):**
- **LIPI:228.1** `2₂ 1₁ TWENTY? 1₂ → RECEIVED/DUE` as "a quantity docket" — the minimal claim ("indisputably a numeric record closed by the jar operator") is fully covered by VERIFIED A1/A3/A6-position. *Reject the "~24 base units" total and "TWENTY?"* — A4's value-10 is flagged UNPROVEN in the manifest, and prose totals launder it.
- **LIPI:3150.1** (11-sign, 5-entry ledger) — the *structure* (repeated [qty][noun] pairs with two header signs) is the strongest single exhibit for hypothesis D and survives even if every gloss is wrong.
- **The GATE_FORMULA construction** (LIPI:1536.1, LIPI:4010.1): the exclusivity statistics are real ([7ₛ] never [7][FISH], depletion p=0.00027; the seven post-fish-7 texts all in the G017+G575/G585+G740 frame). Endorse the *fee/tariff/unit-of-account* re-reading of register ₛ — **with explicit credit that "fee" semantics for numerical-metrological phrases is Mukhopadhyay 2023's license-fee-slab reading** independently converged upon. *Reject the confident "GATE/checkpoint" gloss for G575* — it is an A13 slot-induced gloss with no independent evidence; "STANDARD-measure" or "assessed" fit the same slot.
- **The composite closing block** (LIPI:1073.1, LIPI:1885.1; `BIRD-hook-X-RECEIVED` at 3 sites): the modularity insight (mass tablets = detached formula) is genuinely novel and matches Mukhopadhyay's mass-produced-license reading of tablets; endorse.
- **The P5 rebus verdict** — the project's single most important deliverable for the field. The harness detected the 6-fish signal (12×, enrichment 1.6, p=0.077) while failing 7-fish (0 vs 8.09 expected), which is exactly what an honest test looks like. Publish this standalone.

**Reject or demand re-labeling:**
- **"RECEIVED/DUE" as the printed gloss on every jar terminal** (all §§1–7 translations): A6 semantics are EXPERIMENTAL analogies; "licensed/authorized/tax-paid" (Mukhopadhyay 2023) fits the identical distribution. Print `⟨CLOSE⟩` or `RECEIVED/LICENSED?`.
- **"twenty(?) jars-of-X" (LIPI:2582.1) and "PAIRED-TEN?" (LIPI:3711.1)**: crescent values are UNPROVEN (A4); the doubling-to-twenty inference is a second unproven step stacked on the first.
- **LIPI:1971.1 (Kish) as "international document ... same record architecture used in external trade"**: one artifact, findspot ≠ production site, and Mesopotamian-context Indus seals are already known — the *reading* is fine, the *trade-architecture inference* overreaches; downgrade to anecdote.
- **"ISSUED?" for G520 arrow** (LIPI:2644.1): the container-vocabulary correlation is suggestive but "outbound vs inbound" imports a full warehouse model from one operator contrast.
- **Intent census bookkeeping**: translations_round2.md reports GATE_FORMULA 20, RECEIPT 322, ENTITLEMENT 344 — these silently merge the `~`-uncertain classes in round2_stats.json (17+3, 311+11, 208+93+28+15). Merged counts must be labeled; 1,087 UNCLASSIFIED (30.3%) should be stated alongside the 88.3% coverage headline, since "coverage" (sign-glossable) and "classified intent" are different denominators and the current prose invites conflation.

---

## 8. Ranked recommendations for the next iteration

1. **Write the Mukhopadhyay related-work/priority section now** (2019 framework; 2023 tax/license semantics; map PF1→terminal operators, CM→A10 connectives, MET→registers; state exactly what the project adds: reading-order gate, held-out protocol, permutation nulls, rebus falsification, K1 correction).
2. **Re-gloss underdetermined operators** (jar, arrow, gate) with alternative-sets; add a discriminating test for receipt-vs-license (e.g., K5 quantity-swap near-duplicates should concentrate on tablets if tablets are transaction records but on *neither* genre if both are licenses).
3. **Test the lapidary hypothesis**: fish-sign texts vs find-context (bead workshops/lapidaries) using existing find_spot metadata — it adjudicates the project's "referents UNKNOWN" against her gemstone reading, in either direction a publishable result.
4. **Rebuild the Yajnadevam rejection** on anachronism + corpus statistics; demote aDNA to context; add a formal kill-test: apply his published sign→phoneme key to the 618 held-out texts and score Sanskrit-likeness against permuted-corpus nulls with the P5 machinery.
5. **Audit corpus provenance** against Fuls 2023 (2nd ed.) and document the Yajnadevam-lineage ingestion; contact Fuls re: ICIT storage-order convention before claiming the reversal discovery as NOVEL in print.
6. **Benchmark against arXiv:2604.17828** and consider targeting the Pierson 2026 "185 readings" preprint with the falsification harness as a demonstration of the referee role.
7. **Fix the intent-census labeling** and add the FSW scorecard subsection.
8. **Do not submit to the TN prize**; publish the held-out protocol + rebus harness as a methods preprint instead.

## 9. Complete URL list
- https://www.nature.com/articles/s41599-019-0274-1
- https://www.ssrn.com/abstract=3184583
- https://www.nature.com/articles/s41599-021-00868-w
- https://www.nature.com/articles/s41599-023-02320-7
- https://doi.org/10.2139/ssrn.4110151
- https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4412558
- https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5079207
- https://thewire.in/history/decoding-the-indus-script-my-findings-and-what-they-challenge
- https://theprint.in/feature/here-are-two-indians-whove-tried-to-crack-the-indus-script-in-last-10-years/2452190/
- https://www.academia.edu/78867798/A_cryptanalytic_decipherment_of_the_Indus_Script
- https://indusscript.net/ · https://github.com/yajnadevam · https://x.com/yajnadevam
- https://yajnadevam.substack.com/p/refuting-the-falsifications-of-my
- https://ugrashravas.github.io/paniniprotocol/
- http://kyabaat.blogspot.com/2025/03/yajnadevams-indus-valley-script.html
- https://www.academia.edu/128566898/A_short_definitive_flaw_in_the_research_work_of_Yajnadevam_on_deciphering_Indus_script
- https://indus-script.com/yajnadevams-false-claim-refuted/
- https://www.rajeshpnrao.com/ · https://homes.cs.washington.edu/~rao/IndusResponse.html
- https://www.science.org/doi/10.1126/science.1170391
- https://arxiv.org/abs/1702.00523
- https://restofworld.org/2022/indus-translation-ai-code-script/
- https://arxiv.org/abs/2604.17828 (Nair 2026, synthetic-baseline scorecard)
- https://arxiv.org/abs/2503.21074 (Tibetan-Yi visual similarity, 2025)
- https://www.researchgate.net/publication/405297740_A_Computational_Decipherment_Hypothesis_for_the_Indus_Script_185_Proto-Dravidian_Readings_Validated_Across_Two_Independent_Corpora
- https://www.epigraphica.de/indus/menueindus.htm · https://tuberlin.academia.edu/AndreasFuls
- https://www.academia.edu/41952485/Ancient_Writing_and_Modern_Technologies_Structural_Analysis_of_Numerical_Indus_Inscriptions
- https://archaeologymag.com/2025/01/prize-offered-to-decipher-indus-valley-script/
- https://www.smithsonianmag.com/smart-news/officials-are-offering-1-million-to-anyone-who-can-decode-this-ancient-script-180985922/
- https://www.business-standard.com/india-news/tamil-nadu-cm-announces-1-million-for-deciphering-indus-valley-script-nc-125020400475_1.html
- https://news.artnet.com/art-world/ancient-indus-valley-civilization-script-1-million-reward-2602431
- https://languagelog.ldc.upenn.edu/nll/?p=68508
- https://safarmer.com/ · https://safarmer.com/fsw2.pdf
