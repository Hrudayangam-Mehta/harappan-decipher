import type { Metadata } from "next";
import Link from "next/link";
import PageHeader from "@/components/PageHeader";
import Section from "@/components/Section";

export const metadata: Metadata = {
  title: "About",
  description:
    "Data provenance, licensing, limitations, and changelog for the Project Moenjodaro research portal.",
};

const LICENSES = [
  {
    src: "lipi / indus-website / ssc (yajnadevam)",
    license: "GPL-3 repositories",
    note: "Underlying inscription data is the ICIT database (Wells & Fuls); images are CISI plates rehosted at indusscript.net. SSC was scraped from indus.epigraphica.de. Interpretive layers (Sanskrit readings) are quarantined and never used as ground truth.",
  },
  {
    src: "mayig/indus-valley-script-corpus",
    license: "MIT (Michael Carlson, 2024)",
    note: "Work-in-progress digitization of CISI with Parpola sign codes — the exact corpus behind Kriger 2026, which enables the P↔G concordance.",
  },
  {
    src: "dmbiclab repository shell",
    license: "CC0",
    note: "Datasets themselves are on-request (NEH PR-290075-23); only a 79-row sign-label sidecar recovered from public notebooks is used.",
  },
  {
    src: "Mahadevan 1977 (The Indus Script)",
    license: "Archive.org scan",
    note: "holdatllc corpus (M77 numbering) and glossa-lab M↔P crosswalks acquired; provenance under audit; not yet integrated into the master corpus.",
  },
  {
    src: "Kaggle Im-417-150 · Zenodo ivc2tyc",
    license: "Kaggle dataset terms · Zenodo archive",
    note: "Sign-image sets reserved for the vision phase and cross-script visual comparison.",
  },
];

const LIMITATIONS = [
  "No bilingual text exists. Nothing on this portal is a phonetic decipherment, and the project's own ceiling analysis says no public-evidence method can currently deliver one.",
  "Mean text length is ~4 signs; 33% of sign types occur exactly once. Statistical power is real but bounded, and the inventory size itself is partly a segmentation artifact (DC-1).",
  "The corpus is a digitization of a digitization: ICIT scrapes and CISI plate photographs. The blind vision audit shows catalog entries on damaged objects (damage ≥2) lean on editorial reconstruction that photographs cannot always confirm.",
  "816 texts have unknown reading direction; they are canonized by the R/L-majority rule and could individually be flipped.",
  "Site metadata is missing for ~900 SSC-only records; per-object dating is absent corpus-wide.",
  "The Mahadevan M-system concordance is pending, so 50 years of M-numbered scholarship is not yet automatically cross-checked.",
  "Functional readings (jar = “received/due”, lens = “office”) are structural analogies to proto-cuneiform/proto-Elamite bookkeeping — EXPERIMENTAL tier, with explicit falsifiers, not established meanings.",
  "Posterior weights (D .55 / C .25 / A .15 / B .05) are this project's argued judgment, not community consensus.",
];

const CHANGELOG = [
  {
    date: "2026-07-08",
    title: "Phase 4 — synthesis + held-out validation",
    items: [
      "All seven pre-registered claims verified on the 618-text held-out set; nothing demoted.",
      "Decipherment analysis, hypothesis scorecard (D .55 / C .25 / A .15 / B .05), sign function catalog published.",
      "Experimental reading system released: 86 semasiographic glosses, 78.4% mean token coverage, assumption manifest A1–A12.",
      "Research portal (this site) built.",
    ],
  },
  {
    date: "2026-07-08",
    title: "Phase 3 — structural battery",
    items: [
      "Reading-order correction discovered and canonized (jar-sign test).",
      "Positional grammar, entropy funnel, numeral subsystem, PMI communities, motif and cross-site conditioning computed.",
      "Kriger K1–K5 re-audited: K1 uniqueness corrected (at/below shuffle null); K2/K3/K5 hold; K4 sharpened.",
    ],
  },
  {
    date: "2026-07-08",
    title: "Phase 2 — vision",
    items: [
      "698-glyph font atlas fully vision-read into a visual taxonomy.",
      "9-artifact blind-reading audit calibrated catalog reliability against damage grade.",
      "Compound lexicalization (DC-1) discovered on M-1118.",
    ],
  },
  {
    date: "2026-07-08",
    title: "Phase 1 — corpus",
    items: [
      "13,721 records ingested from 8 sources; 4,305 primary artifact-texts unified.",
      "625-text held-out set frozen (stratified, seeded) before any hypothesis formation.",
      "Replication gate passed against arXiv:2604.17828 baselines.",
    ],
  },
];

