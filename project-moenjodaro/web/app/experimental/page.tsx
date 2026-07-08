import type { Metadata } from "next";
import PageHeader from "@/components/PageHeader";
import Section from "@/components/Section";
import TierBadge from "@/components/TierBadge";

export const metadata: Metadata = {
  title: "Experimental readings",
  description:
    "Candidate functional readings of Harappan inscriptions — EXPERIMENTAL tier, published with the full assumption manifest so they can be attacked.",
};

const ASSUMPTIONS = [
  {
    id: "A1",
    text: "Reading order = reverse of stored (visual) order for R/L and unknown-direction texts",
    basis: "jar-sign positional test",
    status: "VERIFIED",
    statusNote: "(held-out)",
  },
  {
    id: "A2",
    text: "Sign function classes per the sign function catalog (position χ²/V + communities + vision)",
    basis: "Phase 3 battery",
    status: "SUPPORTED",
    statusNote: "",
  },
  {
    id: "A3",
    text: "Stroke-group signs are numerals; value = stroke count; short (₁) and long (₂) strokes are DIFFERENT units/denominations; stacked (ₛ) is a third register",
    basis: "font-atlas vision + register co-occurrence (247 texts) + [num][fish] construction",
    status: "SUPPORTED",
    statusNote: "constructions VERIFIED; unit-distinction SUPPORTED; stacked values PROVISIONAL",
  },
  {
    id: "A4",
    text: "Crescent-family signs are higher denominations; single crescent glossed “TEN?”, doubled “TWENTY?”, etc.",
    basis: "tens claim + [crescent][jar] closing formula (20:1, VERIFIED); the specific value 10 is UNPROVEN",
    status: "EXPERIMENTAL",
    statusNote: "",
  },
  {
    id: "A5",
    text: "Adjacent different-register numerals compose additively (e.g. 2₁+6ₛ = 8) — explains near-absence of single-sign 8/9",
    basis: "composite-pair analysis (215 cases; (2,2)×70)",
    status: "EXPERIMENTAL",
    statusNote: "",
  },
  {
    id: "A6",
    text: "Terminal operators: G740 jar = “RECEIVED/DUE” (transaction close), G400 comb = “RECORDED” (tablet close), G520 arrow = “ISSUED?”, G390/G405/G407 = closers of unknown flavor, G617 grid = “ALLOTMENT?”",
    basis: "terminal enrichment (VERIFIED), genre split G740-seals vs G400-tablets (SUPPORTED); the specific semantics are EXPERIMENTAL analogies to proto-cuneiform closing entries",
    status: "EXPERIMENTAL",
    statusNote: "",
  },
  {
    id: "A7",
    text: "Fish/leaf/bird/rake/jar-with-content signs are countable NOUNS (commodities or celestial names); subscripts distinguish graphic variants without asserting what they denote",
    basis: "[numeral][noun] direction 5:1 (VERIFIED)",
    status: "SUPPORTED",
    statusNote: "noun-hood SUPPORTED; referents UNKNOWN",
  },
  {
    id: "A8",
    text: "Lens/diamond/oval header signs = OFFICE/ISSUER marks",
    basis: "initial enrichment 8× (VERIFIED); site-specific opening vocabulary (SUPPORTED)",
    status: "EXPERIMENTAL",
    statusNote: "",
  },
  {
    id: "A9",
    text: "Anthropomorph signs = roles/titles",
    basis: "position + iconography",
    status: "EXPERIMENTAL",
    statusNote: "",
  },
  {
    id: "A10",
    text: "Frequent unclassified signs glossed as connectives/standards with low confidence",
    basis: "community placement only",
    status: "EXPERIMENTAL",
    statusNote: "WEAK",
  },
  {
    id: "A11",
    text: "Lexicalized compounds decomposed per DC-1 table (e.g. G226 → 2₁ FISH₁ 2₁)",
    basis: "vision (M-1118) + decomposition sensitivity (+28% constructions)",
    status: "SUPPORTED",
    statusNote: "",
  },
  {
    id: "A12",
    text: "NO phonetic values are assumed anywhere. Readings are semasiographic.",
    basis: "internal evidence insufficient for phonetics",
    status: "HYPOTHESIS",
    statusNote: "design principle",
  },
];

