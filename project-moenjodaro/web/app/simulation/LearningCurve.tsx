"use client";

import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer,
} from "recharts";

export type CurvePoint = {
  iter: number;
  harappan: number;
  english: number;
  cvsyll: number;
  shuffled: number;
  restart0: number;
};

// Categorical palette: dataviz reference dark slots 1-4, validated on this
// surface (#232019): all six checks pass (worst adjacent CVD dE 8.4, normal 19.8).
const C = {
  harappan: "#3987e5",
  english: "#d95926",
  cvsyll: "#199e70",
  shuffled: "#c98500",
};

const SERIES_LABEL: Record<string, string> = {
  harappan: "Harappan core K=67",
  english: "X1 English-26 (real alphabet)",
  cvsyll: "X3 CV-syllabary",
  shuffled: "N2 shuffled null",
  restart0: "Harappan restart #0 (raw J)",
};

export default function LearningCurve({ data }: { data: CurvePoint[] }) {
  return (
    <div className="rounded border border-ink-600 bg-ink-800/40 p-4">
      <p className="text-xs text-parchment-faint mb-2">
        Simulated-annealing objective J (fraction of adjacent pairs that alternate
        V/C under the induced partition) vs iteration. Solid lines: best-so-far
        envelope across 20 restarts. Faint line: the raw per-iteration J of
        Harappan restart #0 — the &ldquo;loss curve&rdquo; the envelope is
        distilled from. English converges instantly (SA never beats Sukhotin);
        Harappan keeps climbing to 0.736 — but so does the no-phonology slot
        template (0.758), which is why J is pre-registered as non-diagnostic.
      </p>
      <ResponsiveContainer width="100%" height={380}>
        <LineChart data={data} margin={{ top: 8, right: 24, bottom: 8, left: 0 }}>
          <CartesianGrid stroke="#3a352e" strokeDasharray="3 3" />
          <XAxis
            dataKey="iter"
            stroke="#a89b82"
            tick={{ fontSize: 11 }}
            type="number"
            domain={[0, 12000]}
            tickFormatter={(v: number) => (v >= 1000 ? `${v / 1000}k` : `${v}`)}
            label={{ value: "SA iteration", position: "insideBottomRight", offset: -4, fill: "#a89b82", fontSize: 11 }}
          />
          <YAxis
            stroke="#a89b82"
            tick={{ fontSize: 11 }}
            domain={[0.4, 0.8]}
            tickFormatter={(v: number) => v.toFixed(2)}
            label={{ value: "J (alternation objective)", angle: -90, position: "insideLeft", fill: "#a89b82", fontSize: 11 }}
          />
          <Tooltip
            contentStyle={{ background: "#1C1A17", border: "1px solid #4a443a", fontSize: 12 }}
            labelFormatter={(v: number) => `iteration ${v}`}
            formatter={(value: number, name: string) => [
              typeof value === "number" ? value.toFixed(4) : value,
              SERIES_LABEL[name] ?? name,
            ]}
          />
          <Legend
            wrapperStyle={{ fontSize: 12 }}
            formatter={(value: string) => SERIES_LABEL[value] ?? value}
          />
          <Line type="stepAfter" dataKey="restart0" stroke={C.harappan} strokeOpacity={0.28} dot={false} strokeWidth={1} legendType="none" />
          <Line type="stepAfter" dataKey="harappan" stroke={C.harappan} dot={false} strokeWidth={2.5} />
          <Line type="stepAfter" dataKey="english" stroke={C.english} dot={false} strokeWidth={2} />
          <Line type="stepAfter" dataKey="cvsyll" stroke={C.cvsyll} dot={false} strokeWidth={2} />
          <Line type="stepAfter" dataKey="shuffled" stroke={C.shuffled} dot={false} strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
