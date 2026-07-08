import type { Metadata } from "next";
import PageHeader from "@/components/PageHeader";
import SignBrowser, { SignRecord } from "./SignBrowser";
import signsData from "@/public/data/signs.json";

export const metadata: Metadata = {
  title: "Sign browser",
  description:
    "Top-100 Harappan signs: frequency, position profiles, functional readings, and confidence tiers.",
};

export default function SignsPage() {
  const signs = (signsData as SignRecord[]).slice(0, 100);
  return (
    <>
      <PageHeader
        eyebrow="651 sign types · 337 position-tested · reading order corrected"
        title="Sign browser"
        lede="The 100 most frequent signs of the working corpus. Position profiles come from chi-squared tests against corpus marginals (BH-FDR 5%) in reading order; shapes from direct vision reading of the 698-glyph font atlas; functional readings from the sign function catalog. Phonetic values are deliberately assigned nowhere — no internal evidence compels them."
      />
      <div className="mb-6 card px-5 py-4 text-sm text-parchment-dim leading-relaxed">
        <span className="font-semibold text-parchment">How to read this table.</span>{" "}
        The position bar shows where a sign sits within texts (reading order):{" "}
        <span className="text-oxide-bright">initial</span> ·{" "}
        <span className="text-parchment">medial</span> ·{" "}
        <span className="text-terracotta-soft">final</span>. The badge grades the{" "}
        <em>functional reading</em>, not the sign&apos;s existence. A{" "}
        <span className="text-emerald-300">★</span> marks signs whose positional or
        construction claim survived the one-shot held-out test. Confidence (0–100)
        is the catalog&apos;s functional-reading confidence.
      </div>
      <SignBrowser signs={signs} />
    </>
  );
}
