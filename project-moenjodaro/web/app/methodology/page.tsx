import type { Metadata } from "next";
import PageHeader from "@/components/PageHeader";
import Section from "@/components/Section";
import TierBadge from "@/components/TierBadge";

export const metadata: Metadata = {
  title: "Methodology",
  description:
    "Corpus pipeline, the reading-order discovery, the blind vision protocol, and full reproduction commands.",
};

const PIPELINE = [
  {
    step: "1 · Ingest",
    title: "Eight sources, verbatim",
    text: "Every source repo/archive is cloned or downloaded into data/raw/ untouched: lipi, ssc, indus-website (ICIT/Yajnadevam lineage), mayig (Parpola-coded CISI), Mahadevan 1977 acquisitions, Kaggle sign images, Zenodo cross-script glyphs. Interpretive layers (e.g. Sanskrit readings) are quarantined in sidecar files and never treated as ground truth.",
  },
  {
    step: "2 · Parse",
    title: "One parser per source",
    text: "scripts/parse_lipi.py and siblings convert each source to a canonical per-source CSV with a shared schema: artifact id, site, object type, motif, sign sequence (G codes), condition, image links, CISI cross-references.",
  },
  {
    step: "3 · Unify",
    title: "Cross-source dedup + concordance",
    text: "scripts/build_master.py merges 13,721 records into 4,305 primary artifact-texts (csv/json/sqlite), links 2,375 CISI-keyed artifacts across catalogs, and votes P↔G sign concordances (95 candidates at ≥2-artifact support).",
  },
  {
    step: "4 · Quarantine",
    title: "Held-out split before any hypothesis",
    text: "625 texts (14.5%), stratified and seeded, are frozen into held_out_test_set.csv. All hypothesis formation runs on the 3,680-text working set. The held-out set was opened exactly once, for the pre-registered Phase 4 validation.",
  },
  {
    step: "5 · Analyze",
    title: "The structure battery",
    text: "analysis_baselines.py + analysis_battery.py compute replication baselines, positional grammar (χ² vs corpus marginals, BH-FDR 5%), entropy funnels vs permutation nulls, the numeral subsystem, PMI networks with Louvain communities, motif and cross-site conditioning, and the Kriger discriminators.",
  },
];

const READING_ORDER = [
  "The jar sign G740 is unanimously terminal in 50 years of scholarship (Mahadevan, Wells, Parpola).",
  "In the ICIT-lineage digital corpora, G740 sits at stored-position-0 — the start.",
  "The script reads right-to-left on ~78–83% of direction-determinate texts; the corpora store sequences in visual left-to-right order of the impression — the reverse of reading order.",
  "After reversal, all positional statistics snap into agreement with Mahadevan/Wells.",
  "Consequence: any analysis that used stored order without reversal has initial/terminal semantics flipped — including some published ones. Kriger 2026's “position 1” is actually the reading-final slot.",
];

