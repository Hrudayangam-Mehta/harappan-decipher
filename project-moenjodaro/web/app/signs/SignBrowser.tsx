"use client";

import { useMemo, useState } from "react";
import TierBadge from "@/components/TierBadge";

export type SignRecord = {
  sign: string;
  n: number;
  p_initial: number;
  p_medial: number;
  p_final: number;
  final_enrichment: number;
  initial_enrichment: number;
  bh_significant: boolean;
  visual_class: string | null;
  shape: string | null;
  numeral_value: number | null;
  reading: string | null;
  conf: number | null;
  alt: string | null;
  star: boolean;
  tier: string;
  community: number | null;
};

const CLASS_GROUPS: { label: string; test: (c: string) => boolean }[] = [
  { label: "All classes", test: () => true },
  { label: "Numerals", test: (c) => c.startsWith("NUM_") },
  { label: "Crescents", test: (c) => c.startsWith("CRESCENT") },
  { label: "Fish family", test: (c) => c.startsWith("FISH") },
  { label: "Jar family", test: (c) => c.startsWith("JAR") },
  { label: "Lens / diamond headers", test: (c) => c.startsWith("LENS") || c.startsWith("DIAMOND") },
  { label: "Person / figure", test: (c) => c.startsWith("PERSON") || c === "ROBED_FIG" || c === "ZIGZAG_FIG" },
  { label: "Containers (U-cup)", test: (c) => c === "U_CUP" || c === "BOX_U" },
  { label: "Rake / branch / claw", test: (c) => c === "RAKE" || c === "CLAW" || c.startsWith("BRANCH") },
  { label: "Other", test: () => true },
];

function PositionBar({ s }: { s: SignRecord }) {
  const total = s.p_initial + s.p_medial + s.p_final || 1;
  const init = (s.p_initial / total) * 100;
  const med = (s.p_medial / total) * 100;
  const fin = (s.p_final / total) * 100;
  return (
    <div>
      <div className="flex h-2.5 w-32 rounded-full overflow-hidden bg-ink-700">
        <div className="bg-oxide-bright h-full" style={{ width: `${init}%` }} title={`initial ${(s.p_initial * 100).toFixed(0)}%`} />
        <div className="bg-parchment-faint h-full" style={{ width: `${med}%` }} title={`medial ${(s.p_medial * 100).toFixed(0)}%`} />
        <div className="bg-terracotta-bright h-full" style={{ width: `${fin}%` }} title={`final ${(s.p_final * 100).toFixed(0)}%`} />
      </div>
      <p className="text-[0.6rem] text-parchment-faint mt-1 tabular-nums">
        i {(s.p_initial * 100).toFixed(0)} · m {(s.p_medial * 100).toFixed(0)} · f {(s.p_final * 100).toFixed(0)}
      </p>
    </div>
  );
}

type SortKey = "n" | "sign" | "p_final" | "p_initial" | "conf";

