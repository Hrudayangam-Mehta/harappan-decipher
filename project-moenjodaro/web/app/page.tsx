import Link from "next/link";
import TierBadge from "@/components/TierBadge";

const HYPOTHESES = [
  {
    key: "D",
    name: "Mixed logographic–numerical system",
    weight: 0.55,
    color: "bg-terracotta-bright",
    note: "Logographic core + multi-register numeric notation + rigid operator suffix; a limited rebus layer is plausible but unproven.",
  },
  {
    key: "C",
    name: "Administrative identifier system (Kriger 2026)",
    weight: 0.25,
    color: "bg-oxide-bright",
    note: "The record architecture is verified, but pure-ID predictions (uniform digits, super-chance uniqueness) fail. Survives best as a subset of D.",
  },
  {
    key: "A",
    name: "Full Dravidian writing (Mahadevan/Parpola)",
    weight: 0.15,
    color: "bg-amber-500",
    note: "Cannot be excluded — but nothing in this corpus requires phonetic encoding, and within-text non-repetition mildly disfavors it.",
  },
  {
    key: "B",
    name: "Non-linguistic emblems (Farmer–Sproat–Witzel)",
    weight: 0.05,
    color: "bg-slate-500",
    note: "Fails brevity + hapax + numeral + entropy-funnel evidence jointly; counting constructions finish it.",
  },
];

const FINDINGS = [
  {
    title: "The script reads right-to-left — and the digital corpora store it backwards",
    body: "~78–83% of direction-determinate texts read right-to-left, while the ICIT-lineage digital corpora store sequences in visual order — the reverse. Proof: the jar sign G740, unanimously terminal in 50 years of scholarship, sits at stored-position-0. Any analysis that skips this correction flips its grammar.",
    stat: "jar-sign test",
  },
  {
    title: "“THREE FISH” is a real syntactic object",
    body: "Stroke-numerals immediately precede fish-family signs 5:1 over the reverse direction (51:10 on the held-out set). The counted-noun construction, long noted anecdotally, is quantified corpus-wide.",
    stat: "51 : 10 held-out",
  },
  {
    title: "Texts end in a closing formula: [QUANTITY][JAR]",
    body: "Crescent-numerals immediately precede the terminal jar sign 20:1 on held-out data. Roughly 25% of all texts end in the jar sign — the profile of a receipt formula, not free prose.",
    stat: "20 : 1 held-out",
  },
  {
    title: "A record architecture: diverse header → payload → crushed final slot",
    body: "Text-initial slots are more diverse than chance (z = +2.7); text-final slots are rigid (z = −12.5). This entropy funnel is the shape a form or ledger produces — at every text length from 3 to 8.",
    stat: "z = −12.5 final",
  },
  {
    title: "The “2-economy”: one value dominates the numbers",
    body: "Value 2 alone accounts for 51% of all numeral tokens (held-out: 51% exactly). The distribution violates both Benford’s law and natural tally decay — consistent with standardized denominations, not free quantities.",
    stat: "51% of tokens",
  },
  {
    title: "Mass duplication is systemic",
    body: "24% of raw records are exact duplicates (molded tablets), and corpus uniqueness sits at or below frequency-preserving chance — correcting Kriger’s flagship K1 uniqueness argument. These records were replicated like receipts, not composed like prose.",
    stat: "24% duplicates",
  },
];

