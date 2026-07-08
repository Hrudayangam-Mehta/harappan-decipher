"use client";

import { useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ComposedChart,
  Legend,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const AXIS = { fill: "#A89F8C", fontSize: 12 };
const GRID = "#3A352E";
const TOOLTIP_STYLE = {
  backgroundColor: "#232019",
  border: "1px solid #4C4637",
  borderRadius: 6,
  color: "#F5EDD8",
  fontSize: 13,
};

// ---------- Positional entropy ----------

export type EntropyByLength = Record<
  string,
  { n: number; H: number[]; null_mean: number[]; null_sd: number[]; z: number[] }
>;

export function EntropyChart({ data }: { data: EntropyByLength }) {
  const lengths = Object.keys(data).sort((a, b) => Number(a) - Number(b));
  const [len, setLen] = useState("3");
  const entry = data[len];
  const rows = entry.H.map((h, i) => ({
    position: i === 0 ? "initial" : i === entry.H.length - 1 ? "final" : `medial ${i}`,
    H: h,
    null: entry.null_mean[i],
    z: entry.z[i],
  }));

  return (
    <div>
      <div className="flex flex-wrap items-center gap-2 mb-4">
        <span className="text-sm text-parchment-faint mr-2">Text length:</span>
        {lengths.map((l) => (
          <button
            key={l}
            onClick={() => setLen(l)}
            className={`px-3 py-1 rounded text-sm border transition-colors ${
              l === len
                ? "bg-terracotta/30 border-terracotta/60 text-parchment"
                : "border-ink-600 text-parchment-faint hover:text-parchment"
            }`}
          >
            {l} signs
          </button>
        ))}
        <span className="text-xs text-parchment-faint ml-auto tabular-nums">
          n = {entry.n} texts
        </span>
      </div>
      <ResponsiveContainer width="100%" height={340}>
        <ComposedChart data={rows} margin={{ top: 10, right: 20, bottom: 5, left: 0 }}>
          <CartesianGrid stroke={GRID} strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="position" tick={AXIS} axisLine={{ stroke: GRID }} tickLine={false} />
          <YAxis
            tick={AXIS}
            axisLine={{ stroke: GRID }}
            tickLine={false}
            domain={[0, 8]}
            label={{ value: "entropy (bits)", angle: -90, position: "insideLeft", fill: "#A89F8C", fontSize: 12 }}
          />
          <Tooltip
            contentStyle={TOOLTIP_STYLE}
            // eslint-disable-next-line @typescript-eslint/no-explicit-any
            formatter={(value: any, name: any, item: any) => {
              if (name === "observed H") {
                const z: number | undefined = item?.payload?.z;
                return [
                  `${Number(value).toFixed(2)} bits (z = ${z !== undefined && z > 0 ? "+" : ""}${z !== undefined ? z.toFixed(2) : "?"})`,
                  name,
                ];
              }
              return [`${Number(value).toFixed(2)} bits`, name];
            }}
            cursor={{ fill: "rgba(245,237,216,0.04)" }}
          />
          <Legend wrapperStyle={{ color: "#D8CDB2", fontSize: 13 }} />
          <Bar dataKey="H" name="observed H" fill="#C05A44" radius={[3, 3, 0, 0]} maxBarSize={70} />
          <Line dataKey="null" name="permutation null (mean)" stroke="#3D9DB2" strokeWidth={2.5} dot={{ r: 4, fill: "#3D9DB2" }} />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}

// ---------- Numeral values vs Benford ----------

export function BenfordChart({
  observed,
  benford,
}: {
  observed: Record<string, number>;
  benford: Record<string, number>;
}) {
  const rows = Object.keys(benford)
    .sort((a, b) => Number(a) - Number(b))
    .map((d) => ({
      digit: d,
      observed: +(observed[d] * 100).toFixed(1),
      benford: +(benford[d] * 100).toFixed(1),
    }));
  return (
    <ResponsiveContainer width="100%" height={340}>
      <BarChart data={rows} margin={{ top: 10, right: 20, bottom: 5, left: 0 }}>
        <CartesianGrid stroke={GRID} strokeDasharray="3 3" vertical={false} />
        <XAxis dataKey="digit" tick={AXIS} axisLine={{ stroke: GRID }} tickLine={false}
          label={{ value: "numeral value", position: "insideBottom", offset: -2, fill: "#A89F8C", fontSize: 12 }} />
        <YAxis tick={AXIS} axisLine={{ stroke: GRID }} tickLine={false}
          label={{ value: "share of tokens (%)", angle: -90, position: "insideLeft", fill: "#A89F8C", fontSize: 12 }} />
        {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
        <Tooltip contentStyle={TOOLTIP_STYLE} formatter={(v: any) => `${v}%`} cursor={{ fill: "rgba(245,237,216,0.04)" }} />
        <Legend wrapperStyle={{ color: "#D8CDB2", fontSize: 13 }} />
        <Bar dataKey="observed" name="observed (Harappan numerals)" fill="#C05A44" radius={[3, 3, 0, 0]} maxBarSize={40} />
        <Bar dataKey="benford" name="Benford expectation" fill="#3D9DB2" radius={[3, 3, 0, 0]} maxBarSize={40} />
      </BarChart>
    </ResponsiveContainer>
  );
}

// ---------- Raw value counts ----------

export function ValueCountChart({ counts }: { counts: Record<string, number> }) {
  const rows = Object.entries(counts)
    .map(([v, n]) => ({ value: v, count: n }))
    .sort((a, b) => Number(a.value) - Number(b.value));
  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={rows} margin={{ top: 10, right: 20, bottom: 5, left: 0 }}>
        <CartesianGrid stroke={GRID} strokeDasharray="3 3" vertical={false} />
        <XAxis dataKey="value" tick={AXIS} axisLine={{ stroke: GRID }} tickLine={false}
          label={{ value: "numeral value", position: "insideBottom", offset: -2, fill: "#A89F8C", fontSize: 12 }} />
        <YAxis tick={AXIS} axisLine={{ stroke: GRID }} tickLine={false}
          label={{ value: "token count", angle: -90, position: "insideLeft", fill: "#A89F8C", fontSize: 12 }} />
        <Tooltip contentStyle={TOOLTIP_STYLE} cursor={{ fill: "rgba(245,237,216,0.04)" }} />
        <Bar dataKey="count" name="tokens" fill="#D67E63" radius={[3, 3, 0, 0]} maxBarSize={48} />
      </BarChart>
    </ResponsiveContainer>
  );
}
