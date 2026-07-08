const STYLES: Record<string, string> = {
  VERIFIED: "bg-emerald-950/70 text-emerald-300 border-emerald-700/60",
  SUPPORTED: "bg-amber-950/70 text-amber-300 border-amber-700/60",
  HYPOTHESIS: "bg-slate-800/70 text-slate-300 border-slate-600/60",
  EXPERIMENTAL: "bg-violet-950/70 text-violet-300 border-violet-700/60",
  REPLICATION: "bg-emerald-950/70 text-emerald-300 border-emerald-700/60",
  UNREAD: "bg-ink-800 text-parchment-faint border-ink-600",
};

export type Tier =
  | "VERIFIED"
  | "SUPPORTED"
  | "HYPOTHESIS"
  | "EXPERIMENTAL"
  | "REPLICATION"
  | "UNREAD";

export default function TierBadge({
  tier,
  size = "md",
  label,
}: {
  tier: Tier | string;
  size?: "sm" | "md";
  label?: string;
}) {
  const style = STYLES[tier] ?? STYLES.UNREAD;
  const sizeCls =
    size === "sm"
      ? "text-[0.6rem] px-1.5 py-0.5 tracking-wider"
      : "text-[0.65rem] px-2 py-0.5 tracking-widest";
  return (
    <span
      className={`inline-flex items-center rounded-full border font-body font-semibold uppercase whitespace-nowrap ${sizeCls} ${style}`}
    >
      {label ?? tier}
    </span>
  );
}
