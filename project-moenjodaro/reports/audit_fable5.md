# Translation Audit — Rounds 4–6, LEX4, Constellations, and Legacy Files
**Chief translation auditor · 2026-07-08 · Scope:** the 12 flagship sentences (round-5 synthesis = `CURATED` dict in `scripts/build_deciphered_texts.py`, published on /deciphered and in `texts_deciphered_catalog.md`), `round4_new_decipherments.md`, `round6_constellations.md` + `lex4_period_labels.csv` + `constellation_readings.csv`, and the uncorrected legacy files `translations_round2.md` / `showcase.md`, checked against `ASSUMPTIONS.md` (A1–A15) and `reports/expert_panel_review.md`.

**Verified spine (not contradicted by this audit, used as the E-standard):** R-to-L reading order; [NUM][NOUN] 5:1 rightward binding; [CRESCENT][JAR] 20:1; terminal concord > genre (z=27.3 vs 12.2); jar-close never standalone (0/123), 25% of finals; HEADER+2 bonded 96–100% fixity; 95% within-text non-repetition; value-2 = 51% of numeral tokens.

**Classification used throughout:**
- **E** — evidenced by the project's own verified/held-out statistics (numerals, positions, bonded pairs, replications, twins).
- **C** — reasonable convention, *only if it is labeled as such where the reader sees it* (e.g. "received/due" for G740 under A6-EXPERIMENTAL; "house-mark/office" under A8-weakened; register names for ₁/₂; "twenty?" under A4).
- **I** — invention: no internal statistic, no labeled assumption, or a label that was stripped between lens report and synthesis. Content glosses on UNREAD signs are always I.

**Headline verdict: FAIL as canonical translations.** In 9 of the 12 flagship sentences, inventions (I) outnumber evidenced content words (E). The round-5 synthesis systematically launders `[SPECULATION]` tags out of the lens reports; LEX4 re-embeds retracted semantics into "period labels"; and four claims the expert panel formally retracted survive verbatim in `translations_round2.md` and `showcase.md`. Round 4 is the only document that largely passes (with edits). The structural spine itself is sound and is *undersold* by the invented prose.

---

## 1. The laundering mechanism (systemic finding)

The single most important defect is procedural, not lexical. Compare:

- `panel_sentences_field_archaeologist.md` T2: "the beast being fed is the corporate image of the supplier **[SPECULATION]**" … "certified by the bison house and released for dispatch."
- `round5_meaningful_sentences.md` T2 SYNTHESIS: *"…certified by the [bison|unicorn] corporation and released for dispatch."* — no label.
- `build_deciphered_texts.py` CURATED → website: *"certified by the bison corporation and released for dispatch. (HEADER+2 = fused emblem, bonding 100% fixity)"* — the only parenthetical retained is the one that makes the sentence sound *more* validated.

Same pattern for "crescent-term" (archaeologist: "unit or period word … **[SPECULATION]**" → synthesis: "at the crescent-term", flat) and "first grade" (archaeologist invention, no supporting sign at all → synthesis of T10/T11, flat). The synthesis step selectively deleted the speculation labels and kept the statistics-sounding parentheses. That is the opposite of the panel's correction #7 (weak prose must be visibly flagged).

## 2. Quiet re-entry of retracted claims

