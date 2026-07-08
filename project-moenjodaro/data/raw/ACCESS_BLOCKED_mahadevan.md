# ACCESS_BLOCKED: Mahadevan 1977 (M77) corpus — no authentic machine-readable copy on hand

Status: 2026-07 audit (agent_mahadevan2). Every candidate file in
`data/raw/mahadevan/` failed the authenticity/quality audit, so
`data/processed/source_mahadevan.csv` was emitted with 0 rows.
See `data/processed/report_mahadevan.json` and `logs/agent_mahadevan2.log`.

## What the authentic source is
Mahadevan, Iravatham. 1977. *The Indus Script: Texts, Concordance and Tables.*
Memoirs of the Archaeological Survey of India No. 77. New Delhi: ASI.
- 2,906+ texts across Mohenjo-daro, Harappa, Chanhudaro, Lothal, Kalibangan
  and minor sites (NO Dholavira/Rakhigarhi — excavated after 1977).
- 417-sign list; texts printed in READING order, normalized left-to-right.

## What we have and why it is unusable
- `data/raw/mahadevan/M77_djvu.txt` + `archive_metadata.json`: ABBYY FineReader
  OCR of the archive.org scan (item
  `TheIndusScript.TextConcordanceAndTablesIravathanMahadevan`, uploaded 2019).
  The concordance pages are printed sign drawings + tabular numbers; OCR cannot
  recover sign codes (glossa-lab's attempt produced 60% invalid codes).
- `data/raw/mahadevan/holdatllc/indus_corpus_2.csv`: fabricated/synthetic
  sequences with real-looking frequency marginals (below-chance agreement with
  the lipi G-corpus on CISI-matched artifacts; anachronistic sites; invented
  sequential "cisi_number" ids). Do not ingest.
- `data/raw/mahadevan/div3_ivs_corpus*.csv`: verbatim duplicate of the
  Yajnadevam/lipi corpus already ingested as `source_lipi.csv` (G codes, not M77).
- `data/raw/mahadevan/glossa-lab/*`: OCR-derived reconstructions and
  mutually contradictory crosswalks; the lab's own advisory and quality report
  flag the material. Do not ingest.

## How a human can obtain authentic M77 data
1. Manual/vision digitization of the archive.org scan of M77 Part II (Texts):
   ~3,573 printed lines with text number, site code and sign-number sequences.
   The page images (600 ppi JP2/PDF) are good; only OCR fails. A supervised
   vision-model pass with human verification against the printed sign list is
   feasible (see glossa-lab/NOTEBOOK_OCR_ADVISORY.md for cost/model options,
   but apply it to the M77 concordance pages, not the notebooks).
2. Roja Muthiah Research Library (RMRL, Chennai) holds Mahadevan's papers and
   possibly machine-readable concordance material; an outreach draft exists at
   `data/raw/mahadevan/glossa-lab/RMRL_OUTREACH_EMAIL_DRAFT.md`.
3. Interactive Corpus of Indus Texts (ICIT, Fuls & Wells) contains M77
   concordance links per inscription; contact Dr. Andreas Fuls (TU Berlin) for
   an export with M77 text numbers (also yields a real ICIT<->M77 concordance).
4. Published partial M77 tables (sign frequency/positional tables in the book's
   Tables section) can validate any future digitization: sign 342 (jar) is the
   most frequent sign and predominantly text-final.

Do not invent rows; do not re-ingest the rejected files without new evidence.
