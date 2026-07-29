/* Server-rendered adjacency-matrix view of context_network.json:
   8 context groups x top-40 core signs (token share), plus the 8x8
   group-group cosine-similarity half matrix. Sequential encoding uses a
   single hue (blue #3987e5) at varying opacity over the dark surface. */

type NetNode = {
  id: string;
  kind: "group" | "sign";
  n_texts?: number;
  J?: number;
  dAlt?: number;
  freq?: number;
  cls?: string;
};

type NetLink = {
  source: string;
  target: string;
  weight: number;
  share?: number;
  kind?: string;
};

export type Network = { nodes: NetNode[]; links: NetLink[]; note?: string };

const HUE = "57,135,229"; // #3987e5 — one hue for the whole sequential job

export default function ContextMatrix({ net }: { net: Network }) {
  const groups = net.nodes.filter((n) => n.kind === "group");
  const signs = net.nodes.filter((n) => n.kind === "sign");
  const groupSign = net.links.filter((l) => l.kind !== "group-group");
  const groupGroup = net.links.filter((l) => l.kind === "group-group");

  const share = new Map<string, NetLink>();
  for (const l of groupSign) share.set(`${l.source}|${l.target}`, l);
  const maxShare = Math.max(...groupSign.map((l) => l.share ?? 0));

  const sim = new Map<string, number>();
  for (const l of groupGroup) {
    sim.set(`${l.source}|${l.target}`, l.weight);
    sim.set(`${l.target}|${l.source}`, l.weight);
  }
  const simVals = groupGroup.map((l) => l.weight);
  const simMin = Math.min(...simVals);
  const simMax = Math.max(...simVals);

  return (
    <div className="space-y-6">
      {/* group x sign share matrix */}
      <div className="rounded border border-ink-600 bg-ink-800/40 p-4">
        <p className="text-xs text-parchment-faint mb-3">
          Token share of each top-40 core sign within each context group (cell
          intensity = share of the group&apos;s tokens; brightest ={" "}
          {(maxShare * 100).toFixed(1)}% — G740 in TAB). Hover any cell for exact
          counts. Rows are annotated with the group&apos;s 2-state HMM
          alternation score dAlt: every powered group is negative
          (block-structured); TAB is the lone positive — and underpowered.
        </p>
        <div className="overflow-x-auto">
          <table className="border-collapse">
            <thead>
              <tr>
                <th className="sticky left-0 bg-ink-800 px-2 py-1 text-left text-[0.65rem] uppercase tracking-wider text-parchment-faint">
                  group
                </th>
                <th className="px-1 py-1 text-right text-[0.65rem] uppercase tracking-wider text-parchment-faint">
                  dAlt
                </th>
                {signs.map((s) => (
                  <th key={s.id} className="px-px pb-1 align-bottom" title={`${s.id} — corpus freq ${s.freq} · ${s.cls}`}>
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src={`/signs/${s.id}.png`}
                      alt={s.id}
                      width={18}
                      height={18}
                      className="rounded-sm bg-white mx-auto"
                      loading="lazy"
                    />
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {groups.map((g) => (
                <tr key={g.id}>
                  <td className="sticky left-0 bg-ink-800 px-2 py-px font-mono text-[0.7rem] text-parchment-dim whitespace-nowrap">
                    {g.id}
                  </td>
                  <td
                    className={`px-1 py-px text-right font-mono text-[0.65rem] tabular-nums ${
                      (g.dAlt ?? 0) > 0 ? "text-parchment" : "text-parchment-faint"
                    }`}
                    title={`${g.id}: ${g.n_texts} texts · J=${g.J} · dAlt=${g.dAlt?.toFixed(3)}`}
                  >
                    {(g.dAlt ?? 0) > 0 ? "+" : ""}
                    {g.dAlt?.toFixed(2)}
                  </td>
                  {signs.map((s) => {
                    const l = share.get(`${g.id}|${s.id}`);
                    const v = l?.share ?? 0;
                    const alpha = v === 0 ? 0 : 0.1 + 0.9 * (v / maxShare);
                    return (
                      <td key={s.id} className="p-px">
                        <div
                          className="h-[18px] w-[18px] rounded-sm border border-ink-700/60"
                          style={{ backgroundColor: v === 0 ? "transparent" : `rgba(${HUE},${alpha.toFixed(3)})` }}
                          title={
                            l
                              ? `${g.id} × ${s.id}: ${l.weight} tokens (${((l.share ?? 0) * 100).toFixed(1)}% of group)`
                              : `${g.id} × ${s.id}: absent`
                          }
                        />
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* group-group cosine similarity */}
      <div className="rounded border border-ink-600 bg-ink-800/40 p-4 max-w-xl">
        <p className="text-xs text-parchment-faint mb-3">
          Group–group cosine similarity over top-40 sign frequency vectors
          (28 pairs; intensity rescaled to the observed range{" "}
          {simMin.toFixed(2)}–{simMax.toFixed(2)}). All groups draw on one shared
          sign vocabulary — the cross-links are dense, not modular.
        </p>
        <div className="overflow-x-auto">
          <table className="border-collapse">
            <thead>
              <tr>
                <th className="px-2 py-1" />
                {groups.map((g) => (
                  <th key={g.id} className="px-1 pb-1 font-mono text-[0.6rem] font-normal text-parchment-faint">
                    {g.id.slice(0, 4)}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {groups.map((a, i) => (
                <tr key={a.id}>
                  <td className="px-2 py-px font-mono text-[0.65rem] text-parchment-dim whitespace-nowrap">{a.id}</td>
                  {groups.map((b, j) => {
                    if (j >= i) return <td key={b.id} className="p-px" />;
                    const v = sim.get(`${a.id}|${b.id}`);
                    if (v == null) return <td key={b.id} className="p-px" />;
                    const t = simMax > simMin ? (v - simMin) / (simMax - simMin) : 1;
                    const alpha = 0.12 + 0.88 * t;
                    return (
                      <td key={b.id} className="p-px">
                        <div
                          className="flex h-8 w-11 items-center justify-center rounded-sm border border-ink-700/60 font-mono text-[0.6rem] tabular-nums text-parchment"
                          style={{ backgroundColor: `rgba(${HUE},${alpha.toFixed(3)})` }}
                          title={`${a.id} ↔ ${b.id}: cosine ${v.toFixed(4)}`}
                        >
                          {v.toFixed(2)}
                        </div>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