export default function HomePage() {
  return (
    <>
      {/* Hero */}
      <section className="pt-20 pb-16 md:pt-28 md:pb-20">
        <p className="text-xs uppercase tracking-[0.35em] text-terracotta-soft mb-6">
          An open decipherment platform · 2600–1900 BCE
        </p>
        <h1 className="font-display text-5xl md:text-7xl font-semibold tracking-tight text-parchment max-w-4xl leading-[1.05]">
          What do 4,305 Harappan inscriptions actually say?
        </h1>
        <p className="mt-8 text-lg md:text-xl text-parchment-dim leading-relaxed max-w-3xl">
          Project Moenjodaro is a reproducible research attempt on the Indus Valley
          script: a unified corpus, a statistical structure battery, direct vision
          reading of seals, and adversarial hypothesis scoring — with every claim
          tied to a recomputable statistic and tested against a quarantined held-out
          set of 618 texts.
        </p>
        <div className="mt-8 card border-terracotta/40 bg-terracotta/10 px-5 py-4 max-w-3xl">
          <p className="text-sm md:text-base text-parchment leading-relaxed">
            <span className="font-semibold text-terracotta-soft">This is a research attempt, not a final answer.</span>{" "}
            No public-evidence method can currently deliver a full phonetic reading
            of this script — there is no bilingual, and the mean text is 4 signs
            long. What this project offers instead is the strongest{" "}
            <em>structural</em> reading the internal evidence supports, published
            with its assumptions exposed so it can be attacked.
          </p>
        </div>
        <div className="mt-10 flex flex-wrap gap-3">
          <Link
            href="/decipherment"
            className="px-5 py-2.5 rounded bg-terracotta hover:bg-terracotta-bright text-parchment font-medium transition-colors"
          >
            Read the synthesis
          </Link>
          <Link
            href="/signs"
            className="px-5 py-2.5 rounded border border-ink-500 hover:border-oxide text-parchment-dim hover:text-parchment font-medium transition-colors"
          >
            Browse the signs
          </Link>
          <Link
            href="/experimental"
            className="px-5 py-2.5 rounded border border-violet-700/60 text-violet-300 hover:bg-violet-950/40 font-medium transition-colors"
          >
            Experimental readings
          </Link>
        </div>
      </section>

      {/* Verdict + hypothesis bars */}
      <section className="mb-20">
        <div className="card px-6 py-8 md:px-10 md:py-10">
          <p className="text-[0.65rem] uppercase tracking-[0.25em] text-oxide-soft mb-2">
            The project&apos;s current judgment · posterior weights · 2026-07-08
          </p>
          <h2 className="font-display text-2xl md:text-3xl font-semibold text-parchment mb-2">
            So what is this script?
          </h2>
          <p className="text-parchment-dim leading-relaxed max-w-3xl mb-8">
            A mixed logographic–numerical record system: a standardized
            administrative <em className="text-parchment">formulary</em> built from a
            partly site-specific header vocabulary of identity/office logograms, a
            true multi-register numeric notation, and a closed class of terminal
            operators. More than an ID code; less than demonstrated full writing.
            Whether its logograms were read aloud in Dravidian, in something else,
            or purely semasiographically is not decidable from internal evidence in
            this corpus.
          </p>
          <div className="space-y-5">
            {HYPOTHESES.map((h) => (
              <div key={h.key}>
                <div className="flex items-baseline justify-between gap-4 mb-1.5">
                  <p className="text-sm text-parchment">
                    <span className="font-display text-lg font-semibold text-parchment mr-2">
                      {h.key}
                    </span>
                    {h.name}
                  </p>
                  <p className="font-display text-xl font-semibold text-parchment tabular-nums">
                    {(h.weight * 100).toFixed(0)}%
                  </p>
                </div>
                <div className="h-3 rounded-full bg-ink-700 overflow-hidden">
                  <div
                    className={`h-full rounded-full ${h.color}`}
                    style={{ width: `${h.weight * 100}%` }}
                  />
                </div>
                <p className="text-xs text-parchment-faint mt-1.5 max-w-3xl">{h.note}</p>
              </div>
            ))}
          </div>
          <p className="text-xs text-parchment-faint mt-6">
            Full evidence table, Kriger K1–K5 re-audit, and scoring rationale on the{" "}
            <Link href="/hypotheses" className="text-oxide-bright underline underline-offset-4">
              hypotheses page
            </Link>
            .
          </p>
        </div>
      </section>

      {/* Verified findings */}
      <section className="mb-20">
        <div className="flex items-center gap-3 mb-2">
          <p className="text-[0.65rem] uppercase tracking-[0.25em] text-oxide-soft">
            Headline findings
          </p>
          <TierBadge tier="VERIFIED" size="sm" />
        </div>
        <h2 className="font-display text-2xl md:text-3xl font-semibold text-parchment mb-3">
          What survived the held-out test
        </h2>
        <p className="text-parchment-dim max-w-3xl mb-8">
          Seven pre-registered claims were tested once against 618 quarantined
          texts. All seven passed; nothing was demoted. These cards summarize the
          strongest of them.
        </p>
        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {FINDINGS.map((f) => (
            <div key={f.title} className="card px-5 py-6 flex flex-col">
              <div className="flex items-center justify-between mb-4">
                <TierBadge tier="VERIFIED" size="sm" />
                <span className="font-display text-lg text-terracotta-soft font-semibold">
                  {f.stat}
                </span>
              </div>
              <h3 className="font-display text-xl font-semibold text-parchment leading-snug mb-3">
                {f.title}
              </h3>
              <p className="text-sm text-parchment-dim leading-relaxed">{f.body}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Mission strip */}
      <section className="mb-8">
        <div className="grid gap-5 md:grid-cols-3">
          <div className="card px-5 py-6">
            <p className="font-display text-3xl font-semibold text-parchment mb-1">4,305</p>
            <p className="text-sm text-parchment-dim">
              primary artifact-texts unified from the ICIT/Yajnadevam lineage +
              Parpola-coded CISI subset —{" "}
              <Link href="/corpus" className="text-oxide-bright underline underline-offset-4">
                corpus &amp; provenance
              </Link>
            </p>
          </div>
          <div className="card px-5 py-6">
            <p className="font-display text-3xl font-semibold text-parchment mb-1">618</p>
            <p className="text-sm text-parchment-dim">
              held-out texts, quarantined during hypothesis formation and opened
              exactly once —{" "}
              <Link href="/methodology" className="text-oxide-bright underline underline-offset-4">
                methodology
              </Link>
            </p>
          </div>
          <div className="card px-5 py-6">
            <p className="font-display text-3xl font-semibold text-parchment mb-1">8,722</p>
            <p className="text-sm text-parchment-dim">
              seal photographs read blind against catalog transcriptions to
              calibrate the substrate —{" "}
              <Link href="/methodology#vision" className="text-oxide-bright underline underline-offset-4">
                vision protocol
              </Link>
            </p>
          </div>
        </div>
      </section>
    </>
  );
}
