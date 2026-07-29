import fs from "node:fs";
import path from "node:path";
import type { Metadata } from "next";
import PageHeader from "@/components/PageHeader";
import LearningCurve, { CurvePoint } from "./LearningCurve";
import ContextMatrix, { Network } from "./ContextMatrix";

export const metadata: Metadata = {
  title: "Alphabet Simulation — Project Moenjodaro",
  description:
    "Round 8 assume-and-test: induce vowel/consonant structure on the 67-sign non-numeral core, score it against calibrated alphabet, syllabary, null and slot-template controls. Verdict: INDETERMINATE — leaning non-phonographic.",
};

type AlphaRow = {
  sign: string;
  freq: number;
  cls: string;
  sukhotin: string;
  sa: string;
  hmm: string;
  stability_sa: number;
  stability_hmm: number;
};

const CLS_CHIP: Record<string, string> = {
  "C-like": "text-oxide-soft border-oxide/50 bg-oxide/10",
  "V-like": "text-terracotta-soft border-terracotta/50 bg-terracotta/10",
  UNSTABLE: "text-parchment-faint border-ink-500 bg-ink-700/40",
};

function StabilityBar({ v }: { v: number }) {
  return (
    <div className="flex items-center gap-2">
      <div className="h-1.5 w-16 rounded-full bg-ink-700 overflow-hidden">
        <div
          className={`h-full rounded-full ${v >= 0.9 ? "bg-oxide-bright" : "bg-parchment-faint/60"}`}
          style={{ width: `${Math.round(v * 100)}%` }}
        />
      </div>
      <span className="font-mono text-[0.65rem] tabular-nums text-parchment-faint">{v.toFixed(2)}</span>
    </div>
  );
}