| # | Retraction (expert_panel_review.md) | Where it re-enters | Severity |
|---|---|---|---|
| R1 | "Fee/tariff/checkpoint glosses **withdrawn** to 'template T-G17' pending evidence" (§2.2) | `lex4_period_labels.csv` G575 = "gateway with a peg **[checkpoint?]**"; `constellation_readings.csv` rows 55, 146 carry "[checkpoint?]" into readings; `showcase.md` LIPI:1898.1 "plausibly a **checkpoint** or storehouse seal"; `translations_round2.md` §2 retains the entire gate-fee section, including "at the **gate/checkpoint** — received", "**fee**, standard measure, or **tariff** unit", and the claim "stacked-7 **exclusively** in this construction" which the panel *proved false* (17/51) | HIGH — a disproven exclusivity claim and a withdrawn gloss are still published uncorrected |
| R2 | "'Intent-first reading raised coverage +10 pts' is **retracted**; honest net ≈ +4.6 pts; A13 = positional bookkeeping, not semantics" (§2.1) | `translations_round2.md` header "Coverage 78.4%→88.3%" and §"What round 2 changed" item 1: "intent-first reading works … raised coverage +10 points" — verbatim, unflagged | HIGH |
| R3 | Kish downgraded to "Indus-grammar text found at Kish" (§2.6) | `translations_round2.md` §5 still headed "**International document**" and reads "An Indus-grammar **commercial** document that **traveled** to Mesopotamia" | MEDIUM |
| R4 | Census must split firm vs propagated (GATE_FORMULA 17+3~, LEDGER_MULTI 46+43~) (§2.4) | `translations_round2.md` census: "LEDGER_MULTI 89 … GATE_FORMULA 20" — unsplit | MEDIUM |
| R5 | "Renderings resting on conf≤45 glosses **are marked ⚠ in the showcase files**" (§2.7) | There is not a single ⚠ in `showcase.md` or `translations_round2.md` (grep-verified). The panel document claims a correction that was never applied | HIGH — the review asserts compliance that does not exist |
| R6 | Rightward binding mandatory; "affected showcase texts flagged" (§2.3) | Round-5 T12 binds registers **leftward** and misreports them (see §3, T12); no flags exist in showcase.md | HIGH |
| R7 | H3-negative: headers are NOT site/issuer stamps; A13 carries no semantics | Round 5/6 re-personify headers wholesale into acting parties: "The Oval house **takes in**", "the heavy-X linkman **books**", "**sealed by the officer** of…", "**certified by the dancer-official**" — office prose re-entering at scale after the panel reduced office labels to bookkeeping | HIGH |

## 3. Text-by-text audit of the 12 flagship sentences (round-5 synthesis voice)

Content words are classified E/C/I; ratio = E:C:I. "Content word" = every load-bearing noun/verb/modifier in the published sentence.

### T1 · LIPI:3633.1 (M-1328) — E:C:I ≈ 4:5:3
*"Office of the marked-fish jar-store: the standard lot — three great measures, one small of veined leaf, one of pipal leaf — booked in."*
- **"Office of"** — I. There is **no header sign** in this text (initial sign is G233, a fish). Round 4's own analysis calls the head slot a *commodity classifier* proven by the G520 head-swap pair. Round 5 promotes it to an office without any new evidence.
- **"jar-store"** — I. G705 is a measured-container sign (conf 45, ⚠ in round 4); "store" is invented.
- **"the standard lot"** — I. Derived from the duplicate's existence; duplication proves *replication of the record*, not that the text says "standard lot". Also note round 5's gloss "duplicate proves an office title, not a person" is a non sequitur: one holder can own two objects carrying the same text.
- E: three, one, one, list structure. C: marked-fish, veined-leaf, pipal, great/small (register convention), "booked in" (re-voiced A6 close).

### T2 · LIPI:3561.1 (M-1226) — E:C:I ≈ 3:4:5
*"From the [Two-Oval] house: cured fish of two grades with three great jar-measures — certified by the bison corporation and released for dispatch."*
- **"certified by the bison corporation"** — I, I, I. **No evidence anywhere in the project ties the animal motif to certification.** The animal is not in the sign text. Round 5's own convergence #4 says the motif "brands the *holder*", subordinate to the formula. The certification claim was `[SPECULATION]`-tagged in the archaeologist lens and laundered (§1). ("Bison" for a gaur is defensible — gaur = Indian bison — but the seal catalog says gaur.)
- **"cured"** — I. Curing is a lens hypothesis about fish diacritics; no internal statistic distinguishes drying/salting/cured from any other variant meaning.
- **"released for dispatch"** — C+I. G520 = ISSUED? (conf 50) licenses *one* labeled verb; the doubled ceremony is padding.
- **"From the"** — I (invented ablative). E: two fish signs (two variants), three; the HEADER+2 bond (fixity 1.0) is E as *structure*. C: house, grades, great, jar-measures ⚠.
- Internal inconsistency: the operator voice asserts the bonded "2" is emblem-not-count, while the printed suffix voice of the same text counts it ("two small measures each"). Both cannot be canonical.