export default function SignBrowser({ signs }: { signs: SignRecord[] }) {
  const [query, setQuery] = useState("");
  const [group, setGroup] = useState("All classes");
  const [sort, setSort] = useState<SortKey>("n");

  const filtered = useMemo(() => {
    const g = CLASS_GROUPS.find((x) => x.label === group) ?? CLASS_GROUPS[0];
    const isOther = group === "Other";
    const named = CLASS_GROUPS.slice(1, -1);
    let rows = signs.filter((s) => {
      const cls = s.visual_class ?? "";
      const inGroup = isOther
        ? !named.some((ng) => ng.test(cls))
        : g.test(cls);
      if (!inGroup) return false;
      if (!query) return true;
      const q = query.toLowerCase();
      return (
        s.sign.toLowerCase().includes(q) ||
        (s.shape ?? "").toLowerCase().includes(q) ||
        (s.reading ?? "").toLowerCase().includes(q) ||
        (s.visual_class ?? "").toLowerCase().includes(q)
      );
    });
    rows = [...rows].sort((a, b) => {
      if (sort === "sign") return a.sign.localeCompare(b.sign);
      if (sort === "conf") return (b.conf ?? -1) - (a.conf ?? -1);
      return (b[sort] as number) - (a[sort] as number);
    });
    return rows;
  }, [signs, query, group, sort]);

  return (
    <div>
      <div className="flex flex-wrap gap-3 mb-6 items-center">
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search sign ID, shape, reading…"
          className="bg-ink-800 border border-ink-600 rounded px-3 py-2 text-sm text-parchment placeholder:text-parchment-faint focus:outline-none focus:border-oxide w-64"
        />
        <select
          value={group}
          onChange={(e) => setGroup(e.target.value)}
          className="bg-ink-800 border border-ink-600 rounded px-3 py-2 text-sm text-parchment focus:outline-none focus:border-oxide"
        >
          {CLASS_GROUPS.map((g) => (
            <option key={g.label}>{g.label}</option>
          ))}
        </select>
        <select
          value={sort}
          onChange={(e) => setSort(e.target.value as SortKey)}
          className="bg-ink-800 border border-ink-600 rounded px-3 py-2 text-sm text-parchment focus:outline-none focus:border-oxide"
        >
          <option value="n">Sort: frequency</option>
          <option value="sign">Sort: sign ID</option>
          <option value="p_final">Sort: final share</option>
          <option value="p_initial">Sort: initial share</option>
          <option value="conf">Sort: reading confidence</option>
        </select>
        <span className="text-xs text-parchment-faint ml-auto tabular-nums">
          {filtered.length} of {signs.length} signs
        </span>
      </div>

      <div className="card scroll-x">
        <table className="table-museum min-w-[62rem]">
          <thead>
            <tr>
              <th>Sign</th>
              <th>Freq</th>
              <th>Shape (vision)</th>
              <th>Position profile</th>
              <th>Function reading</th>
              <th>Conf</th>
              <th>Tier</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((s) => (
              <tr key={s.sign}>
                <td className="whitespace-nowrap">
                  <span className="font-mono text-parchment font-semibold">{s.sign}</span>
                  {s.star && (
                    <span className="text-emerald-300 ml-1.5" title="Positional/construction claim VERIFIED on held-out set">
                      ★
                    </span>
                  )}
                  {s.numeral_value != null && (
                    <span className="ml-2 text-[0.6rem] uppercase tracking-wider text-oxide-soft border border-oxide/40 rounded px-1 py-0.5">
                      ={s.numeral_value}
                    </span>
                  )}
                </td>
                <td className="tabular-nums text-parchment">{s.n.toLocaleString()}</td>
                <td className="max-w-[14rem]">
                  <span className="text-parchment-dim">{s.shape ?? "—"}</span>
                  {s.visual_class && (
                    <span className="block text-[0.6rem] uppercase tracking-wider text-parchment-faint mt-0.5">
                      {s.visual_class}
                    </span>
                  )}
                </td>
                <td>
                  <PositionBar s={s} />
                </td>
                <td className="max-w-xs">
                  {s.reading ? (
                    <>
                      <span className="text-parchment">{s.reading}</span>
                      {s.alt && s.alt !== "—" && (
                        <span className="block text-xs text-parchment-faint mt-0.5">
                          alt: {s.alt}
                        </span>
                      )}
                    </>
                  ) : (
                    <span className="text-parchment-faint italic">
                      no reading offered — insufficient data (by design)
                    </span>
                  )}
                </td>
                <td className="tabular-nums">{s.conf ?? "—"}</td>
                <td>
                  <TierBadge tier={s.tier} size="sm" />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-xs text-parchment-faint mt-4 leading-relaxed">
        Data: <code>positional_signs.csv</code> (position χ², BH-FDR, reading
        order) joined with <code>gsign_visual_taxonomy.csv</code> (698-glyph
        vision taxonomy) and the function catalog. Tier mapping for readings:
        conf ≥ 70 → SUPPORTED · 50–69 → HYPOTHESIS · &lt; 50 → EXPERIMENTAL; the
        VERIFIED tier is reserved for held-out-tested claims (★), which apply to
        positions and constructions, never to semantics.
      </p>
    </div>
  );
}
