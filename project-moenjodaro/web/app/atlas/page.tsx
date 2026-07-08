import fs from "node:fs";
import path from "node:path";
import type { Metadata } from "next";
import PageHeader from "@/components/PageHeader";
import AtlasBrowser from "./AtlasBrowser";

export const metadata: Metadata = {
  title: "Sign Atlas — Project Moenjodaro",
  description:
    "Every font-attested Harappan sign with its glyph image, corpus frequency, functional gloss, and decipherment status.",
};

export type AtlasRecord = {
  sign: string;
  freq: number;
  gloss: string;
  assumption: string;
  confidence: number;
  status: "READ" | "PARTIAL" | "UNDECIPHERED";
  shape: string;
};

export default function AtlasPage() {
  const raw = fs.readFileSync(
    path.join(process.cwd(), "public", "data", "atlas.json"),
    "utf8"
  );
  const records: AtlasRecord[] = JSON.parse(raw);
  const counts = {
    total: records.length,
    read: records.filter((r) => r.status === "READ").length,
    partial: records.filter((r) => r.status === "PARTIAL").length,
    und: records.filter((r) => r.status === "UNDECIPHERED").length,
  };

  return (
    <main className="mx-auto max-w-content px-4 md:px-8 py-10">
      <PageHeader
        eyebrow="Complete inventory"
        title="Sign Atlas"
        lede={`All ${counts.total} font-attested signs with glyph images: ${counts.read} READ (functional gloss, conf ≥45), ${counts.partial} PARTIAL (weak or slot-induced gloss), ${counts.und} UNDECIPHERED. Glosses are EXPERIMENTAL-tier functional readings under the assumption manifest A1–A13 — never phonetic values. The undeciphered tail covers ~11% of corpus tokens.`}
      />
      <AtlasBrowser records={records} />
    </main>
  );
}
