import type { Metadata } from "next";
import PageHeader from "@/components/PageHeader";
import Section from "@/components/Section";
import TierBadge from "@/components/TierBadge";

export const metadata: Metadata = {
  title: "Hypotheses",
  description:
    "Four hypotheses about the Harappan script scored against measured statistics, with the Kriger K1–K5 re-audit and posterior weights.",
};

const HYPOTHESES = [
  {
    key: "A",
    name: "Dravidian-family linguistic encoding",
    who: "Mahadevan / Parpola",
    desc: "Logo-syllabic writing of a Dravidian language.",
    weight: 0.15,
    color: "bg-amber-500",
  },
  {
    key: "B",
    name: "Non-linguistic emblem system",
    who: "Farmer–Sproat–Witzel",
    desc: "Heraldic/religious symbols, no language.",
    weight: 0.05,
    color: "bg-slate-500",
  },
  {
    key: "C",
    name: "Administrative identifier system",
    who: "Kriger 2026",
    desc: "Registration codes — account numbers + issuing codes.",
    weight: 0.25,
    color: "bg-oxide-bright",
  },
  {
    key: "D",
    name: "Mixed system",
    who: "this project's leading reading",
    desc: "Logographic core + numerical notation + limited phonetic (rebus) layer.",
    weight: 0.55,
    color: "bg-terracotta-bright",
  },
];

// Evidence rows from hypothesis_scorecard.md (all VERIFIED on held-out unless noted).
const EVIDENCE: { evidence: string; a: string; b: string; c: string; d: string; bold?: ("a" | "b" | "c" | "d")[] }[] = [
  {
    evidence: "Header→payload→suffix entropy funnel (initial diverse z=+2.7, final rigid z=−12.5)",
    a: "compatible (suffix morphology… but see K2)",
    b: "poor fit (heraldry front-loads rank)",
    c: "good fit (records end in operator/receipt formula)",
    d: "good fit",
    bold: ["c", "d"],
  },
  {
    evidence: "[numeral][FISH] counted-noun construction (51:10 direction on held-out)",
    a: "compatible (num-noun order exists in Dravidian)",
    b: "very poor fit (emblems don't count)",
    c: "good fit (quantity + commodity code)",
    d: "good fit (numeral phrases)",
    bold: ["d"],
  },
  {
    evidence: "[CRESCENT][JAR] closing formula (20:1 direction)",
    a: "strained (would be a frozen suffix phrase)",
    b: "poor",
    c: "good fit (quantity + transaction operator)",
    d: "good fit",
    bold: ["c", "d"],
  },
  {
    evidence: "Numeral value distribution 2≫1>3, anti-Benford, anti-tally",
    a: "strained (word-initial digits of prose don't look like this)",
    b: "poor (no numbers expected at all)",
    c: "partial (IDs predict ~uniform digits, NOT 2-dominance)",
    d: "good (standard denominations/grades)",
    bold: ["d"],
  },
  {
    evidence: "Multi-register numerals (short/long/stacked/crescent co-occur)",
    a: "neutral",
    b: "poor",
    c: "partial",
    d: "good (proto-Elamite-style parallel systems)",
    bold: ["d"],
  },
  {
    evidence: "K1: uniqueness AT/BELOW shuffle null (mass-produced duplicate formulas)",
    a: "compatible (formulaic genre)",
    b: "compatible",
    c: "hurts C's flagship argument (pure ID registries don't mass-duplicate; Kriger's 98.3%-above-null not reproduced)",
    d: "compatible",
    bold: ["c"],
  },
  {
    evidence: "K2: 95.3% non-repetition within texts",
    a: "strained for phonetic writing (syllable repetition is normal in real words)",
    b: "compatible",
    c: "good (ID digits can avoid repeats by design… but then why formulas?)",
    d: "compatible (logograms rarely repeat in short noun phrases)",
    bold: ["c"],
  },
  {
    evidence: "K3/K5: protected terminal slot; substitution medial-only",
    a: "compatible (grammar)",
    b: "poor",
    c: "good",
    d: "good",
    bold: ["d"],
  },
  {
    evidence: "Cross-site: shared closing grammar, site-specific openings (JS 0.19 vs 0.26, both > null)",
    a: "compatible (dialects?)",
    b: "partial",
    c: "good (standard protocol, local issuers)",
    d: "good",
    bold: ["c", "d"],
  },
  {
    evidence: "Conditional entropy 3.2–3.7 bits, far below shuffle null",
    a: "compatible",
    b: "partial (kudurrus match)",
    c: "compatible",
    d: "compatible",
  },
  {
    evidence: "Zipf −1.49, hapax 33%",
    a: "compatible",
    b: "hapax too high for emblem inventories (real heraldic ~10%)",
    c: "admin baseline overshoots hapax (44%)",
    d: "intermediate — matches",
    bold: ["d"],
  },
  {
    evidence: "400–700 sign inventory incl. lexicalized compounds (DC-1)",
    a: "compatible w/ logo-syllabary",
    b: "too many for emblem repertoire",
    c: "too many for digit alphabet",
    d: "expected (logograms + modifiers)",
    bold: ["d"],
  },
  {
    evidence: "Rakhigarhi aDNA (no Steppe ancestry)",
    a: "constrains language family (anti-Sanskrit; Dravidian/other unaffected)",
    b: "n/a",
    c: "n/a",
    d: "n/a",
  },
  {
    evidence: "Genre reality check: seals = identity instruments, tablets = numerical-heavy working records (motif conditioning)",
    a: "needs genre explanation",
    b: "explains seals, not tablets",
    c: "explains tablets, strains on 26-sign texts",
    d: "explains both",
    bold: ["d"],
  },
];

