import fs from "node:fs";
import path from "node:path";
import type { Metadata } from "next";
import PageHeader from "@/components/PageHeader";
import DriftChart from "./DriftChart";

export const metadata: Metadata = {
  title: "Astral Lens — Project Moenjodaro",
  description:
    "Archaeoastronomical decipherment: precession dating of the Six-Fish/Pleiades reading, the Harappan sky, calendar systems, and honest corpus tests.",
};

export default function AstralPage() {
  const data = JSON.parse(
    fs.readFileSync(path.join(process.cwd(), "public", "data", "astral.json"), "utf8")
  );
  const epochs: Record<string, number> = data.key_epochs_BCE;
  const tests = data.corpus_tests;

  return (
    <main className="mx-auto max-w-content px-4 md:px-8 py-10">
      <PageHeader
        eyebrow="Experimental lens · archaeoastronomy"
        title="The Astral Lens"
        lede="The oldest decipherment tradition reads Indus signs as star and calendar names (the Parpola–Mahadevan dictionary lineage, cf. harappa.com's script dictionary — source page currently 403-blocked; tradition documented from the literature). Our own statistics refuted its strong form — but exactly one astral construction survived, and it carries a date. Chart engine inspiration: occult-kranti/astrology-sim-ant (VSOP87 tropical + Vedic sidereal, nakshatras)."
      />

      <section className="mb-12">
        <h2 className="font-display text-2xl text-parchment mb-3">What our corpus already ruled on</h2>
        <ul className="space-y-2 text-sm text-parchment-dim list-disc pl-5 max-w-3xl">
          <li><b className="text-parchment">Refuted:</b> the general fish=star name-machine. Fish signs profile as counted commodities (z-distance 1.04 vs 4.76 to name-like headers); the predicted Seven-Fish (Ursa Major / <i>eḻu-mīn</i>) construction has <b>zero</b> attestations vs 8.1 expected (p=0.0003); the servant-of-star construction does not exist (p=3×10⁻⁵).</li>
          <li><b className="text-parchment">Survived:</b> the Six-Fish. [6][FISH] occurs 12× — always the stacked-six G016 with the plain fish G220 — mildly enriched (1.6×, p=0.077). In the later nakshatra tradition the Pleiades are precisely &ldquo;the Six&rdquo; (Kṛttikā, six visible sisters; Old Tamil <i>aṟu-mīn</i> &lsquo;six-star&rsquo;).</li>
          <li><b className="text-parchment">Calendar numbers vs fish (this page&apos;s new test):</b> seven-stacked ratio {tests.G017.ratio}× (chance), twelve-grid {tests.G055.ratio}× (chance), crescent family {tests.CRESCENT.ratio}× (modest enrichment, {tests.CRESCENT.with_fish} vs {tests.CRESCENT.expected_if_independent} expected) — a weak lunar-adjacent signal worth watching, nothing more.</li>
        </ul>
      </section>

      <section className="mb-12">
        <h2 className="font-display text-2xl text-parchment mb-3">The date inside the Six-Fish</h2>
        <p className="text-sm text-parchment-dim max-w-3xl mb-4">
          Precession moves the vernal equinox ~50.3″/year along the ecliptic. An asterism &ldquo;heads the year&rdquo; when it stands at the equinox. The classical argument (Jacobi, Tilak, later Parpola): the oldest nakshatra lists <i>begin with Kṛttikā</i> — a convention that only makes astronomical sense when the Pleiades marked the spring equinox. Computing that epoch:
        </p>
        <div className="overflow-x-auto rounded border border-ink-600 max-w-xl mb-4">
          <table className="w-full text-sm">
            <thead><tr className="bg-ink-800 text-parchment-dim text-left text-xs uppercase"><th className="px-3 py-2">Asterism</th><th className="px-3 py-2 text-right">At vernal equinox (BCE)</th><th className="px-3 py-2">vs Harappan window 2600–1900 BCE</th></tr></thead>
            <tbody>
              {Object.entries(epochs).map(([k, v]) => (
                <tr key={k} className="border-t border-ink-700/70">
                  <td className="px-3 py-1.5">{k}</td>
                  <td className="px-3 py-1.5 text-right tabular-nums">{v}</td>
                  <td className="px-3 py-1.5">{v <= 2600 && v >= 1900 ? <span className="text-emerald-300">INSIDE the mature Harappan period</span> : v > 2600 && v < 3200 ? <span className="text-amber-300">early Harappan</span> : <span className="text-parchment-faint">outside</span>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="text-sm text-parchment-dim max-w-3xl mb-6">
          <b className="text-parchment">The Pleiades stood at the vernal equinox ≈2295 BCE — inside the mature Harappan window.</b> If the Six-Fish sign-pair names the Pleiades, the people writing it lived exactly when the Pleiades opened the year. This is a consistency argument, not a proof: the corpus does not encode planetary positions, so no text can be horoscope-dated (nothing chart-like exists to plot — the honest finding of this page). What CAN be said: the one astral reading our statistics tolerate is also the one the sky of 2295 BCE makes chronologically natural.
        </p>
        <DriftChart drift={data.drift} />
      </section>

      <section className="mb-12">
        <h2 className="font-display text-2xl text-parchment mb-3">The Harappan sky &amp; calendars</h2>
        <ul className="space-y-2 text-sm text-parchment-dim list-disc pl-5 max-w-3xl">
          <li>{data.uma_note}</li>
          <li>Yet [7][FISH] is absent from the corpus — if the never-setting Seven had a name here, it was not written as &ldquo;seven fish.&rdquo; The stacked-seven G017 instead lives in the [7ₛ][G575][close] template — administrative, not celestial, on current evidence.</li>
          <li><b className="text-parchment">Calendar systems in play c. 2500 BCE:</b> a 27/28-mansion lunar zodiac (the nakshatra system, first attested later in the Vedic corpus but astronomically anchored to a Kṛttikā-first sky = 3rd millennium); lunisolar reckoning with intercalation (crescent signs as month/tithi markers is compatible with the 1.34× crescent–fish signal but unproven); and a possible 12-count civil structure (the G055 twelve-grid — its fish association is chance, so if calendrical it is months-of-year bookkeeping, not sky-naming).</li>
          <li>Chart-plotting note (per the astrology-sim-ant approach): tropical vs sidereal divergence is a non-issue for 2500 BCE dating — both frames coincide near the epoch where the ayanāṃśa is anchored; any Harappan sky computation here uses simple precession at ±0.5° accuracy, sufficient for century-scale claims only.</li>
        </ul>
      </section>

      <section className="mb-12">
        <h2 className="font-display text-2xl text-parchment mb-3">Verdict</h2>
        <p className="text-sm text-parchment-dim max-w-3xl">
          The astral lens survives only as a <b className="text-parchment">calendar-adjacent hypothesis</b>: Six-Fish as the Pleiades asterism heading a 3rd-millennium year (chronologically self-consistent at ≈2295 BCE), crescents weakly lunar-adjacent, everything else refuted or chance-level. No text encodes a datable configuration. Tier: EXPERIMENTAL throughout; the strong astral dictionary remains dead on this corpus.
        </p>
      </section>
    </main>
  );
}
