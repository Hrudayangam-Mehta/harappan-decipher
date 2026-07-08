import Link from "next/link";
import TierBadge from "./TierBadge";

export default function Footer() {
  return (
    <footer className="mt-24 border-t border-ink-600/80 bg-ink-900/60">
      <div className="mx-auto max-w-content px-4 md:px-8 py-10 grid gap-8 md:grid-cols-3">
        <div>
          <p className="font-display text-lg text-parchment mb-2">Project Moenjodaro</p>
          <p className="text-sm text-parchment-faint leading-relaxed">
            An open, reproducible research attempt on the Harappan (Indus Valley)
            script. This is a research portal, not a claimed decipherment — every
            statement carries a confidence tier and a falsifier.
          </p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-widest text-parchment-faint mb-3">
            Confidence tiers
          </p>
          <div className="flex flex-wrap gap-2">
            <TierBadge tier="VERIFIED" />
            <TierBadge tier="SUPPORTED" />
            <TierBadge tier="HYPOTHESIS" />
            <TierBadge tier="EXPERIMENTAL" />
          </div>
          <p className="text-xs text-parchment-faint mt-3 leading-relaxed">
            VERIFIED = survived the one-shot held-out test (618 texts) ·
            SUPPORTED = significant on the working set · HYPOTHESIS = coherent,
            untested · EXPERIMENTAL = exploratory, may be wrong.
          </p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-widest text-parchment-faint mb-3">Navigate</p>
          <div className="grid grid-cols-2 gap-1 text-sm">
            <Link href="/corpus" className="text-parchment-dim hover:text-parchment">Corpus</Link>
            <Link href="/signs" className="text-parchment-dim hover:text-parchment">Sign browser</Link>
            <Link href="/visualizations" className="text-parchment-dim hover:text-parchment">Visualizations</Link>
            <Link href="/hypotheses" className="text-parchment-dim hover:text-parchment">Hypotheses</Link>
            <Link href="/decipherment" className="text-parchment-dim hover:text-parchment">Decipherment</Link>
            <Link href="/experimental" className="text-parchment-dim hover:text-parchment">Experimental readings</Link>
            <Link href="/methodology" className="text-parchment-dim hover:text-parchment">Methodology</Link>
            <Link href="/about" className="text-parchment-dim hover:text-parchment">About &amp; provenance</Link>
          </div>
        </div>
      </div>
      <div className="border-t border-ink-700">
        <div className="mx-auto max-w-content px-4 md:px-8 py-4 text-xs text-parchment-faint flex flex-wrap justify-between gap-2">
          <span>Phase 4 synthesis · corpus v1.0 · 2026-07-08</span>
          <span>Built by Claude (Fable 5) operating as an autonomous archaeo-linguistic research system</span>
        </div>
      </div>
    </footer>
  );
}