export default function MethodologyPage() {
  return (
    <>
      <PageHeader
        eyebrow="Reproducible by design"
        title="Methodology"
        lede="Every parser, statistic, and figure on this portal is re-runnable from scripts in the repository. This page documents the pipeline, the discovery that gates the whole field, the vision protocol, and the exact reproduction commands."
      />

      <Section kicker="Pipeline" title="From nine repositories to one corpus">
        <div className="space-y-4">
          {PIPELINE.map((p) => (
            <div key={p.step} className="card px-5 py-5 md:flex gap-6">
              <p className="font-display text-lg text-terracotta-soft whitespace-nowrap md:w-28 shrink-0 mb-2 md:mb-0">
                {p.step}
              </p>
              <div>
                <h3 className="font-display text-xl font-semibold text-parchment mb-1.5">{p.title}</h3>
                <p className="text-sm text-parchment-dim leading-relaxed">{p.text}</p>
              </div>
            </div>
          ))}
        </div>
      </Section>

      <Section kicker="Correctness gate" title="The reading-order discovery">
        <div className="flex items-center gap-2 mb-4">
          <TierBadge tier="VERIFIED" size="sm" />
          <p className="text-sm text-parchment-faint">Verified at pipeline level — the jar-sign test.</p>
        </div>
        <p className="text-parchment-dim leading-relaxed max-w-3xl mb-6">
          The single methodological finding that changes everything downstream: the
          digital corpora store this right-to-left script in visual order. The
          argument runs in five steps.
        </p>
        <ol className="space-y-3 max-w-3xl">
          {READING_ORDER.map((t, i) => (
            <li key={i} className="card px-5 py-4 flex gap-4 items-start">
              <span className="font-display text-2xl text-parchment-faint w-6 shrink-0 text-right">{i + 1}</span>
              <p className="text-sm text-parchment-dim leading-relaxed">{t}</p>
            </li>
          ))}
        </ol>
        <p className="text-sm text-parchment-dim mt-5 max-w-3xl">
          The analysis battery therefore canonizes reading order corpus-wide
          (explicit left-to-right texts exempted) before computing any statistic.
        </p>
      </Section>

      <Section kicker="Vision" title="The blind vision protocol" id="vision">
        <p className="text-parchment-dim leading-relaxed max-w-3xl mb-6">
          Catalog transcriptions are themselves hypotheses. To calibrate them, the
          model reads artifact photographs <em className="text-parchment">blind</em> —
          image first, catalog after — and logs every disagreement.
        </p>
        <div className="grid gap-5 md:grid-cols-2">
          <div className="card px-5 py-5">
            <h3 className="font-display text-lg font-semibold text-parchment mb-2">Assets</h3>
            <ul className="text-sm text-parchment-dim space-y-2 leading-relaxed list-disc pl-5">
              <li>8,722 seal photographs (253 MB) local — CISI plates rehosted by the lipi project; 2,946 working-corpus records carry image links.</li>
              <li>698-glyph font atlas rendered and fully vision-read → <code className="text-oxide-soft">gsign_visual_taxonomy.csv</code>: three stroke-numeral registers + crescents + grid identified; fish family, jar dynasty, lens/diamond initials, terminal operators all shape-verified.</li>
            </ul>
          </div>
          <div className="card px-5 py-5">
            <h3 className="font-display text-lg font-semibold text-parchment mb-2">Calibration (9-artifact stratified audit)</h3>
            <ul className="text-sm text-parchment-dim space-y-2 leading-relaxed list-disc pl-5">
              <li>Damage-0 objects: family-level agreement 75–100% with reading order preserved (M-357: 8/8 slots, 6/8 exact).</li>
              <li>Damage ≥2: degrades to ~50%, with a characteristic confusion class (worn anthropomorphs ↔ plants; pole-signs ↔ arrows; veined-leaf ↔ fish lenses).</li>
              <li>Verdict: catalog sequences on clean objects look reliable; damaged-object entries lean on editorial reconstruction that vision cannot always confirm.</li>
            </ul>
          </div>
        </div>
        <div className="card border-oxide/40 bg-oxide/5 px-5 py-5 mt-5 max-w-4xl">
          <p className="text-sm text-parchment leading-relaxed">
            <span className="font-semibold text-oxide-soft">Key structural finding from vision (DC-1):</span>{" "}
            M-1118&apos;s whole inscription is cataloged as ONE sign — G226 “fish
            flanked by stroke pairs” — but the photograph shows three visual units:
            ‖ FISH ‖. The sign lists have <em>lexicalized</em> numeral-flanked
            constructions into single sign IDs, so numeral statistics undercount
            numeral context. The flanked-fish family (≈70 tokens) is decomposed in a
            sensitivity re-analysis (+28% constructions).
          </p>
        </div>
      </Section>

      <Section kicker="Discipline" title="Tiers, pre-registration, and the one-shot test">
        <div className="grid gap-5 md:grid-cols-2">
          <div className="card px-5 py-5">
            <h3 className="font-display text-lg font-semibold text-parchment mb-3">Confidence tiers, everywhere</h3>
            <div className="space-y-3 text-sm text-parchment-dim">
              <p><TierBadge tier="VERIFIED" size="sm" /> <span className="ml-1">survived the held-out test + adversarial review</span></p>
              <p><TierBadge tier="SUPPORTED" size="sm" /> <span className="ml-1">statistically significant on the working set</span></p>
              <p><TierBadge tier="HYPOTHESIS" size="sm" /> <span className="ml-1">coherent, not yet tested</span></p>
              <p><TierBadge tier="EXPERIMENTAL" size="sm" /> <span className="ml-1">exploratory method, may be wrong</span></p>
            </div>
          </div>
          <div className="card px-5 py-5">
            <h3 className="font-display text-lg font-semibold text-parchment mb-3">The one-shot held-out test</h3>
            <p className="text-sm text-parchment-dim leading-relaxed">
              Seven claims were pre-registered against the frozen 618-text held-out
              set and evaluated exactly once: G740 terminal share (25.1%),
              lens-family initial enrichment (8×), numeral→fish direction (51:10),
              crescent→jar direction (20:1), the entropy funnel, non-repetition
              (95.3%), and the modal numeral “2” (51%). All seven passed; nothing
              was demoted. Full numbers in{" "}
              <code className="text-oxide-soft">heldout_validation.json</code>.
            </p>
          </div>
        </div>
      </Section>

      <Section kicker="Replication" title="Reproduce everything">
        <p className="text-parchment-dim leading-relaxed max-w-3xl mb-5">
          From the repository root (<code className="text-oxide-soft">project-moenjodaro/</code>),
          on Windows PowerShell:
        </p>
        <div className="card px-5 py-5 scroll-x">
          <pre className="font-mono text-sm text-parchment-dim leading-relaxed whitespace-pre">
{`python -m venv .venv
.\\.venv\\Scripts\\pip install pandas numpy scipy networkx matplotlib scikit-learn requests beautifulsoup4 lxml tqdm Pillow rich openpyxl

# 1. Re-run per-source parsers
.\\.venv\\Scripts\\python scripts\\parse_lipi.py        # (one per source)

# 2. Build master corpus + concordance + held-out split
.\\.venv\\Scripts\\python scripts\\build_master.py

# 3. Analysis battery (positional grammar, numerals, networks, Kriger audit)
.\\.venv\\Scripts\\python scripts\\analysis_baselines.py
.\\.venv\\Scripts\\python scripts\\analysis_battery.py

# 4. Independent replication of arXiv:2604.17828 on its own corpus lineage
.\\.venv\\Scripts\\python scripts\\replicate_arxiv_subset.py
.\\.venv\\Scripts\\python scripts\\entropy_variant_check.py`}
          </pre>
        </div>
        <p className="text-parchment-dim leading-relaxed max-w-3xl mt-5 mb-3">
          This portal regenerates its own data artifacts at build time:
        </p>
        <div className="card px-5 py-5 scroll-x">
          <pre className="font-mono text-sm text-parchment-dim leading-relaxed whitespace-pre">
{`cd web
npm install
npm run build   # runs scripts/generate-data.mjs, then next build`}
          </pre>
        </div>
        <p className="text-xs text-parchment-faint mt-4">
          Replication gate: raw N / tokens / types 2,536 / 11,135 / 591 vs published
          2,511 / 11,110 / 584; Zipf −1.489 vs −1.492; mean length 4.39 vs 4.42;
          hapax 33.7% vs 33.2%; conditional entropy estimator identified
          (block-entropy difference 3.324 vs published 3.232; plain bigram 3.727 —
          both reported). Exact-duplicate share 24.5% vs 24%.
        </p>
      </Section>
    </>
  );
}
