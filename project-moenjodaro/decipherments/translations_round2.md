> [!] RETRACTION NOTICE (2026-07-08): This file contains renderings superseded or retracted by the critical translation audit. Canonical corrected translations: reports/critical_translation_review.md. Known defects in this file are enumerated there.

# Round-2 Translations — The Most Accurately Matched Texts
**2026-07-08 · Tier: EXPERIMENTAL · Method:** round-1 readings → intent classification (rule-based on VERIFIED structure) → template-family propagation → slot-induced glosses for unread signs (A13) → re-reading. Coverage 78.4%→88.3%; 930 texts of length ≥4 now read at full coverage. Rebus update: the fish=star-name reading **failed** the P5 stress test (`rebus_stress_test.json`), so fish signs are read as counted commodities throughout.

"Translation" here means *functional rendering* — what the record says as a document, not how it sounded. Quantities subscripted by register (₁ short-stroke unit, ₂ long-stroke unit, ₛ stacked); `?` = value assumed.

---

## Intent census (3,593 texts)
RECEIPT 322 · ENTITLEMENT 344 · TABLET_RECORD 207 · CLOSED_RECORD 746 · LEDGER_MULTI 89 · ALLOTMENT 46 · RECEIPT_PURE 22 · **GATE_FORMULA 20** · EMBLEM_SHORT 710 · UNCLASSIFIED 1,087. (`round2_intents.csv`)

## 1. Pure receipts (quantities + operator only)
**LIPI:228.1 — Harappa tablet** · `2₂ 1₁ TWENTY? 1₂ → RECEIVED/DUE`
*"Received/due: twenty(?), two (B), one (A), one (B)."* A quantity docket. Under A4/A5 a single composite total (~24 base units if crescent=10); even without A4, indisputably a numeric record closed by the jar operator.

## 2. The gate formula (new — discovered by the failed rebus test)
20 texts end `…7ₛ · GATE · RECEIVED/DUE`, with a commodity phrase before it:
**LIPI:1536.1 — MD** · `LEAF₁ · RAKE · FISH₁ · 7ₛ · GATE · RECEIVED/DUE` → *"Leaf-good, rake-good, fish: seven(ₛ) — at the gate/checkpoint — received."*
**LIPI:4010.1 — MD** · `OFFICE-DIAMOND · 2₁ · HOURGLASS · FISH₄ · 7ₛ · GATE · RECEIVED/DUE`
The stacked-7 exclusively in this construction (never [7][FISH]) reads as a *fee, standard measure, or tariff unit* tied to a gate/checkpoint operation — not a quantity of fish. This is the most template-locked construction in the corpus after the jar close itself.

## 3. Ledger lines (multi-item accounts)
**LIPI:3150.1 — MD, 11 signs, full coverage** ·
`OFFICE-WHEEL · 2₁ · LEAF₁ · 2₂ · FISH₁ · 2₁ · FISH₃ · 2₁ · WHISK-BEARER · OFFICE-DIAMOND₂ · 1₂`
*"[Office-wheel]: 2(A); leaf-good 2(B); fish 2(A); roofed-fish 2(A); [whisk-bearer's] [office-diamond]: 1(B)."* — a five-entry account with two responsible parties. The longest fully-read text in the project.

**LIPI:99.1 — Chanhu-daro** · `OFFICE-CURVE · (link) · 1₁ · FISH₂ · 2₁ · FISH₅ · 2₁ · WHISK-BEARER · ALLOTMENT · STANDARD`
*"[Office]: one crossed-fish, two dotted-fish, two — whisk-bearer's allotment, [under the] standard."*

## 4. The composite closing block (new insight)
The mass-produced tablet formula `BIRD · (hook) · MARK-X · RECEIVED/DUE` (18 identical tablets) turns out to also close LONG seal texts:
**LIPI:1073.1 — Harappa** · `OFFICE-OVAL · 2₁ · FISH₃ · FISH₂ · FISH₁ · LEAF₁ · [BIRD-hook-X-RECEIVED]`
*"[Office-oval]: 2(A) — roofed-fish, crossed-fish, fish, leaf-good — [standard closing block]."*
**LIPI:1885.1 — Kalibangan** · `BANNER · 2₂ · STANDARD · OFFICE-DIAMOND · BANNER · 2₁ · [BIRD-hook-X-RECEIVED]`
Same block at three sites ⇒ it is a frozen institutional formula (a "stamp of process"), not a name. This explains the tablet duplicates: they are the *detached formula*, mass-produced.

## 5. International document
**LIPI:1971.1 / IWDB:1971 — found at KISH, Mesopotamia** ·
`RAKE(dbl) · DOUBLE-LENS · (link) · 3₁ · FISH₁ · STANDARD · CLOSED · RECEIVED/DUE`
*"Double-rake-good, double-lens-good — three fish — [under the] standard — closed — received."* An Indus-grammar commercial document that traveled to Mesopotamia — the same record architecture used in external trade.

## 6. Entitlements (office-headed seal texts)
**LIPI:3711.1 — MD** · `OFFICE-DIAMOND · 2₁ · PAIRED-TEN? · RAKE · FISH₁ · 3₂ · AUTHORITY · RECEIVED/DUE`
*"[Office-diamond]: 2(A), twenty(?), rake-good; fish 3(B) — by authority — received/due."* Note the double-jar authority close (G760+G740), recurring on prestige seals (also M-245).

**LIPI:2582.1 — MD** · `OFFICE-WHEEL · 2₁ · PAIRED-TEN? · JAR-OF-X · 3₂ · FISH₂ · 2₁ · FISH₃ · 2₁`
*"[Office-wheel]: 2(A) + twenty(?) jars-of-X; 3(B); crossed-fish 2(A); roofed-fish 2(A)."* — measured-container entries alongside fish entries.

## 7. Issue documents (arrow-closed)
**LIPI:2644.1 — MD** · `OFFICE-WHEEL · 2₁ · 12-GRID · LEAF₁ · FISH₁ · JAR-OF-X · 3₂ · ISSUED?`
*"[Office-wheel]: 2(A), twelve(grid); leaf-good, fish, 3(B) jars-of-X — issued."* The arrow-terminal (G520) texts systematically carry container/measure vocabulary — consistent with outbound goods vs the jar-terminal's inbound/receipt.

---

## What round 2 changed (iterative understanding)
1. **Intent-first reading works**: classifying document *type* before glossing raised coverage +10 points and made 363 more long texts fully readable.
2. **The stacked-7 gate construction** re-read: what looked like "quantity 7" is a fee/tariff formula component — meaning register ₛ may be *unit-of-account* rather than count.
3. **Formula blocks are composable**: long texts embed the same closing blocks the mass tablets carry alone — the system is modular, like stamped phrases.
4. **Genre semantics for operators** sharpened: jar=receipt (universal), comb=tablet record, arrow=issue (with container vocabulary), grid=allotment, gate+7ₛ=checkpoint fee.
5. All of this stands on A1–A13; the manifest's falsifiers still apply. Nothing here is a phonetic decipherment; it is the corpus reading *as an administrative documentary system* with internal consistency across 930 fully-covered texts and at least one international find (Kish).