type Reading = {
  ref: string;
  context: string;
  sequence: string;
  gloss: string;
  note: string;
};

const GROUPS: { title: string; blurb: string; readings: Reading[] }[] = [
  {
    title: "The accounting tablets — quantities + operator, nothing else",
    blurb:
      "Records consisting solely of quantities in multiple registers, closed by the jar operator.",
    readings: [
      {
        ref: "LIPI:228.1",
        context: "Harappa, incised tablet",
        sequence: "G032 G001 G904 G031 G740",
        gloss: "2₂ · 1₁ · TWENTY? · 1₂ · RECEIVED/DUE",
        note: "A record consisting solely of quantities in three registers closed by the jar operator. Under A4/A5 the total is a composite quantity (e.g. 20 + 2₂ + 1₁ + 1₂). The cleanest “receipt” in the corpus.",
      },
      {
        ref: "SSC:750-1000:148",
        context: "(ICIT, unprovenanced)",
        sequence: "G904 G002 G001 G032 G740",
        gloss: "TWENTY? · 2₁ · 1₁ · 2₂ · RECEIVED/DUE",
        note: "Same formula, quantities in different order — the two tablets cross-validate the template: [denominations][RECEIVED].",
      },
      {
        ref: "LIPI:3801.1",
        context: "Mohenjo-daro, pot graffito",
        sequence: "G002 G220 G002 G031 G740",
        gloss: "2₁ · FISH₁ · 2₁ · 1₂ · RECEIVED/DUE",
        note: "A pot marked: “2 FISH₁ — 2(₁) 1(₂) — received/due.” Commodity + quantities + close, scratched on the container itself.",
      },
    ],
  },
  {
    title: "The ledger lines — chained quantity-noun pairs",
    blurb: "Line-item syntax: quantity-noun pairs chained like entries in a ledger.",
    readings: [
      {
        ref: "SSC:2000-2500:147",
        context: "(ICIT)",
        sequence: "G820 G002 G220 G002 G220 G002",
        gloss: "OFFICE-WHEEL · 2₁ FISH₁ · 2₁ FISH₁ · 2₁",
        note: "An office mark followed by repeated “2-FISH” line items. FISH₁ occurs twice — one of the rare within-text repetitions, exactly where a ledger would repeat its unit noun.",
      },
      {
        ref: "LIPI:2824.1 · LIPI:3239.1",
        context: "Mohenjo-daro seal · Mohenjo-daro unicorn seal",
        sequence: "—",
        gloss: "2₁ · 2₁ · FISH₂ · 2₁ · FISH₁ and 2₁ · FISH₂ · 2₁ · FISH₁ · 2₁",
        note: "Two different seals permuting the same inventory {2₁×3, FISH₂, FISH₁} — near-anagram records of the same basket, differing in order. Under a linguistic reading these would be different sentences; under a ledger reading they are the same account.",
      },
    ],
  },
  {
    title: "The office-headed entitlements — seals",
    blurb:
      "The same quantity template at different sites with the office mark and commodity variant swapped: shared protocol, local issuer.",
    readings: [
      {
        ref: "LIPI:52.1 / IWDB:52",
        context: "Bhirrana seal (two catalog entries, same artifact)",
        sequence: "G820 G002 G002 G235 G002",
        gloss: "OFFICE-WHEEL · 2₁ · 2₁ · FISH₃(roofed) · 2₁",
        note: "",
      },
      {
        ref: "LIPI:1906.1",
        context: "Kalibangan buffalo seal",
        sequence: "G861 G002 G002 G220 G002",
        gloss: "OFFICE-DIAMOND · 2₁ · 2₁ · FISH₁ · 2₁",
        note: "The SAME quantity template at two different sites with the office mark and commodity variant swapped — the strongest single illustration of “shared protocol, local issuer” (cross-site finding).",
      },
      {
        ref: "LIPI:2768.1",
        context: "Mohenjo-daro gaur seal (vision-validated M-245)",
        sequence: "G817 G002 G503 G460 G921 G070 G760 G740",
        gloss: "OFFICE-OVAL · 2₁ · OFFICE-CONE · PEAKS · ⟨G921⟩ · POLE-4 · RECEIVED-BY-AUTHORITY? · RECEIVED/DUE",
        note: "A long seal text: office marks and unread signs (an office/title chain?) closed by the doubled jar family (G760+G740) — a double-authority close on a prestige object.",
      },
      {
        ref: "LIPI:2853.1",
        context: "Mohenjo-daro bar seal (vision-validated M-357)",
        sequence: "G820 G001 G806 G240 G472 G806 G100 G740",
        gloss: "OFFICE-WHEEL · 1₁ · LEAF₂ · FISH₂ · ⟨G472⟩ · LEAF₂ · PERSON₂ · RECEIVED/DUE",
        note: "Office; one unit; two commodities (LEAF₂ repeated around FISH₂ — bracketing?); a role sign; received. The repetition of LEAF₂ mirrors the ledger-repetition pattern above.",
      },
    ],
  },
  {
    title: "The allotment records",
    blurb: "Candidate land/ration assignment records closed by the grid operator.",
    readings: [
      {
        ref: "LIPI:3779.1",
        context: "Mohenjo-daro tablet",
        sequence: "G904 G032 G597 G142 G617",
        gloss: "TWENTY? · 2₂ · ⟨G597⟩ · PERSON+2 · ALLOTMENT?",
        note: "Quantity, unread standard, person-sign, closed by the grid “ALLOTMENT” operator — a candidate land/ration assignment record.",
      },
      {
        ref: "LIPI:1898.1",
        context: "Kalibangan unicorn seal (vision-validated K-24)",
        sequence: "G575 G252 G002 G093 G760 G740",
        gloss: "GATE-MARK · ⟨G252⟩ · 2₁ · ⟨G093⟩ · RECEIVED-BY-AUTHORITY? · RECEIVED/DUE",
        note: "Gate/entry mark opening, double-jar authority close — plausibly a checkpoint or storehouse seal.",
      },
    ],
  },
];

