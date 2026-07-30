"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";

const LINKS = [
  { href: "/", label: "Overview" },
  { href: "/corpus", label: "Corpus" },
  { href: "/signs", label: "Signs" },
  { href: "/atlas", label: "Atlas" },
  { href: "/deciphered", label: "Texts Deciphered" },
  { href: "/astral", label: "Astral" },
  { href: "/simulation", label: "Simulation" },
  { href: "/network", label: "Network" },
  { href: "/novelty", label: "Novelty" },
  { href: "/visualizations", label: "Visualizations" },
  { href: "/hypotheses", label: "Hypotheses" },
  { href: "/decipherment", label: "Decipherment" },
  { href: "/experimental", label: "Experimental" },
  { href: "/methodology", label: "Methodology" },
  { href: "/about", label: "About" },
];

export default function Nav() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  return (
    <header className="sticky top-0 z-50 border-b border-ink-600/80 bg-ink-900/90 backdrop-blur">
      <div className="mx-auto max-w-content px-4 md:px-8">
        <div className="flex items-center justify-between h-16">
          <Link href="/" className="flex items-baseline gap-3 group">
            <span className="font-display text-xl md:text-2xl font-semibold tracking-tight text-parchment group-hover:text-terracotta-soft transition-colors">
              Project Moenjodaro
            </span>
            <span className="hidden sm:inline text-[0.65rem] uppercase tracking-[0.2em] text-parchment-faint">
              Harappan Script Research
            </span>
          </Link>
          <nav className="hidden lg:flex items-center gap-1">
            {LINKS.map((l) => {
              const active =
                l.href === "/" ? pathname === "/" : pathname.startsWith(l.href);
              return (
                <Link
                  key={l.href}
                  href={l.href}
                  className={`px-2.5 py-1.5 rounded text-[0.8rem] transition-colors ${
                    active
                      ? "text-parchment bg-terracotta/30 border border-terracotta/40"
                      : "text-parchment-faint hover:text-parchment hover:bg-ink-700"
                  }`}
                >
                  {l.label}
                </Link>
              );
            })}
          </nav>
          <button
            className="lg:hidden text-parchment-dim p-2"
            onClick={() => setOpen(!open)}
            aria-label="Toggle menu"
          >
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              {open ? (
                <path d="M6 6l12 12M18 6L6 18" />
              ) : (
                <path d="M4 7h16M4 12h16M4 17h16" />
              )}
            </svg>
          </button>
        </div>
        {open && (
          <nav className="lg:hidden pb-4 grid grid-cols-2 gap-1">
            {LINKS.map((l) => {
              const active =
                l.href === "/" ? pathname === "/" : pathname.startsWith(l.href);
              return (
                <Link
                  key={l.href}
                  href={l.href}
                  onClick={() => setOpen(false)}
                  className={`px-3 py-2 rounded text-sm ${
                    active
                      ? "text-parchment bg-terracotta/30"
                      : "text-parchment-faint hover:text-parchment hover:bg-ink-700"
                  }`}
                >
                  {l.label}
                </Link>
              );
            })}
          </nav>
        )}
      </div>
    </header>
  );
}
