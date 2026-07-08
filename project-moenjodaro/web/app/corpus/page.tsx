import type { Metadata } from "next";
import PageHeader from "@/components/PageHeader";
import Section from "@/components/Section";
import TierBadge from "@/components/TierBadge";

export const metadata: Metadata = {
  title: "Corpus",
  description:
    "Harappan Master Corpus v1.0 — coverage, sources, provenance, and replication audit.",
};

const HEADLINE: [string, string][] = [
  ["Total records ingested (all sources)", "13,721"],
  ["Primary artifact-texts after cross-source dedup", "4,305"],
  ["— with sign sequence", "4,305 (100%)"],
  ["— with photograph URL", "1,705 (40%)"],
  ["— with motif/iconography data", "2,873 (67%)"],
  ["Unique sign types (G system, incl. damaged-context variants)", "651 (working set) / 714 (raw lipi)"],
  ["Mean / median / max inscription length", "3.97 / 4 / 17 signs"],
  ["Reading direction", "R/L 3,359 (78%) · L/R 125 · unknown 816"],
  ["CISI-linked artifacts across ≥2 catalogs", "2,375"],
  ["P↔G sign-concordance candidates (≥2-artifact support)", "95 (of 284 voted)"],
  ["Held-out quarantine set (frozen, stratified, seeded)", "625 (14.5%)"],
  ["Working set for all hypothesis formation", "3,680"],
];

const OBJECT_TYPES = [
  ["SEAL", 1928],
  ["TABLET", 728],
  ["UC", 611],
  ["POT", 383],
  ["TAG", 179],
  ["other", 476],
] as const;

const SITES = [
  ["Mohenjo-daro", 1289],
  ["Harappa", 1154],
  ["Dholavira", 278],
  ["Lothal", 135],
  ["Kalibangan", 132],
  ["Chanhu-daro", 65],
  ["+46 more sites", 0],
] as const;

const MOTIFS = [
  ["unicorn", 1077],
  ["none", 1154],
  ["gaur", 118],
  ["bull", 50],
  ["elephant", 43],
  ["zebu", 40],
  ["rhinoceros", 27],
] as const;

const SOURCES = [
  {
    name: "lipi (yajnadevam)",
    records: "5,680",
    system: "G (ICIT/Wells numeric)",
    role: "Backbone: richest metadata (site, region, material, motif, condition, CISI ids, 2,946 image links), internal duplicate links (2,071)",
    license: "GPL-3 repo; underlying data = ICIT (Wells & Fuls); images = CISI plates rehosted at indusscript.net",
  },
  {
    name: "ssc (yajnadevam)",
    records: "5,319",
    system: "G",
    role: "Same ICIT scrape at raw stage; 4,345 demoted as verbatim duplicates of lipi; ~900 contribute texts/variants lipi lacks",
    license: "Scraped from indus.epigraphica.de (Scrape.ipynb)",
  },
  {
    name: "indus-website (yajnadevam)",
    records: "2,543",
    system: "G",
    role: "Cross-verification corpus (96.5% sequence agreement with lipi); glyph inventory with names (700), 69 allograph pairs, iconography features, museum + dimensions. This is the corpus arXiv:2604.17828 used",
    license: "GPL-3; same ICIT lineage",
  },
  {
    name: "mayig/indus-valley-script-corpus",
    records: "179",
    system: "P (Parpola)",
    role: "CISI-keyed Parpola encodings of Mohenjo-daro unicorn seals = Kriger 2026's exact corpus; enables P↔G concordance voting; per-sign damage/allograph features",
    license: "MIT, Michael Carlson 2024, WIP digitization of CISI",
  },
  {
    name: "dmbiclab",
    records: "0",
    system: "M labels",
    role: "ACCESS_BLOCKED (datasets on request; NEH PR-290075-23); 79-row sign-label sidecar recovered from notebooks",
    license: "CC0 repo shell",
  },
  {
    name: "Mahadevan 1977 acquisitions",
    records: "pending parse",
    system: "M",
    role: "M77 OCR text, holdatllc corpus (M77 numbering), glossa-lab M↔P crosswalks — not yet integrated (next build)",
    license: "Archive.org scan; holdatllc/glossa-lab provenance under audit",
  },
  {
    name: "Kaggle Im-417-150",
    records: "images",
    system: "M-class",
    role: "417 sign classes × 150 images (sign-glyph training set) — reserved for the vision phase",
    license: "Kaggle dataset (storesource, 2024)",
  },
  {
    name: "Zenodo 21158710 (ivc2tyc v1.0.0)",
    records: "images",
    system: "—",
    role: "Indus + Proto-Cuneiform/Proto-Elamite/Yi sign-image sets for cross-script visual comparison",
    license: "Zenodo archive",
  },
];

