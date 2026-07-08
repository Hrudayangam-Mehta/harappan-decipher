export default function PageHeader({
  eyebrow,
  title,
  lede,
}: {
  eyebrow: string;
  title: string;
  lede?: string;
}) {
  return (
    <div className="pt-16 pb-10 md:pt-20 md:pb-14 border-b border-ink-600/60 mb-12">
      <p className="text-xs uppercase tracking-[0.3em] text-terracotta-soft mb-4">{eyebrow}</p>
      <h1 className="font-display text-4xl md:text-5xl font-semibold tracking-tight text-parchment max-w-3xl">
        {title}
      </h1>
      {lede && (
        <p className="mt-5 text-base md:text-lg text-parchment-dim leading-relaxed max-w-3xl">
          {lede}
        </p>
      )}
    </div>
  );
}