export default function AboutPage() {
  return (
    <>
      <PageHeader
        eyebrow="Project Moenjodaro"
        title="About this portal"
        lede="A museum-grade window onto a working research repository. Everything shown here is generated from files in the repository — reports, derived statistics, and reading systems — with provenance and limitations stated in full."
      />

      <Section kicker="Who / what" title="What this project is">
        <div className="prose-museum max-w-3xl">
          <p>
            Project Moenjodaro is a full-stack research attempt at the Indus Valley
            (Harappan) script: unified corpus, statistical structure analysis,
            direct AI vision reading of seals, hypothesis scoring, and this
            interactive research portal. It was built by Claude (Fable 5)
            operating as an autonomous archaeo-linguistic research system.
          </p>
          <p>
            It <strong>is</strong> a serious, reproducible, open attempt to push
            the decipherment frontier: every claim is tied to a recomputable
            statistic, tagged with a confidence tier, and tested against a held-out
            15% of the corpus quarantined during hypothesis formation.
          </p>
          <p>
            It is <strong>not</strong> a claimed decipherment. No public-evidence
            method can currently deliver a full phonetic reading of this script —
            there is no bilingual, and the mean text length is 4.4 signs.
          </p>
        </div>
      </Section>

      <Section kicker="Provenance" title="Data provenance & licensing">
        <div className="space-y-4">
          {LICENSES.map((l) => (
            <div key={l.src} className="card px-5 py-4">
              <div className="flex flex-wrap items-baseline justify-between gap-2 mb-1">
                <p className="text-parchment font-medium">{l.src}</p>
                <p className="text-xs uppercase tracking-widest text-oxide-soft">{l.license}</p>
              </div>
              <p className="text-sm text-parchment-dim leading-relaxed">{l.note}</p>
            </div>
          ))}
        </div>
        <p className="text-sm text-parchment-dim mt-5 max-w-3xl">
          Full source-by-source table, including the access-blocked ledger, on the{" "}
          <Link href="/corpus" className="text-oxide-bright underline underline-offset-4">
            corpus page
          </Link>
          . Scholarly datasets remain the intellectual work of their creators —
          ICIT (Wells &amp; Fuls), CISI (Joshi &amp; Parpola), Mahadevan 1977 — and
          this project's derived statistics should be cited alongside them, not
          instead of them.
        </p>
      </Section>

      <Section kicker="Honesty" title="Limitations">
        <ul className="space-y-3 max-w-3xl">
          {LIMITATIONS.map((t) => (
            <li key={t} className="card px-5 py-4 text-sm text-parchment-dim leading-relaxed">
              {t}
            </li>
          ))}
        </ul>
      </Section>

      <Section kicker="History" title="Changelog">
        <div className="space-y-6 max-w-3xl">
          {CHANGELOG.map((c) => (
            <div key={c.title} className="card px-5 py-5">
              <div className="flex flex-wrap items-baseline justify-between gap-2 mb-2">
                <h3 className="font-display text-xl font-semibold text-parchment">{c.title}</h3>
                <p className="text-xs text-parchment-faint font-mono">{c.date}</p>
              </div>
              <ul className="list-disc pl-5 space-y-1.5 text-sm text-parchment-dim leading-relaxed">
                {c.items.map((i) => (
                  <li key={i}>{i}</li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </Section>

      <Section kicker="Next" title="Research frontiers (ranked by expected information gain)">
        <ol className="list-decimal pl-6 space-y-2 text-parchment-dim leading-relaxed max-w-3xl text-sm">
          <li>Compound decomposition sensitivity analysis (DC-1) — corrects token counts, lengths, numeral stats corpus-wide.</li>
          <li>Register-order algebra on the 247 mixed-register texts — potentially the first semantic decipherment of a Harappan subsystem.</li>
          <li>Doublet-substitution semantics (K5 pairs) — the single fastest A-vs-C/D discriminator.</li>
          <li>Site-exclusivity of header signs — directly tests the issuer-mark reading.</li>
          <li>Full-scale vision audit (100+ artifacts; 8,722 photos local).</li>
          <li>Mahadevan M-corpus integration + tri-catalog concordance.</li>
          <li>Generative adversarial scorecard — four fitted generators scored on K1–K5 + funnel + registers.</li>
          <li>Rebus falsification harness — the Dravidian hypothesis finally gets a quantified pass/fail on open data.</li>
          <li>Tablet-series archaeology — find-spots of the mass-duplicated formulas.</li>
          <li>Weight-object join — the metrology bridge's missing physical leg.</li>
        </ol>
      </Section>
    </>
  );
}
