# Canonical Corpus Schema (v1.0)

Every per-source parser writes `data/processed/source_<name>.csv` (UTF-8, comma-separated,
header row, fields quoted when needed) with EXACTLY these columns, in this order.
Unknown values = empty string. NEVER invent content: if the source does not state it, leave it empty.

| # | Column | Type | Rules |
|---|--------|------|-------|
| 1 | Artifact_ID | str | Source-native primary ID, prefixed by source tag, e.g. `LIPI:1.1`, `MAYIG:M-1A`, `IWDB:17`, `SSC:1500.2` |
| 2 | Corpus_Source | str | One of: `lipi`, `indus-website`, `mayig`, `ssc`, `dmbiclab`, `mahadevan`, `icit-scrape`, `other:<name>` |
| 3 | Find_Spot | str | Site name as given (e.g. `Mohenjo-daro`, `Harappa`, `Alamgirpur`) |
| 4 | Site_Region | str | Region if given (e.g. `Lower Indus`, `Eastern Headwaters`) |
| 5 | Object_Type | str | Source vocabulary preserved (e.g. `SEAL:SS`, `TAG`, `POT:T:g`, `TABLET`) |
| 6 | Material | str | e.g. `Steatite`, `Clay`, `Terracotta` |
| 7 | Image_URL | str | Direct URL or repo-relative path to image if available |
| 8 | Image_License | str | License/attribution note if known, else empty |
| 9 | Sign_Sequence_Original | str | VERBATIM from source, untouched (e.g. `+423-003-001+`) |
| 10 | Sign_Sequence_Normalized | str | Space-separated tokens with system prefix, source order preserved (NO reversal): `G423 G003 G001` |
| 11 | Canonical_Sign_Sequence | str | LEAVE EMPTY — filled at merge time |
| 12 | Sign_System | str | `G` = Yajnadevam/ICIT numeric glyph codes; `P` = Parpola; `M` = Mahadevan 1977; `W` = Wells; `other:<desc>` |
| 13 | Reading_Direction | str | `R/L`, `L/R`, `unknown` — as stated by source; do NOT infer |
| 14 | Motif_Class | str | Normalized to: `unicorn`, `bull`, `zebu`, `elephant`, `rhinoceros`, `tiger`, `buffalo`, `goat`, `pashupati`, `swastika`, `geometric`, `other:<desc>`, `none`, `` (unknown) |
| 15 | Stroke_Mark_Count | int | Count of stroke-numeral tokens in sequence IF the source distinguishes them; else empty |
| 16 | Date_BCE_Start | int | Only if source states a dating; else empty |
| 17 | Date_BCE_End | int | Only if source states a dating; else empty |
| 18 | Damage_Level | int 0–5 | Mapping: complete+Good/Fair=0; complete+worn=1; chipped=2; damaged/partial=3; fragment=4; illegible fragment=5. Empty if no condition info |
| 19 | Inscription_Length | int | Token count of Sign_Sequence_Normalized (integer, computed) |
| 20 | Duplicate_Of | str | Artifact_ID of the record this duplicates (e.g. `LIPI:1.1`) if source marks it (lipi `ref:` notes); else empty |
| 21 | Record_Confidence | float 0–1 | `0.5*complete + 0.3*(1 - Damage_Level/5) + 0.2*has_site`; if condition unknown use 0.5 for that term. Round to 2 decimals |

## Sign token normalization
- Numeric codes: strip `+`/`-` separators, zero-pad to 3 digits, prefix with system letter → `G017`.
- Special markers: keep source damage/uncertain markers as `?` token (e.g. ICIT `000` = illegible → `G000`).
- Multi-line inscriptions: if source separates lines, join lines with ` / ` (space-slash-space) in both sequence columns; count `/` as 0 length.
- NEVER reverse sequences at parse stage. Record direction; merge stage handles orientation.

## Sidecar outputs (per source, when available)
- `data/processed/sidecar_<name>_signs.csv` — sign inventory: `Sign_ID,Sign_System,Description,Unicode_Or_Image,Frequency`
- `data/processed/sidecar_<name>_concordance.csv` — any cross-catalog ID mappings found: `From_System,From_ID,To_System,To_ID,Evidence`
- `data/processed/sidecar_<name>_iconography.csv` — extra iconography features: `Artifact_ID,Feature`
- `data/processed/sidecar_<name>_similarity.csv` — sign-similarity/allograph pairs: `Sign_ID_1,Sign_ID_2,Source_Evidence`
- `data/processed/report_<name>.json` — parser report: `{"source", "records", "records_with_text", "unique_signs", "fields_populated": {...}, "anomalies": [...], "access_blocked": [...]}`

## Prohibitions
- Do not fabricate sign sequences, translations, or datings.
- Do not copy Yajnadevam's Sanskrit readings into any reading/translation field of the canonical record —
  they are one researcher's hypothesis. Put them in a sidecar `sidecar_lipi_claims.csv` if parsed.
- If a source is inaccessible (auth wall, dead link), write an `ACCESS_BLOCKED_<name>.md` stub in
  `data/raw/` describing the URL, what it contains, and how a human could obtain it. Do not invent rows.
