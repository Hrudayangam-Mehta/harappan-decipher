# Project Moenjodaro — An Open Decipherment Platform for the Harappan Script

A full-stack research attempt at the Indus Valley (Harappan) script: unified corpus,
statistical structure analysis, direct AI vision reading of seals, hypothesis scoring,
and an interactive research portal. Built by Claude Fable 5 operating as an autonomous
archaeo-linguistic research system.

**Status: Phase 1 (corpus construction) in progress.**

## What this is — and is not

- It **is** a serious, reproducible, open attempt to push the decipherment frontier:
  every claim is tied to recomputable statistics, tagged with a confidence tier, and
  tested against a held-out 15% of the corpus that is quarantined during hypothesis formation.
- It is **not** a claimed decipherment. No public-evidence method can currently deliver a
  full phonetic reading of this script (no bilingual, mean text length 4.4 signs).
  See `docs/FABLE_DECIPHERMENT_METHODOLOGY.md` §3 for the honest ceiling.

## Layout

```
project-moenjodaro/
  data/raw/        # cloned/downloaded sources, verbatim (9 repos + archives)
  data/processed/  # canonical per-source CSVs, master corpus (csv/json/sqlite), held-out set
  data/derived/    # annotations, sequence stats, networks
  scripts/         # every parser & analysis script (re-runnable)
  reports/         # research outputs (structure, vision, decipherment, experiments)
  docs/            # schema, methodology, paper notes
  web/             # Next.js research portal
  logs/            # per-agent and run logs
  RESEARCH_LOG.md  # dated lab notebook
```

## Data sources

Primary: Yajnadevam/ICIT digitization (`lipi`, `indus-website`, `SSC` repos), mayig CISI/Parpola
corpus, DM-BiCLab seal image datasets, ivc2tyc sign images, Mahadevan 1977 (Archive.org),
plus paper datasets (arXiv:2604.17828 lineage). Full provenance: `reports/corpus_coverage.md`.
Interpretive layers of sources (e.g. Sanskrit readings in the Yajnadevam corpus) are quarantined
in sidecar files and never treated as ground truth.

## Reproduction

```powershell
python -m venv .venv
.\.venv\Scripts\pip install pandas numpy scipy networkx matplotlib scikit-learn requests beautifulsoup4 lxml tqdm Pillow rich openpyxl
# 1. Re-run per-source parsers
.\.venv\Scripts\python scripts\parse_lipi.py        # (one per source)
# 2. Build master corpus + concordance + held-out split
.\.venv\Scripts\python scripts\build_master.py
# 3. Analysis battery
.\.venv\Scripts\python scripts\analysis_baselines.py
```

## Confidence tiers used everywhere

`VERIFIED` — survived held-out test + adversarial review ·
`SUPPORTED` — statistically significant on the working set ·
`HYPOTHESIS` — coherent, not yet tested ·
`EXPERIMENTAL` — exploratory method, may be wrong.
