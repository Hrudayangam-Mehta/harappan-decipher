"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  LabelList,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export type CurveRow = {
  iter: number;
  mean: number;
  fold1?: number;
  fold2?: number;
  fold3?: number;
  fold4?: number;
  fold5?: number;
};

export type PromotionRound = {
  round: number;
  promotions: number;
  promoted: { sign: string; role: string; prob: number }[];
};

// Single-hue chart: mean curve + its per-fold envelope are one entity (the
// propagation model), so folds are the same categorical slot-1 blue at low
// opacity, not extra hues. Baselines are labeled dashed reference lines in
// muted ink. Slot 1 dark (#3987e5) is validated on this surface (see
// GraphExplorer.tsx palette note).
const BLUE = "#3987e5";
const MUTED = "#a89b82";

const SERIES_LABEL: Record<string, string> = {
  mean: "mean of 25 folds (5 reps × 5-fold)",
  fold1: "replicate-0 folds",
  fold2: "replicate-0 folds",
  fold3: "replicate-0 folds",
  fold4: "replicate-0 folds",
  fold5: "replicate-0 folds",
};

export default function PropagationChart({
  curve,
  baselines,
  rounds,
}: {
  curve: CurveRow[];
  baselines: { null_acc: number; prior: number; chance: number; majority: number };
  rounds: PromotionRound[];
}) {
  const barData = rounds.map((r) => ({
    name: `loop ${r.round}`,
    promotions: r.promotions,
    promoted: r.promoted.map((p) => `${p.sign}→${p.role} (${p.prob.toFixed(2)})`).join(", "),
  }));

  return (
    <div className="grid lg:grid-cols-[2fr,1fr] gap-4">
      <div className="rounded border border-ink-600 bg-ink-800/40 p-4">
        <p className="text-xs text-parchment-faint mb-2">
          Masked-recovery accuracy per message-passing iteration: 20% of seed roles hidden per
          fold, accuracy = argmax-role recovery on the hidden seeds. Thick line: mean over all
          25 folds. Faint lines: the five folds of replicate 0. Dashed rules: the three
          baselines the model must beat — and the one it merely matches.
        </p>
        <ResponsiveContainer width="100%" height={340}>
          <LineChart data={curve} margin={{ top: 8, right: 24, bottom: 8, left: 0 }}>
            <CartesianGrid stroke="#3a352e" strokeDasharray="3 3" />
            <XAxis
              dataKey="iter"
              stroke={MUTED}
              tick={{ fontSize: 11 }}
              type="number"
              domain={[1, 60]}
              tickCount={7}
              label={{ value: "iteration", position: "insideBottomRight", offset: -4, fill: MUTED, fontSize: 11 }}
            />
            <YAxis
              stroke={MUTED}
              tick={{ fontSize: 11 }}
              domain={[0, 0.75]}
              tickFormatter={(v: number) => v.toFixed(1)}
              label={{ value: "masked-recovery accuracy", angle: -90, position: "insideLeft", fill: MUTED, fontSize: 11 }}
            />
            <Tooltip
              contentStyle={{ background: "#1C1A17", border: "1px solid #4a443a", fontSize: 12 }}
              labelFormatter={(v: number) => `iteration ${v}`}
              formatter={(value: number, name: string) => [
                typeof value === "number" ? value.toFixed(3) : value,
                SERIES_LABEL[name] ?? name,
              ]}
            />
            <Legend
              wrapperStyle={{ fontSize: 12 }}
              payload={[
                { value: "mean of 25 folds", type: "line", id: "mean", color: BLUE },
                { value: "replicate-0 folds", type: "line", id: "fold1", color: "rgba(57,135,229,0.35)" },
              ]}
            />
            <ReferenceLine
              y={baselines.prior}
              stroke={MUTED}
              strokeDasharray="6 4"
              label={{ value: `positional-prior only ${baselines.prior.toFixed(3)}`, fill: MUTED, fontSize: 10, position: "insideTopRight" }}
            />
            <ReferenceLine
              y={baselines.null_acc}
              stroke={MUTED}
              strokeDasharray="2 4"
              label={{ value: `degree-preserving null ${baselines.null_acc.toFixed(3)}`, fill: MUTED, fontSize: 10, position: "insideBottomRight" }}
            />
            <ReferenceLine
              y={baselines.chance}
              stroke={MUTED}
              strokeDasharray="1 5"
              label={{ value: `chance ${baselines.chance.toFixed(3)}`, fill: MUTED, fontSize: 10, position: "insideBottomRight" }}
            />
            {(["fold1", "fold2", "fold3", "fold4", "fold5"] as const).map((f) => (
              <Line key={f} type="stepAfter" dataKey={f} stroke={BLUE} strokeOpacity={0.22} dot={false} strokeWidth={1} legendType="none" isAnimationActive={false} />
            ))}
            <Line type="stepAfter" dataKey="mean" stroke={BLUE} dot={false} strokeWidth={2.5} isAnimationActive={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="rounded border border-ink-600 bg-ink-800/40 p-4 flex flex-col">
        <p className="text-xs text-parchment-faint mb-2">
          Auto-loop promotions: after each propagation round, previously-unlabeled signs crossing
          p ≥ 0.85 are promoted into the graph and the loop re-runs. It converges in two rounds.
        </p>
        <ResponsiveContainer width="100%" height={240}>
          <BarChart data={barData} margin={{ top: 20, right: 8, bottom: 0, left: -20 }} barCategoryGap="35%">
            <CartesianGrid stroke="#3a352e" strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="name" stroke={MUTED} tick={{ fontSize: 11 }} />
            <YAxis stroke={MUTED} tick={{ fontSize: 11 }} allowDecimals={false} domain={[0, 4]} />
            <Tooltip
              contentStyle={{ background: "#1C1A17", border: "1px solid #4a443a", fontSize: 12 }}
              formatter={(value: number, _name: string, entry: any) => [
                `${value} promoted${entry?.payload?.promoted ? ` — ${entry.payload.promoted}` : ""}`,
                "promotions",
              ]}
              cursor={{ fill: "rgba(245,237,216,0.05)" }}
            />
            <Bar dataKey="promotions" fill={BLUE} radius={[4, 4, 0, 0]} maxBarSize={56}>
              <LabelList dataKey="promotions" position="top" fill="#D8CDB2" fontSize={12} />
            </Bar>
          </BarChart>
        </ResponsiveContainer>
        <ul className="mt-2 space-y-1 text-[0.7rem] text-parchment-dim">
          {rounds
            .flatMap((r) => r.promoted.map((p) => ({ ...p, round: r.round })))
            .map((p) => (
              <li key={p.sign} className="flex items-center gap-2">
                <span className="font-mono text-oxide-soft">{p.sign}</span>
                <span>→ {p.role}</span>
                <span className="ml-auto font-mono tabular-nums text-parchment-faint">p {p.prob.toFixed(3)} · loop {p.round}</span>
              </li>
            ))}
        </ul>
      </div>
    </div>
  );
}
