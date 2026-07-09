import fs from "node:fs";
import path from "node:path";
import type { Metadata } from "next";
import PageHeader from "@/components/PageHeader";

export const metadata: Metadata = {
  title: "Novelty — Project Moenjodaro",
  description: "The new contributions of this project, each stated against prior art.",
};

const ITEMS: { title: string; prior: string; novel: string; grade: string }[] = [
  { title: "Reading-order proof for digital corpora", prior: "ICIT-lineage datasets used without orientation audit; published analyses mixed visual and reading order.", novel: "Proved stored sequences are visual (reverse reading) order via the jar-sign positional test; corrected all downstream statistics. A correctness gate for the whole computational field.", grade: "VERIFIED" },
  { title: "Pre-registered held-out validation", prior: "No computational Indus study (2004–2026) quarantined data before hypothesis formation.", novel: "15% frozen split, opened once: 7/7 pre-registered structural claims verified on unseen texts.", grade: "VERIFIED" },
  { title: "Quantified constructions", prior: "Numeral-noun and crescent-jar adjacency noted anecdotally.", novel: "[NUM][NOUN] 5:1 and [CRESCENT][JAR] 20:1 with held-out confirmation; enumerative NOUN-NUM as a distinct binding.", grade: "VERIFIED" },
  { title: "K1 uniqueness correction", prior: "Kriger 2026: 98.3% uniqueness above chance ⇒ ID codes.", novel: "Uniqueness is AT/BELOW frequency-preserving null on every stratum — the flagship ID-code argument fails as operationalized.", grade: "VERIFIED" },
  { title: "Rebus falsification harness", prior: "fish=mīn/star package asserted for 60 years, never statistically tested.", novel: "Corpus-wide test: [7][FISH] absent (p=0.0003), fish profiles as counted items, servant-construction nonexistent (p=3×10⁻⁵). First honest refutation; the Six-Fish weakly survives.", grade: "VERIFIED (negative)" },
  { title: "Concord-vs-genre decomposition", prior: "Operator vs suffix readings of terminals argued rhetorically since Mahadevan 1977.", novel: "Conditional-MI test with stratified nulls: terminal choice tracks preceding class (z=27.3) over object genre (z=12.2) — first quantitative evidence the closing system behaves like bound morphology.", grade: "SUPPORTED" },
  { title: "Bonded-emblem discovery (HEADER+2)", prior: "The '2' after header signs counted as a numeral in all frequency studies.", novel: "Ligature-grade bonds (96–100% fixity, n>100): the 2 is part of the emblem — partially dissolving the famous 2-dominance into title morphology.", grade: "SUPPORTED" },
  { title: "Kober-grid paradigm classes", prior: "Slot-substitution used qualitatively (twin seals) in the literature.", novel: "Full frame-alternation grid with permutation null: 54 linked pairs vs 9 chance (z=12.5); 6 paradigm classes; class-grade glosses with evidence strings.", grade: "SUPPORTED" },
  { title: "Compound decomposition (DC-1)", prior: "Sign lists treat flanked forms (‖fish‖) as atomic signs.", novel: "Vision evidence that catalogs lexicalize [num][noun][num] phrases; decomposition raises numeral-noun constructions +28%; numerals = 21.9% of all tokens.", grade: "SUPPORTED" },
  { title: "Per-token E/C/I evidence grading", prior: "Decipherment claims traditionally all-or-nothing.", novel: "Every token of every reading tagged Evidenced/Convention/Invention: E 27.5%, E+C 67.4% — the first Indus translation corpus with word-level evidence accounting.", grade: "METHOD" },
  { title: "Rule-based deterministic translator", prior: "All prior 'translations' are free compositions.", novel: "12-rule engine, every output traceable to rule IDs; 1,384 of 3,593 texts translate fully by rule with zero free composition (TRANSLATION_RULES.md).", grade: "METHOD" },
  { title: "Adversarial audit practice", prior: "Decipherment literature lacks internal red-teams; failures (rongorongo, Phaistos) went uncorrected for years.", novel: "Hostile four-school audit ran against our own translations; SEVERE verdict accepted; retraction banners published in-repo — including retracting our own showcase renderings.", grade: "METHOD" },
  { title: "Complete visual sign atlas + open pipeline", prior: "No open dataset joins sign images, function, evidence grade, and per-text readings.", novel: "698-sign image atlas, 4,305-artifact unified corpus with concordances, all scripts reproducible, all served on an open portal.", grade: "RESOURCE" },
  { title: "The boundary theorem", prior: "Field oscillates between decipherment claims and blanket skepticism.", novel: "Explicit proof-sketch of why phonetic completion is not derivable from existing public evidence, with three concrete unlock conditions (docs/THE_DECIPHERMENT.md).", grade: "SYNTHESIS" },
];

export default function NoveltyPage() {
  let ruleStats: any = null;
  try {
    ruleStats = JSON.parse(fs.readFileSync(path.join(process.cwd(), "public", "data", "rule_translations.json"), "utf8"));
  } catch {}
  return (
    <main className="mx-auto max-w-content px-4 md:px-8 py-10">
      <PageHeader eyebrow="What is actually new here" title="Novelty"
        lede="Each contribution stated against prior art, with its evidence grade. Convergent prior work is credited on /about and in the reports (esp. Mukhopadhyay 2019/2023, Mahadevan 1977, Wells & Fuls, Parpola)." />
      <div className="space-y-5">
        {ITEMS.map((it, i) => (
          <div key={i} className="rounded-lg border border-ink-600 bg-ink-800/40 p-5">
            <div className="flex flex-wrap items-baseline gap-3 mb-2">
              <h2 className="font-display text-xl text-parchment">{i + 1}. {it.title}</h2>
              <span className="rounded border border-oxide/50 bg-oxide/10 text-oxide px-2 py-0.5 text-[0.65rem] tracking-wide">{it.grade}</span>
            </div>
            <p className="text-sm text-parchment-faint mb-1"><span className="uppercase text-[0.65rem] tracking-wider mr-2">Prior art</span>{it.prior}</p>
            <p className="text-sm text-parchment"><span className="uppercase text-[0.65rem] tracking-wider mr-2 text-terracotta-soft">New</span>{it.novel}</p>
          </div>
        ))}
      </div>
      {ruleStats && (
        <section className="mt-12">
          <h2 className="font-display text-2xl text-parchment mb-3">Rule-based translations — live sample</h2>
          <p className="text-xs text-parchment-faint mb-4">{ruleStats.fully_rule_translated} of {ruleStats.n_texts} texts translate fully by rule (no free composition). Each cites its fired rules.</p>
          <div className="overflow-x-auto rounded border border-ink-600">
            <table className="w-full text-xs">
              <thead><tr className="bg-ink-800 text-parchment-dim text-left uppercase"><th className="px-3 py-2">Artifact</th><th className="px-3 py-2">Rule translation</th><th className="px-3 py-2">Rules</th></tr></thead>
              <tbody>
                {ruleStats.examples.slice(0, 12).map((e: any) => (
                  <tr key={e.Artifact_ID} className="border-t border-ink-700/70">
                    <td className="px-3 py-1.5 font-mono text-oxide whitespace-nowrap">{e.Artifact_ID}</td>
                    <td className="px-3 py-1.5 text-parchment">{e.Rule_Translation}</td>
                    <td className="px-3 py-1.5 text-parchment-faint whitespace-nowrap">{e.Rules_Fired}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </main>
  );
}
