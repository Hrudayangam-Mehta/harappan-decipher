# Corpus Coverage Report — Harappan Master Corpus v1.0
**Date:** 2026-07-08 · **Build:** `scripts/build_master.py` · **Master:** `data/processed/harappan_corpus_master.{csv,json,sqlite}`

## 1. Headline numbers

| Quantity | Value |
|---|---|
| Total records ingested (all sources) | **13,721** |
| Primary artifact-texts after cross-source dedup | **4,305** |
| — with sign sequence | 4,305 (100%) |
| — with photograph URL | 1,705 (40%) |
| — with motif/iconography data | 2,873 (67%) |
| Unique sign types (G system, incl. damaged-context variants) | 651 (working set) / 714 (raw lipi) |
| Mean / median / max inscription length | 3.97 / 4 / 17 signs |
| Reading direction | R/L 3,359 (78%) · L/R 125 · unknown 816 |
| CISI-linked artifacts across ≥2 catalogs | 2,375 |
| P↔G sign-concordance candidates (≥2-artifact support) | 95 (of 284 voted) |
| Held-out quarantine set (frozen, stratified, seeded) | **625 (14.5%)** — `held_out_test_set.csv` |
| Working set for all hypothesis formation | **3,680** — `harappan_corpus_working.csv` |

Object types (primaries): SEAL 1,928 · TABLET 728 · UC 611 · POT 383 · TAG 179 · other ~476.
Top sites: Mohenjo-daro 1,289 · Harappa 1,154 · Dholavira 278 · Lothal 135 · Kalibangan 132 · Chanhu-daro 65 · +46 more sites.
Top motifs: unicorn 1,077 · none 1,154 · gaur 118 · bull 50 · elephant 43 · zebu 40 · rhinoceros 27.

## 2. Sources ingested

| Source | Records | Sign system | Role in master | License/provenance |
|---|---|---|---|---|
| `lipi` (yajnadevam) | 5,680 | G (ICIT/Wells numeric) | **Backbone**: richest metadata (site, region, material, motif, condition, CISI ids, 2,946 image links), internal duplicate links (2,071) | GPL-3 repo; underlying data = ICIT (Wells & Fuls); images = CISI plates rehosted at indusscript.net |
| `ssc` (yajnadevam) | 5,319 | G | Same ICIT scrape at raw stage; 4,345 demoted as verbatim duplicates of lipi; ~900 contribute texts/variants lipi lacks | scraped from indus.epigraphica.de (Scrape.ipynb) |
| `indus-website` (yajnadevam) | 2,543 | G | Cross-verification corpus (96.5% sequence agreement with lipi); glyph inventory w/ names (700), 69 allograph pairs, iconography features, museum + dimensions | GPL-3; same ICIT lineage — this is the corpus arXiv:2604.17828 used (2,511 raw / 584 types ≈ our 2,536 / 591) |
| `mayig/indus-valley-script-corpus` | 179 | **P (Parpola)** | CISI-keyed Parpola encodings of MD unicorn seals = **Kriger 2026's exact corpus**; enables P↔G concordance voting; per-sign damage/allograph features | MIT, Michael Carlson 2024, WIP digitization of CISI |
| `dmbiclab` | 0 | M labels | ACCESS_BLOCKED (datasets on request; NEH PR-290075-23); 79-row sign-label sidecar recovered from notebooks | CC0 repo shell |
| Mahadevan 1977 acquisitions | pending parse | M | `data/raw/mahadevan/`: M77 OCR text, holdatllc corpus (M77 numbering), glossa-lab M↔P crosswalks — **not yet integrated** (next build) | Archive.org scan; holdatllc/glossa-lab provenance under audit |
| Kaggle Im-417-150 | images | M-class | 417 sign classes × 150 images (sign-glyph training set) — reserved for vision phase | Kaggle dataset (storesource, 2024) |
| Zenodo 21158710 (ivc2tyc v1.0.0) | images | — | Indus + Proto-Cuneiform/Proto-Elamite/Yi sign-image sets for cross-script visual comparison | Zenodo archive |

Empty placeholders: `source_icit-harappa.csv`, `source_papers.csv` (those agents produced notes/PDFs, no inscription records — correct behavior).

## 3. Access-blocked ledger
- **ICIT live database** (indus.epigraphica.de): no export/API; we hold the 2021-era scrape via SSC. → `data/raw/ACCESS_BLOCKED_icit.md`
- **DM-BiCLab image datasets**: on-request only. → `data/raw/ACCESS_BLOCKED_dmbiclab.md`
- **arXiv:2604.17828 code**: "upon request / upon acceptance"; no URL in PDF. Replicated independently instead (§4).
- CISI print volumes I–III: not digitized openly; plate photos partially available via indusscript.net rehost.

## 4. Pipeline validation — replication audit (PASSED)

Replication of arXiv:2604.17828 on its own corpus lineage (`replicate_arxiv_subset.py`, `entropy_variant_check.py`):

| Metric | Paper | Ours | Δ |
|---|---|---|---|
| Raw inscriptions | 2,511 | 2,536 | +1.0% |
| Raw tokens | 11,110 | 11,135 | +0.2% |
| Sign types | 584 | 591 | +1.2% |
| Exact-dedup N | 1,916 | 1,914 | −0.1% |
| Zipf slope | −1.492 | −1.489 | ✓ |
| Mean length | 4.42 | 4.39 | ✓ |
| Hapax rate | 33.2% | 33.7% | ✓ |
| Conditional entropy | 3.232 | 3.324 (block-entropy difference estimator) | ✓ estimator identified; plain bigram estimator gives 3.727 — both reported |

Full-corpus baselines (working set, 4 views) in `data/derived/sequence_stats/baseline_replication.{json,md}`.
Kriger's 98.3% uniqueness replicates as 98.9% on the complete+unique view (D).

## 5. Known gaps & planned fixes
1. Mahadevan M-system corpus (holdatllc/div3) not yet parsed into `source_mahadevan.csv` → M↔G concordance missing (crosswalk files acquired, quality audit pending).
2. SSC rows carry no site metadata; the ~900 non-duplicate SSC primaries have empty Find_Spot.
3. `UC` object-type code and `other:*` motif codes need legend resolution against ICIT documentation.
4. Stroke_Mark_Count populated only for the mayig P-system records; G-system numeral sign list to be derived in Phase 3 from the indus-website glyph names.
5. Dating fields empty corpus-wide (no source provides per-object dates; site-period tables could add coarse ranges later).
