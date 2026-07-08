"use client";

import { useMemo, useState } from "react";
import type { DecipheredText, GroupMeta, TokenRow } from "./page";

const TIER_CHIP: Record<string, string> = {
  CONFIRMED: "bg-emerald-900/50 text-emerald-300 border-emerald-700/50",
  SUPPORTED: "bg-amber-900/50 text-amber-300 border-amber-700/50",
  HYPOTHETICAL: "bg-violet-900/50 text-violet-300 border-violet-700/50",
  UNREAD: "bg-red-900/40 text-red-300 border-red-800/50",
};

function TokenCard({ t }: { t: TokenRow }) {
  return (
    <div className="flex flex-col items-center gap-1 min-w-[72px]">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={`/signs/${t.sign}.png`} alt={t.sign} width={52} height={52} className="rounded bg-white" loading="lazy" />
      <span className="font-mono text-[0.6rem] text-oxide">{t.sign}</span>
      <span className="text-[0.7rem] text-parchment text-center leading-tight max-w-[90px]">{t.gloss}</span>
      <span className={`rounded border px-1 py-px text-[0.55rem] tracking-wide ${TIER_CHIP[t.tier]}`}>
        {t.tier === "HYPOTHETICAL" ? "HYP" : t.tier === "SUPPORTED" ? "SUPP" : t.tier === "CONFIRMED" ? "CONF" : "UNRD"}
      </span>
    </div>
  );
}

function TextCard({ t }: { t: DecipheredText }) {
  return (
    <div className="rounded-lg border border-ink-600 bg-ink-800/40 p-5">
      <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1 mb-4">
        <span className="font-display text-lg text-parchment">{t.id}</span>
        <span className="text-xs text-parchment-faint">
          {t.site || "unprovenanced"} · {t.motif || "no motif"} · {t.object} · {t.length} signs
        </span>
        <span className={`ml-auto rounded border px-2 py-0.5 text-[0.6rem] ${TIER_CHIP[t.text_tier] ?? ""}`}>
          weakest token: {t.text_tier}
        </span>
      </div>
      <div className="grid gap-5 md:grid-cols-[220px_1fr]">
        <div>
          {t.image ? (
            /* eslint-disable-next-line @next/next/no-img-element */
            <img src={t.image} alt={`Artifact ${t.id}`} className="rounded border border-ink-600 w-full bg-white" loading="lazy" />
          ) : (
            <div className="rounded border border-dashed border-ink-600 h-28 flex items-center justify-center text-xs text-parchment-faint">
              no photograph in corpus
            </div>
          )}
          <p className="mt-2 text-[0.65rem] text-parchment-faint">
            Photo: CISI plate via indusscript.net rehost. Signs shown in reading order (right-to-left on the artifact).
          </p>
        </div>
        <div>
          <div className="flex flex-wrap gap-3 pb-4 border-b border-ink-700/60">
            {t.tokens.map((tok, i) => (
              <TokenCard key={i} t={tok} />
            ))}
          </div>
          <div className="pt-4 space-y-2 text-sm">
            {t.translation_operator ? (
              <>
                <p><span className="text-oxide text-xs uppercase tracking-wider mr-2">Operator voice</span><span className="text-parchment">{t.translation_operator}</span></p>
                <p><span className="text-terracotta-soft text-xs uppercase tracking-wider mr-2">Suffix voice</span><span className="text-parchment-dim">{t.translation_suffix}</span></p>
              </>
            ) : (
              <p><span className="text-oxide text-xs uppercase tracking-wider mr-2">Functional reading</span><span className="text-parchment">{t.reading_auto}</span></p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default function DecipheredBrowser({ groups, texts }: { groups: GroupMeta[]; texts: DecipheredText[] }) {
  const [active, setActive] = useState<string>("ALL");
  const shown = useMemo(
    () => texts.filter((t) => active === "ALL" || t.group === active),
    [texts, active]
  );
  const byGroup = useMemo(() => {
    const m = new Map<string, DecipheredText[]>();
    for (const t of shown) {
      m.set(t.group, [...(m.get(t.group) ?? []), t]);
    }
    return m;
  }, [shown]);

  return (
    <div>
      <div className="flex flex-wrap gap-2 mb-10">
        <button onClick={() => setActive("ALL")}
          className={`px-3 py-1.5 rounded border text-xs ${active === "ALL" ? "bg-terracotta/30 border-terracotta/60 text-parchment" : "border-ink-600 text-parchment-faint hover:text-parchment"}`}>
          All families ({texts.length})
        </button>
        {groups.map((g) => {
          const n = texts.filter((t) => t.group === g.id).length;
          if (!n) return null;
          return (
            <button key={g.id} onClick={() => setActive(g.id)}
              className={`px-3 py-1.5 rounded border text-xs ${active === g.id ? "bg-terracotta/30 border-terracotta/60 text-parchment" : "border-ink-600 text-parchment-faint hover:text-parchment"}`}>
              {g.title} ({n})
            </button>
          );
        })}
      </div>
      {groups.map((g) => {
        const list = byGroup.get(g.id);
        if (!list?.length) return null;
        return (
          <section key={g.id} className="mb-14">
            <h2 className="font-display text-2xl text-parchment mb-1">{g.title}</h2>
            <p className="text-sm text-parchment-dim max-w-3xl mb-1">{g.description}</p>
            <p className="text-xs text-parchment-faint mb-6">Evidence status: {g.evidence_status}</p>
            <div className="space-y-6">
              {list.map((t) => (
                <TextCard key={t.id} t={t} />
              ))}
            </div>
          </section>
        );
      })}
    </div>
  );
}