export default function ExperimentalPage() {
  return (
    <>
      <PageHeader
        eyebrow="decipherments/ · readings_all.csv · 3,593 texts"
        title="Experimental readings"
        lede="Functional readings produced by applying the verified record grammar plus twelve explicit assumptions to every text in the working corpus. They are the strongest reading system the internal evidence currently supports — published so they can be attacked."
      />

      {/* BIG experimental warning banner */}
      <div className="mb-14 rounded-lg border-2 border-violet-600/70 bg-violet-950/40 px-6 py-7 md:px-8">
        <div className="flex flex-wrap items-center gap-3 mb-3">
          <TierBadge tier="EXPERIMENTAL" />
          <span className="font-display text-2xl md:text-3xl font-semibold text-violet-200">
            These are NOT translations.
          </span>
        </div>
        <p className="text-violet-100/90 leading-relaxed max-w-4xl">
          Everything on this page is <strong>EXPERIMENTAL tier</strong> — the lowest
          confidence tier in this project. These are <em>functional</em> readings,
          not phonetic translations, and not a claimed decipherment of language.
          Zero phonetic values are used anywhere (assumption A12). Every gloss
          traces to one of the twelve assumptions below; change an assumption and
          the readings change. That is the point: this is a{" "}
          <strong>falsifiable reading system</strong>, and the falsification tests
          are queued in the research frontiers. Glosses marked{" "}
          <code className="bg-violet-900/50 px-1 rounded">?</code> have{" "}
          <em>assumed values</em> (e.g. TEN?);{" "}
          <code className="bg-violet-900/50 px-1 rounded">⟨G###⟩</code> means no
          gloss is assigned at all.
        </p>
      </div>

      <Section kicker="Headline numbers" title="Coverage of the reading system">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[
            ["78.4%", "mean token coverage across 3,593 texts"],
            ["2,230", "texts read at ≥80% coverage"],
            ["567", "texts of length ≥4 read at full coverage"],
            ["0", "phonetic assumptions used (A12) — 86 sign glosses, all semasiographic"],
          ].map(([v, k]) => (
            <div key={k} className="card px-5 py-5">
              <p className="font-display text-3xl font-semibold text-parchment">{v}</p>
              <p className="text-xs text-parchment-faint mt-1.5 leading-relaxed">{k}</p>
            </div>
          ))}
        </div>
        <div className="prose-museum max-w-3xl mt-6">
          <p>
            <strong>How to read a gloss.</strong>{" "}
            <code>OFFICE-WHEEL · 2₁ · 2₁ · FISH₃(roofed) · 2₁</code> means: header
            sign G820 (an issuer/office mark under A8), then numeral 2 in unit-A
            twice, the roofed-fish noun, numeral 2 — structurally:{" "}
            <em>&ldquo;[office] — 2, 2 FISH₃, 2&rdquo;</em>. Subscripts: ₁ =
            short-stroke unit · ₂ = long-stroke unit · ₛ = stacked register.
          </p>
        </div>
      </Section>

      <Section kicker="Showcase" title="Curated readings (highest coverage × confidence)">
        <div className="space-y-12">
          {GROUPS.map((g, gi) => (
            <div key={g.title}>
              <h3 className="font-display text-xl md:text-2xl font-semibold text-parchment mb-1">
                {gi + 1}. {g.title}
              </h3>
              <p className="text-sm text-parchment-faint mb-5">{g.blurb}</p>
              <div className="space-y-4">
                {g.readings.map((r) => (
                  <div key={r.ref} className="card px-5 py-5">
                    <div className="flex flex-wrap items-baseline justify-between gap-2 mb-3">
                      <p className="font-mono text-sm text-oxide-soft">{r.ref}</p>
                      <p className="text-xs text-parchment-faint">{r.context}</p>
                    </div>
                    {r.sequence !== "—" && (
                      <p className="font-mono text-sm text-parchment-faint mb-2">{r.sequence}</p>
                    )}
                    <p className="font-display text-lg md:text-xl text-parchment tracking-wide mb-3">
                      → {r.gloss}
                    </p>
                    {r.note && (
                      <p className="text-sm text-parchment-dim leading-relaxed">{r.note}</p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </Section>

      <Section kicker="The manifest" title="Assumption manifest A1–A12">
        <p className="text-parchment-dim leading-relaxed max-w-3xl mb-6">
          Every gloss in the reading system traces to one of these assumptions.
          Each carries its evidentiary basis and its current status — and below the
          table, the explicit conditions under which each one dies.
        </p>
        <div className="card scroll-x">
          <table className="table-museum min-w-[60rem]">
            <thead>
              <tr>
                <th>ID</th>
                <th>Assumption</th>
                <th>Basis</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {ASSUMPTIONS.map((a) => (
                <tr key={a.id}>
                  <td className="font-mono text-parchment font-semibold whitespace-nowrap">{a.id}</td>
                  <td className="max-w-md text-parchment">{a.text}</td>
                  <td className="max-w-sm">{a.basis}</td>
                  <td>
                    <TierBadge tier={a.status} size="sm" />
                    {a.statusNote && (
                      <span className="block text-xs text-parchment-faint mt-1">{a.statusNote}</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      <Section kicker="Falsifiers" title="What would make these readings collapse">
        <ul className="space-y-3 max-w-3xl">
          {[
            "A3 (units-distinction) dies if short/long strokes freely substitute in doublet pairs — they don't so far: G031↔G032 and G002↔G003 swaps stay within register.",
            "A4 dies if crescent+stroke totals are inconsistent with any denomination system on the 176 co-occurrence texts — then “TWENTY?” et al. become mere signs.",
            "A5 dies if [2][6ₛ] contexts behave like two separate counted items rather than one quantity.",
            "A6's semantics die if G740-final texts show no genre/economic correlates distinct from G400-final ones — the operators fall back to “terminal class marker”.",
            "A8 dies if header lens variants are uniformly distributed across sites.",
          ].map((t) => (
            <li key={t} className="card border-terracotta/30 px-5 py-4 text-sm text-parchment-dim leading-relaxed">
              {t}
            </li>
          ))}
        </ul>
        <p className="text-sm text-parchment-faint mt-5 max-w-3xl">
          The tests are queued in <code>reports/research_frontiers.md</code>. The
          readings survive or die by them.
        </p>
      </Section>
    </>
  );
}
