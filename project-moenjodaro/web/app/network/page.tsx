import fs from "node:fs";
import path from "node:path";
import type { Metadata } from "next";
import PageHeader from "@/components/PageHeader";
import GraphExplorer, { GLink, GNode } from "./GraphExplorer";
import PropagationChart, { CurveRow, PromotionRound } from "./PropagationChart";

export const metadata: Metadata = {
  title: "Knowledge Graph — Project Moenjodaro",
  description:
    "Round 9: every verified layer of the decipherment — glosses, bonds, paradigm classes, intents, frozen blocks, communities — compiled into one typed knowledge graph, with role propagation validated by masked recovery against a degree-preserving null.",
};

const VIOLATION_LABEL: Record<string, string> = {
  "V1:CLOSE-initial": "V1 · CLOSE-initial",
  "V2:EMBLEM-final": "V2 · EMBLEM-final",
  "V3:noun-num-order": "V3 · noun–num order",
};

export default function NetworkPage() {
  const pub = (f: string) => path.join(process.cwd(), "public", "data", f);
  const kg = JSON.parse(fs.readFileSync(pub("knowledge_graph.json"), "utf8"));
  const curves = JSON.parse(fs.readFileSync(pub("propagation_curves.json"), "utf8"));
  const view = JSON.parse(fs.readFileSync(pub("network_view.json"), "utf8"));
  const signs = JSON.parse(fs.readFileSync(pub("signs.json"), "utf8")) as {
    sign: string;
    reading: string;
    conf: number;
  }[];

  const readingOf = new Map(signs.map((s) => [s.sign, { reading: s.reading, conf: s.conf }]));
  const nodes: GNode[] = kg.nodes.map((n: GNode) => ({
    ...n,
    gloss: readingOf.get(n.id)?.reading ?? null,
    conf: readingOf.get(n.id)?.conf ?? null,
  }));
  const links: GLink[] = kg.links;

  const mv = curves.masked_validation;
  const curveData: CurveRow[] = mv.mean_curve_per_iteration.map((m: number, i: number) => ({
    iter: i + 1,
    mean: m,
    fold1: mv.fold_curves_rep0[0]?.[i],
    fold2: mv.fold_curves_rep0[1]?.[i],
    fold3: mv.fold_curves_rep0[2]?.[i],
    fold4: mv.fold_curves_rep0[3]?.[i],
    fold5: mv.fold_curves_rep0[4]?.[i],
  }));
  const baselines = {
    null_acc: curves.null.mean_accuracy,
    prior: curves.baselines.positional_prior_only,
    chance: curves.baselines.chance,
    majority: curves.baselines.majority_class,
  };
  const rounds: PromotionRound[] = curves.auto_loop.rounds;

  const nSigns = nodes.filter((n) => n.type === "sign").length;
  const nLabeled = nodes.filter((n) => n.type === "sign" && n.role && n.role !== "UNRESOLVED").length;
  const relTypes = new Set(links.map((l) => l.type)).size;

  const acc = mv.mean_final_accuracy;
  const accStd = mv.std_final_accuracy;

  const inferred = view.inferred;
  const anomalies = view.anomalies;
  const anomalyPct = ((anomalies.total / anomalies.corpus) * 100).toFixed(1);

  const tiles = [
    { k: "Nodes", v: kg.meta.n_nodes.toLocaleString(), sub: `${nSigns} signs + ${kg.meta.n_nodes - nSigns} context nodes` },
    { k: "Typed edges", v: kg.meta.n_links.toLocaleString(), sub: `${relTypes} relation types, all approved round-9 relations` },
    { k: "Role-labeled signs", v: `${nLabeled}`, sub: `of ${nSigns} sign nodes · 7 functional roles` },
    { k: "Masked recovery", v: `${(acc * 100).toFixed(1)}%`, sub: `±${(accStd * 100).toFixed(1)} · null ${(baselines.null_acc * 100).toFixed(1)}% · chance ${(baselines.chance * 100).toFixed(1)}%` },
    { k: "Grammar anomalies", v: anomalies.total.toLocaleString(), sub: `${anomalyPct}% of ${anomalies.corpus.toLocaleString()} readable texts` },
  ];

  return (
    <main className="mx-auto max-w-content px-4 md:px-8 py-10">
      <PageHeader
        eyebrow="Structural lens · Round 9"
        title="The Knowledge Graph"
        lede="Every verified layer of the project — LEX glosses, 24 ligature bonds, 6 paradigm classes, text intents, constellation groups, 4 frozen blocks, 17 Louvain communities, positional profiles — compiled into a single typed graph of 672 nodes and 1,332 edges. Functional roles (round-8 verdict: non-phonographic leaning) propagate along the edges by message passing; the propagation is validated by masked seed recovery against a degree-preserving null. What the graph infers are roles, not readings."
      />

      {/* headline tiles */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3 mb-12">
        {tiles.map((t) => (
          <div key={t.k} className="rounded border border-ink-600 bg-ink-800/40 p-3">
            <p className="text-[0.6rem] uppercase tracking-[0.15em] text-parchment-faint mb-1">{t.k}</p>
            <p className="font-display text-xl text-parchment">{t.v}</p>
            <p className="text-[0.65rem] text-parchment-faint mt-1 leading-snug">{t.sub}</p>
          </div>
        ))}
      </div>

      {/* (1) interactive graph */}
      <section className="mb-14">
        <h2 className="font-display text-2xl text-parchment mb-3">Explore the graph</h2>
        <p className="text-sm text-parchment-dim max-w-3xl mb-4">
          Nodes are signs, colored by functional role and sized by corpus frequency; hollow
          diamonds are context nodes (sites, object types, intents, paradigm classes, frozen
          blocks). Edge families can be toggled: <span className="font-mono text-xs">NEXT</span>{" "}
          (reading-order adjacency), <span className="font-mono text-xs">BOND</span> (ligatures),{" "}
          <span className="font-mono text-xs">PARA</span> (Kober-grid paradigm links),{" "}
          <span className="font-mono text-xs">CO-TEXT</span> (same-text co-occurrence) and the
          context relations. The layout is a 220-tick force simulation seeded from the compiled
          coordinates; click any node for its dossier.
        </p>
        <GraphExplorer nodes={nodes} links={links} />
      </section>

      {/* (2) learning curve */}
      <section className="mb-14">
        <h2 className="font-display text-2xl text-parchment mb-3">Does propagation actually learn?</h2>
        <p className="text-sm text-parchment-dim max-w-3xl mb-4">
          The instrument view: hide 20% of the seed roles, run the message passing, and count how
          many hidden roles the graph recovers — 5 replicates × 5 folds. The model reaches{" "}
          <b className="text-parchment">{(acc * 100).toFixed(1)}% ± {(accStd * 100).toFixed(1)}</b>,
          beating the degree-preserving null ({(baselines.null_acc * 100).toFixed(1)}%) and chance
          ({(baselines.chance * 100).toFixed(1)}%), but only barely clearing the positional-prior-only
          baseline ({(baselines.prior * 100).toFixed(1)}%): most of what the graph &ldquo;knows&rdquo;
          about a sign&rsquo;s role is already in <i>where the sign stands in a text</i>. The naive
          &ldquo;neighbors share roles&rdquo; kernel lands at the null — NEXT and BOND edges are
          syntagmatic, connecting <i>different</i> roles — which is why the model learns per-edge-type
          role-coupling kernels instead.
        </p>
        <PropagationChart curve={curveData} baselines={baselines} rounds={rounds} />
      </section>

      {/* (3) graph-inferred roles */}
      <section className="mb-14">
        <h2 className="font-display text-2xl text-parchment mb-3">Graph-inferred roles</h2>

        <div className="rounded border border-oxide/40 bg-oxide/10 p-4 max-w-3xl mb-5">
          <p className="text-xs uppercase tracking-[0.2em] text-oxide-soft mb-2">Honesty banner — read before the table</p>
          <p className="text-sm text-parchment-dim leading-relaxed">
            These are <b className="text-parchment">structural role inferences, not decipherments</b>.
            The propagation&rsquo;s masked-recovery accuracy is {(acc * 100).toFixed(1)}% ± {(accStd * 100).toFixed(1)} against a
            degree-preserving null of {(baselines.null_acc * 100).toFixed(1)}% and a positional-prior-only baseline of{" "}
            {(baselines.prior * 100).toFixed(1)}% — a real but modest signal. Of {inferred.n_previously_unlabeled} previously-unlabeled
            signs scored, only <b className="text-parchment">{inferred.n_promoted} cross the p ≥ {inferred.promotion_p} promotion
            threshold</b> and enter the graph (the auto-loop&rsquo;s third promotion, G460 → LINK, already carried the LEX gloss
            PEAKS). Everything below the line is an evidence-backed lead, not a label; rows whose probability comes from the
            positional prior alone are excluded.
          </p>
        </div>

        <div className="overflow-x-auto rounded border border-ink-600 max-w-4xl">
          <table className="w-full text-sm min-w-[44rem]">
            <thead>
              <tr className="bg-ink-800 text-parchment-dim text-left text-xs uppercase">
                <th className="px-3 py-2">glyph</th>
                <th className="px-3 py-2">sign</th>
                <th className="px-3 py-2">inferred role</th>
                <th className="px-3 py-2 text-right">p</th>
                <th className="px-3 py-2 text-right">freq</th>
                <th className="px-3 py-2">position</th>
                <th className="px-3 py-2">strongest evidence edges</th>
                <th className="px-3 py-2">status</th>
              </tr>
            </thead>
            <tbody>
              {inferred.rows.map((r: any) => (
                <tr key={r.sign} className={`border-t border-ink-700/70 ${r.promoted ? "" : "opacity-70"}`}>
                  <td className="px-3 py-1.5">
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img src={`/signs/${r.sign}.png`} alt={r.sign} width={30} height={30} className="rounded bg-white" loading="lazy" />
                  </td>
                  <td className="px-3 py-1.5 font-mono text-xs text-oxide-soft">{r.sign}</td>
                  <td className="px-3 py-1.5 text-parchment">{r.role}</td>
                  <td className="px-3 py-1.5 text-right font-mono tabular-nums text-parchment-dim">{r.prob.toFixed(3)}</td>
                  <td className="px-3 py-1.5 text-right font-mono tabular-nums text-parchment-faint">{r.freq}</td>
                  <td className="px-3 py-1.5 font-mono text-[0.65rem] text-parchment-faint">{r.pos_profile ?? "—"}</td>
                  <td className="px-3 py-1.5 font-mono text-[0.65rem] text-parchment-faint">
                    {r.evidence.length
                      ? r.evidence.map((e: any) => `${e.ref} (${e.type} ${e.w.toFixed(2)})`).join(" · ")
                      : "—"}
                  </td>
                  <td className="px-3 py-1.5">
                    {r.promoted ? (
                      <span className="rounded border border-terracotta/50 bg-terracotta/15 px-1.5 py-0.5 text-[0.65rem] text-terracotta-soft whitespace-nowrap">
                        PROMOTED p ≥ {inferred.promotion_p}
                      </span>
                    ) : (
                      <span className="rounded border border-ink-500 px-1.5 py-0.5 text-[0.65rem] text-parchment-faint whitespace-nowrap">lead</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* (4) anomalies strip */}
      <section className="mb-14">
        <h2 className="font-display text-2xl text-parchment mb-3">Grammar anomalies — the interesting objects</h2>
        <p className="text-sm text-parchment-dim max-w-3xl mb-4">
          The canonical record grammar (header <span className="font-mono text-xs">EMBLEM*</span> … body …{" "}
          <span className="font-mono text-xs">CLOSE</span>) holds for {(100 - Number(anomalyPct)).toFixed(1)}% of the{" "}
          {anomalies.corpus.toLocaleString()} readable texts. The {anomalies.total} texts that break it are where a
          decipherment either fails or learns something: below, the {anomalies.texts.length} heaviest violators
          (most rules broken, longest texts first).
        </p>

        <div className="flex flex-wrap gap-3 mb-4">
          {Object.entries(anomalies.by_violation).map(([v, n]) => (
            <div key={v} className="rounded border border-ink-600 bg-ink-800/40 px-3 py-2">
              <p className="font-mono text-[0.7rem] text-terracotta-soft">{VIOLATION_LABEL[v] ?? v}</p>
              <p className="text-xs text-parchment-faint mt-0.5 max-w-[16rem]">{anomalies.rules[v]}</p>
              <p className="font-display text-lg text-parchment mt-1">{(n as number).toLocaleString()} texts</p>
            </div>
          ))}
        </div>

        <div className="overflow-x-auto pb-3 -mx-1 px-1">
          <div className="flex gap-3 w-max">
            {anomalies.texts.map((t: any) => (
              <div key={t.id} className="w-80 shrink-0 rounded border border-ink-600 bg-ink-800/40 p-3 flex flex-col">
                <div className="flex items-baseline justify-between gap-2 mb-1.5">
                  <span className="font-mono text-xs text-oxide-soft">{t.id}</span>
                  <span className="text-[0.65rem] text-parchment-faint whitespace-nowrap">{t.site} · {t.object}</span>
                </div>
                <p className="font-mono text-[0.7rem] text-parchment-dim leading-relaxed mb-1.5 break-words">{t.seq.join(" ")}</p>
                <p className="font-mono text-[0.65rem] text-parchment-faint leading-relaxed mb-1.5 break-words">{t.role_path}</p>
                <p className="text-xs text-parchment-dim leading-relaxed mb-2">{t.gloss}</p>
                <div className="mt-auto flex flex-wrap gap-1">
                  {t.violations.map((v: string) => (
                    <span key={v} className="rounded border border-terracotta/50 bg-terracotta/10 px-1.5 py-0.5 text-[0.6rem] text-terracotta-soft">
                      {VIOLATION_LABEL[v] ?? v}
                    </span>
                  ))}
                  {t.open_record && (
                    <span className="rounded border border-oxide/50 bg-oxide/10 px-1.5 py-0.5 text-[0.6rem] text-oxide-soft">open record</span>
                  )}
                  {t.twin_frame && (
                    <span className="rounded border border-parchment-faint/40 px-1.5 py-0.5 text-[0.6rem] text-parchment-dim">twin frame</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
        <p className="text-xs text-parchment-faint max-w-3xl">
          Reading direction note: sequences are shown in reading order (reverse of stored order
          unless the artifact is marked L/R). A violation is a statement about the <i>role
          grammar</i>, not about the artifact — twin frames and open records are approved round-9
          text attributes, flagged here because they co-occur with violations more than chance.
        </p>
      </section>

      <p className="text-xs text-parchment-faint max-w-3xl mb-8">
        Sources: <span className="font-mono">scripts/round9_knowledge_graph.py</span> ·{" "}
        <span className="font-mono">decipherments/round9_graph_labels.csv</span> ·{" "}
        <span className="font-mono">decipherments/readings_v4_graph.csv</span> ·{" "}
        <span className="font-mono">decipherments/wiki/INDEX.md</span> (per-sign dossiers, worked
        Dholavira-board example). TAB-stratum phonography watch (dAlt +0.90, underpowered) is an
        annotation on the OBJ:TAB node, not a propagation input.
      </p>
    </main>
  );
}
