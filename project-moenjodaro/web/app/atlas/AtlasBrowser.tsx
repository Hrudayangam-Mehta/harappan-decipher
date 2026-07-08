"use client";

import { useMemo, useState } from "react";
import type { AtlasRecord } from "./page";

const STATUS_STYLES: Record<string, string> = {
  READ: "bg-emerald-900/40 text-emerald-300 border-emerald-700/50",
  PARTIAL: "bg-amber-900/40 text-amber-300 border-amber-700/50",
  EXTRAPOLATED: "bg-sky-900/40 text-sky-300 border-sky-700/50",
  "FAMILY-ONLY": "bg-violet-900/40 text-violet-300 border-violet-700/50",
  UNDECIPHERED: "bg-red-900/30 text-red-300 border-red-800/50",
};

export default function AtlasBrowser({ records }: { records: AtlasRecord[] }) {
  const [status, setStatus] = useState<string>("ALL");
  const [q, setQ] = useState("");

  const filtered = useMemo(
    () =>
      records.filter(
        (r) =>
          (status === "ALL" || r.status === status) &&
          (q === "" ||
            r.sign.toLowerCase().includes(q.toLowerCase()) ||
            r.gloss.toLowerCase().includes(q.toLowerCase()) ||
            r.shape.toLowerCase().includes(q.toLowerCase()))
      ),
    [records, status, q]
  );

  return (
    <div>
      <div className="flex flex-wrap items-center gap-2 mb-6">
        {["ALL", "READ", "PARTIAL", "EXTRAPOLATED", "FAMILY-ONLY", "UNDECIPHERED"].map((s) => (
          <button
            key={s}
            onClick={() => setStatus(s)}
            className={`px-3 py-1.5 rounded border text-xs tracking-wide ${
              status === s
                ? "bg-terracotta/30 border-terracotta/60 text-parchment"
                : "border-ink-600 text-parchment-faint hover:text-parchment"
            }`}
          >
            {s}
          </button>
        ))}
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Search sign / gloss / shape…"
          className="ml-auto w-64 max-w-full rounded border border-ink-600 bg-ink-800 px-3 py-1.5 text-sm text-parchment placeholder:text-parchment-faint focus:outline-none focus:border-oxide"
        />
        <span className="text-xs text-parchment-faint">{filtered.length} signs</span>
      </div>

      <div className="overflow-x-auto rounded border border-ink-600">
        <table className="w-full text-sm">
          <thead>
            <tr className="bg-ink-800 text-parchment-dim text-left text-xs uppercase tracking-wider">
              <th className="px-3 py-2">Sign</th>
              <th className="px-3 py-2">Code</th>
              <th className="px-3 py-2 text-right">Freq</th>
              <th className="px-3 py-2">Shape (vision)</th>
              <th className="px-3 py-2">Functional gloss</th>
              <th className="px-3 py-2">Basis</th>
              <th className="px-3 py-2 text-right">Conf</th>
              <th className="px-3 py-2">Status</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((r) => (
              <tr key={r.sign} className="border-t border-ink-700/70 hover:bg-ink-800/50">
                <td className="px-3 py-1.5">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src={`/signs/${r.sign}.png`}
                    alt={r.sign}
                    width={44}
                    height={44}
                    className="rounded bg-white"
                    loading="lazy"
                  />
                </td>
                <td className="px-3 py-1.5 font-mono text-oxide">{r.sign}</td>
                <td className="px-3 py-1.5 text-right tabular-nums">{r.freq}</td>
                <td className="px-3 py-1.5 text-parchment-dim">{r.shape}</td>
                <td className="px-3 py-1.5">{r.gloss || "—"}</td>
                <td className="px-3 py-1.5 text-parchment-faint">{r.assumption || "—"}</td>
                <td className="px-3 py-1.5 text-right tabular-nums">{r.confidence || ""}</td>
                <td className="px-3 py-1.5">
                  <span className={`inline-block rounded border px-2 py-0.5 text-[0.65rem] tracking-wide ${STATUS_STYLES[r.status]}`}>
                    {r.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