### T3 · LIPI:3278.1 (M-868) — E:C:I ≈ 3:4:5
Same frame; *"certified by the unicorn corporation and released for dispatch"* — identical defects.

### T4 · LIPI:1020.1 — E:C:I ≈ 5:5:6
*"Lens-house consignment: two small and two great measures of fish, roofed-fish and leaf; three small at the crescent-term; two great of pole-crates — raked in, all received."*
- **"Lens-house"** — I as printed. G921 is UNREAD in the catalog (the site shows tier UNREAD); reading it as a G920 allograph is LEAP-2, labeled in round 3, unlabeled here.
- **"consignment"** — I (imported from the archaeologist lens).
- **"at the crescent-term"** — I, and worse: it **contradicts A4**, under which crescents are denominations (the [CRESCENT][JAR] 20:1 closing formula is the spine evidence *for* the denomination reading). Reading G900 as a calendar term is a `[SPECULATION]`-tagged lens idea laundered into synthesis.
- **"pole-crates"** — I. G590 is glossed STANDARD/"standard on a pole" everywhere else in the project. "Crates" appears from nowhere.
- **"raked in"** — I. G405 = CLOSED?(rake): a close of unknown flavor (A6). The verb is shape theater.
- Also: the sentence distributes 2₁, 2₂ across "fish, roofed-fish and leaf" — but the sequence is [2₁][2₂][FISH][FISH₃][LEAF₂]: two numerals, three nouns. Any distribution is unlicensed.

### T5 · LIPI:228.1 — E:C:I ≈ 3:4:2
*"Received: two great, one small; one great more at the double-crescent term — settled."*
- **"at the double-crescent term"** — I; contradicts the project's own showcase reading of the *same text* ("composite total ~24 if crescent=10", A4/A5). The synthesis silently swapped a denomination for a date.
- **"settled"** — I; there is one terminal, already rendered "Received".
- **"more"** — C at best (A5 additive composition is EXPERIMENTAL and unlabeled here).

### T6 · LIPI:2853.1 (M-357) — E:C:I ≈ 2:4:5
*"Spoked-lens establishment: one leaf-lot of crossed fish, processed at the rake-frame and re-packed in leaf — certified by the dancer-official, booked in."*
- **"processed at the rake-frame"** — I×2. **G472 is UNREAD** (tier UNREAD in the catalog). The synthesis gives an unread sign both a shape identity ("rake-frame") and an event ("processed at").
- **"re-packed in leaf"** — I. The LEAF₂ repetition is real and rare (E, against a 95% non-repetition baseline); "two packing stages" is a story about it.
- **"certified by the dancer-official"** — I + C/I. G100 = person-sign, conf ≤49 (A9 EXPERIMENTAL). "Certified by" is invented; nothing in the corpus statistics associates person-signs with certification.

### T7 · LIPI:2768.1 (M-245) — E:C:I ≈ 1:2:8 — worst in set
*"The Oval house takes in two lots of striped-cone goods from the three-peaks country via the lens-house station, under the four-branch standard — jarred, pronged shut, and booked."*
- **"takes in two lots"** — I + double-counting: T2's operator voice declares HEADER+2 a fused emblem ("2 is part of the emblem, not a count"); here the *same bonded pair* G817+G002 is read as a count. The synthesis uses whichever reading the sentence needs.
- **"striped-cone goods"** — I. G503 is a header-class sign (OFFICE-CONE under A8; "kiln/brick-stack" in LEX4). Reading it as a commodity contradicts both of the project's own glosses.
- **"from the three-peaks country"** — I. G460 PEAKS → toponym + ablative, invented. This is geography prose of exactly the kind (gates, stations, checkpoints, routes) the panel withdrew.
- **"via the lens-house station"** — I. **G921 is UNREAD**; "station" + route "via" invented.
- **"jarred, pronged shut, and booked"** — I theater. G760+G740 is a bonded compound close (fixity 0.95 — E as structure); it licenses one labeled close, not a three-verb pageant.
- The honest content of this text: a chain of header/emblem-class signs, **no numerals bound to commodities, no fish, no leaf** — and the translation invents an entire import transaction.

