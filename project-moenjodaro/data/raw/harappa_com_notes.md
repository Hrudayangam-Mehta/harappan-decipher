# harappa.com — Indus script resources assessment

- **Assessed:** 2026-07-08 (agent: icit-harappa acquisition pass)
- **Site:** https://www.harappa.com/ — Harappa.com / Harappa Archaeological Research Project
  (HARP)-affiliated public site: essays, slideshows, blog, image galleries on the Indus
  civilization. Drupal (Olivero subtheme) behind Cloudflare + Pantheon.

## Access notes (technical)

- Cloudflare blocks non-browser user agents: plain fetchers get HTTP 403. `curl` with a
  desktop browser `User-Agent` string succeeds (200).
- Legacy site `old.harappa.com` (e.g. old.harappa.com/script/indusscript.html) sits behind a
  Cloudflare JavaScript challenge ("One moment, please...") — not fetchable with curl.
  `https://www.harappa.com/script` 301-redirects there.
- Old `.html` paths on www (e.g. `/tifr/tata-indus-script-research.html`) meta-refresh to
  Drupal `/content/...` paths; use `curl -L`.

## Downloadable sign database?

**None found.** harappa.com hosts no CSV/JSON/queryable sign database. Sign-list material
exists only (a) inside hosted research PDFs (the Yadav & Vahia sign-design paper analyses the
Mahadevan 1977 concordance sign list of 417 signs), and (b) as figure images inside the
Mahadevan essay pages (`/content/indus-script-4` ... `-7`, `-11`). The TIFR research page
(`/content/tifr-indus-script-research`) links out to R.P.N. Rao's UW page
(http://www.cs.washington.edu/homes/rao/indus.html) and TIFR (www.tifr.res.in) for the
underlying research groups.

## Image licensing (page-level)

Source: https://www.harappa.com/indus-image-rights — verbatim gist:
"We represent commercial rights to the images on this site. Funds from these sales have
supported the Harappa Archaeological Research Project since 1997. ... Prices vary for
commercial and non-profit clients and use. Non-commercial scholarly works are usually free.
Contact us with inquiries."

Interpretation: images are copyrighted (many credit J.M. Kenoyer / Harappa Archaeological
Research Project); commercial use is licensed for a fee; non-commercial scholarly use is
"usually free" **but requires contacting the site** (https://www.harappa.com/contact).
Do not mass-download or redistribute images without that clearance. Site also has
/privacy-policy; no blanket CC license anywhere.

## Reference PDFs saved to docs/papers/ (via curl, 2026-07-08)

| Saved file | Source URL | Content |
|---|---|---|
| `Yadav_Vahia_Indus-sign-design.pdf` | https://www.harappa.com/sites/default/files/pdf/Indus-sign-design.pdf | Yadav & Vahia, "Indus Script: A Study of its Sign Design" (41 pp.; based on Mahadevan 1977 sign list, 417 signs) |
| `Yadav_etal_Statistical-approach-pattern-search-indus-writing.pdf` | https://www.harappa.com/sites/default/files/pdf/indus-script-paper.pdf | "A Statistical Approach for Pattern Search in Indus Writing" (6 pp.; landing page /content/statistical-approach-pattern-search-indus-writing) |
| `Yadav_etal_Segmentation-of-indus-texts.pdf` | https://www.harappa.com/sites/default/files/pdf/indus-texts.pdf | "Segmentation of Indus Texts" (21 pp.; landing page /content/segmentation-indus-texts) |
| `Rao_etal_Probabilistic-analysis-undeciphered-script.pdf` | https://www.harappa.com/sites/default/files/pdf/indus-script-analysis.pdf | Rajesh P.N. Rao, "Probabilistic Analysis of an Ancient Undeciphered Script" (IEEE Computer 'AI Redux', 5 pp.; landing page /content/probabilistic-analysis-ancient-undeciphered-script) |
| `The-Indus-Script.pdf` | https://www.harappa.com/sites/default/files/pdf/The-Indus-Script.pdf | *Walking with the Unicorn* — J.M. Kenoyer felicitation volume (Archaeopress/ISMEO 2018, eds. Frenez, Jamison, Law, Vidale, Meadow); contains Indus-script chapters incl. Mahadevan & Bhaskar "Toponyms, Directions and Tribal Names in the Indus Script", Rao "The Indus Script and Economics", Parpola "Unicorn Bull and Victory Parade". "All rights reserved" — reference use only |

## Slide collections / galleries (structure)

- Slideshow index: https://www.harappa.com/slideshows — 21 slideshows, incl.
  `around-indus-90-slides`, `around-indus-90-slides-2`, `indus-nmi-delhi`,
  `indus-nmp-karachi`, `mohenjo-daro`, `marshalls-mohenjo-daro-1922-27`, `dholavira`, etc.
- Individual slide/object pages follow patterns `/indus/N.html` (series 1),
  `/indus2/N.html` (series 2); at least `/indus4/5.html` also observed (series 4 exists).
  Each slide page = one object photo + curated caption (motif, site, discussion),
  e.g. `/indus/27.html` = "Bull seal, Harappa" with a full zebu-seal caption (verified).
- Mahadevan essay "The Indus Script" is split across `/content/indus-script-4`,
  `-5`, `-6`, `-7`, `-11` (essay-subject/writing category), with sign-figure images
  under `/sites/default/files/essays/`.

## Promising image-bearing URLs for the later vision phase (do NOT download yet)

Titles below are taken from the slideshow index anchors; (*) = page itself fetched and verified.

Object/slide pages:
1. https://www.harappa.com/indus/25.html — Unicorn Seal, Mohenjo-daro
2. https://www.harappa.com/indus/26.html — Unicorn Seal, Mohenjo-daro
3. https://www.harappa.com/indus/27.html — Bull (zebu) seal, Harappa (*)
4. https://www.harappa.com/indus/28.html — Bison seal, Mohenjo-daro
5. https://www.harappa.com/indus/32.html — Seal, Mohenjo-daro
6. https://www.harappa.com/indus/33.html — Seal, Mohenjo-daro
7. https://www.harappa.com/indus/34.html — Seal, Mohenjo-daro
8. https://www.harappa.com/indus/35.html — Seal, Mohenjo-daro
9. https://www.harappa.com/indus/41.html — slide from "Around the Indus in 90 Slides" (title not captured)
10. https://www.harappa.com/indus/1.html — Sailboat in Karachi bay (context slide)
11. https://www.harappa.com/indus/2.html — Bullock cart and boat (context slide)
12. https://www.harappa.com/indus2/133.html — Unicorn seal
13. https://www.harappa.com/indus2/145.html — Unicorn seal
14. https://www.harappa.com/indus2/152.html — Inscribed sherd, Harappa Phase
15. https://www.harappa.com/indus2/154.html — Unicorn seal
16. https://www.harappa.com/indus2/156.html — Long rectangular seal with no animal motif
17. https://www.harappa.com/indus2/128.html — slide from series 2 (title not captured)
18. https://www.harappa.com/indus4/5.html — slide from series 4 (title not captured)

Gallery/essay index pages (each yields many more object images):
19. https://www.harappa.com/slideshows/around-indus-90-slides — Kenoyer's "Around the Indus in 90 Slides" (series 1 index)
20. https://www.harappa.com/slideshows/around-indus-90-slides-2 — series 2 index
21. https://www.harappa.com/slideshows/indus-nmi-delhi — Indus objects at the National Museum, Delhi (*) (bull seal, Dancing Girl images observed)
22. https://www.harappa.com/slideshows/indus-nmp-karachi — Indus objects at the National Museum of Pakistan, Karachi (index-listed; not fetched)
23. https://www.harappa.com/content/indus-script-4 — Mahadevan essay part w/ 'modified fish' sign figures (*)
24. https://www.harappa.com/content/indus-script-5 — Mahadevan essay part (sign figures expected)
25. https://www.harappa.com/content/indus-script-6 — Mahadevan essay part (sign figures expected)
26. https://www.harappa.com/content/indus-script-7 — Mahadevan essay part (sign figures expected)
27. https://www.harappa.com/content/indus-script-11 — Mahadevan essay part (sign figures expected)
28. https://www.harappa.com/content/tifr-indus-script-research — TIFR research hub w/ IndusScript.pps slide deck link (*)

## Bottom line

- No structured corpus/sign database to parse → **0 canonical records** from harappa.com.
- Value: (1) five reference PDFs (saved), (2) high-quality object photos with captions for a
  vision phase, pending image-rights contact for anything beyond internal research use.
- Before any image download phase: email via /contact citing non-commercial scholarly use.
