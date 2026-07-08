import fs from "node:fs";
import path from "node:path";
import type { Metadata } from "next";
import PageHeader from "@/components/PageHeader";
import DecipheredBrowser from "./DecipheredBrowser";

export const metadata: Metadata = {
  title: "Texts Deciphered — Project Moenjodaro",
  description:
    "Complete functional readings of Harappan inscriptions: seal image, symbol-by-symbol translation, sentence meaning, grouped by template family.",
};

export type TokenRow = {
  sign: string;
  gloss: string;
  assumption: string;
  conf: number;
  tier: "CONFIRMED" | "SUPPORTED" | "HYPOTHETICAL" | "UNREAD";
};
export type DecipheredText = {
  id: string;
  site: string;
  motif: string;
  object: string;
  group: string;
  pinned: boolean;
  image: string;
  sequence: string[];
  tokens: TokenRow[];
  text_tier: string;
  reading_auto: string;
  translation_operator: string;
  translation_suffix: string;
  length: number;
};
export type GroupMeta = {
  id: string;
  title: string;
  description: string;
  evidence_status: string;
};

export default function DecipheredPage() {
  const raw = fs.readFileSync(
    path.join(process.cwd(), "public", "data", "deciphered_texts.json"),
    "utf8"
  );
  const data: { groups: GroupMeta[]; texts: DecipheredText[] } = JSON.parse(raw);

  return (
    <main className="mx-auto max-w-content px-4 md:px-8 py-10">
      <PageHeader
        eyebrow="Candidate readings · EXPERIMENTAL tier"
        title="Texts Deciphered"
        lede="Complete functional readings: the artifact photograph, a symbol-by-symbol translation with per-token confidence tier, and the sentence meaning in both admissible voices (transaction-operator and bound-suffix — our concord test found the terminals behave partly as suffixes). Texts are grouped by shared template family; within a family the same frame recurs with variable slots. Nothing here is a phonetic decipherment; tiers state exactly what each word stands on."
      />
      <div className="mb-8 flex flex-wrap gap-3 text-xs">
        <span className="rounded border border-emerald-700/50 bg-emerald-900/40 text-emerald-300 px-2 py-1">CONFIRMED — held-out-verified structure (conf ≥70)</span>
        <span className="rounded border border-amber-700/50 bg-amber-900/40 text-amber-300 px-2 py-1">SUPPORTED — significant, untested semantics (50–69)</span>
        <span className="rounded border border-violet-700/50 bg-violet-900/40 text-violet-300 px-2 py-1">HYPOTHETICAL — weak/slot-induced (≤49)</span>
        <span className="rounded border border-red-800/50 bg-red-900/30 text-red-300 px-2 py-1">UNREAD</span>
      </div>
      <DecipheredBrowser groups={data.groups} texts={data.texts} />
    </main>
  );
}
