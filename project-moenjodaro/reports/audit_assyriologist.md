# Audit — Assyriological / Administrative-Text-Editorial Review of Rounds 4–6
**Reviewer persona:** editor of Ur III and Old Assyrian administrative texts; ATU/proto-cuneiform conventions (Nissen–Damerow–Englund school). **Scope:** `round4_new_decipherments.md`, `round5_meaningful_sentences.md`, `round6_constellations.md` + `lex4_period_labels.csv`, `translations_round2.md`, `showcase.md`, `ASSUMPTIONS.md`, checked against `expert_panel_review.md` and the underlying CSVs (`readings_all.csv`, `bonded_pairs.csv`, `texts_deciphered_catalog.md`, `round3_long_texts.md`, the four `panel_sentences_*` lens reports).

**Verified spine respected throughout this audit** (and by me below): R→L reading order; [NUM][NOUN] 5:1; [CRESC][JAR] 20:1; terminal concord > genre (z=27 vs 12); jar-close never standalone, 25% of finals; fish=star refuted; HEADER+2 bonded 96–100% fixity; non-repetition 95%; value-2 = 51% of numeral tokens. Nothing below contradicts these; everything below is about what has been **built on top of them without license**.

---

## PART I — Findings

### A. Retracted claims quietly reintroduced (the most serious category)

**A1. LEAP-1 ("rare tail signs = party signatures") — REJECTED in round 3, reintroduced wholesale in round 5.**
`round3_long_texts.md` §4 is unambiguous: the party-signature hypothesis for rare tail signs was tested (`signature_block_test.py`, enrichment 1.24×, Fisher p=0.458), **rejected**, and "no PARTY-SIGN glosses were added anywhere." `ASSUMPTIONS.md` A14 repeats the rejection. Yet:
- Round 5, T10 synthesis: *"sealed by the officer of the hatched-pennant, rayed-circle and notched-diamond emblems"* — G368 G192 G871, two of them UNREAD rare signs, rendered as a three-emblem countersignature. This **is** LEAP-1, renamed.
- Round 5, T11: *"the Four of the bowtie-hook house"* — G004 G099 G535 (G535 rare, unread) as a signing collective.
- Round 5, T8: *"annex: three great measures **attested by** the lens-in-lens, the claw, and the Archer of the Y-branch"* — G809, G308 (n=4), G953 read as witnesses.
- Round 5, T9: *"**certified by** the Archer at the Bud-Standard."*
- `texts_deciphered_catalog.md` lines 503, 514, 525, 536 print these same countersignature readings as the "operator voice" of record.
"Countersigned / attested by / sealed by / certified by" are synonyms of "party signature." A hypothesis that failed its own pre-registered test may not return as prose. The comparativist lens marked these [speculation]; the round-5 SYNTHESIS lines and the catalog dropped the labels.