### T8 · LIPI:2832.1 — E:C:I ≈ 3:5:8
*"Spoked-lens establishment: two units — roofed, crossed and dotted fish grades — cleared for dispatch; the Y-jars pronged shut and booked; annex: three great measures attested by the lens-in-lens, the claw, and the Archer of the Y-branch, for the Oval house."*
- **G466 and G953 are UNREAD and silently omitted** from the sentence — the reader cannot see that 4/17 signs are unread.
- **"attested by the lens-in-lens, the claw"** — I×2 on UNREAD signs (G809, G308). Round 3 honestly bracketed these; round 5 makes them witnesses.
- **"the Archer of the Y-branch"** — I. G390 is a *terminal-class* sign (CLOSED?, A6); re-reading it as a title element contradicts the project's own terminal classification.
- **"for the Oval house"** — I (invented dative; G817's non-initial function is unknown).
- **"cleared for dispatch" / "pronged shut and booked"** — the doubled-verb theater again.

### T9 · LIPI:3077.1 — E:C:I ≈ 3:4:5
*"The heavy-X linkman books the bird-and-hook goods, and likewise the veined leaf — he being the Archer of the Bud-Standard — one double-measure, one single (standard issue)."*
- **"the heavy-X linkman"** — I. G692+G060 are a header + linker (bonded, fixity 1.0 — E as structure); personifying them as an acting individual is invention and R7 re-entry.
- **"bird-and-hook goods"** — I. The project's own group meta for the [BIRD·HOOK·X] block says "**meaning unknown**". "Goods" asserts a referent class.
- **"the Bud-Standard"** — LEAP-3, labeled in round 3, unlabeled here → I as printed.
- **"(standard issue)"** — I: round 5 itself lists three competing voices for the [1·G840·1] block (ration/term-date/countersign) and then prints one as settled.
- Contrast round 3's rendering of the same text, which was honest and should be restored.

### T10 · LIPI:2551.1 — E:C:I ≈ 3:5:8
*"Double-gable bureau standing order — one measure of roofed and plain fish, dispatched under the heavy-X hook and booked — sealed by the officer of the hatched-pennant, rayed-circle and notched-diamond emblems — one double-measure, one single, first grade."*
- **"Double-gable bureau"** — I. Welds G920 (HYPO) + one G482 gable (HYPO) into a named institution; "double" corresponds to nothing.
- **"standing order"** — I.
- **"sealed by the officer of the … rayed-circle and notched-diamond emblems"** — I×4. "Sealed by" and "officer" invented; **"rayed-circle" (G192) and "notched-diamond" (G871) are content glosses on UNREAD signs**.
- **"first grade"** — I, flagged specifically: the tail is [G001][G840][G001]. Both G001s are already consumed by "one double-measure, one single". **"First grade" has no sign left to stand on.** Nothing anywhere licenses "grade": G840 is DOUBLE-LENS-GOOD?/balance-pans (HYPO), and the only "grade" machinery in the project (fish diacritics; LEAP-6 G455) involves neither sign. It is a free-floating invention imported from the archaeologist lens.

### T11 · LIPI:2757.1 — E:C:I ≈ 3:4:6
*"…sealed by the Four of the bowtie-hook house — one double-measure, one single, first grade."*
- **"the Four"** — G004 = numeral 4 (E); reading it as a collective noun is the Dravidian *nalvar* speculation, labeled SPEC in the suffix voice but printed unlabeled in the operator voice.
- **"bowtie-hook house"** — I on UNREAD G099, G535. **"first grade"** — I, as in T10.
- The E-core here is genuinely strong (identical 9-sign record, divergent 6-sign tails; LEAP-1 party-signature reading tested and *rejected*, p=0.46) — and the honest, more interesting fact ("the tails differ and we proved we don't know what they are") is replaced by invented signatures.

### T12 · LIPI:3150.1 — E:C:I ≈ 5:4:4, plus one outright ERROR
*"Spoked-lens establishment, two units: two great of Y-leaf, two of fish, two small of roofed-fish — with the whisk-bearer attending — one great lot to the diamond-house; ledger line left open."*
- **Register/binding ERROR (R6 re-entry).** Sequence: G820 **G002 G803** | **G032 G220** | **G002 G235** | **G002 G140** | G850 G031. Under the project's own held-out-verified rightward binding: **2₁(small)→leaf, 2₂(great)→fish, 2₁→roofed-fish, 2₁→whisk-bearer**. The published sentence says "two **great** of Y-leaf, two of fish, two **small** of roofed-fish" — it binds leftward and swaps the registers, the exact defect the panel corrected in §2.3, and it drops the 2₁ bound to the whisk-bearer.
- **"one great lot to the diamond-house"** — inverted order (G850 precedes G031) plus invented dative; under rightward binding the final 1₂ dangles nounless, which actually *supports* the open-entry reading.
- **"ledger line left open"** — E, and genuinely good: no terminal, against a corpus where 25% of finals are jar-closes. The best sentence-fragment in round 5.

**Round-5 aggregate: E 39 : C 50 : I 65.** Inventions are the plurality of content words across the flagship set; in 9/12 texts I > E.

## 4. LEX4 "period labels" audit (`lex4_period_labels.csv`, round 6 header)

"Child-eye, **period-true** voice" is itself unfalsifiable theater — no evidence bears on what a Harappan child (or scribe) perceived. Beyond the framing, the labels smuggle semantics in three ways:

1. **Retracted claim re-entry:** G575 "gateway with a peg **[checkpoint?]**" (R1). The panel withdrew checkpoint semantics entirely; the bracket reintroduces it in the layer that every constellation reading inherits.
2. **Confidence-mark stripping:** G617/G615 "[allotment]" (prior: ALLOTMENT**?**), G760 "[authority close]" (prior: RECEIVED-BY-AUTHORITY**?**), G520 "[dispatch close]" (prior: ISSUED**?**). Dropping the question marks upgrades A6-EXPERIMENTAL semantics silently.
3. **Fresh inventions presented as observations:**
   - The **fish-curing industry**: G240 "trussed fish (tied for drying)", G235 "fish under a drying roof", G233 "gutted fish (scored)", G231 "salted fish (dotted)", G243 "fresh fish (scaled)". The internal evidence says only: fish variants are distinct signs, counted, in distinct numeric company. Drying racks, salting, gutting and freshness are read off graph diacritics with zero support. This resurrects the round-5 lens *hypothesis* (fish diacritics = processing grades) as a settled taxonomy.
   - G090 "standing person **[recipient]**" — "recipient" is new semantics with no source anywhere in the project (prior gloss: PERSON/SERVANT).
   - G590 "standard on a pole **(procession sign)**" — processions never appear in any analysis.
   - G840 "two balance-pans **(a weighing)**" — the weighing event is invented; prior gloss had "?".
   - G176 "rope knot **[binds the record]**" — function invented from shape metaphor.
   - G388 "pipal leaf **(the king-tree)**" — smuggles the SPEC-labeled Dravidian *aracan* (pipal/king) overlay into a "period" label.
   - G550 "drum / hourglass **toy**", G503 "**kiln / brick-stack**", G920 "**cargo-boat (hull + load)**" — iconographic guesses stated flat; G503 and G920 flip functional class (header/office → object) with no reconciliation against A8.
   - G435 "**fishhook**" (prior: "(hook)") — the shape-only "fish-" prefix manufactures a fishing lexical field: see C5 below.

## 5. Constellations audit (`round6_constellations.md`, `constellation_readings.csv`)

- The combinatoric fact (order-free trios recurring in ≥8 texts) is E. But **C1 (G002+G740+G861) and C2 (G002+G220+G740) are frame artifacts**: G861+G002 is a bonded emblem (fixity 0.96) and G740 is the default close (25% of finals). Their co-occurrence in 61/59 texts is the template, not a discovery; presenting them as "constellations" inflates trivia.
- **C5 (G255 perched bird + G435 "fishhook" + G690 crossed sticks) — the "fisher's consignment" problem.** This trio is precisely the project's own **mass-formula closing block** whose group meta says "**meaning unknown**" and whose bondedness (BIRD+hook 0.97, hook+X 0.96) makes it a frozen institutional formula. Relabeling G435 "fishhook" (shape alone) and printing it inside fish-heavy texts invites the reading of a fishing kit / fisher's consignment. Nothing ties the hook graph to fishing; the E-facts are its bonding, its mass replication on tablets, and its embedding as a terminator at 3+ sites. Any "fisher" gloss is I.
- Every constellation reading inherits the LEX4 bracket semantics ([record closed], [dispatch close], [checkpoint?], [house-mark]), so the whole file silently republishes A6/A8 experimental semantics — and one retracted claim — as period narration.

## 6. Round 4 audit (`round4_new_decipherments.md`) — PASS with edits

The most disciplined document in the set: ⚠ on weak glosses, dual terminal voices, replication and minimal-pair arguments, photo checks. Three edits required:
1. **"two individuals don't share an 8-sign 'name'; one consignment record is copied twice"** — overreach. A single holder can own two objects with one text; duplication proves reproduction, not office-hood. Round 5 then inflates this to "duplicate **proves** an office title" (T1) — strike "proves".
2. **Mixed binding without a stated rule:** [G705][G033] is read "three jar-measures" (numeral binding leftward onto the container) in the same sentence where [G001][G806] binds rightward. The container-then-count construction may be real (PMI 4.0), but it must be declared as a distinct measure-phrase convention, or rendered neutrally ("jar-unit: three").
3. "vision-validated 7/7" and damage-consistency claims are unverifiable from the repo as stated; they should cite the image files and score sheet.

## 7. Legacy files (`translations_round2.md`, `showcase.md`) — non-compliant

See §2 (R1–R5). These files predate-in-logic but share a date with the panel review, which claims its corrections were applied to them ("marked ⚠ in the showcase files"). They were not. Either apply the corrections in place or stamp both files "SUPERSEDED — see expert_panel_review.md §2" at the top. Specific lines that must not stand as published: `translations_round2.md` lines 15–19 (gate/checkpoint/fee/tariff + false exclusivity), line 55 ("+10 points"), §5 heading ("International document"), line 58 ("gate+7ₛ=checkpoint fee"); `showcase.md` line 56 ("plausibly a checkpoint or storehouse seal").

---

## 8. CORRECTED MASTER TRANSLATION SET (new canonical renderings)

Rules: E-material in roman; *C-material italicized* (each C word rests on a labeled assumption: A6 close-semantics, A8 house-mark, A3 registers, A4 crescents, A7 noun-hood, ⚠ = conf ≤45). UNREAD signs stay visible as [Gxxx]. Registers rendered ⟨A⟩ = short-stroke, ⟨B⟩ = long-stroke, ⟨S⟩ = stacked (values relative, unproven). No animals, no certification, no places, no dates, no grades.

**T1 · M-1328 / LIPI:3633.1** (+ verbatim duplicate SSC:3500-4000:146; head-swap pair SSC:2000-2500:324)
> Marked-fish [head/classifier slot]: *jar-unit*⚠ three⟨B⟩; one⟨A⟩ *veined-leaf good*; one⟨A⟩ *pipal good* — *received/due* (‖ *-CLOSE suffix*).
> The identical 8-sign record recurs on a second object of a different type, and the same 7-sign body recurs with the head swapped — the head slot is a variable classifier. Whether it names a commodity class, a person, or an office is undetermined.

**T2 · M-1226 / LIPI:3561.1** (twin of M-868)
> *Oval house-mark* with bonded "2" (fixity 1.00 — emblem or count, undecided): marked-fish, roofed-fish; *jar-unit*⚠ three⟨B⟩ — *issued* (‖ *arrow-class close*, concord-selected by counted nouns).
> Same frame as M-868 with only the two fish slots refilled: a standard two-commodity form. The gaur is the seal's iconography, not part of the written text; no evidence connects it to certification or to any corporate body.

**T3 · M-868 / LIPI:3278.1**
> *Oval house-mark* with bonded "2": plain-fish, dotted-fish; *jar-unit*⚠ three⟨B⟩ — *issued* (‖ *arrow-class close*).
> Twin of M-1226 (unicorn iconography). The frame is proven by replication; the fish-variant slots are its only variables.

**T4 · LIPI:1020.1**
> [G921 — unread; *curve house-mark variant* only if LEAP-2 is accepted] X-mark: 2⟨A⟩, 2⟨B⟩ — fish, roofed-fish, *veined-leaf*⚠ (numeral-to-noun pairing ambiguous: two numerals, three nouns); 3⟨A⟩, *twenty?*, 2⟨B⟩; *standard-sign*⚠ — *rake-family close* — *received/due*.
> A multi-commodity, multi-register record, fully glossed except one sign; the crescent is a *denomination* under A4, value unproven — not a date.

**T5 · LIPI:228.1**
> 2⟨B⟩ · 1⟨A⟩ · *twenty?* · 1⟨B⟩ — *received/due*.
> A numbers-only docket. If crescents compose additively with strokes (A4+A5, both unproven), the total ≈ 24 base units; the commodity was supplied by context, as with Uruk numerical tablets (*analogy*).

**T6 · M-357 / LIPI:2853.1**
> *Wheel house-mark*: one⟨A⟩ *veined-leaf*⚠, crossed-fish, [G472 — unread], *veined-leaf*⚠, *person-sign (role?)* — *received/due*.
> The leaf sign repeats around the fish — a genuinely rare event against the 95% non-repetition norm. Its function (bracketing? two entries?) is unknown; no packing, processing, or certification can be read from it.

**T7 · M-245 / LIPI:2768.1**
> *Oval house-mark* with bonded "2"; *cone-mark*⚠; three-peaks sign⚠; [G921 — unread]; four-branch-pole sign⚠ — *by-authority*⚠ + *received/due* (bonded compound close, fixity 0.95).
> A chain of header/emblem-class signs with no bound quantities and no commodity signs, ending in the doubled jar close seen on prestige objects. Content undetermined: this text tells us about the *closing morphology*, not about goods, places, or routes.

**T8 · LIPI:2832.1** (17 signs, longest)
> Block A — *Wheel house-mark*: 2⟨A⟩; roofed-fish, crossed-fish, dotted-fish; *issued*; [G466 — unread]; *jar-unit₂*⚠ — *by-authority*⚠ *received/due*.
> Block B (annex) — three⟨B⟩ [G809 — unread, in the counted-good slot per LEAP-4]; [G308 — unread]; bowman-sign⚠; *close*; *oval house-mark*; [G953 — unread].
> 13/17 signs glossed, 4 unread. A two-block compound document; who or what the annex signs name is unknown.

**T9 · LIPI:3077.1** (three chained blocks)
> Entry 1 — *X house-mark* + *link*: [BIRD·HOOK·X closing block — bonded, mass-replicated, function unknown] — *received/due*.
> Entry 2 — *X house-mark* + *link*: *veined-leaf good*⚠ — *received/due*.
> Annex — bowman-sign⚠; [G374 — unread; *office-satellite* only under LEAP-3]; one⟨A⟩ [G840⚠] one⟨A⟩.
> The closest thing in the corpus to a page with three entries under one mark. The [1·G840·1] tail is a frozen block shared with T10/T11; ration-unit, term-date, and countersign readings all remain open.

**T10 · LIPI:2551.1** (counterfoil twin A)
> *Curve house-mark*: one⟨A⟩ roofed-fish, plain fish — *issued*; *X house-mark* + *link*, gable-sign⚠ — *received/due*; tail: *pennant*⚠, [G192 — unread], [G871 — unread], one⟨A⟩ [G840⚠] one⟨A⟩.
> Shares its first nine signs verbatim with LIPI:2757.1; only the tails differ. The party-signature reading of such tails was tested and rejected (LEAP-1, p=0.46) — the tails are a variable slot of unknown content. No officer, no seal-er, no grade.

**T11 · LIPI:2757.1** (counterfoil twin B)
> [Identical 9-sign record as T10] — tail: four⟨A⟩ (‖ *collective 'the Four'*, SPEC), [G099 — unread], [G535 — unread], one⟨A⟩ [G840⚠] one⟨A⟩.
> One shared transaction record, two divergent tails on two differently-decorated seals: the strongest internal evidence that tail blocks vary by holder while the record is fixed.

**T12 · LIPI:3150.1** (11 signs, no terminal)
> *Wheel house-mark* with bonded "2": 2⟨A⟩ *veined-leaf*⚠; 2⟨B⟩ fish; 2⟨A⟩ roofed-fish; 2⟨A⟩ whisk-bearer-sign⚠; *diamond mark-2*⚠ 1⟨B⟩ — and no closing sign: an open (unclosed) record, against a corpus where a quarter of finals are jar-closes.
> N.B. rightward binding corrected: the leaf takes 2⟨A⟩ and the plain fish 2⟨B⟩ — round 5 had these registers swapped — and the final 1⟨B⟩ has no following noun, consistent with the open entry.

### Corrected LEX4 labels (worst offenders → replacements)
| Sign | Published | Corrected |
|---|---|---|
| G575 | gateway with a peg [checkpoint?] | gateway/portal-shaped sign [template T-G17 slot; function withdrawn per panel §2.2] |
| G233 | gutted fish (scored) | fish with interior score-marks (variant meaning unknown) |
| G231 | salted fish (dotted) | fish with a dot (variant meaning unknown) |
| G240 | trussed fish (tied for drying) | fish crossed by bands (variant meaning unknown) |
| G235 | fish under a drying roof | fish under a roof-stroke (variant meaning unknown) |
| G243 | fresh fish (scaled) | fish with scale-marks |
| G435 | fishhook | hook shape [second element of the bonded BIRD·HOOK·X block, meaning unknown] |
| G090 | standing person [recipient] | standing person [role unknown] |
| G590 | standard on a pole (procession sign) | pole with attachment ("standard"?, *convention*) |
| G840 | two balance-pans (a weighing) | double-lens / paired-pans shape ⚠ (referent unknown) |
| G176 | rope knot [binds the record] | rope-knot shape (pre-terminal affinity; function unknown) |
| G388 | pipal leaf (the king-tree) | pipal leaf |
| G520 | arrow [dispatch close] | arrow [close; *'issued' voice experimental*] |
| G617/G615 | sown field plot [allotment] | gridded-plot sign [*allotment?* — A6 experimental] |
| G550 | drum / hourglass toy [house-mark] | hourglass shape [*house-mark*, A8] |
| G503 | kiln / brick-stack | tiered-cone shape [*header-class*, A8 — object identity unknown] |
| G920 | cargo-boat (hull + load) [house-mark] | loaded-curve shape [*house-mark*, A8 — 'boat' unverified] |

### Corrected constellation C5
> C5 = the bonded closing block [BIRD · HOOK · X] (pair fixities 0.97/0.96), mass-produced alone on tablets and embedded as a terminator in long texts at 3+ sites. Function unknown; a frozen institutional formula is the best-supported description. It is not fishing tackle, and no "fisher" reading is licensed by anything in the project.

---

## 9. Style rules for all future renderings (enforceable)
1. No content word may outrank its gloss confidence: conf ≤45 ⇒ ⚠ visible in the sentence, not only in a table.
2. UNREAD signs appear as [Gxxx] in every published sentence; never skip, never shape-gloss into narrative.
3. One close, one verb: a terminal licenses exactly one labeled verb (no "jarred, pronged shut, and booked").
4. Numerals bind rightward, always; any leftward (measure-phrase) construction must be declared as a named convention before use.
5. Lens `[SPECULATION]` tags are load-bearing: synthesis may drop a claim or keep its tag, never keep the claim and drop the tag.
6. Iconography (animals) is never rendered as text content; no certification, corporation, or agency may be attributed to a motif.
7. Retracted claims may be republished only inside a visible retraction notice; every legacy file carries a supersession stamp.
8. A sign may not switch functional class (header ↔ commodity ↔ terminal) between texts without a declared, tested rule.
9. Bonded HEADER+2 must be read the same way (emblem or count) across all texts until the recount (round-5 queue item 1) decides it.
10. "Period-true" and similar authenticity framings are banned; labels are modern conventions and say so.
