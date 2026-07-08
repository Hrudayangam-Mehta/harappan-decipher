import type { Metadata } from "next";
import PageHeader from "@/components/PageHeader";
import Section from "@/components/Section";
import TierBadge from "@/components/TierBadge";
import { BenfordChart, EntropyChart, ValueCountChart } from "./charts";
import type { EntropyByLength } from "./charts";
import entropyData from "@/public/data/positional_entropy.json";
import numeralData from "@/public/data/numeral_subsystem.json";
import communitiesData from "@/public/data/communities.json";

export const metadata: Metadata = {
  title: "Visualizations",
  description:
    "Positional entropy funnel, numeral value distribution vs Benford, and PMI community structure of the Harappan corpus.",
};

// Labels for the first communities, from structural_analysis.md §4 (Louvain on the
// PMI-positive bigram graph). Later communities are unlabeled by the report.
const COMMUNITY_LABELS: Record<number, { name: string; note: string }> = {
  0: { name: "C0 · Terminal cluster", note: "The closing-operator company: jar, comb, man, pronged jar — the signs that end texts." },
  1: { name: "C1 · Fish-counting cluster A", note: "Crossed-fish and company: takes the long-stroke register and the arrow operator." },
  2: { name: "C2 · Connective / marked-jar cluster", note: "Curved-hook linker, marked jar variants, header satellites." },
  3: { name: "C3 · Fish-counting cluster B", note: "Plain fish and company: takes 2-long strokes, crescents, and the rake." },
  4: { name: "C4 · Header cluster", note: "Lens/diamond/oval family + the numeral 2 — the text-opening vocabulary." },
  5: { name: "C5 · Rake / branch suffix family", note: "Y-branch, rakes, box-on-pole: the secondary operator family." },
  6: { name: "C6 · U-cup / robed-figure cluster", note: "Container nouns and dignitary figures." },
  7: { name: "C7 · Single-stroke + geometric cluster", note: "Unit strokes and geometric satellites." },
};

