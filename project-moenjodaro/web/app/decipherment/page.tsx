import type { Metadata } from "next";
import Link from "next/link";
import PageHeader from "@/components/PageHeader";
import Section from "@/components/Section";
import TierBadge from "@/components/TierBadge";

export const metadata: Metadata = {
  title: "Decipherment analysis",
  description:
    "The Phase 4 synthesis: what is definitively established about the Harappan script, what this analysis adds, and how far the numeral-metrology bridge can be pushed.",
};

const ESTABLISHED = [
  {
    tier: "VERIFIED",
    label: "jar-sign test",
    text: "Right-to-left reading (~78–83% of direction-determinate texts), with the digital corpora storing sequences in visual order — the reverse. Any analysis not correcting for this flips its grammar.",
  },
  {
    tier: "VERIFIED",
    label: "",
    text: "A real numeral system: stroke groups in at least three graphic registers (short 1–7, long 1–6, stacked ~3–9, a 12-grid) plus a crescent family. Numerals sit medially, attach to countable signs, and violate both Benford and natural-tally distributions.",
  },
  {
    tier: "VERIFIED",
    label: "",
    text: "Rigid record architecture: text-initial slots are more diverse than chance (z=+2.7), text-final slots are crushed (z=−12.5); ~25% of all texts end in one sign (G740 “jar”).",
  },
  {
    tier: "VERIFIED",
    label: "replication",
    text: "Extreme brevity (mean 3.9–4.4 signs), non-repetition within texts (95%), 33% hapax vocabulary of ~600–700 sign types — inventory size is partly a segmentation artifact (see DC-1).",
  },
  {
    tier: "VERIFIED",
    label: "corrects Kriger's K1",
    text: "Mass duplication is systemic: 24% of raw records are exact duplicates (molded tablets), and corpus uniqueness is at or below frequency-preserving chance.",
  },
  {
    tier: "SUPPORTED",
    label: "literature",
    text: "Standardized binary weights (1:2:4:8:16:32:64) coexist with the script at every major site (from the literature; not re-derived here).",
  },
  {
    tier: "SUPPORTED",
    label: "hard constraint",
    text: "No Steppe ancestry in Harappan aDNA (Rakhigarhi) — a hard constraint against proto-Sanskrit identifications; silent on Dravidian/isolate.",
  },
];

const ADDITIONS = [
  {
    tier: "VERIFIED",
    title: "The reading-order correction",
    text: "A correctness gate for the whole computational field: the ICIT-lineage corpora store visual order, the reverse of reading order for this right-to-left script.",
  },
  {
    tier: "VERIFIED",
    title: "Counted-noun constructions, quantified",
    text: "Stroke-numerals immediately precede fish-family signs 5:1 over the reverse (51:10 held-out). “THREE FISH” is a real syntactic object in this script.",
  },
  {
    tier: "VERIFIED",
    title: "A closing formula",
    text: "Crescent-numerals immediately precede the terminal jar 20:1 (held-out). Texts end in [QUANTITY][JAR].",
  },
  {
    tier: "SUPPORTED",
    title: "Registers are not allographs",
    text: "Short/long/stacked strokes and crescents co-occur and chain ([lens][2-short][2-long][fish] ×5) — the signature of multi-denomination notation, directly analogous to proto-Elamite's parallel numeric systems for different commodity classes.",
  },
  {
    tier: "VERIFIED",
    title: "The “2-economy”",
    text: "Value 2 alone is 51% of all numeral tokens (held-out: 51% exactly). Whatever is counted comes overwhelmingly in ones, twos, threes with a minor 6/7/12 regime.",
  },
  {
    tier: "SUPPORTED",
    title: "Unsupervised grammar recovery",
    text: "PMI communities split the inventory into header (lens family + G002), two fish-counting payload clusters, and a suffix-operator cluster (jar/comb/man) with no positional supervision.",
  },
  {
    tier: "SUPPORTED",
    title: "Site protocol",
    text: "Closing grammar is shared across Mohenjo-daro and Harappa; opening vocabulary is site-specific (JS 0.19 vs 0.26, null p95 0.14). Standardized suffix protocol, local head content.",
  },
  {
    tier: "SUPPORTED",
    title: "Compound lexicalization (DC-1)",
    text: "Catalogs freeze [strokes][FISH][strokes] into single sign IDs (G226 etc.) — the numeral system extends inside the sign list. Established by direct vision reading.",
  },
];

