"use client";

import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ReferenceLine, ReferenceArea, ResponsiveContainer,
} from "recharts";

export default function DriftChart({ drift }: { drift: Record<string, number>[] }) {
  return (
    <div className="rounded border border-ink-600 bg-ink-800/40 p-4">
      <p className="text-xs text-parchment-faint mb-2">
        Ecliptic longitude of key asterisms vs year (precession drift). 0° = vernal equinox. Shaded band = mature Harappan period; the Alcyone (Pleiades) line crosses zero inside it.
      </p>
      <ResponsiveContainer width="100%" height={340}>
        <LineChart data={drift} margin={{ top: 8, right: 24, bottom: 8, left: 0 }}>
          <CartesianGrid stroke="#3a352e" strokeDasharray="3 3" />
          <XAxis dataKey="year" stroke="#a89b82" tick={{ fontSize: 11 }}
            tickFormatter={(v: number) => (v < 0 ? `${-v} BCE` : `${v} CE`)} />
          <YAxis stroke="#a89b82" tick={{ fontSize: 11 }} domain={[0, 120]}
            label={{ value: "ecliptic longitude °", angle: -90, position: "insideLeft", fill: "#a89b82", fontSize: 11 }} />
          <Tooltip contentStyle={{ background: "#1C1A17", border: "1px solid #4a443a", fontSize: 12 }}
            labelFormatter={(v: number) => (v < 0 ? `${-v} BCE` : `${v} CE`)} />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          <ReferenceArea x1={-2600} x2={-1900} fill="#8B3A2A" fillOpacity={0.12} />
          <ReferenceLine y={0} stroke="#2A7B8C" strokeDasharray="4 4" />
          <Line type="monotone" dataKey="Alcyone" stroke="#F5EDD8" dot={false} strokeWidth={2} />
          <Line type="monotone" dataKey="Aldebaran" stroke="#2A7B8C" dot={false} />
          <Line type="monotone" dataKey="Regulus" stroke="#8B3A2A" dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