**A2. Gate/checkpoint semantics — withdrawn by the panel (correction #2), still live in two places.**
- `translations_round2.md` §2 still reads *"a fee, standard measure, or tariff unit tied to a gate/checkpoint operation"* and renders LIPI:1536.1 *"at the gate/checkpoint — received"*, and still asserts the falsified exclusivity claim ("The stacked-7 exclusively in this construction"; the panel found 17/51). The file was never edited; the promised ⚠ marks (panel correction #7) were never applied to it.
- `lex4_period_labels.csv` line 47: `G575, gateway with a peg [checkpoint?]` — the withdrawn functional gloss re-enters the base lexicon inside a bracket, from which round 6 propagates it into every reading containing G575.

**A3. "Intent-first reading raised coverage +10 points" — retracted by the panel (correction #1), still printed.**
`translations_round2.md` line 55: *"Intent-first reading works: classifying document type before glossing raised coverage +10 points."* The panel retracted exactly this sentence (dead-code bug; honest net ≈ +4.6 pts; A13 = positional bookkeeping, not semantics). The census (§"Intent census") also still prints GATE_FORMULA 20 and LEDGER_MULTI 89 without the firm/propagated split the panel required (17+3~, 46+43~), and §5 still headlines Kish as an **"International document"** / "commercial document... external trade" after the panel downgraded it to "Indus-grammar text found at Kish." If a file is superseded, it must say so at the top; a reader of `translations_round2.md` today receives four retracted claims as current.

**A4. Leftward quantity binding — corrected by the panel (correction #3), reintroduced in the flagship reading of round 4.**
Round 4 announces "strict rightward quantity binding" and then renders M-1328 as *"three jar-measures"* (G705·G033 = JAR-then-3: the numeral bound LEFT to the container) while rendering G001·G806 rightward ("one leaf-good") **in the same sentence**. M-1226 repeats it ("three jar-measures"), as do the catalog and round 5 ("three great jar-measures"). The honest alternatives are never shown: either (a) [container][numeral] is a distinct measure-phrase construction — which must be claimed and tested explicitly, since it inverts the verified [NUM][NOUN] order — or (b) under A5, 3₂+1₁ composes and binds rightward to LEAF, giving a materially different text. Round 4 silently picks (a) while claiming to obey the rule that forbids it.

**A5. The Dravidian *aracan* rebus — declared SPECULATIVE overlay in round 5 §"changed" item 5, smuggled into the base lexicon.**
`lex4_period_labels.csv` line 28: `G388, pipal leaf (the king-tree)`. "King-tree" is the *arasu/aracan* (pipal=king) pun — a phonetic Dravidian rebus, i.e., precisely what A12 forbids and what round 5 itself quarantines as SPEC. A "child's picture label" has no business knowing Tamil botany-royalty homophony. Round 6 then repeats it in every C-reading containing G388.

**A6. Operator-voice certainty restored through synthesis lines.**
The panel's plan item 1 ordered *neutral* terminal glosses with dual renderings side-by-side. Round 4 formally complies (operator ‖ suffix), but the blockquoted "final" readings and every round-5 SYNTHESIS line are operator-voice: "booked in," "issued," "received," "settled," "released for dispatch." The suffix reading — which the panel's own concord result (z=27 vs 12) *favors* — survives only as a one-line alternative. The catalog prints A6's "ISSUED?" without its question mark in prose ("— issued."). This is retraction-compliance in the table and reintroduction in the headline.

### B. Translations that say more than the evidence licenses

**B1. Round 4, M-1328 — the head noun of the flagship decipherment sits on a damaged sign.**
The photo check itself says: *"right end damage coincides with the G233 slot"* and the validation score is "7/8 clear + 1 damage-consistent." The one damaged sign is the HEAD — the word that supplies "Marked-fish [consignment]" in the headline. No damage sigla appear anywhere; the table gives G233 conf 55 with no bracket. A professional edition prints ⸢G233⸣(?) and does not headline the text by its least-secure sign.

**B2. Round 4, M-1328 — the duplicate-text argument is a false dichotomy.**
*"two individuals don't share an 8-sign 'name'; one consignment record is copied twice."* Third options are ignored: (i) the SSC duplicate (ICIT class PP — medium unstated in our files) may be an **impression or stamped object made by this or an identical matrix**, in which case duplication is simply what seals do and proves nothing about content; (ii) an office/title string — name+title formulas duplicate trivially across a holder's seals (Mesopotamian parallel: duplicate seals of one official are attested). Note the project itself cannot decide what the duplication proves: round 4 says "consignment record, **not** a personal name"; round 5 T1 says "**office title**, not a person." A consignment record and an office title are different things; the same observation is cited for each. And verbatim duplication *including quantities* is evidence **against** a transaction record (real receipts vary in quantities) and **for** a fixed formula/title — the file concedes this by inventing "the standard lot" (see B3).

**B3. Round 5 synthesis vocabulary with no sign behind it.** Exact phrases, none derivable from any glossed sign:
- T1: "Office of," "jar-store," "**the standard lot**," "booked in."
- T2/T3: "**cured** fish," "**certified by the [bison|unicorn] corporation**," "released for dispatch." (The corporation is the seal's *animal*, which the project's own finding #4 says brands the holder, not the text.)
- T4: "raked in, all received"; "pole-crates."
- T6: "**processed at the rake-frame and re-packed in leaf**" — built on G472, which the catalog itself marks UNREAD; "certified by the dancer-official."
- T7: "takes in ... **from the three-peaks country via the lens-house station, under the four-branch standard**" — an itinerary built from three HYPO/unread signs; the D-lens SPEC labels are dropped in the synthesis.
- T9: "**linkman**" (from G060 '(link)', itself A10-WEAK), "**he being** the Archer of the Bud-Standard" (an invented equational clause), "one double-measure, one single" (quantifying G840, an unidentified sign).
- T10/T11: "**one disbursement round, two legal persons**," "**first grade**" (the field lens's ordinal fantasy on [1 G840 1]).
- T12: "with the whisk-bearer **attending**," "one great lot **to** the diamond-house" (an invented dative), "ledger line left open."
- LIPI:228.1 (catalog + round 5 T5): "at the double-crescent **term** — **settled**." A4 says crescent = higher denomination; the term/date reading is a *second, incompatible* hypothesis used in parallel without choosing, and "settled" is pure flavor.

**B4. Round 5 T12 contradicts its own register convention.**
The comparativist fixed long-stroke = greater unit ([speculation], but consistently applied: "two **small** measures of Y-leaf, two **great** of fish"). The synthesis renders the same signs as "two **great** of Y-leaf, two of fish, two **small** of roofed-fish" — registers scrambled relative to the lens it claims to synthesize. Also, under strict rightward binding the third 2₁ binds G140: "2 whisk-figure" (compare the panel's appellative-numeral profile — 'the Two X' is admissible); both renderings silently dodge the numeral-before-person problem.

**B5. "No terminal = open/running ledger entry" (round 5, T12; "new intent axis" #3).**
Jar-close is 25% of finals; terminal-less texts are a large fraction of the corpus. Reading *absence* of a sign as a positive bookkeeping state ("open entry") with no independent correlate (find-context, medium, wear) is unfalsifiable. Linear B analogy misfires too (see C5).

**B6. Round 4, M-1226 — numeral distributed over two nouns.**
"two — marked-fish, roofed-fish —": the verified construction is a [NUM][NOUN] bigram; distributing one numeral over a following noun *pair* is unattested in the project's own construction inventory. Worse, round 5 (bonding: G817+G002 fixity 1.00) says that in header position the "2" is **part of the emblem, not a count** — so round 4 and round 5 read the same token of the same text incompatibly, on the same day, and neither flags the other.

**B7. Round 6 — base-rate co-occurrence sold as discovery.**
A "constellation" = an order-free trio in ≥8 texts. C1 {G002, G740, G861} and C2 {G002, G220, G740} are composed of: the commonest numeral (2 = 51% of numeral tokens), the commonest terminal (25% of finals), the commonest commodity, the commonest header. In a corpus of rigid slot grammar, these trios co-occur in dozens of texts **by construction**. No permutation null is reported — despite panel plan item 3 ("skeptic's N=1000 permutation battery formally attached to every future coverage claim"). The title "All Member Texts Deciphered" inflates "read" to "each sign given a nickname": *"notched bead [house-mark] · two sticks · double rake · big-eared storage jar [record closed]"* is not a decipherment; it is the lexicon file echoed per line.

**B8. `lex4_period_labels.csv` — functional assertions disguised as picture labels.**
The bracketed matter carries the entire EXPERIMENTAL semantic apparatus into a file billed as "child-eye, period-true": `[record closed]` (A6, EXPERIMENTAL), `[dispatch close]`, `[house-mark]`, `[binds the record]` (G176 — basis: a bonded pair, nothing more), `[allotment]`, `[checkpoint?]` (withdrawn, A2 above), `[big number?]`, `(procession sign)` (G590 — a cultic claim from nowhere), `(the king-tree)` (A5 above). The fish family is silently converted into a **dried-fish industry**: "trussed fish (tied for drying)," "fish under a drying roof," "salted fish (dotted)," "gutted fish (scored)." The verified fact is only that fish-signs profile as counted nouns and the diacritics are stable graphic variants. "Drying roof" is one vision-lens guess; by round 5 it has become convergence item (4), "processing grades of a dried-fish commodity system," attributed to four "independent" lenses — who all read from this same CSV. Refuting fish=star does not license fish=dried-fish.

**B9. Independence theater in round 5.**
*"a sentence skeleton that four independent lenses reconstructed identically without them"* — the four lenses are four prompts over the same readings, the same lex4 glosses, and the same bonded-pairs file. Their agreement on the skeleton is inheritance, not replication. Convergence item (3) is worse: ration-unit vs term-date vs countersignature for [1·G840·1] are three mutually exclusive *functions* declared "voice differs, function agreed." Where the lenses genuinely disagree, the disagreement is renamed agreement.

### C. The accountant-lens comparanda, checked line by line (my specialty)

**C1. `šu ba-ti` — cited correctly, applied to the wrong object class.** The Ur III template `N unit COMMODITY / ki PN-ta / PN₂ šu ba-ti` is quoted accurately. But šu ba-ti closes a **tablet** recording one dated transaction between named parties. In every archive cited (Ur III, PF, Knossos), the transaction verb lives on the *record*; the *seal* carries identity/authority (PN, title, patronymic, servant-of-X). Equating the commonest terminal of a corpus that is overwhelmingly **seals** with a receipt verb inverts the instrument/record distinction that structures Mesopotamian administration.

**C2. `ba-zi` — semantics right, "exact structural counterpart" wrong.** ba-zi / zi-ga marks expenditure on tablets, normally with the debited account named (`zi-ga PN`). The Indus arrow-terminal follows numerals/nouns with no party slot anywhere in evidence. "Exact" should be "loose genre analogy." Same category error as C1: a seal cannot 'book out.'

**C3. Persepolis *halmi* — definition right, application a category error.** The halmi is the **sealed document** the traveler carries; the seal *authenticates* it. Calling seal M-245 (T7) "virtually a halmi" collapses authenticator into authorization. The correct PF analogue for an Indus stamp seal is the **seal** (PFS number), never the halmi.

**C4. "PFS 0007*, the bureau seal of Parnaka's office" — misattributed.** Parnaka sealed with PFS 9* and, from Darius year 22, PFS 16*. PFS 7* is a heavily used office seal (travel-ration contexts), not Parnaka's bureau. Sloppy citation in the very passage that anchors the "office matrix" argument. (Also: PFS 7* is one matrix used by many hands; M-1328's duplicate — if a second *matrix* — is a different and rarer phenomenon.)

**C5. Aegean comparanda misused.**
- *a-pu-do-si* is a **noun** ("delivery/payment"), a heading term contrasted with *o(-pe-ro)* in assessment records — not a closing verb. Equating G740 with "Linear B a-pu-do-si 'delivery made'" as "the RECEIVED-verb" misdescribes Linear B.
- *o-pe-ro* is an explicit written word for deficit. Using it to gloss T12's **absence** of a terminal is backwards: in Linear B, verb-less entries are the unmarked norm; absence carries no "due, not yet received" meaning.

**C6. Ur III date-line order inverted.** The comparativist grounds crescent-as-term on "the iti month notation that **precedes** the verb." In the standard Ur III receipt the date (`iti ... mu ...`) **follows** šu ba-ti at the end of the tablet. The Indus order (CRESC before jar-close, 20:1) therefore does *not* mirror Ur III format; the claimed parallel has the opposite word order. (The parallel could be rescued via ration-period phrases inside the entry, but then it must be argued, not asserted.)

**C7. `šu-nigin` totals don't match.** T12's final [NOUN][NUM] pair is compared to Ur III totals — but šu-nigin lines *begin* with the total-word followed by quantities. The comparison supports nothing; the reversed pair remains an unexplained anomaly and should be printed as one.

**C8. The one comparandum used correctly:** Uruk V–IV numerical tablets for LIPI:228.1 (numbers-only docket; commodity supplied by context). This is a genuine, order-compatible genre parallel — and note it is also the *most modest* reading in the whole dossier. The lesson generalizes.

**C9. The rescue hypothesis is circular.** Insight 4 ("seals here are standing pre-printed transaction forms") exists solely to explain away C1–C3. No Bronze Age administration used seals as transaction-form matrices with frozen quantities; the observation it explains (verbatim duplication, standard "2", HEADER+2 emblems, concord that behaves like suffix agreement) is *equally* explained by the mainstream alternative — seal text = name/title/affiliation string — which the panel's own posterior shift toward linguistic encoding (A: 0.25, appellative-numeral profile, eḻuvar-type group titles) independently supports. When one hypothesis requires inventing an unattested institution and the other matches every known sealing culture, the burden of proof is not symmetric, and the renderings should not read as if it were.

### D. Smaller defects
- `showcase.md` / `translations_round2.md`: "~24 base units if crescent=10" and "20 + 2₂ + 1₁ + 1₂" add unlike denominations A3 says are different units — like totaling 3 barig + 1 ban₂ as "4."
- `texts_deciphered_catalog.md` headline voices carry no SPEC labels ("certified by the bison corporation and released for dispatch" as the *operator voice of record* for LIPI:3561.1).
- Round 4 basis column, G233: "counted-noun profile (**rebus test**)" — the rebus test *failed*; citing it as a basis for a commodity gloss is at best confusing.
- Round 4 calls both readings "complete decipherments" while the catalog tiers the same texts HYPOTHETICAL; round 3 calls LIPI:3077.1 "our most completely deciphered long inscription" while the catalog tiers it UNREAD. Pick one vocabulary.
- Round 5 header claims "speculation labeled," which is true of the lens reports and false of the synthesis lines — the only lines most readers will read.

---

## PART II — Model editions (how a professional would print these five texts)

### Editorial conventions (adapted ATU/CDLI practice)
- **Transliteration**: catalog numbers Gnnn are the only committed identification. *Italic small-cap labels* (FISH.m, LEAF.b, PIPAL, JAR.c…) are **conventional designations** of graphic families — names of shapes, not translations (as ATU's "GI" names a sign, not a reed).
- **Numerals**: `n(A)` short-stroke system, `n(B)` long-stroke system, `n(S)` stacked, `CRESC`/`2CRESC` crescent system. Systems are distinct (A3-verified constructions); **inter-system ratios unknown; no totals are ever computed.**
- **Terminals**: `TERM.J` (G740), `TERM.A` (G520), `TERM.Jp` (G760+G740 compound, bonded). Function marker of the close-class; voice (transaction operator vs bound nominal suffix) **undetermined** — concord evidence (z=27) currently favors suffix-like selection.
- **Sigla**: `[ ]` lost; `⸢ ⸣` damaged/partially preserved; `x` illegible; `?` uncertain identification; `( )` editor's supplement in translation; `:` block boundary (editorial). Signs with catalog confidence ≤45 or A10/A13/A15 glosses are transliterated by number only.
- **A professional refuses**: connected prose; agents and verbs not carried by a sign; commodity identities (no "dried fish," no "grain"); crescent values; register magnitudes ("great/small"); any reading of rare unread signs.

---

### 1. M-1328 (LIPI:3633.1) — Mohenjo-daro, steatite bar seal, no motif
**Text** (reading order per A1, R→L on original):

> ⸢G233⸣? G705 G033 G001 G806 G001 G388 G740
> ⸢*FISH.m*⸣? · *JAR.c* · 3(B) · 1(A) · *LEAF.b* · 1(A) · *PIPAL* · TERM.J

**Translation:** *"…-fish(?) — c-jar(-sign) 3(B) — 1(A) b-leaf — 1(A) pipal(-leaf) — (close)."*
A connected translation is refused: the head sign is damaged, the JAR.c–3(B) sequence is order-anomalous, and the terminal's voice is open.

**Apparatus:**
- 1 (G233): sign stands in the damaged right edge of impression M-1328_imp_a; catalog reading retained as ⸢ ⸣?; identification "marked fish" conf 55. **The text may not be cited as the "Marked-fish" record**; its head is its least secure sign.
- 2–3 (G705 G033): [container][numeral] inverts the verified [NUM][NOUN] order. Two admissible parses, neither demonstrated: (a) measure-phrase construction *JAR.c*-3(B) (requires a corpus test of [G705][NUM] as a construction class before any rendering "three jar-measures" is permitted); (b) 3(B)+1(A) composite quantity (A5) binding rightward to *LEAF.b*, i.e. "c-jar(-goods): 3(B)+1(A) b-leaf, 1(A) pipal." Editions must print both until the test is run.
- 4–7: two clean [NUM][NOUN] bigrams (the verified construction), value 1 each.
- 8 (G740): 25% of finals, never standalone (0/123); close-class marker; receipt-verb reading unproven (see C1).
- **Duplicates/parallels:** verbatim 8-sign duplicate SSC:3500-4000:146 (ICIT class PP — *medium must be established*: if an impression or object stamped from this or an identical matrix, the duplication is mechanically trivial). Head-swap parallel SSC:2000-2500:324 (G520 for ⸢G233⸣?): the 7-sign body is a fixed frame with a variable head slot. **What duplication proves:** a fixed formula. **What it cannot decide:** consignment record vs office/title designation vs owner formula. The frozen quantities weigh *against* a live transaction record.

### 2. M-1226 (LIPI:3561.1) — Mohenjo-daro, gaur seal
**Text:**

> G817 G002 G233 G235 G705 G033 G520
> *HEAD.o*+2 · *FISH.m* · *FISH.r* · *JAR.c* · 3(B) · TERM.A

**Translation:** *"Oval-head(+2): m-fish, r-fish — c-jar(-sign) 3(B) — (close-A)."*
Refused: "two" as a count (see app.); "issued"; "jar-measures"; any commodity identity for the fish variants.

**Apparatus:**
- 1–2 (G817+G002): bonded pair, fixity 1.00 (n=102, `bonded_pairs.csv`). The "2" is plausibly emblem-internal (round-5 bonding result) and **must not** be translated as a count; the alternative count reading requires distributing one numeral over two following nouns, a construction otherwise unattested in the verified inventory. Print fused, translate neither.
- 5–6 (G705 G033): same order anomaly as M-1328:2–3; same two parses; here parse (b) is unavailable (no following noun), which is the strongest single argument *for* a [G705][NUM] measure construction — say so, and test it.
- 7 (G520): close-class terminal; concord: selected by counted-noun/numeral predecessors. "Dispatched/issued" is an unproven analogy (C2); as suffix, a noun-class close. Dual note in commentary only.
- **Parallels:** M-868 (LIPI:3278.1) identical frame, fish slots G220 G231; LIPI:3354.1 retains closing block [G705 G033 G520] under a leaf head. The frame [HEAD+2 | fish-slot ×2 | G705 3(B) G520] is genuinely established **as a frame**. Its *meaning* — invoice, entitlement, title-with-class-suffix — is not.
- Iconography: gaur vs unicorn varies against an identical frame; the animal is therefore not encoded by the text. No "bison corporation certifies" may be printed: the corporation, the certifying, and the releasing are all editorial fiction.

### 3. LIPI:228.1 — Harappa, incised tablet
**Text:**

> G032 G001 G904 G031 G740
> 2(B) · 1(A) · *2CRESC* · 1(B) · TERM.J

**Translation:** *"2(B), 1(A), 2-crescent(-unit?), 1(B) — (close)."*
Refused: any total (systems A, B, CRESC have no established ratios); "twenty"; "term/installment"; "settled."

**Apparatus:**
- A numerical docket: quantities in three graphic systems + close, nothing else. Genre parallel (legitimate, order-compatible): Uruk V–IV numerical tablets and Aegean counter-nodules, where commodity and parties were carried by context. This licenses the *genre* label "numerical record," no more.
- 3 (G904): crescent system; [CRESC][JAR] 20:1 is verified as a positional formula. Two live hypotheses — higher denomination (A4) vs term/period marker — are **mutually exclusive**; no rendering may use both ("twenty(?) … at the term"). NB the Ur III analogy for the term reading fails on word order (date follows šu ba-ti; see Part I C6).
- Parallel SSC:750-1000:148 (same inventory, different order) shows the docket's sign order is not fixed — consistent with a quantity record, and *inconsistent* with a rigid formula; this is the one place the "receipt" family reading is at its strongest.

### 4. LIPI:3077.1 — Mohenjo-daro, unicorn seal, 15 signs
**Text:**

> G692 G060 G255 G435 G690 G740 : G692 G060 G803 G740 : G125 G374 G001 G840 G001
> *Xh*+*lk* · *BIRD* · *HOOK* · *Xm* · TERM.J : *Xh*+*lk* · *LEAF.a* · TERM.J : *BOWMAN*? · x(G374) · 1(A) · G840? · 1(A)

**Translation:** *"Xh-lk: BIRD-HOOK-Xm — (close). Xh-lk: a-leaf — (close). BOWMAN(?), x, 1(A)-G840-1(A)."*
Refused: "linkman," "books," "goods," "he being the Archer of the Bud-Standard," "one double-measure, one single," "certified," "first term/installment/grade."

**Apparatus:**
- Segmentation (the one defensible interpretive act): G692+G060 is a bonded pair (fixity 1.00, n=37) whose **repetition** — against 95% corpus non-repetition — plus doubled medial TERM.J marks two parallel blocks with a common opening and a verb-less/close-less coda. Structure: [A B P₁ TERM.J][A B P₂ TERM.J][coda]. This much is printable.
- 3–5 (G255 G435 G690): themselves a bonded chain (BIRD+HOOK 0.97; HOOK+Xm 0.96) and the mass-tablet closing block — i.e., block 1's "payload" may be a frozen formula, not goods at all. The edition must show this possibility; round 5 hides it.
- 11 (G125): anthropomorph, A9 EXPERIMENTAL; "Bowman" is a shape name only. 12 (G374): unread (LEAP-3 is a labeled leap; conf too low to print).
- 13–15 ([1(A) G840 1(A)]): fixed trigram shared verbatim with LIPI:2551.1/2757.1 tails. Print as an **unexplained fixed string**. The three competing readings on file (ration-unit / date / countersign) are incompatible; none has an independent correlate; the countersign reading additionally descends from rejected LEAP-1.
- Catalog tier is UNREAD; round 3's "most completely deciphered long inscription" and round 5's connected sentence are both withdrawn by this edition.

### 5. LIPI:3150.1 — Mohenjo-daro, unicorn seal, 11 signs
**Text:**

> G820 G002 G803 G032 G220 G002 G235 G002 G140 G850 G031
> *WHEEL.h* · 2(A) · *LEAF.a* · 2(B) · *FISH* · 2(A) · *FISH.r* · 2(A) · *WHISK-FIGURE* · *DIAMOND.b* · 1(B)

**Translation:** *"Wheel-head: 2(A) a-leaf; 2(B) fish; 2(A) r-fish; 2(A) whisk-figure; b-diamond, 1(B)."*
Refused: "two units" for the header numeral; "great/small"; "attending"; "one great lot **to** the diamond-house"; "ledger line left open."

**Apparatus:**
- 2 (G002): header-adjacent "2." G820+G002 is *not* in the bonded-pairs table (unlike G817/G861+G002); whether it is emblem-internal or the first count is undetermined — print unbound, translate neither way.
- 3–9: four strict rightward [NUM][NOUN] bigrams — including, honestly printed, **2(A) WHISK-FIGURE**. The numeral binds the person-class sign; cf. the corpus appellative-numeral profile (pre-jar enrichment at 7, 12): "the Two whisk-figures" as a group-title is as admissible as a ration line. Prior editions bound this numeral leftward to r-fish to avoid the problem; that violates the panel's binding correction and is barred.
- 10–11 (G850 G031): final [NOUN][NUM] — reversal of the verified order, text-final, and the numeral has nothing to its right to bind. An anomaly to be flagged, not a "total line" (šu-nigin does not match structurally, C7) and not a dative.
- No terminal: a fact of the text. Whether terminal-less texts constitute a distinct document state ("open entry") is untested; absence is not evidence.

---

## PART III — Verdict

**Severity: MAJOR.** The verified structural spine is genuinely strong and none of it is contradicted by this audit. But the *translations* of rounds 4–6 are systematically over-licensed: three panel retractions are back in print (leftward binding; gate/checkpoint; the +10-pt claim via the unedited round-2 file), one round-3 rejection (LEAP-1 party signatures) has been wholesaled back into round 5 as "countersigned/attested/certified by," a SPECULATIVE phonetic rebus (*aracan*) has been laundered into the base lexicon, round 6's "decipherments" are lexicon echoes over base-rate co-occurrences with no null model, and the accountant comparanda contain five checkable errors of Assyriological/Aegean fact (iti order, a-pu-do-si, šu-nigin, o-pe-ro-from-absence, PFS 7*) plus one systematic category error (transaction verbs on seals) papered over by an unattested institution invented for the purpose. The honest core deliverable — frames, bonded blocks, numeral systems, close-class morphology — is publishable under the editorial conventions of Part II. The prose sentences are not.

**Priority fixes:**
1. Stamp `translations_round2.md` and `showcase.md` SUPERSEDED with pointers to panel corrections, or apply the promised ⚠ edits.
2. Strike every "countersigned/attested/certified/sealed-by" reading (round 5 T8–T11, catalog operator voices) pending a redesigned tail-block test.
3. Strip functional brackets and the *aracan* pun from `lex4_period_labels.csv`; rerun round 6 with a permutation null before calling any trio a constellation.
4. Re-render all five flagship texts per Part II; run the [G705][NUM] measure-phrase test before "jar-measures" appears in print again.
5. Add the mainstream alternative (seal text = name/title/office string with class suffixes) as a co-equal rendering wherever the operator voice appears — the project's own concord result demands it.