const TOP10 = [
  {
    rank: 1,
    sign: "G740",
    n: "1,267",
    shape: "two-handled jar",
    reading: "Terminal transaction/authority operator (“received/due/issued-by”)",
    conf: "80",
    verified: true,
    alt: "Parpola/Mahadevan: suffixal -an/genitive of a title; a phonetic grammatical suffix",
    change: "doublet analysis showing G740⇄G400 swap correlates with linguistic context, not object genre",
  },
  {
    rank: 2,
    sign: "G002",
    n: "583",
    shape: "2 short strokes",
    reading: "Numeral “2 units-A”; also header multiplier after lens signs",
    conf: "85",
    verified: false,
    alt: "dual marker on preceding noun",
    change: "mixed-register order tests",
  },
  {
    rank: 3,
    sign: "G220",
    n: "284",
    shape: "plain fish",
    reading: "Counted commodity/celestial logogram (a noun)",
    conf: "75",
    verified: false,
    alt: "Parpola: mīn “fish/star” rebus for deity names",
    change: "rebus stress test (Phase 5) producing consistent external correlations",
  },
  {
    rank: 4,
    sign: "G240",
    n: "256",
    shape: "crossed fish",
    reading: "Second countable noun, distinct distribution cluster from G220",
    conf: "70",
    verified: false,
    alt: "fish+ligature = compound noun",
    change: "decomposition analysis",
  },
  {
    rank: 5,
    sign: "G520",
    n: "233",
    shape: "up-arrow",
    reading: "Secondary terminal operator; takes numerals",
    conf: "60",
    verified: false,
    alt: "lance/spear logogram; syllable",
    change: "motif/site conditioning of G520-final texts",
  },
  {
    rank: 6,
    sign: "G390",
    n: "200",
    shape: "Y-branch",
    reading: "Terminal operator class member",
    conf: "55",
    verified: false,
    alt: "plant logogram",
    change: "community neighborhood shift after compound decomposition",
  },
  {
    rank: 7,
    sign: "G400",
    n: "328",
    shape: "E-comb",
    reading: "Terminal operator dominating no-motif records (tablets) — the “working-document” closer vs G740 the “seal” closer",
    conf: "70",
    verified: false,
    alt: "phonetic suffix variant of jar",
    change: "genre-controlled swap test",
  },
  {
    rank: 8,
    sign: "G820/G817/G861",
    n: "157/145/169",
    shape: "spoked lens / notched oval / notched diamond",
    reading: "Header/issuer/office markers (the diverse initial class)",
    conf: "65",
    verified: false,
    alt: "Wells: place-name determinatives; Parpola: celestial body logograms",
    change: "site-exclusivity analysis: if specific lens variants are site-locked → issuer marks",
  },
  {
    rank: 9,
    sign: "G798/G900/G904",
    n: "138/89/54",
    shape: "crescent pair / crescent / double crescent",
    reading: "Higher-denomination numerals feeding the jar formula",
    conf: "75",
    verified: true,
    alt: "moon-deity logogram",
    change: "composite-quantity consistency test",
  },
  {
    rank: 10,
    sign: "G090/G100",
    n: "109/90",
    shape: "standing man / dancer-man",
    reading: "Animate classifier or title/role sign, terminal-adjacent",
    conf: "55",
    verified: false,
    alt: "verb “to stand/serve”; syllable",
    change: "juxtaposition with lens-family in headers",
  },
];

const HELDOUT = [
  ["G740 terminal share", "25.1%"],
  ["Lens-family initial enrichment", "8×"],
  ["Numeral→fish direction", "51 : 10"],
  ["Crescent→jar direction", "20 : 1"],
  ["Entropy funnel", "intact (6.51 → 5.31 bits)"],
  ["Non-repetition", "95.3%"],
  ["Numeral “2” modal share", "51%"],
];

