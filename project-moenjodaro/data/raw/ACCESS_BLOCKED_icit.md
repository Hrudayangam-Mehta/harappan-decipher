# ACCESS BLOCKED: ICIT — Interactive Corpus of Indus Texts

- **URL:** https://www.indus.epigraphica.de/
- **Checked:** 2026-07-08 (agent: icit-harappa acquisition pass)
- **Status:** BLOCKED — the entire site (including the landing page) is behind HTTP Basic
  Authentication. No page, export, download, or API endpoint is reachable without credentials.

## Observed behavior

```
GET https://www.indus.epigraphica.de/
HTTP/1.1 401 Unauthorized
Server: Apache
WWW-Authenticate: Basic realm="Enter the general ICIT user connection details"
```

The 401 error page is a generic bilingual (English/German) Apache error document. No
robots.txt-level public content, no terms-of-use page, no self-service registration form,
and no export/download/API documentation is visible from outside the auth wall.

## What the database contains (per the authors' public pages)

- 4,537 inscribed objects, 5,509 texts, 19,616 sign occurrences (Wells & Fuls).
- Tools: searchable sign list, digital corpus of Indus texts, statistical analysis tools,
  spatial distribution mapping of inscribed artefacts.
- Online since 2009. Earlier host (caddy.igg.tu-berlin.de/indus/welcome.htm) reported down
  since June 2021 (Digital Classicist wiki); current host is indus.epigraphica.de.

## How a human can obtain access

- The authors' public info page states: "Ask the administrator (email: fuls(at)epigraphica.de)
  to get access to the database."
  - Public info page: https://www.epigraphica.de/indus/menueindus.htm
  - Mirror at TU Berlin: https://www.user.tu-berlin.de/fuls/Homepage/indus/menueindus.htm
  - Alternate contact reported by third-party sources: andreas.fuls(at)tu-berlin.de
- There is a help document referenced on the info page: `help_onlinedatabase.pdf`
  (on epigraphica.de; not fetched in this pass).
- No evidence of any bulk export, CSV/JSON download, or API even for registered users;
  access appears to be interactive/query-based. Confirm with the administrator.

## Alternative legitimate acquisition routes (print/ebook)

- Fuls, Andreas (2022/2023). *Corpus of Indus Inscriptions* (ebook; sold via Amazon Kindle,
  ISBN/ASIN B0CCL11SSJ) — a published corpus derived from the ICIT data.
- Wells, Bryan K. (2011). *Epigraphic Approaches to Indus Writing* (Oxbow Books).
- Wells, Bryan K. & Fuls, Andreas — various papers on mathematical epigraphy of the
  Indus script (e.g. Fuls 2021 lecture "Mathematical epigraphy and the Interactive Corpus
  of Indus Texts (ICIT)").

## Citation

Wells, Bryan K. & Fuls, Andreas. *Interactive Corpus of Indus Texts (ICIT)*, online database,
https://www.indus.epigraphica.de/ (online since 2009). Contact: fuls(at)epigraphica.de.

## Licensing / terms

Unknown — not visible outside the auth wall. The Digital Classicist wiki entry carries its own
CC-BY notice for the wiki text only; that does NOT apply to ICIT data. Assume all ICIT data is
copyright Wells & Fuls until the administrator states otherwise.

## Recommendation

Email Andreas Fuls (fuls@epigraphica.de) requesting research credentials for a
non-commercial Indus-script corpus project, and ask explicitly about (a) bulk export,
(b) permitted redistribution of derived sign sequences, (c) preferred citation.
Do NOT scrape or attempt to bypass the auth wall. No rows were generated for this source.
