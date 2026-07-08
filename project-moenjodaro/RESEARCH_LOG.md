# RESEARCH LOG — Project Moenjodaro

## 2026-07-08 — Session 2: Phase 5 + decipherments + Phase 6 launch

### Phase 5a (analysis_phase5.py → phase5_patterns.json)
- Decomposition: numerals = 21.9% of all tokens; [num][fish] +28% after DC-1 decomposition.
- Register algebra: 215 adjacent composites, (2,2)×70 modal; S→L order 77% adjacent vs 65% separated (H2 ✓).
- Doublets: 10 near-duplicate pairs differ ONLY in quantity (3↔4, 1↔2, 2↔3, 2↔crescent) — receipts.
- H1 additive-numerals: composite 8/9 spellings (20) > single-sign (14) ✓ weak.
- H3 office-mark site exclusivity: NEGATIVE — headers are universal categories w/ regional taste; A8 downgraded.
- H4: G400 comb = tablet-specific closer (20.5% vs 2.7% seals, 7.6×); jar universal ✓.
- H5: duplicates concentrate in tablets ✓. MDL: 8.1% bigram compression gain over shuffle.

### decipherments/ (NEW — user-requested)
- generate_decipherments.py: functional readings for all 3,593 working texts, 78.4% mean
  token coverage, 86-gloss lexicon, ZERO phonetic assumptions, A1–A12 manifest with falsifiers.
- Showcase: accounting tablets (`2₂ 1₁ TWENTY? 1₂ RECEIVED`), ledger lines (`2 FISH 2 FISH 2`),
  cross-site same-template office-headed entitlements. Tier: EXPERIMENTAL throughout.

### Phase 6 workflow launched (wf_90dad1f3-561): website + Mahadevan integration + rebus test.

### Session 2 (continued): round-2 decipherment + agent results
- **Rebus stress test (P5) — REFUTATION-leaning**: fish=mīn-as-star-name fails corpus-wide:
  no 6/7 enrichment (perm p=0.86); [7][FISH] = 0 vs 8.1 expected (p=2.7e-4, significant
  AVOIDANCE); fish z-profile matches counted-commodity (1.04) not headers (4.76);
  [FISH][G090 servant] construction = 0 vs 10.5 expected (p=2.7e-5). Sole survivor:
  [6][FISH] exists 12× (weak, p=0.077). Discovered new fixed formula [G017 7ₛ][G575 GATE][G740].
- **Mahadevan audit — data REJECTED**: holdatllc/div3/glossa-lab "M77" corpora fail
  authenticity (13.6% ≈ chance length agreement vs lipi; evidence-free crosswalks;
  internal contradictions). 0-row source emitted + ACCESS_BLOCKED_mahadevan.md.
  No fabricated data entered the corpus. Genuine M77 digitization remains an open need (RMRL outreach).
- **Round-2 decipherment**: intent-first reading (10 intent classes, 2,506 texts typed,
  136 family-propagated), 99 slot-induced glosses (A13) → coverage 88.3% (+10pts),
  930 full-coverage len≥4 texts (+363). New insights: composite closing blocks shared
  by tablets and long seals; gate-fee construction; arrow-terminal=issue documents w/
  container vocabulary; Kish (Mesopotamia) seal follows identical grammar.
- decipherments/: round2_readings.csv, round2_induced_lexicon.csv, round2_intents.csv,
  round2_stats.json, translations_round2.md.

### Website (Phase 6) — LIVE
- Next.js 14 portal built by agent (13/13 pages, exit 0): 9 routes — /, /corpus, /signs
  (interactive top-100 browser), /visualizations (entropy funnel + Benford charts),
  /hypotheses, /decipherment, /experimental (violet-banner showcase + A1–A12),
  /methodology, /about. Museum aesthetic (stone/parchment/terracotta/teal,
  Cormorant Garamond + Inter), TierBadge component throughout.
- **Hosted locally: http://localhost:8420** (production `next start`, portable Node
  v20.19.4 from session scratchpad — note: scratchpad is session-scoped; for a
  permanent server install Node system-wide and run `npm run start -- -p 8420` in web/).
- All 9 routes verified HTTP 200.