export default function DeciphermentPage() {
  return (
    <>
      <PageHeader
        eyebrow="Phase 4 synthesis · 2026-07-08 · corpus 4,305 texts · working 3,680 · held-out 618"
        title="The Harappan script: a decipherment analysis"
        lede="Every claim below carries a tier: VERIFIED (held-out + replication), SUPPORTED (significant on the working set), HYPOTHESIS (coherent, untested), EXPERIMENTAL. The synthesis ends with a direct assessment — and with what it would take to crack the script."
      />

      <Section kicker="§1" title="What is definitively established (hard evidence only)">
        <ol className="space-y-4">
          {ESTABLISHED.map((item, i) => (
            <li key={i} className="card px-5 py-4 flex gap-4 items-start">
              <span className="font-display text-2xl text-parchment-faint w-8 shrink-0 text-right">
                {i + 1}
              </span>
              <div>
                <div className="flex flex-wrap items-center gap-2 mb-1.5">
                  <TierBadge tier={item.tier} size="sm" />
                  {item.label && (
                    <span className="text-[0.65rem] uppercase tracking-widest text-parchment-faint">
                      {item.label}
                    </span>
                  )}
                </div>
                <p className="text-parchment-dim leading-relaxed text-sm md:text-base">{item.text}</p>
              </div>
            </li>
          ))}
        </ol>
      </Section>

      <Section kicker="§2" title="What this analysis adds">
        <div className="grid gap-5 md:grid-cols-2">
          {ADDITIONS.map((a) => (
            <div key={a.title} className="card px-5 py-5">
              <div className="flex items-center justify-between mb-2">
                <TierBadge tier={a.tier} size="sm" />
              </div>
              <h3 className="font-display text-xl font-semibold text-parchment mb-2">{a.title}</h3>
              <p className="text-sm text-parchment-dim leading-relaxed">{a.text}</p>
            </div>
          ))}
        </div>
      </Section>

      <Section kicker="§3" title="The numeral–metrology bridge (pushed as far as the data allows)">
        <div className="prose-museum max-w-3xl">
          <p>
            <strong>Established:</strong> three verified facts triangulate — (i)
            quantities cluster at 1–3 with 2 dominant; (ii) a binary weight system
            1:2:4:8…; (iii) two graphic registers chain in sequence.
          </p>
        </div>
        <div className="card border-slate-600/60 px-6 py-6 my-6 max-w-3xl">
          <div className="flex items-center gap-2 mb-3">
            <TierBadge tier="HYPOTHESIS" size="sm" />
            <span className="text-xs uppercase tracking-widest text-parchment-faint">high confidence</span>
          </div>
          <p className="text-parchment-dim leading-relaxed">
            <span className="text-parchment font-semibold">The strongest coherent reading:</span>{" "}
            the registers encode <em className="text-parchment">different units/denominations</em>{" "}
            (not digits of one number): short strokes = count of unit A, long strokes
            = count of unit B, crescents = a larger denomination (the classical
            &ldquo;tens&rdquo; reading remains compatible: crescent texts overlap
            stroke texts 176× as composite quantities). Under a binary-weight
            economy, &ldquo;2 of unit n&rdquo; ≡ &ldquo;1 of unit n+1&rdquo;, so a
            mature system would <em className="text-parchment">prefer</em> writing
            small multipliers (1–3) of the right denomination over long tallies —{" "}
            <span className="text-parchment font-semibold">
              exactly the observed 2-dominant, thin-tailed distribution.
            </span>{" "}
            The 6/7/12 bump (G016/G017/G055 stacked+grid forms) then marks a
            secondary duodecimal-flavored register, plausibly time/calendar or a
            dozen-based commodity count.
          </p>
          <p className="text-sm text-parchment-faint leading-relaxed mt-4">
            <span className="text-oxide-soft font-medium">Test that would confirm:</span>{" "}
            if registers are denominations, cross-register order should be fixed
            (larger unit first or last, consistently) — testable on the 247
            mixed-register texts; and stacked forms should never co-occur with their
            own value in another register expressing the same total. Queued as
            research frontier #2.
          </p>
        </div>
        <div className="card border-slate-600/60 px-6 py-6 max-w-3xl">
          <div className="flex items-center gap-2 mb-3">
            <TierBadge tier="HYPOTHESIS" size="sm" />
          </div>
          <p className="text-parchment-dim leading-relaxed">
            <span className="text-parchment font-semibold">What the jar formula means:</span>{" "}
            [QUANTITY][JAR]-END with the jar also standing alone as the modal
            terminal reads naturally as an{" "}
            <em className="text-parchment">operator: &ldquo;…delivered/received/allocated: N (units)&rdquo;</em>{" "}
            — functionally cognate to proto-cuneiform&apos;s account-closing entries
            and to the ubiquitous Mesopotamian &ldquo;received&rdquo; formula,{" "}
            <em className="text-parchment">without</em> requiring any phonetic value.
          </p>
        </div>
      </Section>

      <Section kicker="§4" title="Top 10 sign functional readings">
        <div className="card scroll-x">
          <table className="table-museum min-w-[72rem]">
            <thead>
              <tr>
                <th>#</th>
                <th>Sign (n)</th>
                <th>Shape (vision)</th>
                <th>Function reading</th>
                <th>Conf.</th>
                <th>Strongest alternative</th>
                <th>What would change it</th>
              </tr>
            </thead>
            <tbody>
              {TOP10.map((r) => (
                <tr key={r.rank}>
                  <td className="tabular-nums">{r.rank}</td>
                  <td className="whitespace-nowrap">
                    <span className="font-mono text-parchment font-semibold">{r.sign}</span>
                    <span className="block text-xs text-parchment-faint">n={r.n}</span>
                  </td>
                  <td>{r.shape}</td>
                  <td className="max-w-xs text-parchment">{r.reading}</td>
                  <td>
                    <span className="tabular-nums font-semibold text-parchment">{r.conf}</span>
                    {r.verified && (
                      <span className="block mt-1">
                        <TierBadge tier="VERIFIED" size="sm" label="★ position" />
                      </span>
                    )}
                  </td>
                  <td className="max-w-xs">{r.alt}</td>
                  <td className="max-w-xs">{r.change}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="text-xs text-parchment-faint mt-3">
          Extended catalog with 40 detailed entries and family-level readings on the{" "}
          <Link href="/signs" className="text-oxide-bright underline underline-offset-4">
            sign browser
          </Link>
          .
        </p>
      </Section>

      <Section kicker="§5" title="The held-out test (opened once)">
        <p className="text-parchment-dim leading-relaxed max-w-3xl mb-6">
          All seven pre-registered claims were <strong className="text-parchment">VERIFIED</strong>{" "}
          on 618 unseen texts. Nothing was demoted.
        </p>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {HELDOUT.map(([k, v]) => (
            <div key={k} className="card px-4 py-4">
              <p className="font-display text-xl font-semibold text-emerald-300">{v}</p>
              <p className="text-xs text-parchment-faint mt-1">{k}</p>
            </div>
          ))}
        </div>
        <p className="text-xs text-parchment-faint mt-3">
          Full numbers: <code>data/derived/sequence_stats/heldout_validation.json</code>
        </p>
      </Section>

      <Section kicker="§6" title="So what IS this script? (direct assessment)">
        <div className="card border-terracotta/40 bg-terracotta/5 px-6 py-8 md:px-10 max-w-4xl">
          <p className="font-display text-xl md:text-2xl text-parchment leading-relaxed">
            This is a mixed logographic–numerical record system: a standardized
            administrative <em>formulary</em>, built from (i) a diverse, partly
            site-specific header vocabulary of identity/office logograms, (ii) a
            true multi-register numeric notation counting a small set of
            standardized denominations, and (iii) a closed class of terminal
            operators marking transaction/authority — with mass-produced duplicates
            showing the same records were replicated like receipts, not composed
            like prose.
          </p>
          <p className="text-parchment-dim leading-relaxed mt-6">
            It is more than an ID code (it has formulas, counted nouns, and 26-sign
            texts), and less than demonstrated full writing (nothing yet{" "}
            <em className="text-parchment">requires</em> phonetics; signs almost
            never repeat as syllables would). Whether the logograms were read aloud
            in Dravidian, in something else, or purely semasiographically is{" "}
            <strong className="text-parchment">
              not decidable from internal evidence in this corpus
            </strong>{" "}
            — that is a statement about the evidence, not a hedge.
          </p>
          <div className="mt-6 pt-6 border-t border-ink-600 text-sm text-parchment-dim">
            <span className="text-parchment font-semibold">Probability weights:</span>{" "}
            D (mixed logographic-numerical) <strong className="text-terracotta-soft">0.55</strong> ·
            C (administrative ID, strict Kriger-form) <strong className="text-parchment">0.25</strong> ·
            A (full Dravidian writing) <strong className="text-parchment">0.15</strong> ·
            B (non-linguistic emblems) <strong className="text-parchment">0.05</strong>.{" "}
            <Link href="/hypotheses" className="text-oxide-bright underline underline-offset-4">
              Reasoning →
            </Link>
          </div>
        </div>
      </Section>

      <Section kicker="§7" title="What would crack it">
        <div className="prose-museum max-w-3xl">
          <p>
            <strong>
              A single stratified hoard pairing inscribed tablets with
              weighed/counted goods
            </strong>{" "}
            (or one bilingual with Akkadian at a Gulf entrepôt — Harappan seals are
            already known from Mesopotamian contexts) would fix the denominations,
            and the whole numeric layer would cascade into readings.
          </p>
          <p>
            Short of excavation luck, the highest-leverage computational move is{" "}
            <strong>compound decomposition (DC-1) + doublet-substitution semantics
            (K5 pairs)</strong>: if the medial swaps behave like denominations,
            D→C+D consolidates; if they behave like sound alternations in names, A
            revives sharply.
          </p>
        </div>
      </Section>
    </>
  );
}
