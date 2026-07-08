# Round 3 — The Longest Inscriptions, Read End-to-End
**2026-07-08 · Tier: EXPERIMENTAL.** Round-3 rule (user-mandated): leaps are allowed but may only build on *our own verified/tested structures* — no borrowed literature assumptions. Every leap below is tagged **[LEAP-x]** and was tested where a test was possible. One leap **failed its test and was rejected** (§4).

## 1. New structural finding: compound documents
**182 working-set texts carry the jar operator G740 NON-finally** with a mean 2.06-sign continuation after it — i.e., multi-block documents: `[record · RECEIVED] + [continuation block]`, sometimes iterated. The clearest case chains two full records with the SAME office mark:

**LIPI:3077.1 — Mohenjo-daro unicorn seal, 15 signs** — the closest thing in the corpus to a "page" with three entries:
```
G692 G060 G255 G435 G690 G740 · G692 G060 G803 G740 · G125 G374 G001 G840 G001
```
> **Entry 1:** OFFICE-X · (link) · [BIRD–hook–X closing block] · RECEIVED/DUE
> **Entry 2:** OFFICE-X · (link) · LEAF₁ · RECEIVED/DUE
> **Entry 3 (annex):** ARCHER-figure · office-satellite [LEAP-3: G374, bud-standard, clusters with BANNER/OFFICE signs] · 1 ⟨double-lens good⟩ 1 (flanked-lens quantity phrase)

*Functional rendering:* "[Office X]: standard consignment — received. [Office X]: leaf-goods — received. Annex: the archer-official('s) office; one double-measure, one." Fourteen of 15 signs carry grounded glosses; G374's is a labeled leap. **This is our most completely deciphered long inscription.**

## 2. The 17-sign maximum-length text
**LIPI:2832.1 — Mohenjo-daro, sign-only seal (no motif), 17 signs:**
```
G820 G002 G235 G240 G231 G520 G466 G706 G760 G740 · G033 G809 G308 G125 G390 G817 G953
```
> **Block A:** OFFICE-WHEEL · 2₁ · roofed-fish · crossed-fish · dotted-fish · ISSUED · ⟨G466 UNREAD, hapax⟩ · jar-of-X₂ · by-authority · RECEIVED/DUE
> **Block B:** 3₂ · ⟨G809 lens-in-lens: counted-good slot [LEAP-4, after numeral]⟩ · ⟨G308 claw-implement, n=4⟩ · ARCHER-figure · CLOSED · OFFICE-OVAL · ⟨G953 UNREAD, final satellite⟩

*Functional rendering:* "[Office-wheel]: 2 — three fish grades — issued — [?] measured container — by authority — received. || 3(B) [lens-good], [claw-item]; archer-official — closed — [office-oval] [?]." **13/17 signs read with grounded glosses; 4 remain honestly unread.** Block A is a complete issue-and-receipt record; Block B a closure annex under a second office.

## 3. The 15-sign twins — a controlled experiment nature ran for us
**LIPI:2551.1** (unicorn) and **LIPI:2757.1** (gaur) share an IDENTICAL 9-sign record, then diverge:
```
shared:  G920 G001 G235 G220 G520 G692 G060 G482 G740
2551:  + G368 G192 G871 G001 G840 G001
2757:  + G004 G099 G535 G001 G840 G001
```
> **Shared record:** OFFICE-CURVE · 1₁ · roofed-fish · fish · ISSUED · OFFICE-X · (link) · (gable) · RECEIVED/DUE
> **Tails:** both end `1₁ ⟨double-lens⟩ 1₁` (the flanked-lens quantity phrase) but differ in their middle signs (G192/G871 vs G004/G099/G535 — all rare).

Two different animals, two different tail-sign sets, one identical transaction record. The tails are the *variable party/annex slot* structurally — but see §4.

## 4. A leap made, tested, and REJECTED
**Hypothesis (LEAP-1, rejected):** rare signs (freq ≤3) are party "signatures" and should concentrate in post-operator tail blocks corpus-wide.
**Test** (`signature_block_test.py`, 182 multi-block texts): rare-sign rate in tails 5.6% vs heads 4.5% — enrichment 1.24×, Fisher p=0.458. **Not supported.** The twins' pattern is real but does not generalize; tail blocks are mostly built from ordinary vocabulary. Rare signs stay UNREAD; no PARTY-SIGN glosses were added anywhere. (Both rates do exceed the 2.6% pre-terminal baseline of ordinary texts — tails are *somewhat* laxer territory, worth a better-designed test.)

## 5. Leaps retained (each grounded in our own data, all EXPERIMENTAL)
| ID | Leap | Grounding | Where used |
|---|---|---|---|
| LEAP-2 | **G921 = shape variant (allograph) of G920** OFFICE-CURVE | vision: same lens-on-curve form at smaller module; both initial/medial office positions | completes LIPI:1020.1 (below) |
| LEAP-3 | **G374 = office-satellite standard** (bud-on-stem) | co-occurs with BANNER/OFFICE-CURVE/STANDARD in 6/19 contexts; never after numerals | LIPI:3077.1 annex |
| LEAP-4 | **post-numeral slot ⇒ counted-good reading** for otherwise-unread lens-family signs (G809 etc.) | the [numeral][noun] construction is held-out VERIFIED; the slot licenses the *class*, not the identity | LIPI:2832.1 block B |
| LEAP-5 | **G063 = operator-linker ("and/also closed")** | 7/14 contexts sit BETWEEN two operators (RECEIVED _ CLOSED-rake) | LIPI:5361.1 |
| LEAP-6 | **G455 = grade/quality mark on adjacent commodity** | 24/38 medial, flanked by LEAF/FISH/OFFICE, feeds RECEIVED | pending re-read |

## 6. Longest FULLY-read text after leaps
**LIPI:1020.1 — Harappa unicorn seal, 13 signs, 13/13 glossed** (G921 via LEAP-2):
```
G921 G690 G002 G032 G220 G235 G806 G003 G900 G032 G590 G405 G740
```
> OFFICE-CURVE(var) · MARK-X · 2₁ · 2₂ · fish · roofed-fish · leaf₂ · 3₁ · TEN? · 2₂ · STANDARD · CLOSED(rake) · RECEIVED/DUE
*"[Office-curve, X-marked]: 2(A) 2(B) — fish, roofed-fish, leaf-goods — 3(A), ten(?), 2(B) — under the standard — closed — received."*
A complete multi-commodity, multi-quantity delivery record — **every sign carries a gloss**, with exactly one allograph leap and the crescent value still marked uncertain. This is the "completely deciphered long script" this round can honestly deliver.

## 7. What still blocks total decipherment of the long texts
Hapax/rare signs in annex blocks: G466, G809, G308, G953, G192, G871, G099, G535, G686, G793 (all ≤5 occurrences — statistically unreadable by construction; only new excavated attestations or image-level iconographic identification can read them). They are listed with images in `undeciphered_signs.md`.