export default function SimulationPage() {
  const pub = (f: string) => path.join(process.cwd(), "public", "data", f);
  const results = JSON.parse(fs.readFileSync(pub("simulation_results.json"), "utf8"));
  const alphabet: AlphaRow[] = JSON.parse(fs.readFileSync(pub("simulation_alphabet.json"), "utf8"));
  const network: Network = JSON.parse(fs.readFileSync(pub("simulation_network.json"), "utf8"));

  const H = results.corpora.HARAPPAN_K67;
  const dt = results.decision_table;
  const curves = results.curves;

  const curveData: CurvePoint[] = curves.HARAPPAN_K67.sa_iter.map((it: number, i: number) => ({
    iter: it,
    harappan: curves.HARAPPAN_K67.sa_best_envelope[i],
    english: curves.X1_ENGLISH.sa_best_envelope[i],
    cvsyll: curves.X3_CVSYLL.sa_best_envelope[i],
    shuffled: curves.N2_SHUFFLED_NULL.sa_best_envelope[i],
    restart0: curves.HARAPPAN_K67.sa_cur_restart0[i],
  }));

  const fmtCI = (ci?: number[]) => (ci ? `[${ci[0].toFixed(3)}, ${ci[1].toFixed(3)}]` : "—");
  const rows = dt.rows;
  const decisionRows = [
    {
      n: 1, stat: "T7 transfer agreement", value: rows["1_T7_agree"].value.toFixed(3),
      ci: fmtCI(rows["1_T7_agree"].CI),
      alpha: "≥ 0.87", syll: "0.70–0.82", logo: "≤ 0.60",
      falls: "SYLLABARY", x4: "yes (0.500–0.900)",
      note: "primary discriminator: do opening-stratum labels agree with interior-stratum labels?",
    },
    {
      n: 2, stat: "T7 transfer drop", value: `+${rows["2_T7_drop"].value.toFixed(3)}`,
      ci: fmtCI(rows["2_T7_drop"].CI),
      alpha: "≤ 0.02", syll: "0.02–0.06", logo: "≥ 0.15",
      falls: "LOGO/FORMULARY", x4: "yes (0.057–0.348)",
      note: "loss of J when opening-induced labels are transported to interiors — 27× the syllabary control",
    },
    {
      n: 3, stat: "V-ratio (induced vowel share)", value: rows["3_V_ratio"].value.toFixed(3),
      ci: "—",
      alpha: "0.29–0.38", syll: "0.40–0.48", logo: "X4 covers",
      falls: "ALPHABET", x4: "yes — hit not citable (envelope covers the alphabet band)",
      note: "the one alphabet-band hit; disqualified because the no-phonology template reproduces it",
    },
    {
      n: 4, stat: "HMM alternation dAlt", value: rows["4_hmm_dAlt"].value.toFixed(3),
      ci: "modal over 20 restarts",
      alpha: "positive, ≥ 0.55", syll: "positive, 0.45–0.60", logo: "may be negative",
      falls: "LOGO/FORMULARY", x4: "NO — below the X4 floor (−0.294)",
      note: "sign is first-class: both real-language controls come out strongly positive; Harappan is blocks, not alternation",
    },
  ];

  // alphabet table: stable classes first, then UNSTABLE, freq-desc inside each
  const clsOrder: Record<string, number> = { "C-like": 0, "V-like": 1, UNSTABLE: 2 };
  const alphaSorted = [...alphabet].sort(
    (a, b) => clsOrder[a.cls] - clsOrder[b.cls] || b.freq - a.freq
  );
  const nStable = alphabet.filter((r) => r.cls !== "UNSTABLE").length;

  const tiles = [
    { k: "Verdict (rows 1–4)", v: dt.verdict, sub: "pre-registered scoring rule" },
    { k: "Adjacent pairs tested", v: H.pairs.toLocaleString(), sub: `${H.tokens.toLocaleString()} tokens · ${H.runs.toLocaleString()} runs` },
    { k: "Power vs unicity", v: `${H.unicity.ratio.toFixed(1)}×`, sub: `N_unicity ≈ ${Math.round(H.unicity.N_unicity)} pairs (66-bit partition)` },
    { k: "Induced |V|", v: `${H.nV} of 67`, sub: "falsifier F1 triggers: > 15 ⇒ not a segmental alphabet" },
    { k: "HMM dAlt", v: H.hmm_dAlt.toFixed(3), sub: "blocks, not alternation — replicated at K=81 and in SEAL" },
  ];

  return (
    <main className="mx-auto max-w-content px-4 md:px-8 py-10">
      <PageHeader
        eyebrow="Experimental lens · Round 8 · seed 20260729"
        title="The Alphabet Simulation"
        lede="Assume-and-test: pretend the 67-sign non-numeral core IS a phonographic script, run three independent vowel/consonant inducers on it (Sukhotin, 2-state HMM, simulated annealing at 12,000 iterations × 20 restarts), and score the result against calibrated controls — real English, a CV-syllabary re-encoding, frequency-matched nulls, and a no-phonology slot template built from the project's own verified sign classes. The corpus cannot be a pure alphabet overall (651 sign types); this run tests the core, under a pre-registered decision table."
      />

      {/* (a) framing + verdict */}
      <section className="mb-12">
        <h2 className="font-display text-2xl text-parchment mb-3">The assume-and-test protocol, and its verdict</h2>
        <p className="text-sm text-parchment-dim max-w-3xl mb-6">
          Texts of length ≥ 3 in reading order; numerals and crescents excluded with the
          split-not-close rule; the top-67 non-numeral core (77.1% of the stream) as candidate
          inventory. Every statistic below was banded <i>before</i> the run
          (spec: <span className="font-mono text-xs">docs/vc_induction_spec.md</span>), and the
          same inducers were re-run on every control at the same corpus shape. All phonographic
          bands are conditional on a Dravidian-type substrate.
        </p>

        <div className="grid grid-cols-2 md:grid-cols-5 gap-3 mb-8">
          {tiles.map((t) => (
            <div key={t.k} className="rounded border border-ink-600 bg-ink-800/40 p-3">
              <p className="text-[0.6rem] uppercase tracking-[0.15em] text-parchment-faint mb-1">{t.k}</p>
              <p className={`font-display text-xl ${t.v === "INDETERMINATE" ? "text-terracotta-soft" : "text-parchment"}`}>{t.v}</p>
              <p className="text-[0.65rem] text-parchment-faint mt-1 leading-snug">{t.sub}</p>
            </div>
          ))}
        </div>

        <div className="overflow-x-auto rounded border border-ink-600 mb-4">
          <table className="w-full text-sm min-w-[64rem]">
            <thead>
              <tr className="bg-ink-800 text-parchment-dim text-left text-xs uppercase">
                <th className="px-3 py-2">row</th>
                <th className="px-3 py-2">statistic</th>
                <th className="px-3 py-2 text-right">Harappan</th>
                <th className="px-3 py-2">bootstrap CI</th>
                <th className="px-3 py-2">alphabet band</th>
                <th className="px-3 py-2">syllabary band</th>
                <th className="px-3 py-2">logo/formulary band</th>
                <th className="px-3 py-2">falls in</th>
                <th className="px-3 py-2">inside X4 envelope?</th>
              </tr>
            </thead>
            <tbody>
              {decisionRows.map((r) => (
                <tr key={r.n} className="border-t border-ink-700/70 align-top">
                  <td className="px-3 py-2 text-parchment-faint">{r.n}</td>
                  <td className="px-3 py-2 text-parchment">{r.stat}<p className="text-[0.68rem] text-parchment-faint mt-0.5 max-w-[16rem]">{r.note}</p></td>
                  <td className="px-3 py-2 text-right font-mono tabular-nums text-parchment">{r.value}</td>
                  <td className="px-3 py-2 font-mono text-xs text-parchment-faint whitespace-nowrap">{r.ci}</td>
                  <td className="px-3 py-2 text-parchment-dim whitespace-nowrap">{r.alpha}</td>
                  <td className="px-3 py-2 text-parchment-dim whitespace-nowrap">{r.syll}</td>
                  <td className="px-3 py-2 text-parchment-dim whitespace-nowrap">{r.logo}</td>
                  <td className="px-3 py-2"><span className={`rounded border px-1.5 py-0.5 text-[0.65rem] tracking-wide whitespace-nowrap ${r.falls === "ALPHABET" ? "text-parchment-faint border-ink-500" : "text-parchment border-terracotta/40 bg-terracotta/15"}`}>{r.falls}</span></td>
                  <td className="px-3 py-2 text-parchment-dim text-xs">{r.x4}</td>
                </tr>
              ))}
              <tr className="border-t border-ink-700/70 text-parchment-faint">
                <td className="px-3 py-2">7</td>
                <td className="px-3 py-2">J itself (alternation score)</td>
                <td className="px-3 py-2 text-right font-mono tabular-nums">{rows["7_J"].value_sa.toFixed(3)}</td>
                <td className="px-3 py-2 font-mono text-xs">Sukhotin {rows["7_J"].value_suk.toFixed(3)}</td>
                <td className="px-3 py-2 text-xs" colSpan={4}>pre-registered NON-DIAGNOSTIC: the no-phonology slot template scores 0.758 and its sweep envelope (0.622–0.885) swallows every band</td>
                <td className="px-3 py-2 text-xs">yes — meaningless</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div className="rounded border border-terracotta/40 bg-terracotta/10 p-4 max-w-3xl">
          <p className="text-sm text-parchment leading-relaxed">
            <b>Verdict: {dt.verdict} — leaning non-phonographic.</b>{" "}
            ALPHABET needs rows 1–4 jointly (fails 1, 2, 4; falsifier F1 also triggers — induced |V| = 25 &gt; 15).
            SYLLABARY needs rows 1–3 plus a positive row 4 (fails 2, 3, 4).
            LOGO/FORMULARY needs rows 1–2 in its column (row 1 is not) or all four rows inside the
            X4 envelope (row 4 sits outside it — on the <i>more</i> block-like side). Under the
            pre-registered rule this split outcome is a legal, publishable result: the alphabet
            hypothesis is refuted, the syllabary unsupported, the formulary reading uncontradicted
            but undeclarable.
          </p>
        </div>
      </section>

      {/* (b) learning curve */}
      <section className="mb-12">
        <h2 className="font-display text-2xl text-parchment mb-3">The learning curve</h2>
        <p className="text-sm text-parchment-dim max-w-3xl mb-4">
          Karpathy-style instrument view: watch the optimizer learn. If the core were an
          alphabet, annealing on the alternation objective should converge to something a real
          alphabet also reaches — and it does climb higher than English. But the control that
          climbs highest of all encodes <i>no phonology whatsoever</i> (the slot template), which
          is exactly why the height of this curve was pre-registered as non-diagnostic. The curve
          shows the search worked (all 20 restarts dipped and recovered; penalty inactive at every
          reported optimum); it does not show the script is phonographic.
        </p>
        <LearningCurve data={curveData} />
        <div className="mt-4 rounded border border-ink-600 bg-ink-800/40 p-4">
          <p className="text-xs text-parchment-faint mb-2">
            Full instrument panel as generated by <span className="font-mono">scripts/round8_alphabet_sim.py</span> (static export: SA envelopes, HMM log-likelihood traces, per-corpus diagnostics).
          </p>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src="/images/learning_curve.png"
            alt="Round 8 learning-curve panel: SA objective envelopes and HMM log-likelihood per iteration for the Harappan core and all controls"
            className="w-full max-w-4xl rounded border border-ink-700"
            loading="lazy"
          />
        </div>
        <div className="mt-4 overflow-x-auto rounded border border-ink-600 max-w-3xl">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-ink-800 text-parchment-dim text-left text-xs uppercase">
                <th className="px-3 py-2">corpus</th>
                <th className="px-3 py-2 text-right">J (SA)</th>
                <th className="px-3 py-2 text-right">V-ratio</th>
                <th className="px-3 py-2 text-right">dAlt</th>
                <th className="px-3 py-2 text-right">T7 agree</th>
                <th className="px-3 py-2 text-right">T7 drop</th>
              </tr>
            </thead>
            <tbody>
              {[
                ["Harappan core (K=67)", H, true],
                ["X1 English-26 (real alphabet)", results.corpora.X1_ENGLISH, false],
                ["X3 CV-syllabary", results.corpora.X3_CVSYLL, false],
                ["N2 shuffled null", results.corpora.N2_SHUFFLED_NULL, false],
                ["X4 slot template (no phonology)", results.corpora.X4_SLOT_TEMPLATE, false],
              ].map(([label, c, hero]: any) => (
                <tr key={label} className={`border-t border-ink-700/70 ${hero ? "text-parchment" : "text-parchment-dim"}`}>
                  <td className="px-3 py-1.5">{label}</td>
                  <td className="px-3 py-1.5 text-right font-mono tabular-nums">{c.J_final.toFixed(3)}</td>
                  <td className="px-3 py-1.5 text-right font-mono tabular-nums">{c.V_ratio.toFixed(3)}</td>
                  <td className="px-3 py-1.5 text-right font-mono tabular-nums">{c.hmm_dAlt > 0 ? "+" : ""}{c.hmm_dAlt.toFixed(3)}</td>
                  <td className="px-3 py-1.5 text-right font-mono tabular-nums">{c.t7 ? c.t7.T7_agree.toFixed(3) : "—"}</td>
                  <td className="px-3 py-1.5 text-right font-mono tabular-nums">{c.t7 ? `+${c.t7.T7_drop.toFixed(3)}` : "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* (c) candidate alphabet table */}
      <section className="mb-12">
        <h2 className="font-display text-2xl text-parchment mb-3">The candidate &ldquo;alphabet&rdquo;</h2>
        <p className="text-sm text-parchment-dim max-w-3xl mb-4">
          If the core were an alphabet, these 67 signs would be its letters. Three independent
          estimators voted on each sign&apos;s class; a sign earns a stable call only with
          SA stability ≥ 0.90 across 20 restarts <i>and</i> three-way estimator agreement.
          Only <b className="text-parchment">{nStable} of 67</b> qualify ({nStable - 1} C-like,
          1 V-like) — per the spec this is per-sign confidence for downstream use, <i>not</i>{" "}
          evidence for any script type. Everything else is UNSTABLE: its &ldquo;vowelness&rdquo;
          depends on which objective you ask.
        </p>
        <div className="rounded border border-ink-600 overflow-hidden">
          <div className="overflow-x-auto max-h-[34rem] overflow-y-auto">
            <table className="w-full text-sm min-w-[46rem]">
              <thead className="sticky top-0 z-10">
                <tr className="bg-ink-800 text-parchment-dim text-left text-xs uppercase">
                  <th className="px-3 py-2">glyph</th>
                  <th className="px-3 py-2">sign</th>
                  <th className="px-3 py-2 text-right">freq</th>
                  <th className="px-3 py-2">class</th>
                  <th className="px-3 py-2">Sukhotin</th>
                  <th className="px-3 py-2">SA</th>
                  <th className="px-3 py-2">HMM</th>
                  <th className="px-3 py-2">SA stability</th>
                  <th className="px-3 py-2">HMM stability</th>
                </tr>
              </thead>
              <tbody>
                {alphaSorted.map((r) => (
                  <tr key={r.sign} className="border-t border-ink-700/70">
                    <td className="px-3 py-1">
                      {/* eslint-disable-next-line @next/next/no-img-element */}
                      <img src={`/signs/${r.sign}.png`} alt={r.sign} width={30} height={30} className="rounded bg-white" loading="lazy" />
                    </td>
                    <td className="px-3 py-1 font-mono text-xs text-oxide-soft">{r.sign}</td>
                    <td className="px-3 py-1 text-right font-mono tabular-nums text-parchment-dim">{r.freq}</td>
                    <td className="px-3 py-1">
                      <span className={`rounded border px-1.5 py-0.5 text-[0.65rem] tracking-wide ${CLS_CHIP[r.cls] ?? CLS_CHIP.UNSTABLE}`}>{r.cls}</span>
                    </td>
                    <td className="px-3 py-1 font-mono text-xs text-parchment-dim">{r.sukhotin}</td>
                    <td className="px-3 py-1 font-mono text-xs text-parchment-dim">{r.sa}</td>
                    <td className="px-3 py-1 font-mono text-xs text-parchment-dim">{r.hmm}</td>
                    <td className="px-3 py-1"><StabilityBar v={r.stability_sa} /></td>
                    <td className="px-3 py-1"><StabilityBar v={r.stability_hmm} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        <p className="text-xs text-parchment-faint mt-2 max-w-3xl">
          Estimator agreement on Harappan: Sukhotin↔SA 0.789, Sukhotin↔HMM 0.607, HMM↔SA 0.524
          (chance = 0.5). On English the same three estimators recover the vowel class at
          accuracy 0.87 / 0.87 / 0.82. A corpus on which the objectives pull apart is a corpus
          whose V/C structure is objective-dependent — not a property of the writing system.
        </p>
      </section>

      {/* (d) context cross-link network */}
      <section className="mb-12">
        <h2 className="font-display text-2xl text-parchment mb-3">Context cross-links</h2>
        <p className="text-sm text-parchment-dim max-w-3xl mb-4">
          The group↔sign structure behind the context re-runs: 8 context groups (5 object types,
          3 site groups) × the top-40 core signs, shown as an adjacency matrix (the exported
          network has 315 group→sign links and 28 group–group similarity links). Only SEAL clears
          the 1.5× unicity power floor (1.59×) and it reproduces the global signature: J = 0.702,
          V-ratio 0.373, dAlt = −0.706. TAB is the one anomaly — the only group whose best 2-state
          fit alternates (dAlt = +0.90) — but at 0.74× unicity it is underpowered: a Round-9 lead,
          not a result.
        </p>
        <ContextMatrix net={network} />
      </section>

      {/* (e) honest limits */}
      <section className="mb-12">
        <h2 className="font-display text-2xl text-parchment mb-3">Honest limits</h2>
        <div className="rounded border border-oxide/40 bg-oxide/10 p-5 max-w-3xl">
          <p className="text-xs uppercase tracking-[0.2em] text-oxide-soft mb-3">Tier: EXPERIMENTAL — instrument run, not a decipherment claim</p>
          <ul className="space-y-2 text-sm text-parchment-dim list-disc pl-5">
            <li><b className="text-parchment">Everything is conditional on a Dravidian-type substrate</b> (Krishnamurti reconstruction). A Munda or isolate substrate voids the specific thresholds — though not the control contrasts.</li>
            <li><b className="text-parchment">J decides nothing.</b> The no-phonology slot template beats the real corpus (0.758 &gt; 0.736) and its envelope swallows every band. Any argument citing the height of the learning curve is void by pre-registration.</li>
            <li><b className="text-parchment">The English control was tiled</b> from 4,745 inline letters to fill the 6,355-token budget; repetition if anything makes the alphabet control look <i>more</i> regular, so the Harappan–English contrasts are conservative.</li>
            <li><b className="text-parchment">X3&apos;s V-ratio (0.627) is inflated</b> vs the spec pilot (0.463) — small inline stream, 84-type CV inventory before restriction. Row 3&apos;s &ldquo;YES vs X3&rdquo; separation (0.373 vs 0.627) is unaffected.</li>
            <li><b className="text-parchment">Only 19 of 67 signs earn a stable class call;</b> the rest are objective-dependent. Only those 19 are eligible for later class-based arguments.</li>
            <li><b className="text-parchment">Only SEAL is statistically powered</b> among context groups; Mohenjo-daro, Harappa and OTHER_SITE show the same negative-dAlt profile but sit below the unicity floor — reported flagged, not scored. TAB&apos;s positive dAlt is an underpowered lead.</li>
            <li><b className="text-parchment">INDETERMINATE is the verdict, not a euphemism for &ldquo;logographic.&rdquo;</b> The formulary reading is merely the only one no row contradicts. What is solid and new: dAlt &lt; 0 at K=67, replicated at K=81 and in SEAL — the core is best described as blocks that persist, not classes that alternate; no phonographic reading predicts that. This strengthens, and does not overturn, the standing 0.50 posterior on mixed logographic-numerical content.</li>
          </ul>
        </div>
      </section>

      <p className="text-xs text-parchment-faint max-w-3xl mb-8">
        Sources: <span className="font-mono">decipherments/round8_alphabet_simulation.md</span> ·{" "}
        <span className="font-mono">data/derived/simulation/results.json</span> (seed 20260729) ·
        spec <span className="font-mono">docs/vc_induction_spec.md</span> with pre-registration{" "}
        <span className="font-mono">docs/phonotactic_predictions.md</span>.
      </p>
    </main>
  );
}