const REPLICATION = [
  ["Raw inscriptions", "2,511", "2,536", "+1.0%"],
  ["Raw tokens", "11,110", "11,135", "+0.2%"],
  ["Sign types", "584", "591", "+1.2%"],
  ["Exact-dedup N", "1,916", "1,914", "−0.1%"],
  ["Zipf slope", "−1.492", "−1.489", "✓"],
  ["Mean length", "4.42", "4.39", "✓"],
  ["Hapax rate", "33.2%", "33.7%", "✓"],
  [
    "Conditional entropy",
    "3.232",
    "3.324 (block-entropy-difference estimator)",
    "✓ estimator identified; plain bigram gives 3.727 — both reported",
  ],
];

function DistBar({
  rows,
  max,
  color,
}: {
  rows: readonly (readonly [string, number])[];
  max: number;
  color: string;
}) {
  return (
    <div className="space-y-2.5">
      {rows.map(([label, n]) => (
        <div key={label} className="grid grid-cols-[7.5rem_1fr_3.5rem] items-center gap-3">
          <span className="text-sm text-parchment-dim truncate">{label}</span>
          <div className="h-2.5 rounded-full bg-ink-700 overflow-hidden">
            {n > 0 && (
              <div className={`h-full rounded-full ${color}`} style={{ width: `${(n / max) * 100}%` }} />
            )}
          </div>
          <span className="text-xs text-parchment-faint tabular-nums text-right">
            {n > 0 ? n.toLocaleString() : "—"}
          </span>
        </div>
      ))}
    </div>
  );
}