export default function VisualizationsPage() {
  const entropy = entropyData as EntropyByLength;
  const numerals = numeralData as {
    value_distribution: Record<string, number>;
    benford: { expected_benford: Record<string, number>; observed: Record<string, number> };
    binary_weights: { powers_of_2_share: number };
    cooccurrence: Record<string, number>;
  };
  const communities = (communitiesData as { n_communities: number; communities: string[][] });

  return (
    <>
      <PageHeader
        eyebrow="Derived artifacts · sequence_stats + networks"
        title="Visualizations"
        lede="Three windows into the corpus structure: the entropy funnel that defines the record architecture, the anti-Benford numeral distribution that defines the counting system, and the unsupervised community structure that recovers the grammar."
      />

      <Section kicker="Record architecture" title="The positional entropy funnel">
        <div className="flex items-center gap-2 mb-4">
          <TierBadge tier="VERIFIED" size="sm" />
          <p className="text-sm text-parchment-faint">
            Held-out check C5 passed: initial 6.51 &gt; final 5.31 bits.
          </p>
        </div>
        <p className="text-parchment-dim leading-relaxed max-w-3xl mb-6">
          Shannon entropy of the sign distribution at each position, for texts of a
          fixed length (reading order), against a permutation null. The initial
          slot is <em className="text-parchment">more diverse than chance</em>{" "}
          (z = +2.7 at length 3) while the final slot is crushed (z = −12.5,
          reaching −19.7 at length 6). A diverse header, a payload, and a rigid
          closing formula — the profile a form or ledger produces, not free prose,
          and not the front-loaded rigidity of heraldic blazons.
        </p>
        <div className="card px-4 py-6 md:px-6">
          <EntropyChart data={entropy} />
        </div>
        <p className="text-xs text-parchment-faint mt-3">
          Source: <code>data/derived/sequence_stats/positional_entropy.json</code> ·
          bars = observed entropy per slot; line = permutation-null mean; hover for z-scores.
        </p>
      </Section>

      <Section kicker="The numeral subsystem" title="Value distribution vs Benford">
        <div className="flex items-center gap-2 mb-4">
          <TierBadge tier="VERIFIED" size="sm" />
          <p className="text-sm text-parchment-faint">
            “2” is modal at 51% of numeral tokens — on working and held-out sets alike.
          </p>
        </div>
        <p className="text-parchment-dim leading-relaxed max-w-3xl mb-6">
          If the stroke signs were leading digits of naturally distributed
          magnitudes, they would follow Benford&apos;s law (30% ones). If they were
          free tallies, counts would decay from 1 upward. Neither happens:{" "}
          <em className="text-parchment">value 2 alone is 51% of all numeral tokens</em>,
          with a secondary regime at 6/7/12. That is the signature of standardized
          denominations or grades — and 74% of numeral tokens carry values in
          {" {1, 2, 4, 8}"}, the same ratios as the verified Harappan binary weight
          system.
        </p>
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="card px-4 py-6 md:px-6">
            <h3 className="font-display text-lg font-semibold text-parchment mb-4">
              Share of tokens: observed vs Benford (values 1–9)
            </h3>
            <BenfordChart observed={numerals.benford.observed} benford={numerals.benford.expected_benford} />
          </div>
          <div className="card px-4 py-6 md:px-6">
            <h3 className="font-display text-lg font-semibold text-parchment mb-4">
              Raw token counts by value (1–12, all registers)
            </h3>
            <ValueCountChart counts={numerals.value_distribution} />
          </div>
        </div>
        <div className="grid gap-4 sm:grid-cols-3 mt-6">
          <div className="card px-5 py-4">
            <p className="font-display text-2xl font-semibold text-parchment">247</p>
            <p className="text-xs text-parchment-faint mt-1">
              texts where short- and long-stroke registers co-occur — registers are
              functionally distinct, not allographs
            </p>
          </div>
          <div className="card px-5 py-4">
            <p className="font-display text-2xl font-semibold text-parchment">176</p>
            <p className="text-xs text-parchment-faint mt-1">
              texts where crescents co-occur with strokes — composite quantities
              across denominations
            </p>
          </div>
          <div className="card px-5 py-4">
            <p className="font-display text-2xl font-semibold text-parchment">74%</p>
            <p className="text-xs text-parchment-faint mt-1">
              of numeral tokens carry a value in {"{1, 2, 4, 8}"} — the binary-weight
              ratios found on Harappan balance weights
            </p>
          </div>
        </div>
        <p className="text-xs text-parchment-faint mt-3">
          Source: <code>data/derived/sequence_stats/numeral_subsystem.json</code>
        </p>
      </Section>

      <Section kicker="Network structure" title="PMI communities — grammar recovered unsupervised">
        <div className="flex items-center gap-2 mb-4">
          <TierBadge tier="SUPPORTED" size="sm" />
          <p className="text-sm text-parchment-faint">
            Louvain on the PMI-positive bigram graph: 651 nodes, 2,919 edges, {communities.n_communities} communities.
          </p>
        </div>
        <p className="text-parchment-dim leading-relaxed max-w-3xl mb-6">
          With no positional supervision at all, community detection splits the
          inventory into a header cluster, two distinct fish-counting payload
          clusters, and a suffix-operator cluster — the same header → payload →
          suffix grammar the entropy funnel shows. Fish variants partition by which
          numeral register and which operators they take: fish-with-modifier signs
          are not interchangeable decorations.
        </p>
        <div className="grid gap-5 md:grid-cols-2">
          {communities.communities.slice(0, 8).map((members, idx) => {
            const label = COMMUNITY_LABELS[idx];
            return (
              <div key={idx} className="card px-5 py-5">
                <h3 className="font-display text-lg font-semibold text-parchment">
                  {label ? label.name : `C${idx}`}
                </h3>
                {label && <p className="text-xs text-parchment-faint mt-1 mb-3">{label.note}</p>}
                <div className="flex flex-wrap gap-1.5 mt-2">
                  {members.slice(0, 14).map((m) => (
                    <span key={m} className="font-mono text-xs px-1.5 py-0.5 rounded bg-ink-700 text-parchment-dim border border-ink-600">
                      {m}
                    </span>
                  ))}
                  {members.length > 14 && (
                    <span className="text-xs text-parchment-faint px-1 py-0.5">
                      +{members.length - 14} more
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
        <details className="mt-5 card px-5 py-4">
          <summary className="text-sm text-parchment-dim cursor-pointer hover:text-parchment">
            Show the remaining {communities.communities.length - 8} smaller communities
          </summary>
          <div className="mt-4 space-y-4">
            {communities.communities.slice(8).map((members, i) => (
              <div key={i + 8}>
                <p className="text-xs uppercase tracking-widest text-parchment-faint mb-1.5">
                  C{i + 8} · {members.length} signs
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {members.map((m) => (
                    <span key={m} className="font-mono text-xs px-1.5 py-0.5 rounded bg-ink-700 text-parchment-dim border border-ink-600">
                      {m}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </details>
        <p className="text-xs text-parchment-faint mt-3">
          Source: <code>data/derived/networks/communities.json</code> · labels C0–C7
          from structural_analysis.md §4; the remainder are unlabeled by the report.
        </p>
      </Section>
    </>
  );
}