## 2026-07-08 — Session 1 (continued): Phases 2–3

### Phase 3 battery (reports/structural_analysis.md)
- **Reading-order canonization**: ICIT-lineage corpora store VISUAL L→R = reverse reading order.
  Proven via G740 jar-terminal test. All battery stats recomputed in reading order.
- Terminal class: G740 jar (25% of finals), G400, G390, G520, G090, G700, G405/407, G151/154...
- Initial class: lens/diamond family G820/G861/G817/G920 + G140, G550, G692...
- Entropy funnel: initial z=+2.7 ABOVE null, final z=−12.5 below → header/payload/suffix record shape.
- Numerals: value dist 2≫1>3≫rest (2 = 51%; anti-Benford AND anti-tally); registers co-occur
  (247 texts short+long, 176 crescent+stroke) → multi-register denominations, not allographs.
  [numeral][FISH] construction quantified (G032→G220 66×...); [CRESCENT][G740 jar] closing formula.
- Louvain: 17 communities recover header/payload/suffix + TWO fish-counting clusters unsupervised.
- Cross-site: MD vs Harappa — initial-slot JS 0.257 > terminal 0.190 > null p95 0.137:
  shared closing grammar, site-specific openings.
- K1 CORRECTION: uniqueness is AT/BELOW frequency-preserving shuffle null on every stratum
  (Kriger's 98.3%-vs-91% not reproduced; his null looks wrong). K5 middle-substitution REPLICATES
  (21 medial / 2 initial / 0 final on his stratum). K3 funnel strong.

### Phase 2 vision (reports/vision_analysis.md, disagreement_cases.md)
- Discovered 8,722 local seal photos (lipi/public/seal_images, 253MB) — full CISI plate rehost.
- Rendered + vision-read ALL 698 font glyphs → gsign_visual_taxonomy.csv (numeral registers,
  fish family, jar dynasty, lens initials identified by shape).
- Blind-read audit ×9: damage-0 agreement 75–100% family-level, order preserved; template grammar
  visible sign-for-sign on M-245 and M-357.
- DC-1 finding: catalogs LEXICALIZE [strokes][fish][strokes] as one sign (G226 etc.) —
  numeral context is undercounted; decomposition sensitivity analysis queued.

## 2026-07-08 — Session 1: Environment + Corpus Acquisition

### Environment
- Windows 11, Python 3.12.9, venv at `.venv` with pandas/numpy/scipy/networkx/sklearn/matplotlib/bs4/lxml/tqdm/Pillow/rich/openpyxl. Verified `ENV OK`.
- Directory tree created per project plan.

### Source discovery (web)
- **arXiv:2604.17828** confirmed real: "How Non-Linguistic Is the Indus Sign System? A Synthetic-Baseline Scorecard" (Ashish Nair).
  Uses ICIT/Yajnadevam corpus: 1,916 dedup inscriptions, 11,110 tokens, 584 sign types. Code "on request" → ACCESS_BLOCKED candidate.
- **Yajnadevam GitHub**: `indus-website` (SQL relational corpus), `lipi` (live app: inscriptions.csv 5,680 rows w/ CISI ids,
  sites, motifs, direction, +###-###+ sign codes, image mapping JSON 241KB), `SSC` (scraped corpus segments + valid.csv 3,086 rows).
- **mayig/indus-valley-script-corpus**: per-artifact JSON, CISI-style IDs (M-1A), Parpola sign codes + feature vectors.
- **DM-BiCLab/Deep-Learning-...**: JCAA 2025 paper repo (NEH grant PR-290075-23), ASR-net + MI-net, seal images.
- **oohalakkadi/ivc2tyc**: undergrad thesis, IVC vs Tibetan-Yi corridor script sign images (arXiv:2503.21074 related).
- **varundataquest/Indus-Valley-Text-Analysis**: ICIT text analysis notebooks (may embed corpus extracts).
- **ramnerd/IVC_script_decoded**, **agnelsh/ivc_script**: hobbyist decipherment attempts w/ datasets.
- **Mahadevan 1977** scanned on Archive.org (TheIndusScript.TextConcordanceAndTablesIravathanMahadevan). Machine-readable M77: hunting.
- ICIT online (indus.epigraphica.de): 4,537 objects / 5,509 texts / 19,616 sign occurrences — interactive, downloadability unknown.
- Kaggle: "Im-417-150 Indus Script Sign Dataset" (2024) — needs auth check.

### Acquired (git shallow clones into data/raw/)
indus-website, Deep-Learning-in-Archiving-Indus-Script-and-Motif-Information, ivc2tyc,
indus-valley-script-corpus (mayig), Indus-Valley-Text-Analysis, IVC_script_decoded, ivc_script, lipi, SSC. All OK.

### Key decision
- Canonical schema pinned in `docs/CANONICAL_SCHEMA.md` v1.0. Sign systems: G (Yajnadevam/ICIT numeric), P (Parpola), M (Mahadevan), W (Wells).
- Yajnadevam Sanskrit readings are quarantined to a sidecar claims file — hypothesis, not ground truth.
- Parse fan-out via workflow: one agent per source (9 agents, run wf_97d1a7fc-78e).

### Provenance discoveries (major)
1. **SSC = raw scrape of ICIT itself** (indus.epigraphica.de/icitview.php, per Scrape.ipynb):
   5,319 records, 702 unique signs. lipi text overlap 95.1% → lipi is ICIT-derived + Yajnadevam
   metadata enrichment. Therefore our G codes ARE ICIT/Wells sign numbers. Cite Wells & Fuls.
2. **mayig repo = Kriger's 2026 corpus exactly**: 179 MD unicorn seals, 182 sign types (matches
   his published numbers 1:1), Parpola sign codes. His K1–K5 exact values captured in
   `docs/kriger_2026_notes.md` (98.3% vs 91% null uniqueness; entropy dip at pos-4; 8 near-dup
   pairs varying middle-only).
3. **Images**: lipi `seal_id_and_image_mapping.json` → 3,318 CISI-keyed artifacts with photos at
   `https://indusscript.net/seal_images/<file>` (verified live). License: CISI plates rehosted —
   treat as research-use, credit CISI.
4. **DM-BiCLab**: no data in repo (on-request only) → ACCESS_BLOCKED_dmbiclab.md. Their grapheme
   labels use undocumented hex codes; no concordance possible from repo alone.
5. arXiv:2604.17828 + 6 methods papers downloaded to docs/papers/.
6. Tamil Nadu $1M Iravatham Mahadevan Prize (Jan 2025) — field context.

### Dataset milestone (Phase 1 complete)
- All 4 inscription-bearing sources parsed to canonical schema (lipi 5,680 / ssc 5,319 /
  indus-website 2,543 / mayig 179). Workflow agents for lipi/induswebsite hit a session limit
  AFTER writing their outputs — files intact, reports verified.
- Master built: 13,721 records → **4,305 primary artifact-texts**; SSC demoted via verbatim
  text match (4,345 rows); CISI-base linking across catalogs (2,375 linked artifacts);
  **284 P↔G sign-concordance candidates (95 with ≥2-artifact support)** from positional voting.
- **Held-out set frozen**: 625 records (14.5%), seeded/stratified; working set 3,680.
- **Replication audit PASSED** on arXiv:2604.17828 lineage: N/tokens/types/Zipf/mean/hapax all
  within ~1%; conditional entropy matches under block-entropy-difference estimator (3.324 vs
  3.232; plain-bigram estimator gives 3.727 — estimator identified via variant sweep).
- Kriger uniqueness replicates: 98.9% (complete+unique view) vs his 98.3%.
- Pushed to GitHub (commit d117126 + milestone commit).

### Scripts authored
- `scripts/build_master.py` — merge, CISI-linking, primary election, P↔G sign-concordance voting,
  canonicalization (G→C backbone), guarded 15% stratified held-out split, sqlite/csv/json emit.
- `scripts/analysis_baselines.py` — replication battery under 4 corpus views (A all / B complete /
  C unique texts / D complete+unique) incl. 1,000-shuffle uniqueness null.
- `docs/FABLE_DECIPHERMENT_METHODOLOGY.md` — the P1–P8 protocol contract for Phases 2–5.