export default function CorpusPage() {
  return (
    <>
      <PageHeader
        eyebrow="Harappan Master Corpus v1.0 · build: scripts/build_master.py"
        title="The corpus"
        lede="13,721 records from eight sources, deduplicated to 4,305 primary artifact-texts — every one carrying a sign sequence, and 14.5% frozen into a held-out quarantine before any hypothesis was formed."
      />

      <Section kicker="Coverage" title="Headline numbers">
        <div className="card scroll-x">
          <table className="table-museum">
            <thead>
              <tr>
                <th>Quantity</th>
                <th>Value</th>
              </tr>
            </thead>
            <tbody>
              {HEADLINE.map(([q, v]) => (
                <tr key={q}>
                  <td>{q}</td>
                  <td className="text-parchment font-medium whitespace-nowrap">{v}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      <Section kicker="Composition" title="What the corpus is made of">
        <div className="grid gap-6 md:grid-cols-3">
          <div className="card px-5 py-6">
            <h3 className="font-display text-lg font-semibold text-parchment mb-4">
              Object types (primaries)
            </h3>
            <DistBar rows={OBJECT_TYPES} max={1928} color="bg-terracotta-bright" />
          </div>
          <div className="card px-5 py-6">
            <h3 className="font-display text-lg font-semibold text-parchment mb-4">Top sites</h3>
            <DistBar rows={SITES} max={1289} color="bg-oxide-bright" />
          </div>
          <div className="card px-5 py-6">
            <h3 className="font-display text-lg font-semibold text-parchment mb-4">Top motifs</h3>
            <DistBar rows={MOTIFS} max={1154} color="bg-amber-500" />
          </div>
        </div>
        <p className="text-xs text-parchment-faint mt-4">
          “UC” is an ICIT object-type code pending legend resolution; “none” motifs
          are mostly tablets and pottery — the most numerical stratum of the corpus.
        </p>
      </Section>

      <Section kicker="Provenance" title="Sources ingested">
        <div className="card scroll-x">
          <table className="table-museum min-w-[64rem]">
            <thead>
              <tr>
                <th>Source</th>
                <th>Records</th>
                <th>Sign system</th>
                <th>Role in master</th>
                <th>License / provenance</th>
              </tr>
            </thead>
            <tbody>
              {SOURCES.map((s) => (
                <tr key={s.name}>
                  <td className="text-parchment font-medium whitespace-nowrap">{s.name}</td>
                  <td className="whitespace-nowrap">{s.records}</td>
                  <td className="whitespace-nowrap">{s.system}</td>
                  <td className="max-w-md">{s.role}</td>
                  <td className="max-w-xs">{s.license}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="text-xs text-parchment-faint mt-4">
          Empty placeholders (source_icit-harappa.csv, source_papers.csv) are
          correct behavior: those agents produced notes/PDFs, not inscription
          records. Interpretive layers of sources (e.g. Sanskrit readings in the
          Yajnadevam corpus) are quarantined in sidecar files and never treated as
          ground truth.
        </p>
      </Section>

      <Section kicker="Honesty ledger" title="Access-blocked sources">
        <ul className="space-y-3">
          {[
            ["ICIT live database (indus.epigraphica.de)", "No export/API; we hold the 2021-era scrape via SSC.", "data/raw/ACCESS_BLOCKED_icit.md"],
            ["DM-BiCLab image datasets", "On-request only (NEH PR-290075-23).", "data/raw/ACCESS_BLOCKED_dmbiclab.md"],
            ["arXiv:2604.17828 code", "“Upon request / upon acceptance”; no URL in the PDF. Replicated independently instead.", "replication audit below"],
            ["CISI print volumes I–III", "Not digitized openly; plate photos partially available via the indusscript.net rehost.", "—"],
          ].map(([name, note, file]) => (
            <li key={name} className="card px-5 py-4">
              <p className="text-parchment font-medium">{name}</p>
              <p className="text-sm text-parchment-dim mt-1">{note}</p>
              <p className="text-xs text-parchment-faint mt-1 font-mono">{file}</p>
            </li>
          ))}
        </ul>
      </Section>

      <Section kicker="Pipeline validation" title="Replication audit — passed">
        <div className="flex items-center gap-2 mb-4">
          <TierBadge tier="REPLICATION" label="REPLICATION GATE PASSED" />
          <p className="text-sm text-parchment-faint">
            arXiv:2604.17828 reproduced on its own corpus lineage before any new claims were made.
          </p>
        </div>
        <div className="card scroll-x">
          <table className="table-museum min-w-[40rem]">
            <thead>
              <tr>
                <th>Metric</th>
                <th>Paper</th>
                <th>Ours</th>
                <th>Δ</th>
              </tr>
            </thead>
            <tbody>
              {REPLICATION.map(([m, p, o, d]) => (
                <tr key={m}>
                  <td className="text-parchment">{m}</td>
                  <td>{p}</td>
                  <td>{o}</td>
                  <td>{d}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="text-sm text-parchment-dim mt-4">
          Kriger&apos;s 98.3% uniqueness replicates as 98.9% on the complete+unique
          view. Full-corpus baselines across four corpus views live in{" "}
          <code className="text-oxide-soft">data/derived/sequence_stats/baseline_replication.json</code>.
        </p>
      </Section>

      <Section kicker="Known gaps" title="Planned fixes">
        <ol className="list-decimal pl-6 space-y-2 text-parchment-dim leading-relaxed">
          <li>
            Mahadevan M-system corpus (holdatllc/div3) not yet parsed into{" "}
            <code className="text-oxide-soft">source_mahadevan.csv</code> → M↔G concordance missing
            (crosswalk files acquired, quality audit pending).
          </li>
          <li>SSC rows carry no site metadata; the ~900 non-duplicate SSC primaries have empty find-spots.</li>
          <li>“UC” object-type code and “other:*” motif codes need legend resolution against ICIT documentation.</li>
          <li>Stroke_Mark_Count populated only for the mayig P-system records; the G-system numeral sign list was derived in Phase 3 from glyph names.</li>
          <li>Dating fields are empty corpus-wide — no source provides per-object dates; site-period tables could add coarse ranges later.</li>
        </ol>
      </Section>
    </>
  );
}