const KRIGER = [
  {
    k: "K1 (uniqueness)",
    finding:
      "DOES NOT DISCRIMINATE as claimed — observed uniqueness ≤ null everywhere (his null of 91% appears mis-computed; ours is 98–99% on his own stratum). The corpus is less unique than chance → repeated formulas are systematic. Hurts strong-C.",
    verdict: "corrected",
  },
  {
    k: "K2 (non-repetition)",
    finding: "High (95%) — mildly anti-A (phonetic scripts repeat signs within words), pro-C/D.",
    verdict: "holds",
  },
  {
    k: "K3 (edge entropy)",
    finding: "Strong asymmetric funnel — pro-C/D, anti-B.",
    verdict: "holds",
  },
  {
    k: "K4 (numerals vs Benford)",
    finding:
      "Numerals confirmed as quantity-like but with denomination structure (2-dominant) — pro-D, partial-C, anti-B.",
    verdict: "sharpened",
  },
  {
    k: "K5 (near-dup substitutability)",
    finding: "Medial-only substitution — pro-C/D (slot-structured records), anti-B.",
    verdict: "holds",
  },
];

const SCORES = [
  ["Statistical fit", 5, 2, 6, 8],
  ["Explanatory power (% of patterns)", 5, 2, 6, 8],
  ["Archaeological consistency (seals+tablets+weights)", 6, 4, 7, 8],
  ["Genetic constraint compliance", 7, null, null, 7],
  ["Parsimony", 4, 6, 6, 5],
  ["Cross-site robustness", 5, 3, 7, 8],
] as const;

const POSTERIORS = [
  {
    key: "D",
    label: "Mixed logographic-numerical system",
    weight: 0.55,
    color: "bg-terracotta-bright",
    rationale:
      "Logographic core (motif-linked identity/office signs in the diverse header), true multi-register numerical notation (verified constructions), rigid operator suffix; a limited phonetic/rebus layer is plausible but unproven.",
  },
  {
    key: "C",
    label: "Administrative identifier system",
    weight: 0.25,
    color: "bg-oxide-bright",
    rationale:
      "The record architecture is verified, but pure-ID predictions (uniform digits, super-chance uniqueness, no long formulas) fail; C survives best as a subset of D (the tablets).",
  },
  {
    key: "A",
    label: "Full Dravidian writing",
    weight: 0.15,
    color: "bg-amber-500",
    rationale:
      "Cannot be excluded; the counted-noun order and genre brevity are compatible; but nothing in our data requires phonetic encoding, and K2 mildly disfavors it.",
  },
  {
    key: "B",
    label: "Non-linguistic emblems",
    weight: 0.05,
    color: "bg-slate-500",
    rationale:
      "Fails brevity+hapax+numeral+funnel jointly; the 2604.17828 scorecard already showed it discriminates from heraldic baselines on all four metrics; our funnel and counting constructions finish it.",
  },
];

