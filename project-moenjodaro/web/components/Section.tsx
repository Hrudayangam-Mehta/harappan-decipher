import { ReactNode } from "react";

export default function Section({
  kicker,
  title,
  children,
  id,
}: {
  kicker?: string;
  title: string;
  children: ReactNode;
  id?: string;
}) {
  return (
    <section id={id} className="mb-16 scroll-mt-24">
      {kicker && (
        <p className="text-[0.65rem] uppercase tracking-[0.25em] text-oxide-soft mb-2">{kicker}</p>
      )}
      <h2 className="font-display text-2xl md:text-3xl font-semibold tracking-tight text-parchment mb-6">
        {title}
      </h2>
      {children}
    </section>
  );
}
