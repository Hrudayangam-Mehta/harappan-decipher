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
  status: "READ" | "PARTIAL" | "EXTRAPOLATED" | "FAMILY-ONLY" | "UNDECIPHERED";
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
    ext: records.filter((r) => r.status === "EXTRAPOLATED").length,
    fam: records.filter((r) => r.status === "FAMILY-ONLY").length,
    und: records.filter((r) => r.status === "UNDECIPHERED").length,
  };

  return (
    <main className="mx-auto max-w-content px-4 md:px-8 py-10">
      <PageHeader
        eyebrow="Complete inventory"
        title="Sign Atlas"
        lede={`All ${counts.total} font-attested signs with glyph images: ${counts.read} READ (functional gloss, conf ≥45), ${counts.partial} PARTIAL (weak/slot-induced), ${counts.ext} EXTRAPOLATED (A15: family × behavioral-role gloss, hypothesis tier), ${counts.fam} FAMILY-ONLY (rare signs, shape family only)${counts.und ? `, ${counts.und} UNDECIPHERED` : ""}. With the A15 layer, 99.8% of corpus tokens carry a functional gloss — every gloss a falsifiable positional prediction, never a phonetic value (manifest A1–A15).`}
      />
      <AtlasBrowser records={records} />
    </main>
  );
}
