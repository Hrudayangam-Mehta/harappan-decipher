"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";

export type GNode = {
  id: string;
  label: string;
  type: string; // sign | group | class | site | block | object
  grade: string;
  freq: number;
  community: number;
  x: number;
  y: number;
  role?: string;
  prob?: number;
  seed?: boolean;
  graph_inferred?: boolean;
  pos_profile?: string;
  gloss?: string | null;
  conf?: number | null;
};

export type GLink = { source: string; target: string; type: string; weight: number };

// Role palette: dataviz reference dark categorical slots 1-7 on surface #232019.
// Validated (adjacent pairlist): ALL SIX CHECKS PASS — worst adjacent CVD dE 8.4,
// worst normal-vision 19.3, all >= 3:1 contrast. Under --pairs all a 7-hue set
// cannot clear the floors (worst normal 9.8 violet-blue, CVD 1.6 magenta-aqua);
// mitigations shipped per the relief rule: legend with counts + click-to-focus,
// role as text in tooltip/panel/table, and a shape channel for the two rare
// confusable roles (LINK = triangle, BLOCK-PART = square).
const ROLE_COLOR: Record<string, string> = {
  NUMERAL: "#3987e5",
  EMBLEM: "#d95926",
  COMMODITY: "#199e70",
  PERSON: "#c98500",
  CLOSE: "#d55181",
  LINK: "#008300",
  "BLOCK-PART": "#9085e9",
  UNRESOLVED: "#57503f",
};
const META_COLOR = "#A89F8C";

const EDGE_GROUPS: { key: string; label: string; types: string[]; hint: string }[] = [
  { key: "NEXT", label: "NEXT", types: ["NEXT"], hint: "reading-order adjacency" },
  { key: "BOND", label: "BOND", types: ["BOND"], hint: "ligature bonds" },
  { key: "PARA", label: "PARA", types: ["PARA"], hint: "pairwise frame-alternation links (class partition ejected)" },
  { key: "CO-TEXT", label: "CO-TEXT", types: ["CO-TEXT"], hint: "same-text co-occurrence" },
  {
    key: "CONTEXT",
    label: "context",
    types: ["FORMULA", "IN-GROUP", "ON-OBJECT", "AT-SITE", "IN-CLASS", "IN-BLOCK"],
    hint: "sites, object types, intents, frozen blocks",
  },
];

const MAX_EDGES = 1200;
const TICKS = 220;

type Transform = { k: number; tx: number; ty: number };

function roleColor(n: GNode): string {
  if (n.type !== "sign") return META_COLOR;
  return ROLE_COLOR[n.role ?? "UNRESOLVED"] ?? ROLE_COLOR.UNRESOLVED;
}

