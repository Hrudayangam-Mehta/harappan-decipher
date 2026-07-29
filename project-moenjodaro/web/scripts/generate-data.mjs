/**
 * generate-data.mjs — builds web/public/data/*.json from project-moenjodaro artifacts.
 *
 * Sources (all read-only):
 *   data/derived/sequence_stats/positional_signs.csv   (position profiles, chi2, enrichment)
 *   data/derived/annotations/gsign_visual_taxonomy.csv (vision shape taxonomy)
 *   data/derived/sequence_stats/positional_entropy.json
 *   data/derived/sequence_stats/numeral_subsystem.json
 *   data/derived/sequence_stats/heldout_validation.json
 *   data/derived/networks/communities.json
 *
 * Function readings are transcribed from reports/sign_function_catalog.md — the
 * canonical human-audited catalog. This script does not invent readings; signs not
 * covered by the catalog's detailed entries fall back to the catalog's family-level
 * readings (section 2) keyed by visual class, or to "no reading offered".
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..", ".."); // project-moenjodaro/
const OUT = path.resolve(__dirname, "..", "public", "data");
fs.mkdirSync(OUT, { recursive: true });

const read = (p) => fs.readFileSync(path.join(ROOT, p), "utf8");

// ---------- tiny CSV parser (no quoted fields in these files) ----------
function parseCsv(text) {
  const lines = text.trim().split(/\r?\n/);
  const header = lines[0].split(",");
  return lines.slice(1).map((line) => {
    const cells = line.split(",");
    const row = {};
    header.forEach((h, i) => (row[h.trim()] = (cells[i] ?? "").trim()));
    return row;
  });
}

// ---------- detailed readings from reports/sign_function_catalog.md ----------
// { reading, conf, alt, star } — star = position/construction claim VERIFIED on held-out.
const CATALOG = {
  G740: { reading: "Terminal transaction/authority operator (“received / due / issued-by”)", conf: 80, alt: "Phonetic suffix (Parpola -an / genitive of a title)", star: true },
  G002: { reading: "Numeral 2, unit-A; header multiplier after lens signs", conf: 85, alt: "Dual/plural marker", star: true },
  G400: { reading: "Working-record closing operator (tablet closer vs G740 the seal closer)", conf: 70, alt: "Syllable / suffix variant of jar", star: false },
  G220: { reading: "Countable commodity/celestial noun — a counted noun", conf: 75, alt: "mīn “fish/star” rebus → deity name (Parpola)", star: true },
  G032: { reading: "Numeral 2, unit-B (long register)", conf: 80, alt: "—", star: false },
  G240: { reading: "Second countable noun, distinct commodity cluster", conf: 70, alt: "Fish × ligature compound noun", star: false },
  G520: { reading: "Secondary terminal operator; takes numerals", conf: 60, alt: "Spear logogram; direction marker", star: true },
  G033: { reading: "Numeral 3, unit-B (long register)", conf: 80, alt: "—", star: false },
  G001: { reading: "Numeral 1, unit-A (short register)", conf: 80, alt: "Word-divider (rejected: too structured)", star: false },
  G031: { reading: "Numeral 1, unit-B (long register)", conf: 80, alt: "Word-divider (rejected: too structured)", star: false },
  G390: { reading: "Terminal operator class member", conf: 55, alt: "Plant noun/logogram", star: true },
  G235: { reading: "Modified fish noun #3 (“roofed fish”)", conf: 65, alt: "Parpola: mahā-mīn “great star”", star: false },
  G060: { reading: "Linker/ditto connective, or unit-C tick", conf: 40, alt: "Numeral variant; phonetic sign", star: false },
  G861: { reading: "Header: office/issuer/place marker", conf: 65, alt: "Yoni/field logogram; celestial body", star: true },
  G817: { reading: "Header: office/issuer/place marker", conf: 65, alt: "Yoni/field logogram; celestial body", star: true },
  G003: { reading: "Numeral 3, unit-A (short register)", conf: 85, alt: "—", star: false },
  G820: { reading: "Header marker, chief office/site — the top initial sign", conf: 65, alt: "Wheel/sun logogram", star: true },
  G741: { reading: "Jar-operator variant (marked transaction type)", conf: 55, alt: "Allograph of G740", star: false },
  G590: { reading: "Operator of the rake/branch suffix family", conf: 45, alt: "Standard/banner logogram", star: false },
  G176: { reading: "Connective within suffix formulas", conf: 45, alt: "Rope/bond logogram", star: false },
  G055: { reading: "Numeral 12 / dozen-register (3×4 grid)", conf: 60, alt: "Field/plot logogram", star: true },
  G798: { reading: "Higher-denomination quantity (tens?) — feeds the jar closing formula", conf: 75, alt: "Moon logogram", star: true },
  G233: { reading: "Fish-noun #4 (marked grade)", conf: 60, alt: "Phonetic modification", star: false },
  G920: { reading: "Header marker (lens-on-curve)", conf: 55, alt: "Boat logogram", star: true },
  G415: { reading: "Counted implement-noun or operator", conf: 50, alt: "Comb/loom logogram", star: false },
  G090: { reading: "Role/title classifier, terminal-adjacent", conf: 55, alt: "Verb “stand/serve”; syllable", star: true },
  G705: { reading: "Measured-container noun (“N jars-of-X”)", conf: 55, alt: "Phonetic sign", star: false },
  G100: { reading: "Animate role sign #2 (dancer figure)", conf: 50, alt: "Deity/dancer logogram", star: false },
  G407: { reading: "Terminal operator family with G390", conf: 50, alt: "—", star: true },
  G405: { reading: "Terminal operator family with G390", conf: 50, alt: "—", star: true },
  G900: { reading: "Higher denomination (ten?) — precedes terminal jar", conf: 70, alt: "Moon logogram", star: true },
  G904: { reading: "Higher denomination, doubled crescent — precedes terminal jar", conf: 70, alt: "Moon-deity logogram", star: true },
  G760: { reading: "Jar-operator variant (issuing authority?)", conf: 50, alt: "Trident emblem", star: false },
  G255: { reading: "Fixed-formula component (mass-duplicated tablet series)", conf: 45, alt: "Bird deity", star: false },
  G840: { reading: "Counted noun (grain measure?)", conf: 45, alt: "Eye-pair", star: false },
  G550: { reading: "Header marker (open bowtie)", conf: 50, alt: "Double-axe?", star: true },
  G368: { reading: "Header/affiliation flag", conf: 50, alt: "Banner logogram", star: false },
  G700: { reading: "Container-operator (terminal class)", conf: 55, alt: "—", star: true },
  G140: { reading: "Office/ceremony header (initial anthropomorph)", conf: 50, alt: "Fly-whisk servant title", star: true },
  G690: { reading: "Formula component (tablet series)", conf: 45, alt: "Placeholder/cancel mark", star: false },
  G692: { reading: "Header marker (heavy X)", conf: 45, alt: "Placeholder/cancel mark", star: true },
  G706: { reading: "Measured container #2 (takes numeral 3)", conf: 50, alt: "—", star: false },
  G151: { reading: "Dignitary/witness role sign (robed figure)", conf: 50, alt: "Deity image", star: true },
  G154: { reading: "Dignitary/witness role sign (robed figure)", conf: 50, alt: "Deity image", star: true },
  G156: { reading: "Dignitary/witness role sign (robed figure)", conf: 50, alt: "Deity image", star: false },
  G503: { reading: "Header marker (mountain/kiln?)", conf: 45, alt: "—", star: true },
  G231: { reading: "Fish grade #5 (fish + interior stroke)", conf: 55, alt: "—", star: false },
  G617: { reading: "Plot/allotment operator (3×3 grid, terminal class)", conf: 45, alt: "Field logogram", star: true },
  G615: { reading: "Plot/allotment operator family (3×3 grid)", conf: 45, alt: "Field logogram", star: false },
  G803: { reading: "Counted noun (veined leaf)", conf: 45, alt: "—", star: false },
  G806: { reading: "Counted noun (veined leaf)", conf: 45, alt: "—", star: false },
  G527: { reading: "Terminal operator class member (flag-E)", conf: 45, alt: "—", star: true },
};

// Signs the catalog flags as lexicalized [num][FISH][num] compounds (DC-1).
const FLANKED_FISH = new Set(["G222", "G226", "G232", "G234", "G236", "G241"]);

// ---------- family-level fallbacks (catalog section 2), keyed by visual class ----------
function familyReading(cls, value, freq) {
  if (!cls) return null;
  if (cls === "NUM_SHORT") return { reading: `Numeral ${value || "?"} , unit-A (short register)`.replace(" ,", ","), conf: 70 };
  if (cls === "NUM_LONG") return { reading: `Numeral ${value || "?"}, unit-B (long register)`, conf: 70 };
  if (cls === "NUM_STACKED") return { reading: `Numeral ≈${value || "?"} (stacked register)`, conf: 60 };
  if (cls === "NUM_GRID") return { reading: "Numeral 12 (dozen/grid register)", conf: 55 };
  if (cls === "NUM_DIAG") return { reading: "Numeral register variant (diagonal strokes)", conf: 45 };
  if (cls === "NUM_ENCLOSED") return { reading: "Enclosed numeral compound — decompose (DC-1)", conf: 45 };
  if (cls.startsWith("CRESCENT")) return { reading: "Higher-denomination numeral (crescent family)", conf: 55 };
  if (cls.startsWith("FISH")) {
    return { reading: "Counted commodity noun (fish family)", conf: 50 };
  }
  if (cls.startsWith("JAR")) return { reading: "Jar-operator family variant", conf: 45 };
  if (cls.startsWith("LENS") || cls.startsWith("DIAMOND")) return { reading: "Header-family satellite (lens/diamond)", conf: 45 };
  if (cls.startsWith("LEAF")) return { reading: "Counted noun (leaf family)", conf: 45 };
  if (cls.startsWith("PERSON") || cls === "ROBED_FIG" || cls === "ZIGZAG_FIG") return { reading: "Role/title sign with attribute modification (person family)", conf: 40 };
  if (cls === "U_CUP" || cls === "BOX_U") return { reading: "Container noun/operator (U-cup family)", conf: 45 };
  if (cls === "RAKE" || cls === "CLAW" || cls.startsWith("BRANCH")) return { reading: "Operator satellite (claw/rake/branch family)", conf: 40 };
  if (cls === "COMB" || cls === "COMB_X") return { reading: "Closing-operator family (comb)", conf: 45 };
  if (freq >= 10) return { reading: "Unclassified — community placement only", conf: 30 };
  return null; // rare geometric tail: no reading offered, by design
}

function tierFor(conf, star) {
  if (conf == null) return "UNREAD";
  if (conf >= 70) return "SUPPORTED";
  if (conf >= 50) return "HYPOTHESIS";
  return "EXPERIMENTAL";
}

// ---------- build signs.json ----------
const positional = parseCsv(read("data/derived/sequence_stats/positional_signs.csv"));
const taxonomy = parseCsv(read("data/derived/annotations/gsign_visual_taxonomy.csv"));
const taxoMap = new Map(taxonomy.map((r) => [r.Sign_ID, r]));

const communities = JSON.parse(read("data/derived/networks/communities.json"));
const communityOf = new Map();
communities.communities.forEach((members, idx) => {
  members.forEach((s) => communityOf.set(s, idx));
});

const signs = positional
  .map((r) => {
    const t = taxoMap.get(r.sign);
    const cls = t ? t.Visual_Class : null;
    const value = t && t.Numeral_Value_Candidate ? Number(t.Numeral_Value_Candidate) : null;
    const n = Number(r.n);
    let entry = CATALOG[r.sign] || null;
    if (!entry && FLANKED_FISH.has(r.sign)) {
      entry = { reading: "Lexicalized [num][FISH][num] compound — decompose before inference (DC-1)", conf: 45, alt: "Single compound noun", star: false };
    }
    if (!entry) {
      const fam = familyReading(cls, value, n);
      entry = fam ? { ...fam, alt: null, star: false } : { reading: null, conf: null, alt: null, star: false };
    }
    return {
      sign: r.sign,
      n,
      p_initial: Number(r.p_initial),
      p_medial: Number(r.p_medial),
      p_final: Number(r.p_final),
      final_enrichment: Number(r.final_enrichment),
      initial_enrichment: Number(r.initial_enrichment),
      bh_significant: r.bh_significant === "True",
      visual_class: cls,
      shape: t ? t.Shape_Description : null,
      numeral_value: value,
      reading: entry.reading,
      conf: entry.conf,
      alt: entry.alt || null,
      star: !!entry.star,
      tier: tierFor(entry.conf, entry.star),
      community: communityOf.has(r.sign) ? communityOf.get(r.sign) : null,
    };
  })
  .sort((a, b) => b.n - a.n)
  .slice(0, 150);

fs.writeFileSync(path.join(OUT, "signs.json"), JSON.stringify(signs, null, 1));

// ---------- copy small derived artifacts verbatim ----------
const COPIES = [
  ["data/derived/sequence_stats/positional_entropy.json", "positional_entropy.json"],
  ["data/derived/sequence_stats/numeral_subsystem.json", "numeral_subsystem.json"],
  ["data/derived/sequence_stats/heldout_validation.json", "heldout_validation.json"],
  ["data/derived/networks/communities.json", "communities.json"],
  ["data/derived/sequence_stats/cross_site.json", "cross_site.json"],
];
for (const [src, dst] of COPIES) {
  const abs = path.join(ROOT, src);
  const size = fs.statSync(abs).size;
  if (size > 2 * 1024 * 1024) throw new Error(`${src} exceeds 2MB copy limit`);
  fs.copyFileSync(abs, path.join(OUT, dst));
}

// ---------- Round 8 alphabet-simulation artifacts (data/derived/simulation) ----------
const SIM_COPIES = [
  ["data/derived/simulation/results.json", "simulation_results.json"],
  ["data/derived/simulation/context_network.json", "simulation_network.json"],
];
for (const [src, dst] of SIM_COPIES) {
  fs.copyFileSync(path.join(ROOT, src), path.join(OUT, dst));
}

// alphabet_table.csv -> simulation_alphabet.json
const alphaRows = parseCsv(read("data/derived/simulation/alphabet_table.csv")).map((r) => ({
  sign: r.sign,
  freq: Number(r.freq),
  cls: r.class,
  sukhotin: r.sukhotin_lab,
  sa: r.sa_majority_lab,
  hmm: r.hmm_lab,
  stability_sa: Number(r.stability_sa),
  stability_hmm: Number(r.stability_hmm),
}));
fs.writeFileSync(path.join(OUT, "simulation_alphabet.json"), JSON.stringify(alphaRows, null, 1));

// learning_curve.png -> public/images/
const IMG = path.resolve(__dirname, "..", "public", "images");
fs.mkdirSync(IMG, { recursive: true });
fs.copyFileSync(
  path.join(ROOT, "data/derived/simulation/learning_curve.png"),
  path.join(IMG, "learning_curve.png")
);

console.log(`generate-data: wrote signs.json (${signs.length} signs) + ${COPIES.length + SIM_COPIES.length} artifacts + simulation_alphabet.json (${alphaRows.length} rows) + learning_curve.png to public/`);
