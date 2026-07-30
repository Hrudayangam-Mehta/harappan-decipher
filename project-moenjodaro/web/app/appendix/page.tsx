import type { Metadata } from "next";
import Link from "next/link";
import PageHeader from "@/components/PageHeader";

export const metadata: Metadata = {
  title: "Appendix — Project Moenjodaro",
  description:
    "Supporting studies, exploratory lenses, negative results, and methods behind the main decipherment pages.",
};

const SECTIONS: {
  title: string;
  items: { href: string; label: string; desc: string; status: string }[];
}[] = [
  {
    title: "Sign studies",
    items: [
      {
        href: "/signs",
        label: "Sign Browser (top 100)",
        desc: "Interactive browser of the hundred most frequent signs: position profiles, function readings, confidence badges. The complete 698-sign inventory lives on the Atlas page in the main toolbar.",
        status: "SUPPORTED · superseded in the toolbar by the Atlas",
      },
      {
        href: "/visualizations",
        label: "Visualizations",
        desc: "Positional entropy funnel with permutation nulls, numeral distribution vs Benford, and the seventeen Louvain sign communities.",
        status: "VERIFIED / SUPPORTED statistics",
      },
    ],
  },
  {
    title: "Hypothesis tests & exploratory lenses",
    items: [
      {
        href: "/simulation",
        label: "Alphabet Simulation (Round 8)",
        desc: "The assume-and-test refutation of the alphabet hypothesis: Sukhotin, 2-state HMM, annealing auto-loop against calibrated controls. A pre-registered negative result — kept in full.",
        status: "REFUTATION · pre-registered",
      },
      {
        href: "/astral",
        label: "Astral Lens",
        desc: "Archaeoastronomy: the Six-Fish/Pleiades precession dating (~2295 BCE), the never-setting Seven, calendar-sign tests. The strong star-dictionary stays refuted; the calendar-adjacent remainder is watch-listed.",
        status: "EXPERIMENTAL · mostly negative",
      },
      {
        href: "/experimental",
        label: "Experimental Readings",
        desc: "The assumption-manifest reading system (A1–A16), showcase renderings with their audit retraction notes, and the falsifier ledger.",
        status: "EXPERIMENTAL · audit-corrected",
      },
    ],
  },
  {
    title: "Contributions & methods",
    items: [
      {
        href: "/novelty",
        label: "Novelty",
        desc: "What this project added to the field: the reading-order correction, rebus stress-test refutation, K1 correction, bonded emblems, the rule-based translator, and the audit trail itself.",
        status: "summary of contributions",
      },
      {
        href: "/methodology",
        label: "Methodology",
        desc: "Corpus pipeline, the reading-order discovery, blind-vision protocol, held-out discipline, and full reproduction commands.",
        status: "reference",
      },
    ],
  },
];

export default function AppendixPage() {
  return (
    <main className="mx-auto max-w-content px-4 md:px-8 py-10">
      <PageHeader
        eyebrow="Supporting material"
        title="Appendix"
        lede="The main toolbar carries the decipherment spine — data (Corpus), inventory (Atlas), readings (Texts Deciphered), structure (Network), synthesis (Decipherment), and judgment (Hypotheses). Everything else lives here: exploratory lenses, pre-registered negative results, visual studies, and methods. Nothing was deleted in the reorganization; every page keeps its address, and the negative results are displayed with the same care as the positive ones — they are load-bearing."
      />
      {SECTIONS.map((s) => (
        <section key={s.title} className="mb-12">
          <h2 className="font-display text-2xl text-parchment mb-5">{s.title}</h2>
          <div className="grid gap-4 md:grid-cols-2">
            {s.items.map((it) => (
              <Link
                key={it.href}
                href={it.href}
                className="rounded-lg border border-ink-600 bg-ink-800/40 p-5 hover:border-terracotta/60 hover:bg-ink-800/70 transition-colors group"
              >
                <div className="font-display text-lg text-parchment group-hover:text-terracotta-soft mb-1">
                  {it.label}
                </div>
                <p className="text-sm text-parchment-dim leading-relaxed mb-3">{it.desc}</p>
                <span className="text-[0.65rem] uppercase tracking-[0.15em] text-parchment-faint">
                  {it.status}
                </span>
              </Link>
            ))}
          </div>
        </section>
      ))}
    </main>
  );
}