function Cell({ text, strong }: { text: string; strong?: boolean }) {
  return (
    <td className={strong ? "text-parchment font-medium" : ""}>{text}</td>
  );
}

export default function HypothesesPage() {
  return (
    <>
      <PageHeader
        eyebrow="Scorecard · working corpus 3,680 texts + held-out 618 (7/7 verified)"
        title="Four hypotheses, one scorecard"
        lede="Each candidate explanation of the script is scored against the same measured statistics, with Kriger's five discriminators re-audited from scratch. The result is a probability distribution, not a verdict — and the two runners-up are explicitly not closed."
      />

      <Section kicker="The candidates" title="What the script could be">
        <div className="grid gap-5 md:grid-cols-2">
          {HYPOTHESES.map((h) => (
            <div key={h.key} className="card px-5 py-5">
              <div className="flex items-baseline justify-between mb-1">
                <p className="font-display text-2xl font-semibold text-parchment">{h.key}</p>
                <p className="font-display text-xl text-parchment tabular-nums">
                  {(h.weight * 100).toFixed(0)}%
                </p>
              </div>
              <p className="text-parchment font-medium">{h.name}</p>
              <p className="text-xs text-parchment-faint mb-2">({h.who})</p>
              <div className="h-2 rounded-full bg-ink-700 overflow-hidden mb-3">
                <div className={`h-full rounded-full ${h.color}`} style={{ width: `${h.weight * 100}%` }} />
              </div>
              <p className="text-sm text-parchment-dim">{h.desc}</p>
            </div>
          ))}
        </div>
      </Section>

      <Section kicker="Evidence" title="Fourteen evidence rows, four verdicts each">
        <div className="flex items-center gap-2 mb-4">
          <TierBadge tier="VERIFIED" size="sm" />
          <p className="text-sm text-parchment-faint">
            All rows verified on the held-out set unless noted in the row itself.
          </p>
        </div>
        <div className="card scroll-x">
          <table className="table-museum min-w-[74rem]">
            <thead>
              <tr>
                <th className="min-w-[18rem]">Evidence</th>
                <th>A · Dravidian writing</th>
                <th>B · emblems</th>
                <th>C · ID codes</th>
                <th>D · mixed</th>
              </tr>
            </thead>
            <tbody>
              {EVIDENCE.map((row) => (
                <tr key={row.evidence}>
                  <td className="text-parchment">{row.evidence}</td>
                  <Cell text={row.a} strong={row.bold?.includes("a")} />
                  <Cell text={row.b} strong={row.bold?.includes("b")} />
                  <Cell text={row.c} strong={row.bold?.includes("c")} />
                  <Cell text={row.d} strong={row.bold?.includes("d")} />
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      <Section kicker="Re-audit" title="Kriger K1–K5, re-run from scratch">
        <p className="text-parchment-dim leading-relaxed max-w-3xl mb-6">
          Kriger 2026&apos;s five discriminators were recomputed on the full working
          corpus (3,593 texts) and on his exact stratum (Mohenjo-daro unicorn
          seals). Four hold or sharpen. One — the flagship — corrects.
        </p>
        <div className="space-y-4">
          {KRIGER.map((k) => (
            <div key={k.k} className="card px-5 py-4 flex flex-col md:flex-row md:items-start gap-3">
              <div className="md:w-56 shrink-0">
                <p className="font-mono text-parchment font-semibold">{k.k}</p>
                <span
                  className={`inline-block mt-1 text-[0.6rem] uppercase tracking-widest px-2 py-0.5 rounded-full border ${
                    k.verdict === "corrected"
                      ? "text-terracotta-soft border-terracotta/50 bg-terracotta/10"
                      : k.verdict === "sharpened"
                        ? "text-oxide-soft border-oxide/50 bg-oxide/10"
                        : "text-emerald-300 border-emerald-700/50 bg-emerald-950/40"
                  }`}
                >
                  {k.verdict}
                </span>
              </div>
              <p className="text-sm text-parchment-dim leading-relaxed">{k.finding}</p>
            </div>
          ))}
        </div>
        <div className="card scroll-x mt-6">
          <table className="table-museum min-w-[48rem]">
            <thead>
              <tr>
                <th></th>
                <th>Kriger 2026 (179 MD-unicorn)</th>
                <th>Ours (full working, 3,593)</th>
                <th>Ours (MD-unicorn stratum, 528)</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="text-parchment">K1 uniqueness</td>
                <td>98.3% vs null 91% → &ldquo;above chance&rdquo;</td>
                <td>69.4% vs null 85.3% → <strong className="text-terracotta-soft">below</strong></td>
                <td>98.5% vs null 99.3% → <strong className="text-terracotta-soft">below</strong></td>
              </tr>
              <tr>
                <td className="text-parchment">K2 non-repetition</td>
                <td>(assumed high)</td>
                <td>95.3%</td>
                <td>94.9%</td>
              </tr>
              <tr>
                <td className="text-parchment">K3 edge entropy</td>
                <td>pos-1 constrained (visual order)</td>
                <td>reading-final constrained (H 5.61 vs initial 7.14)</td>
                <td>final 4.41 vs initial 6.55</td>
              </tr>
              <tr>
                <td className="text-parchment">K5 near-dup substitution</td>
                <td>middle-only (8 pairs)</td>
                <td>middle-dominant: 100 medial / 50 initial / 15 final (len≥4)</td>
                <td>21 medial / 2 initial / 0 final — <strong className="text-emerald-300">replicates</strong></td>
              </tr>
            </tbody>
          </table>
        </div>
        <p className="text-xs text-parchment-faint mt-3">
          Note: Kriger&apos;s &ldquo;position 1&rdquo; is the reading-final slot — his
          corpus stores visual order. See the methodology page for the reading-order correction.
        </p>
      </Section>

      <Section kicker="Scores" title="Criterion scores (0–10)">
        <div className="card scroll-x">
          <table className="table-museum min-w-[42rem]">
            <thead>
              <tr>
                <th>Criterion</th>
                <th>A</th>
                <th>B</th>
                <th>C</th>
                <th>D</th>
              </tr>
            </thead>
            <tbody>
              {SCORES.map(([crit, a, b, c, d]) => (
                <tr key={crit as string}>
                  <td className="text-parchment">{crit}</td>
                  <td className="tabular-nums">{a ?? "n/a"}</td>
                  <td className="tabular-nums">{b ?? "n/a"}</td>
                  <td className="tabular-nums">{c ?? "n/a"}</td>
                  <td className="tabular-nums font-semibold text-parchment">{d}</td>
                </tr>
              ))}
              <tr>
                <td className="text-parchment font-semibold">Total</td>
                <td className="tabular-nums font-semibold text-parchment">32</td>
                <td className="tabular-nums font-semibold text-parchment">17</td>
                <td className="tabular-nums font-semibold text-parchment">32</td>
                <td className="tabular-nums font-semibold text-terracotta-soft">44</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p className="text-xs text-parchment-faint mt-3">
          Parsimony note: A scores 4 because it posits a full language with unproven
          phonetics; genetic constraint applies only to language-family claims.
        </p>
      </Section>

      <Section kicker="Posterior weights" title="The project's judgment · 2026-07-08">
        <div className="space-y-6">
          {POSTERIORS.map((p) => (
            <div key={p.key}>
              <div className="flex items-baseline justify-between gap-4 mb-1.5">
                <p className="text-parchment">
                  <span className="font-display text-xl font-semibold mr-2">{p.key}</span>
                  {p.label}
                </p>
                <p className="font-display text-2xl font-semibold text-parchment tabular-nums">
                  {p.weight.toFixed(2)}
                </p>
              </div>
              <div className="h-3 rounded-full bg-ink-700 overflow-hidden">
                <div className={`h-full rounded-full ${p.color}`} style={{ width: `${p.weight * 100}%` }} />
              </div>
              <p className="text-sm text-parchment-faint mt-1.5 max-w-3xl">{p.rationale}</p>
            </div>
          ))}
        </div>
        <div className="card border-oxide/40 bg-oxide/5 px-5 py-5 mt-8">
          <p className="text-sm text-parchment leading-relaxed">
            <span className="font-semibold text-oxide-soft">Honest ambiguity:</span>{" "}
            C and A are not closed. The single measurement that would move mass
            fastest: decompose the lexicalized compounds (DC-1) and test whether the
            &ldquo;phonetic-looking&rdquo; doublet substitutions (K5 medial pairs)
            pattern like sound values or like denomination swaps.
          </p>
        </div>
      </Section>
    </>
  );
}
