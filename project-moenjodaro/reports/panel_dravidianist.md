# Panel Review — Dravidian Historical Linguistics (Mahadevan tradition)
**Reviewer persona:** Dravidian historical linguist (DEDR, Old Tamil epigraphy, Proto-Dravidian reconstruction; Mahadevan positional-analysis lineage)
**Date:** 2026-07-08
**Scope reviewed:** `decipherments/translations_round2.md`, `decipherments/ASSUMPTIONS.md`, `reports/decipherment_analysis.md`, `reports/structural_analysis.md`, `reports/experimental_methods.md`, `data/derived/sequence_stats/rebus_stress_test.json`, `decipherments/round2_stats.json`, plus fresh corpus checks run for this review on `data/processed/harappan_corpus_working.csv` (reading-order corrected, Sign_System=G, n=3,680; my pipeline reproduces the project's G798→G740 47×, G900→G740 24×, G904→G740 23× exactly, so the numbers below are commensurable with yours).

---

## 0. Summary verdict

The verified core of this project is, from where I sit, the most useful computational contribution to Indus studies since Mahadevan 1977 — largely because it *re-derives Mahadevan's positional architecture from scratch and quantifies it*. The diverse-initial / crushed-final entropy funnel is exactly the structure M77's positional tables showed (initial "name" diversity, a closed terminal class dominated by the jar); your reading-order correction agrees with M77, which printed texts in reading order. The P5 rebus stress test is a genuine advance: [7][FISH] at 0 attestations vs 8.09 expected (p=0.00027), fish signs profiling with counted commodities (z-distance 1.04) not headers (4.76), and G090 *never* following a fish (0 vs 10.5 expected, p=2.7e-05) — that is the first statistically honest interrogation of the mīn rebus package, and Parpola's astral name-machine does not survive it. I accept that result without reservation.

But the round-2 EXPERIMENTAL layer commits the same sin in the opposite direction: it imports **proto-cuneiform transaction semantics** onto terminal signs with exactly the evidential standing that Parpola's Old Tamil asterisms had — positional fit plus analogy. Every one of your verified structural facts is equally compatible with a **Dravidian agglutinative name+title+suffix reading** of the Mahadevan type, and several of my fresh checks (below) actually lean *toward* the suffix reading: the jar never occurs as a standalone text (0/123 one-sign texts), 33% of jar tokens are non-final (425/1,288 medial), terminal signs chain at text-end in largely fixed order (459 texts; JAR→COMB 92× vs COMB→JAR 12×) like agglutinative morphotactics, and quantity-swap minimal pairs — the signature of a real ledger — are nearly absent (3/120 clean minimal pairs). The verdict on round 2: **structurally sound, semantically overcommitted, and currently unfalsified against its strongest rival, which is not Parpola's astral reading but Mahadevan's morphological one.** The good news: the discriminating tests need no new data.

---

## 1. Q1 — Is the verified grammar compatible with a Dravidian NP / nominal-sentence reading?

**Yes, fully — and that is precisely the problem.** Take the verified skeleton:

```
RECORD := HEADER? BODY TERMINAL      (terminal never repeated; substitution medial-only)
BODY   := ( [NUM] NOUN | NUM )+
```

Proto-Dravidian is head-final, exclusively suffixing, and agglutinative. A PDr nominal sentence / seal legend has the shape:

```
[clan/place attributive] [name elements...] [title] [person/gender suffix (-aṉ/-ar/-aḷ)] ([case])
```

Mapping is one-to-one:

| Verified fact | Formulary reading (project) | Dravidian NP reading (Mahadevan) |
|---|---|---|
| Diverse header slot (z=+2.7), site-flavored | office/category mark | attributive clan/place/lineage element (adnominals precede the head in PDr) — site-flavored onomastics is *expected* |
| [NUM][NOUN] 5:1 | counted commodity ("3 FISH") | PDr attributive numeral order: *iru-/mū-/ēḻ-* + noun (iru-kaḷiṟu "two elephants"); lexicalized numeral compounds (aṟu-mīṉ type) use exactly this order |
| Crushed terminal slot (z=−12.5), jar 25% | closed operator class | closed suffix inventory — gender/number/case morphemes are precisely a small closed class |
| [CRESCENT][JAR] 20:1 close | quantity + "received" | numeral + person suffix = **pronominalized (appellative) numeral**: Old Tamil oruvaṉ "the One (man)", iruvar "the Two", eḻuvar "the Seven", paṉṉiruvar "the Twelve" — a productive, ancient Dravidian formation |
| Terminal never repeated | one operator per record | one person/case slot per NP — agglutinative morphotactics forbids doubling (my check: G740 G740 occurs 3× in 3,680 texts — at noise level, but note it is not literally zero) |
| Substitution medial-only (21/2/0 in MD-unicorn) | quantities/commodities vary, frame fixed | name elements vary medially; clan prefix and suffix are frozen — Tamil onomastics exactly ([village]-[X]-aṉ) |
| Closing grammar shared across sites, headers divergent | standardized suffix protocol | a shared *language* (morphology) with local name stock — this is what a language looks like across sites |

The funnel, the 5:1, the 20:1, and medial-only substitution **do not discriminate**. Anyone who tells you the verified grammar "reads naturally" as receipts is doing what Parpola did with asterisms.

### 1a. Could the terminal operators be CASE/POSSESSIVE suffixes rather than transaction verbs?

Yes. Concretely: G740 jar = masc. sg. *-aṉ(ṟ)* or genitive (Mahadevan's two historical positions), G520 arrow = non-masc. sg. (his 2011 *ampu*/Old Telugu -(a)mbu reading), G400 comb = a third suffix (plural -ar? honorific? feminine?), G090/G100/G151 man-signs = person determinatives after the suffix (cf. Egyptian A1 — your own catalog concedes the slot logic). Points from my fresh checks that the round-2 layer must answer:

1. **Jar never stands alone.** 0 of 123 single-sign texts are G740, while G400 (4×) and G520 (4×) do occur alone. A universal "RECEIVED" stamp should be the *first* thing to occur alone (cf. your own mass-produced detached formula argument); a bound suffix *cannot* occur alone. The most frequent sign in the corpus refusing to be a text by itself is suffix behavior.
2. **425 medial jar tokens (33% of 1,288).** A transaction close sits mid-text 425 times? The suffix reading gets this for free: medial jar = internal NP boundary in multi-name texts ("X-aṉ Y-aṉ ..."). Your round-2 §4 "composable closing blocks" is an ad-hoc rescue of the operator reading; the morphological reading predicted it.
3. **Terminal chaining is order-rigid.** At text end: JAR→COMB 92×, PRONGED-JAR→JAR 85×, JAR→MAN 68×, DANCER→JAR 48×, Y-BRANCH→JAR 45×, LOOP→JAR 30× — vs COMB→JAR only 12×. Fixed-order chains of closed-class elements are the signature of **suffix morphotactics** (stem–gender–case–determinative). Under A6 you must read "…received, recorded" (fine) but also "…recorded, received" 12× (awkward) and "authority, received" (G760+G740 85×) as stacked verbs.
4. **The jar's left vocabulary is enormous** (181 distinct left-neighbor types in my run) — high stem diversity before an invariant terminal is what a productive suffix does. Operators also predict this, but note the asymmetry below.

### 1b. The corpus test that discriminates suffix-reading vs operator-reading

The two readings make **opposite conditioning predictions** about terminal choice:

- **Suffix/concord reading:** the choice among {jar, arrow, comb} is governed by the *linguistic class of the stem* (gender/noun-class of the preceding name/title), and this conditioning is **invariant across object types and sites** (grammar does not care what it is written on).
- **Operator/genre reading:** the choice is governed by the *document type* (seal vs tablet vs pot; motif; site function), and is **invariant across preceding-sign classes** (any commodity can be received or issued).

**The test:** on all texts with a terminal-class final sign, estimate the two conditional dependencies
`I(TERMINAL ; LEFT-CLASS | OBJECT_TYPE)` vs `I(TERMINAL ; OBJECT_TYPE | LEFT-CLASS)`
(mutual information with permutation nulls; equivalently a multinomial logistic regression TERMINAL ~ LEFT_CLASS + OBJECT_TYPE + SITE with likelihood-ratio tests on each term). This is a sharpened version of the falsifier you already registered in `decipherment_analysis.md` §4 row 1 ("doublet analysis showing G740⇄G400 swap correlates with linguistic context, not object genre") — but you registered it and never ran it, and round 2 proceeded as if the operator reading had won.

Current evidence is genuinely split, which is why the test matters:
- **Pro-operator:** comb is 7.6× enriched on tablet finals vs seal finals (H4). Genuine genre conditioning.
- **Pro-suffix:** my preliminary check of left-neighbor vocabularies (support ≥2) gives Jaccard overlap G740↔G400 = 0.08, G740↔G520 = 0.14, G400↔G520 = 0.09 — and it stays this low *within* the seal stratum (0.06–0.13). The terminals select nearly disjoint left vocabularies even holding object type fixed. That is stem-selection (concord-like), which A6 does not predict. (Caveat: frequency imbalance deflates Jaccard; use the MI formulation with nulls.)
- Your own community structure already hints at concord: C1 clusters the **arrow** with the crossed-fish G240 and 3-long G033; C3 clusters plain fish G220 with G032/G798. Two noun classes selecting different numerals *and different terminals* is either two commodity-account subsystems — or two genders.

Secondary discriminators (run all; they are cheap):
- **Arithmetic-consistency test** (operator-favoring if it passes): on the 176 crescent+stroke co-occurrence texts, does the pre-jar crescent value stand in any consistent denominational relation (A4/A5 mapping) to the payload stroke totals? Receipts must total; suffixes must not. A5's machinery is exactly this test — run it *on the closing formula specifically*.
- **Standalone/medial census** (suffix-favoring, done above): formalize points 1–3 with nulls.
- **Pre-jar value profile** (see §3, P3): the stroke values immediately before jar are *not* the corpus profile — value 7 is enriched 5.2×, value 12 enriched 8.1×, values 1 and 3 depleted (0.3×, 0.4×) (my run: n=92 stroke/grid tokens before G740). "Totals" should look like sums of a 2-dominant economy; "the Seven" (eḻuvar) and "the Twelve" (paṉṉiruvar) are corporate-body titles any Dravidianist will recognize. Neither reading owns this yet — but the operator reading did not predict it and the appellative reading does.

---

## 2. Q2 — Which A6 operator semantics a Dravidianist rejects, and why

Going down A6 (`ASSUMPTIONS.md`), tier EXPERIMENTAL:

| A6 gloss | Verdict | Why |
|---|---|---|
| **G740 jar = "RECEIVED/DUE"** | **Withhold as universal; reject as translation** | Best-supported operator candidate, but §1a facts (never standalone; 33% medial; suffix chaining; 181-type left diversity) fit -aṉ/genitive at least as well. Until the concord-vs-genre test runs, every round-2 rendering "…— received/due" is an untested analogy dressed as a translation. |
| **G400 comb = "RECORDED"** | **Reject the gloss** | The 7.6× tablet enrichment shows *register difference*, not semantics. "Recorded" is imported wholesale from proto-cuneiform. A morphological alternative (different suffix population on working documents — e.g., non-elite names, plural/collective marking) generates the same enrichment. Nothing anchors the semantic content. |
| **G520 arrow = "ISSUED?"** | **Reject** | This is the one A6 entry that collides head-on with an explicit published Dravidian analysis: jar/arrow mutual exclusivity (Parpola 1994; never adjacent, never co-final) was read by Mahadevan (2011) as **gender pairing** — arrow = ampu rebus → Old Telugu -(a)mbu, non-masculine singular, opposed to masculine jar. Your own C1 community (arrow selecting the crossed-fish noun class) is concord-compatible. "Issue documents with container vocabulary" and "non-masculine noun class" both explain the container correlate. Underdetermined; the "ISSUED?" gloss launders a guess into 322 RECEIPT vs issue-class intent labels. |
| **G617 grid = "ALLOTMENT?"** | **Reject as under-evidenced** | n=59, catalog confidence 45. "Plot/field logogram" (your alternative) is fine; the *operator semantics* is free-floating. In round 2 this becomes an intent class (ALLOTMENT 46) — 46 texts classified on a conf-45 gloss. |
| **G390/G405/G407 = "closers of unknown flavor"** | Accept | This is the right epistemic register for all of A6. Note that A6's honesty here indicts the specificity elsewhere. |
| **GATE + 7ₛ = "checkpoint fee/tariff"** (round-2 §2, extends A6) | **Reject firmly** | Triple-stacked speculation: (i) G575/G585 = "gate" is a shape guess with no distributional support offered; (ii) ₛ-register = "unit-of-account" is PROVISIONAL by your own A3; (iii) "fee/tariff" is pure narrative. Worse, my minimal-pair scan found the alleged frozen tariff constant **swapping with an ordinary numeral**: G503 [G017 ↔ G033] G740 G400 — the "7ₛ" slot alternates with 3-long in an otherwise identical text. A tariff constant does not participate in numeral minimal pairs; a quantity does. Also note [FISH][7ₛ] order is the *wrong order* for the eḻu-mīṉ asterism too — this construction currently supports nobody's semantics. |
| **G760+G740 = "by AUTHORITY — received"** (round-2 §6) | **Reject the verbal reading** | Two jar-family signs adjacent 85× at text end is, to a morphologist, stem+suffix or a geminated/honorific suffix variant, not two stacked performatives. "Prestige seals carry it" is equally predicted by honorific morphology (-ār/-aṉār!) — Old Tamil honorific suffix doubling is textbook. |

**What I would not reject:** the *functional* claim that the terminal class closes records, jar's terminal enrichment, the genre split as a real conditioning signal, and the semasiographic design principle A12. My objection is uniformly to the **semantic glosses** and to round 2 converting them into an intent census (RECEIPT 322, ENTITLEMENT 344, …) whose class definitions presuppose A6.

---

## 3. Q3 — Three testable predictions that discriminate "agglutinative name+title strings" from "administrative formulary" on THIS corpus

All three run on existing files; I report preliminary numbers from my own pass where I have them.

**P1 — The quantity-swap doublet test (K5 sharpened).**
A working ledger produces *minimal pairs differing only in quantity*: same frame, different amount (proto-Elamite and proto-cuneiform archives are full of them). An onomasticon produces minimal pairs differing in *lexical* (name) slots, with numerals frozen inside compound names.
*Prediction:* Formulary ⇒ among Hamming-1 pairs over unique texts (length ≥4, damage-free), NUM↔NUM same-slot substitutions exceed the class-frequency-matched null (numerals ≈22% of tokens post-DC-1 ⇒ null ≈5% of pairs); name-strings ⇒ at or below null, with substitution mass in non-numeral slots.
*Preliminary result (my run, n=1,053 clean unique texts):* 120 minimal pairs total; **NUM↔NUM = 3 (2.5%)**; OTHER↔OTHER = 78; FISH↔OTHER = 11; FISH↔FISH = 7. As it stands this is *below* the naive null and leans against free-quantity records (it is compatible with your "quantities are standardized denominations" reading, but that reading converges functionally with frozen name-compounds — you should say so). Formalize with register-matched nulls and composite-numeral-aware alignment before drawing conclusions.

**P2 — Concord-vs-genre decomposition of terminal choice** (full specification in §1b).
*Prediction:* Names+suffixes ⇒ `I(T; LEFT-CLASS | OBJECT)` significant and stable across sites; `I(T; OBJECT | LEFT-CLASS)` ≈ 0. Formulary ⇒ the reverse. Current split evidence (comb 7.6× genre effect vs my within-stratum left-vocabulary disjointness, Jaccard 0.06–0.14) means the test has real resolving power — neither term is obviously zero.

**P3 — The appellative-numeral test on the closing formula.**
*Prediction:* If [NUM][JAR] closes are transaction totals, pre-jar values should (i) arithmetically relate to payload quantities on the 176 mixed-register texts under some fixed A4/A5 denomination mapping, and (ii) distribute like sums from a 2-dominant economy (mass at 2–4, thin tail). If [NUM][JAR] is a pronominalized appellative title ("the N"), pre-jar values should (i) show *zero* arithmetic relation to payload, and (ii) concentrate on socially salient group numerals — in Dravidian institutional history: 5, 7, 8, 12 (aim-perum-kuḻu "the Five Great Assemblies", eḻuvar "the Seven [patrons]", eṇ-pēr-āyam "the Eight Retinues", paṉṉiruvar "the Twelve").
*Preliminary result (my run):* immediately before G740, value 7 enriched **5.2×**, value 12 enriched **8.1×**, value 6 2.3×, values 1/3 depleted to 0.3×/0.4× of corpus share (n=92 stroke/grid tokens; crescents additional: G798 47, G900 24, G904 23). The pre-jar value profile is *not* the payload profile. Half of P3 is already answered in the appellative direction; the arithmetic half (i) is the operator reading's chance to strike back — run it.

(A fourth, free of charge, because it costs one groupby: **numeral+JAR by object type** — Mahadevan-era "N pots (of offering)" literal-vessel readings predict pottery contexts; my run finds numeral+jar bigrams on POT objects only 5× vs SEAL 76×, other 63×. The literal vessel-count reading is dead on this corpus; neither the project nor I should resurrect it.)

---

## 4. Q4 — What Mahadevan himself said about the jar sign (and jar + numerals) that this project should re-examine

Your `data/raw/ACCESS_BLOCKED_mahadevan.md` correctly notes you have **no authentic machine-readable M77** — which shows, because the round-2 documents engage Parpola's rebus in detail while engaging Mahadevan only as a one-cell "alternative" in the catalog. The relevant record:

1. **M77 positional facts (1977).** Sign 342 (jar) is the most frequent sign (~1,395 occurrences, ~1/10 of all sign tokens), overwhelmingly text-final — **971 times at text end, three times the next most frequent final sign** — and the whole terminal class is a small closed set. Your funnel and your 25%-terminal-share finding are a re-derivation and refinement of this. *Action:* your held-out G740 numbers should be formally cross-tabulated against M77's Tables (frequency + position) as an external replication anchor — the one authentic use you can make of M77 without re-digitizing it (per your own blocked-access note, the printed Tables can validate).
2. **Mahadevan's evolving jar interpretation — he wavered, and each stage is a hypothesis your corpus can now test.** (a) Early/most common supposition: jar = **genitive case suffix** (with arrow as locative/dative alternative) on name+title strings. (b) **2011: person-number-gender marker** — jar = masculine singular, arrow = non-masculine singular via ampu → Old Telugu -(a)mbu rebus, built precisely on the jar/arrow **mutual exclusivity** (Parpola 1994 documents the exclusivity; both men treated it as grammatically significant). Your "operators never repeated" verified fact *is* this exclusivity, generalized — you verified Mahadevan's premise and then adopted the conclusion of neither. (c) **Late ideographic reading:** the jar as a ritual/offering vessel tied to priestly office — his argument that the "**jar-born**" (kumbha-yoni) legends of priestly lineages (the Agastya cycle; Mahadevan 1986, *Agastya Legend and the Indus Civilization*) descend from the Indus jar sign "with which most names and titles are associated." Under (c) the jar is a *title-forming noun* ("pot-[priest]"), not a case ending — which matters to you because a title-noun **can** be counted and modified.
3. **The jar + numerals configuration is not your discovery — it is a known crux, and Mahadevan's dual-functioning reading is the one to re-examine.** M77's pair tables already record numeral+342 sequences; the modified jar variants (your G741 "jar with marks", G760 "pronged jar") appear there as distinct sign entries. Mahadevan's ideographic turn (c) was motivated exactly by the fact that a pure grammatical suffix should not take numeral modification or graphic ligatures, while a substantive title-noun can. Your VERIFIED [CRESCENT][JAR] 20:1 close therefore does not by itself refute the suffix reading (Dravidian supplies the pronominalized-numeral parse, §1a) *and* does not confirm the operator reading — it re-poses Mahadevan's own crux with better statistics. *Action items:* (i) extract M77's numeral+342 and 342-variant pair counts (via the ICIT export route you already identified — Fuls holds M77 concordance links) and check them against your 92 stroke/grid + 94 crescent pre-jar bigrams; (ii) test his (b) gender reading with the P2 concord test; (iii) test his (c) title reading by checking whether pre-jar anthropomorphs (G100→G740 48×, and the G740→G090 82× post-jar man) pattern as determinative morphology (my §1a chain data is where to start).
4. **What Mahadevan would have said about your round 2:** that you have rediscovered his sentence — HEADER (attribute) + BODY (name elements) + TERMINAL (suffix) — and then translated it into Sumerian. He read the same architecture as Dravidian names and titles of the ruling class; you read it as receipts. The corpus, not the analogy, must arbitrate — and §1b/§3 are the arbitration.

One point *against* my own tradition, for balance: Mahadevan's name+title reading never explained why **numerals sit medially attached to fish-nouns 5:1** with 2-dominant values, nor why no-motif tablets are the most numerical stratum, nor mass duplication (18 identical "name tags" is absurd; 18 identical receipts is Tuesday). The formulary reading carries those facts more naturally. The truth may be stratified: **identity strings on seals, quantity records on tablets** — your own motif-conditioning (§5 of the structural report) points that way, and the two-population model is testable by running P1–P3 *separately on seals and tablets*.

---

## 5. Specific round-2 readings: endorsed / rejected

**Endorsed (as functional readings, at their stated EXPERIMENTAL tier):**
- **LIPI:228.1** as "a numeric record closed by the jar" — yes, *minus* the "Received/due" gloss and minus the "~24 base units" composite arithmetic (A4 value-10 is UNPROVEN by your own manifest; don't print totals).
- **LIPI:3150.1** as a multi-entry structured record — the strongest single text for the formulary reading (genuine noun repetition with per-noun quantities is hard for an onomasticon). But see the binding inconsistency below.
- **§4 composite closing block** (G255-G435-G690-G740 embedded in long texts at three sites) — the modular "frozen block" observation is real and important, and it is *reading-neutral* (frozen formula vs frozen honorific string). Good discovery.
- The **Kish text** (LIPI:1971.1) as evidence the same record architecture traveled — endorse the architecture claim; the word-by-word rendering inherits every A6 objection.

**Rejected as rendered:**
- **LIPI:1536.1 / 4010.1 gate formula** — "at the gate/checkpoint — received," "fee/tariff unit": see §2; the G017↔G033 minimal pair is direct internal evidence against a frozen tariff constant.
- **LIPI:3711.1** "— by authority — received/due" (G760+G740): stacked-performative reading rejected, §2.
- **LIPI:2644.1** "— issued": rides entirely on the rejected A6 arrow gloss.
- **All "RECEIVED/DUE" renderings** pending the §1b test — write "TERMINAL-1 (jar)" and lose nothing but false confidence.

**Internal inconsistency that must be fixed regardless of reading:** in the ledger renderings (LIPI:3150.1, LIPI:99.1, LIPI:2582.1) quantities are glossed as attaching to the **preceding** noun ("leaf-good 2(B); fish 2(A)…"), i.e. NOUN-NUM binding — but your VERIFIED construction is [NUM][NOUN] at 5:1. In `OFFICE-WHEEL · 2₁ · LEAF₁ · 2₂ · FISH₁ · …` the verified direction parses "2₁ LEAF₁" = "two leaf", "2₂ FISH₁" = "two fish", changing every item boundary in the translation. Round 2 silently switches binding direction per text. Either defend NOUN-NUM as a licensed minority construction (the 1-in-5 residue; N.B. attested Dravidian *accounting* order in Old Tamil epigraphy is in fact noun-first — "nel(lu) X kalam" — a delicious irony either way) or re-parse the ledgers. Currently the showcase translations contradict the project's own flagship statistic.

**Reporting integrity flags:**
- The intent census in `translations_round2.md` **silently pools uncertain (~) classes and subclasses**: RECEIPT "322" = 311 + 11 ~RECEIPT; CLOSED_RECORD "746" = 714 + 32 ~; ENTITLEMENT "344" = 208 + 93 NO_QTY + 28 ~ + 15 ~NO_QTY; **LEDGER_MULTI "89" = 46 firm + 43 uncertain (48% tilde)**; GATE_FORMULA "20" = 17 + 3 ~ (compare `round2_stats.json`). State the pooling or report the split.
- Coverage 88.3% is presented as progress, but 136 family-propagated + 99 slot-induced glosses are **model-generated labels feeding back into the model's own template families** — coverage of self-consistent guesses is not evidence. 1,087 UNCLASSIFIED + 710 EMBLEM_SHORT ≈ 50% of texts remain functionally unread; say so up front.
- "Operators never repeated": G740 G740 occurs 3× in the working set. Immaterial statistically, but "never" should be "3/3,680 (≤0.1%, within damage/segmentation noise)".

---

## 6. Advice, ranked

1. Run the **concord-vs-genre decomposition** (P2/§1b). It is the registered-but-unrun falsifier for A6 and simultaneously the strongest published Dravidian hypothesis (Mahadevan 2011 gender pairing). Whichever way it falls, the project's headline sharpens enormously.
2. Run the **arithmetic-consistency test** on the [NUM][JAR] close (P3-i). It is the only test that can positively *confirm* the operator reading rather than merely surviving.
3. Formalize the **quantity-swap doublet test** (P1) with proper nulls; my preliminary 3/120 NUM↔NUM demands explanation under the ledger reading.
4. Fix the **NOUN-NUM binding inconsistency** and the **intent-census pooling** before any external release.
5. Pursue the **ICIT/Fuls export** for M77 concordance links — every Mahadevan cross-check in §4 needs it, and it doubles as an independent corpus-integrity audit.
6. Relabel round-2 renderings with reading-neutral operator tags (TERMINAL-1/2/3) until 1–2 are run. The intent classes can survive relabeling; the English verbs cannot.

## Sources
- [Iravatham Mahadevan's Reading of Indus Script: A Critical Review (ResearchGate)](https://www.researchgate.net/publication/370480645_Iravatham_Mahadevan's_Reading_of_Indus_Script_A_Critical_Review) — jar/arrow as case suffixes (genitive vs locative/dative); Mahadevan 2011 gender-marker revision; arrow = -(a)mbu via Old Telugu.
- [Indus script — Wikipedia](https://en.wikipedia.org/wiki/Indus_script) — jar/arrow mutual exclusivity (Parpola 1994); person-number-gender marker discussion.
- [On the Most Frequently Used Symbol in the Indus Script (Academia.edu)](https://www.academia.edu/37603997/On_the_Most_Frequently_Used_Symbol_in_the_Indus_Script_B_B_Lal_1979_Sign_342_of_worlds_oldest_writing_ca_3300_BCE_signifies_Meluhha_rebus_scribe_supercargo) — sign 342 frequency/terminality context.
- [Interpreting the Indus Script: The Dravidian Solution — I. Mahadevan (harappa.com PDF)](https://www.harappa.com/sites/default/files/pdf/Indus-Dravidian-script.pdf) and [The Terminal Indus Sign (harappa.com)](https://www.harappa.com/content/terminal-indus-sign) — jar 971× text-final; name+title reading; "jar-born" legends (access-blocked at review time; figures corroborated via the search index and M77 Tables as cited in the project's own `ACCESS_BLOCKED_mahadevan.md`).
- [The Arrow Sign in the Indus Script (harappa.com)](https://www.harappa.com/arrow/2.html); [Deciphering the Indus Script — Parpola (harappa.com)](https://www.harappa.com/script/parpola0.html) — Parpola's suffix and mīn readings.
- [Statistical Analysis of the Tables in Mahadevan's Concordance (JQL 2018)](https://www.tandfonline.com/doi/abs/10.1080/09296174.2017.1406294) — M77 positional classes, 417-sign list.
- Mahadevan, I. 1977. *The Indus Script: Texts, Concordance and Tables* (ASI Memoir 77); Mahadevan, I. 1986. "Agastya Legend and the Indus Civilization," *Journal of Tamil Studies*; DEDR: mīṉ "fish" (4885) vs miṉ/mīṉ "glitter/star" (4876); ampu "arrow" (DEDR 178) — reviewer's standard references.