export default function GraphExplorer({ nodes, links }: { nodes: GNode[]; links: GLink[] }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const wrapRef = useRef<HTMLDivElement>(null);

  const [filters, setFilters] = useState<Record<string, boolean>>({
    NEXT: true,
    BOND: true,
    PARA: true,
    "CO-TEXT": false,
    CONTEXT: false,
  });
  const [selectedId, setSelectedId] = useState<string | null>("G740");
  const [focusRole, setFocusRole] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [hoverInfo, setHoverInfo] = useState<{ x: number; y: number; text: string } | null>(null);
  const [settled, setSettled] = useState(false);

  // ---------- static graph structures ----------
  const index = useMemo(() => {
    const m = new Map<string, number>();
    nodes.forEach((n, i) => m.set(n.id, i));
    return m;
  }, [nodes]);

  const typeToGroup = useMemo(() => {
    const m = new Map<string, string>();
    for (const g of EDGE_GROUPS) for (const t of g.types) m.set(t, g.key);
    return m;
  }, []);

  const maxWByType = useMemo(() => {
    const m = new Map<string, number>();
    for (const l of links) m.set(l.type, Math.max(m.get(l.type) ?? 0, l.weight));
    return m;
  }, [links]);

  const edges = useMemo(
    () =>
      links
        .map((l) => ({
          a: index.get(l.source) ?? -1,
          b: index.get(l.target) ?? -1,
          type: l.type,
          group: typeToGroup.get(l.type) ?? "CONTEXT",
          w: l.weight,
          wn: l.weight / (maxWByType.get(l.type) || 1),
        }))
        .filter((e) => e.a >= 0 && e.b >= 0 && e.a !== e.b),
    [links, index, typeToGroup, maxWByType]
  );

  const visibleEdges = useMemo(() => {
    const on = edges.filter((e) => filters[e.group]);
    if (on.length <= MAX_EDGES) return on;
    return [...on].sort((x, y) => y.wn - x.wn).slice(0, MAX_EDGES);
  }, [edges, filters]);

  const neighborsOf = useCallback(
    (id: string) => {
      const out: { other: GNode; type: string; w: number }[] = [];
      for (const l of links) {
        let otherId: string | null = null;
        if (l.source === id) otherId = l.target;
        else if (l.target === id) otherId = l.source;
        if (!otherId) continue;
        const oi = index.get(otherId);
        if (oi === undefined) continue;
        out.push({ other: nodes[oi], type: l.type, w: l.weight });
      }
      out.sort((a, b) => b.w - a.w);
      const seen = new Set<string>();
      return out.filter((e) => {
        const k = `${e.other.id}|${e.type}`;
        if (seen.has(k)) return false;
        seen.add(k);
        return true;
      });
    },
    [links, index, nodes]
  );

  const roleCounts = useMemo(() => {
    const c: Record<string, number> = {};
    for (const n of nodes) {
      if (n.type !== "sign") continue;
      const r = n.role ?? "UNRESOLVED";
      c[r] = (c[r] ?? 0) + 1;
    }
    return c;
  }, [nodes]);

  const maxFreq = useMemo(() => Math.max(...nodes.map((n) => n.freq), 1), [nodes]);

  // ---------- mutable simulation state (refs: no re-render per tick) ----------
  const sim = useRef<{
    px: Float32Array;
    py: Float32Array;
    vx: Float32Array;
    vy: Float32Array;
    alpha: number;
    tick: number;
  } | null>(null);
  const tRef = useRef<Transform>({ k: 1, tx: 0, ty: 0 });
  const hoverRef = useRef<number>(-1);
  const needsDraw = useRef(true);
  const userTouchedView = useRef(false);
  const stateRef = useRef({ filters, selectedId, focusRole, visibleEdges });
  stateRef.current = { filters, selectedId, focusRole, visibleEdges };

  const seedSim = useCallback(() => {
    const N = nodes.length;
    const px = new Float32Array(N);
    const py = new Float32Array(N);
    for (let i = 0; i < N; i++) {
      const n = nodes[i];
      const meta = n.type !== "sign";
      const s = meta ? 4.2 : 1.0; // meta nodes were exported on a smaller scale
      px[i] = n.x * s + (Math.random() - 0.5) * 10;
      py[i] = n.y * s + (Math.random() - 0.5) * 10;
    }
    sim.current = { px, py, vx: new Float32Array(N), vy: new Float32Array(N), alpha: 1, tick: 0 };
  }, [nodes]);

  const springs = useMemo(() => {
    const REST: Record<string, number> = { BOND: 26, NEXT: 55, PARA: 48, "CO-TEXT": 85, CONTEXT: 130 };
    const K: Record<string, number> = { BOND: 0.06, NEXT: 0.018, PARA: 0.025, "CO-TEXT": 0.004, CONTEXT: 0.0018 };
    return edges.map((e) => ({
      a: e.a,
      b: e.b,
      rest: REST[e.group] ?? 100,
      k: (K[e.group] ?? 0.002) * (0.5 + 0.5 * e.wn),
    }));
  }, [edges]);

  const stepSim = useCallback(() => {
    const s = sim.current;
    if (!s || s.tick >= TICKS) return false;
    const { px, py, vx, vy } = s;
    const N = px.length;
    const alpha = s.alpha;

    // pairwise repulsion with cutoff
    const CUT = 170;
    const CUT2 = CUT * CUT;
    for (let i = 0; i < N; i++) {
      for (let j = i + 1; j < N; j++) {
        const dx = px[i] - px[j];
        if (dx > CUT || dx < -CUT) continue;
        const dy = py[i] - py[j];
        if (dy > CUT || dy < -CUT) continue;
        const d2 = dx * dx + dy * dy;
        if (d2 > CUT2) continue;
        const d = Math.max(Math.sqrt(d2), 4);
        const f = (1300 * alpha) / (d * d);
        const fx = (dx / d) * f;
        const fy = (dy / d) * f;
        vx[i] += fx;
        vy[i] += fy;
        vx[j] -= fx;
        vy[j] -= fy;
      }
    }
    // springs
    for (const sp of springs) {
      const dx = px[sp.b] - px[sp.a];
      const dy = py[sp.b] - py[sp.a];
      const d = Math.max(Math.sqrt(dx * dx + dy * dy), 1);
      const f = sp.k * (d - sp.rest) * alpha;
      const fx = (dx / d) * f;
      const fy = (dy / d) * f;
      vx[sp.a] += fx;
      vy[sp.a] += fy;
      vx[sp.b] -= fx;
      vy[sp.b] -= fy;
    }
    // gravity + integrate
    const capV = 1 + 14 * alpha;
    for (let i = 0; i < N; i++) {
      vx[i] -= px[i] * 0.012 * alpha;
      vy[i] -= py[i] * 0.012 * alpha;
      vx[i] *= 0.6;
      vy[i] *= 0.6;
      const sp = Math.sqrt(vx[i] * vx[i] + vy[i] * vy[i]);
      if (sp > capV) {
        vx[i] *= capV / sp;
        vy[i] *= capV / sp;
      }
      px[i] += vx[i];
      py[i] += vy[i];
    }
    s.alpha *= 0.988;
    s.tick += 1;
    return s.tick < TICKS;
  }, [springs]);

  const fitView = useCallback(() => {
    const s = sim.current;
    const cv = canvasRef.current;
    if (!s || !cv) return;
    const w = cv.clientWidth;
    const h = cv.clientHeight;
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    for (let i = 0; i < s.px.length; i++) {
      if (s.px[i] < minX) minX = s.px[i];
      if (s.px[i] > maxX) maxX = s.px[i];
      if (s.py[i] < minY) minY = s.py[i];
      if (s.py[i] > maxY) maxY = s.py[i];
    }
    const pad = 40;
    const k = Math.min((w - pad * 2) / Math.max(maxX - minX, 1), (h - pad * 2) / Math.max(maxY - minY, 1));
    tRef.current = {
      k,
      tx: w / 2 - ((minX + maxX) / 2) * k,
      ty: h / 2 - ((minY + maxY) / 2) * k,
    };
    needsDraw.current = true;
  }, []);

  // ---------- drawing ----------
  const draw = useCallback(() => {
    const cv = canvasRef.current;
    const s = sim.current;
    if (!cv || !s) return;
    const ctx = cv.getContext("2d");
    if (!ctx) return;
    const dpr = window.devicePixelRatio || 1;
    const w = cv.clientWidth;
    const h = cv.clientHeight;
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) {
      cv.width = Math.round(w * dpr);
      cv.height = Math.round(h * dpr);
    }
    const { k, tx, ty } = tRef.current;
    const { selectedId: selId, focusRole: focus, visibleEdges: ve, filters: flt } = stateRef.current;
    const selIdx = selId ? index.get(selId) ?? -1 : -1;
    const hovIdx = hoverRef.current;
    const { px, py } = s;

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    ctx.setTransform(dpr * k, 0, 0, dpr * k, dpr * tx, dpr * ty);

    const showMeta = flt.CONTEXT;
    const nodeVisible = (i: number) => (nodes[i].type === "sign" ? true : showMeta);
    const nodeDim = (i: number): boolean => {
      if (!focus) return false;
      const n = nodes[i];
      if (n.type !== "sign") return true;
      return (n.role ?? "UNRESOLVED") !== focus;
    };

    // edges
    ctx.lineCap = "round";
    for (const e of ve) {
      if (!nodeVisible(e.a) || !nodeVisible(e.b)) continue;
      const touchesSel = selIdx >= 0 && (e.a === selIdx || e.b === selIdx);
      let alpha = 0.05 + 0.4 * e.wn;
      let color = "#8a8272";
      if (selIdx >= 0) alpha *= touchesSel ? 1 : 0.3;
      if (touchesSel) {
        color = "#F5EDD8";
        alpha = Math.max(alpha, 0.55);
      }
      if (focus && !(!nodeDim(e.a) || !nodeDim(e.b))) alpha *= 0.25;
      ctx.globalAlpha = Math.min(alpha, 0.9);
      ctx.strokeStyle = color;
      ctx.lineWidth = (touchesSel ? 1.4 : 0.8) / k;
      ctx.beginPath();
      ctx.moveTo(px[e.a], py[e.a]);
      ctx.lineTo(px[e.b], py[e.b]);
      ctx.stroke();
    }

    // nodes
    for (let i = 0; i < nodes.length; i++) {
      if (!nodeVisible(i)) continue;
      const n = nodes[i];
      const meta = n.type !== "sign";
      const r = meta ? 5.5 : 2.4 + 10 * Math.sqrt(n.freq / maxFreq);
      const dim = nodeDim(i);
      ctx.globalAlpha = dim ? 0.16 : n.role === "UNRESOLVED" || (!meta && !n.role) ? 0.75 : 0.95;
      const col = roleColor(n);
      ctx.beginPath();
      if (meta) {
        // hollow diamond
        ctx.moveTo(px[i], py[i] - r);
        ctx.lineTo(px[i] + r, py[i]);
        ctx.lineTo(px[i], py[i] + r);
        ctx.lineTo(px[i] - r, py[i]);
        ctx.closePath();
        ctx.strokeStyle = col;
        ctx.lineWidth = 1.2 / k;
        ctx.stroke();
      } else if (n.role === "LINK") {
        // triangle (shape channel: green vs aqua/blue backup)
        ctx.moveTo(px[i], py[i] - r * 1.25);
        ctx.lineTo(px[i] + r * 1.1, py[i] + r * 0.85);
        ctx.lineTo(px[i] - r * 1.1, py[i] + r * 0.85);
        ctx.closePath();
        ctx.fillStyle = col;
        ctx.fill();
      } else if (n.role === "BLOCK-PART") {
        // square (shape channel: violet vs blue backup)
        ctx.rect(px[i] - r, py[i] - r, r * 2, r * 2);
        ctx.fillStyle = col;
        ctx.fill();
      } else {
        ctx.arc(px[i], py[i], r, 0, Math.PI * 2);
        ctx.fillStyle = col;
        ctx.fill();
      }
      if (i === selIdx || i === hovIdx) {
        ctx.globalAlpha = 1;
        ctx.beginPath();
        ctx.arc(px[i], py[i], r + 2.5 / k + (meta ? 2 : 0), 0, Math.PI * 2);
        ctx.strokeStyle = i === selIdx ? "#F5EDD8" : "#D8CDB2";
        ctx.lineWidth = 1.6 / k;
        ctx.stroke();
      }
    }

    // labels: high-frequency signs + selected + its neighbors + visible meta nodes
    const selNbr = new Set<number>();
    if (selIdx >= 0) {
      for (const e of ve) {
        if (e.a === selIdx) selNbr.add(e.b);
        if (e.b === selIdx) selNbr.add(e.a);
      }
    }
    ctx.textAlign = "center";
    for (let i = 0; i < nodes.length; i++) {
      if (!nodeVisible(i)) continue;
      const n = nodes[i];
      const meta = n.type !== "sign";
      const important = n.freq >= 180 || i === selIdx || i === hovIdx || selNbr.has(i) || meta;
      if (!important) continue;
      if (focus && nodeDim(i) && i !== selIdx) continue;
      const r = meta ? 6 : 2.4 + 10 * Math.sqrt(n.freq / maxFreq);
      const fs = Math.max(9 / k, meta ? 3.2 : 2.8);
      ctx.font = `${fs}px system-ui, sans-serif`;
      const text = n.label.length > 16 ? n.label.slice(0, 15) + "…" : n.label;
      ctx.globalAlpha = 0.9;
      ctx.fillStyle = "#12100D";
      ctx.fillText(text, px[i] + 0.8 / k, py[i] - r - 3 / k + 0.8 / k);
      ctx.fillStyle = i === selIdx ? "#F5EDD8" : meta ? "#A89F8C" : "#D8CDB2";
      ctx.fillText(text, px[i], py[i] - r - 3 / k);
    }
    ctx.globalAlpha = 1;
  }, [nodes, index, maxFreq]);

  // ---------- animation loop ----------
  useEffect(() => {
    seedSim();
    fitView();
    let raf = 0;
    const loop = () => {
      const s = sim.current;
      if (s && s.tick < TICKS) {
        // ~4 physics ticks per frame => settles in ~1s
        for (let i = 0; i < 4 && stepSim(); i++) {
          /* advance */
        }
        if (s.tick >= TICKS) {
          setSettled(true);
          if (!userTouchedView.current) fitView();
        }
        needsDraw.current = true;
      }
      if (needsDraw.current) {
        needsDraw.current = false;
        draw();
      }
      raf = requestAnimationFrame(loop);
    };
    raf = requestAnimationFrame(loop);
    const onResize = () => {
      if (!userTouchedView.current) fitView();
      needsDraw.current = true;
    };
    window.addEventListener("resize", onResize);
    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("resize", onResize);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // redraw on state change
  useEffect(() => {
    needsDraw.current = true;
  }, [filters, selectedId, focusRole]);

  // ---------- interaction ----------
  const hitTest = useCallback(
    (sx: number, sy: number): number => {
      const s = sim.current;
      if (!s) return -1;
      const { k, tx, ty } = tRef.current;
      const wx = (sx - tx) / k;
      const wy = (sy - ty) / k;
      const showMeta = stateRef.current.filters.CONTEXT;
      let best = -1;
      let bestD = Infinity;
      for (let i = 0; i < nodes.length; i++) {
        if (nodes[i].type !== "sign" && !showMeta) continue;
        const r = nodes[i].type !== "sign" ? 6 : 2.4 + 10 * Math.sqrt(nodes[i].freq / maxFreq);
        const dx = s.px[i] - wx;
        const dy = s.py[i] - wy;
        const d = Math.sqrt(dx * dx + dy * dy);
        if (d < Math.max(r + 3, 7 / k) && d < bestD) {
          bestD = d;
          best = i;
        }
      }
      return best;
    },
    [nodes, maxFreq]
  );

  useEffect(() => {
    const cv = canvasRef.current;
    if (!cv) return;
    let down = false;
    let moved = false;
    let lastX = 0;
    let lastY = 0;

    const pos = (ev: PointerEvent | WheelEvent) => {
      const rect = cv.getBoundingClientRect();
      return { x: ev.clientX - rect.left, y: ev.clientY - rect.top };
    };

    const onDown = (ev: PointerEvent) => {
      down = true;
      moved = false;
      const p = pos(ev);
      lastX = p.x;
      lastY = p.y;
      cv.setPointerCapture(ev.pointerId);
    };
    const onMove = (ev: PointerEvent) => {
      const p = pos(ev);
      if (down) {
        const dx = p.x - lastX;
        const dy = p.y - lastY;
        if (Math.abs(dx) + Math.abs(dy) > 3) moved = true;
        if (moved) {
          userTouchedView.current = true;
          tRef.current.tx += dx;
          tRef.current.ty += dy;
          lastX = p.x;
          lastY = p.y;
          needsDraw.current = true;
        }
      } else {
        const i = hitTest(p.x, p.y);
        if (i !== hoverRef.current) {
          hoverRef.current = i;
          needsDraw.current = true;
        }
        cv.style.cursor = i >= 0 ? "pointer" : "grab";
        if (i >= 0) {
          const n = nodes[i];
          const role = n.type === "sign" ? `${n.role ?? "UNRESOLVED"}${n.prob !== undefined ? ` (p ${n.prob.toFixed(2)})` : ""}` : n.type.toUpperCase();
          setHoverInfo({ x: p.x, y: p.y, text: `${n.id}${n.label !== n.id ? ` · ${n.label}` : ""} — ${role}` });
        } else setHoverInfo(null);
      }
    };
    const onUp = (ev: PointerEvent) => {
      if (down && !moved) {
        const p = pos(ev);
        const i = hitTest(p.x, p.y);
        setSelectedId(i >= 0 ? nodes[i].id : null);
      }
      down = false;
    };
    const onWheel = (ev: WheelEvent) => {
      ev.preventDefault();
      userTouchedView.current = true;
      const p = pos(ev);
      const t = tRef.current;
      const factor = Math.exp(-ev.deltaY * 0.0012);
      const nk = Math.min(Math.max(t.k * factor, 0.15), 6);
      // zoom about cursor
      t.tx = p.x - ((p.x - t.tx) / t.k) * nk;
      t.ty = p.y - ((p.y - t.ty) / t.k) * nk;
      t.k = nk;
      needsDraw.current = true;
    };
    const onLeave = () => {
      hoverRef.current = -1;
      setHoverInfo(null);
      needsDraw.current = true;
    };

    cv.addEventListener("pointerdown", onDown);
    cv.addEventListener("pointermove", onMove);
    cv.addEventListener("pointerup", onUp);
    cv.addEventListener("pointerleave", onLeave);
    cv.addEventListener("wheel", onWheel, { passive: false });
    return () => {
      cv.removeEventListener("pointerdown", onDown);
      cv.removeEventListener("pointermove", onMove);
      cv.removeEventListener("pointerup", onUp);
      cv.removeEventListener("pointerleave", onLeave);
      cv.removeEventListener("wheel", onWheel);
    };
  }, [hitTest, nodes]);

  const centerOn = useCallback(
    (id: string) => {
      const i = index.get(id);
      const s = sim.current;
      const cv = canvasRef.current;
      if (i === undefined || !s || !cv) return;
      const t = tRef.current;
      t.tx = cv.clientWidth / 2 - s.px[i] * t.k;
      t.ty = cv.clientHeight / 2 - s.py[i] * t.k;
      userTouchedView.current = true;
      needsDraw.current = true;
    },
    [index]
  );

  const suggestions = useMemo(() => {
    const q = query.trim().toUpperCase();
    if (q.length < 2) return [];
    return nodes
      .filter((n) => n.id.toUpperCase().includes(q) || n.label.toUpperCase().includes(q))
      .sort((a, b) => b.freq - a.freq)
      .slice(0, 6);
  }, [query, nodes]);

  const reheat = () => {
    setSettled(false);
    userTouchedView.current = false;
    seedSim();
    fitView();
  };

  const selected = selectedId != null && index.has(selectedId) ? nodes[index.get(selectedId)!] : null;
  const selectedNeighbors = useMemo(
    () => (selected ? neighborsOf(selected.id).slice(0, 8) : []),
    [selected, neighborsOf]
  );

  const nEdgesOn = visibleEdges.length;

  return (
    <div>
      {/* controls: edge-type filters + search, one row above the chart */}
      <div className="flex flex-wrap items-center gap-x-5 gap-y-2 mb-3">
        {EDGE_GROUPS.map((g) => (
          <label key={g.key} className="flex items-center gap-1.5 text-xs text-parchment-dim cursor-pointer select-none" title={g.hint}>
            <input
              type="checkbox"
              checked={filters[g.key]}
              onChange={() => setFilters((f) => ({ ...f, [g.key]: !f[g.key] }))}
              className="accent-[#C05A44] w-3.5 h-3.5"
            />
            <span className="font-mono">{g.label}</span>
            <span className="text-parchment-faint">({edges.filter((e) => e.group === g.key).length})</span>
          </label>
        ))}
        <div className="relative ml-auto">
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="find a sign… (G740, FISH)"
            className="bg-ink-800 border border-ink-600 rounded px-2.5 py-1.5 text-xs text-parchment placeholder:text-parchment-faint w-52 focus:outline-none focus:border-terracotta/60"
          />
          {suggestions.length > 0 && (
            <div className="absolute right-0 top-full mt-1 z-20 w-64 rounded border border-ink-600 bg-ink-900 shadow-xl">
              {suggestions.map((n) => (
                <button
                  key={n.id}
                  className="w-full text-left px-2.5 py-1.5 text-xs text-parchment-dim hover:bg-ink-700 flex justify-between gap-2"
                  onClick={() => {
                    setSelectedId(n.id);
                    centerOn(n.id);
                    setQuery("");
                  }}
                >
                  <span>
                    <span className="font-mono text-oxide-soft">{n.id}</span>
                    {n.label !== n.id && <span className="ml-1.5">{n.label}</span>}
                  </span>
                  <span className="text-parchment-faint">{n.role ?? n.type}</span>
                </button>
              ))}
            </div>
          )}
        </div>
        <button onClick={reheat} className="text-xs px-2.5 py-1.5 rounded border border-ink-500 text-parchment-dim hover:bg-ink-700" title="re-seed and re-run the 220-tick layout">
          re-run layout
        </button>
        <button onClick={() => { userTouchedView.current = false; fitView(); }} className="text-xs px-2.5 py-1.5 rounded border border-ink-500 text-parchment-dim hover:bg-ink-700">
          fit view
        </button>
      </div>

      <div className="grid lg:grid-cols-[1fr,20rem] gap-4">
        {/* canvas */}
        <div ref={wrapRef} className="relative rounded border border-ink-600 bg-ink-800/40 overflow-hidden">
          <canvas ref={canvasRef} className="w-full h-[34rem] block touch-none" style={{ cursor: "grab" }} />
          {hoverInfo && (
            <div
              className="pointer-events-none absolute z-10 rounded border border-ink-500 bg-ink-900/95 px-2 py-1 text-[0.7rem] text-parchment whitespace-nowrap"
              style={{ left: Math.min(hoverInfo.x + 12, (wrapRef.current?.clientWidth ?? 400) - 220), top: hoverInfo.y + 12 }}
            >
              {hoverInfo.text}
            </div>
          )}
          <div className="absolute bottom-2 left-2 text-[0.62rem] text-parchment-faint bg-ink-900/70 rounded px-1.5 py-0.5">
            {nEdgesOn.toLocaleString()} edges shown · drag to pan · scroll to zoom · click a node
            {!settled && " · settling…"}
          </div>
          {/* legend: role -> color; click = focus */}
          <div className="absolute top-2 left-2 rounded border border-ink-600/80 bg-ink-900/85 p-2 space-y-1">
            {Object.entries(ROLE_COLOR).map(([role, col]) => (
              <button
                key={role}
                onClick={() => setFocusRole((f) => (f === role ? null : role))}
                className={`flex items-center gap-1.5 text-[0.65rem] w-full text-left rounded px-1 py-0.5 ${
                  focusRole === role ? "bg-terracotta/25 text-parchment" : focusRole ? "opacity-40 text-parchment-dim" : "text-parchment-dim"
                } hover:opacity-100`}
                title={`click to ${focusRole === role ? "clear" : "isolate"} ${role}`}
              >
                {role === "LINK" ? (
                  <span style={{ width: 0, height: 0, borderLeft: "5px solid transparent", borderRight: "5px solid transparent", borderBottom: `9px solid ${col}` }} />
                ) : role === "BLOCK-PART" ? (
                  <span className="inline-block w-2.5 h-2.5" style={{ background: col }} />
                ) : (
                  <span className="inline-block w-2.5 h-2.5 rounded-full" style={{ background: col }} />
                )}
                <span className="font-mono">{role}</span>
                <span className="text-parchment-faint ml-auto">{roleCounts[role] ?? 0}</span>
              </button>
            ))}
            <div className="flex items-center gap-1.5 text-[0.65rem] text-parchment-faint px-1 pt-0.5 border-t border-ink-700">
              <span className="inline-block w-2.5 h-2.5 rotate-45 border" style={{ borderColor: META_COLOR }} />
              <span>context node (site · object · intent · class · block)</span>
            </div>
          </div>
        </div>

        {/* side panel */}
        <aside className="rounded border border-ink-600 bg-ink-800/40 p-4 h-[34rem] overflow-y-auto">
          {selected ? (
            <div>
              <div className="flex items-start gap-3 mb-3">
                {selected.type === "sign" && (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img
                    src={`/signs/${selected.id}.png`}
                    alt={selected.id}
                    width={44}
                    height={44}
                    className="rounded bg-white shrink-0"
                    onError={(e) => {
                      (e.currentTarget as HTMLImageElement).style.display = "none";
                    }}
                  />
                )}
                <div>
                  <p className="font-mono text-sm text-oxide-soft">{selected.id}</p>
                  <p className="font-display text-lg text-parchment leading-tight">
                    {selected.label !== selected.id ? selected.label : selected.type === "sign" ? "no gloss" : selected.label}
                  </p>
                </div>
              </div>

              {selected.type === "sign" ? (
                <>
                  <div className="flex flex-wrap gap-1.5 mb-3">
                    <span
                      className="rounded border px-1.5 py-0.5 text-[0.65rem] font-mono"
                      style={{ borderColor: roleColor(selected), color: selected.role === "UNRESOLVED" || !selected.role ? "#A89F8C" : roleColor(selected) }}
                    >
                      {selected.role ?? "UNRESOLVED"}
                    </span>
                    <span className="rounded border border-ink-500 px-1.5 py-0.5 text-[0.65rem] text-parchment-dim">grade {selected.grade}</span>
                    {selected.seed && <span className="rounded border border-oxide/50 bg-oxide/10 px-1.5 py-0.5 text-[0.65rem] text-oxide-soft">seed</span>}
                    {selected.graph_inferred && (
                      <span className="rounded border border-terracotta/50 bg-terracotta/10 px-1.5 py-0.5 text-[0.65rem] text-terracotta-soft">graph-inferred</span>
                    )}
                  </div>

                  {selected.prob !== undefined && (
                    <div className="mb-3">
                      <p className="text-[0.62rem] uppercase tracking-[0.15em] text-parchment-faint mb-1">role probability</p>
                      <div className="flex items-center gap-2">
                        <div className="h-1.5 flex-1 rounded-full bg-ink-700 overflow-hidden">
                          <div className="h-full rounded-full" style={{ width: `${Math.round(selected.prob * 100)}%`, background: roleColor(selected) }} />
                        </div>
                        <span className="font-mono text-xs tabular-nums text-parchment-dim">{selected.prob.toFixed(3)}</span>
                      </div>
                    </div>
                  )}

                  {selected.gloss && (
                    <div className="mb-3">
                      <p className="text-[0.62rem] uppercase tracking-[0.15em] text-parchment-faint mb-1">catalog reading{selected.conf ? ` · conf ${selected.conf}` : ""}</p>
                      <p className="text-xs text-parchment-dim leading-relaxed">{selected.gloss}</p>
                    </div>
                  )}

                  <dl className="grid grid-cols-2 gap-x-3 gap-y-1.5 text-xs mb-4">
                    <dt className="text-parchment-faint">frequency</dt>
                    <dd className="font-mono tabular-nums text-parchment-dim text-right">{selected.freq}</dd>
                    <dt className="text-parchment-faint">community</dt>
                    <dd className="font-mono tabular-nums text-parchment-dim text-right">{selected.community >= 0 ? selected.community : "—"}</dd>
                    {selected.pos_profile && (
                      <>
                        <dt className="text-parchment-faint">position profile</dt>
                        <dd className="font-mono text-parchment-dim text-right">{selected.pos_profile}</dd>
                      </>
                    )}
                  </dl>
                </>
              ) : (
                <p className="text-xs text-parchment-dim mb-4">
                  Context node ({selected.type}). Turn on the <span className="font-mono">context</span> edge filter to see its attachments in the graph.
                </p>
              )}

              <p className="text-[0.62rem] uppercase tracking-[0.15em] text-parchment-faint mb-1.5">top neighbors</p>
              <ul className="space-y-1">
                {selectedNeighbors.map((nb, i) => (
                  <li key={`${nb.other.id}-${nb.type}-${i}`}>
                    <button
                      onClick={() => {
                        setSelectedId(nb.other.id);
                        centerOn(nb.other.id);
                      }}
                      className="w-full flex items-center gap-2 rounded px-1.5 py-1 text-left hover:bg-ink-700"
                    >
                      <span className="inline-block w-2 h-2 rounded-full shrink-0" style={{ background: roleColor(nb.other) }} />
                      <span className="font-mono text-[0.7rem] text-oxide-soft shrink-0">{nb.other.id}</span>
                      <span className="text-[0.7rem] text-parchment-dim truncate">{nb.other.label !== nb.other.id ? nb.other.label : ""}</span>
                      <span className="ml-auto font-mono text-[0.6rem] text-parchment-faint shrink-0">
                        {nb.type} · {nb.w.toFixed(2)}
                      </span>
                    </button>
                  </li>
                ))}
                {selectedNeighbors.length === 0 && <li className="text-xs text-parchment-faint">no edges in the compiled graph</li>}
              </ul>
            </div>
          ) : (
            <div className="h-full flex items-center justify-center text-center">
              <p className="text-sm text-parchment-faint max-w-[14rem]">
                Click a node to inspect its gloss, role probability, grade and neighbors. Use the legend to isolate a role.
              </p>
            </div>
          )}
        </aside>
      </div>
    </div>
  );
}
