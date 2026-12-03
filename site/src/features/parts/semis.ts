/*
 * Semiconductor lookups: the manual's pin-connection chart (manual/semiconductors, pdf 53) and the external
 * datasheet / substitute research (research/semiconductors, still being completed).
 */
import type { Bbox, Confidence, SrcKind, SrcObject } from '../../lib/types.ts';
import { norm, type CatRow } from './model.ts';

export interface ExtSource {
  url: string;
  title?: string;
  type?: string;
  quote?: string;
  date?: string;
}
/** One row of a pin-number crosswalk: the same function sits on a different terminal number. */
export interface PinCrosswalkRow {
  function: string;
  original: string;
  candidate: string;
}
export interface CapacitanceNote {
  printedRows?: { symbol?: string; conditions?: string; typ?: string }[];
  featuresLine?: string;
  reading?: string;
  confidence?: Confidence;
  sourceRevision?: string;
  kind?: SrcKind;
}
export interface Replacement {
  /** Candidate name, sometimes several ("onsemi 2SC5200OTU / FJL4315OTU"). */
  type: string;
  relation?: string;
  caveats?: string;
  maker?: string;
  package?: string;
  /** Lead order of the candidate, e.g. "1 base, 2 collector, 3 emitter". */
  leadMap?: string;
  /** Headline limits of the candidate, e.g. "230 V, 15 A, 150 W; hFE 80–160". */
  limits?: string;
  /** True when the candidate is a different device (not a re-badged original): check it against the circuit. */
  distinctDevice?: boolean;
  capacitance?: CapacitanceNote;
  pinout?: string;
  pinCrosswalk?: PinCrosswalkRow[];
  pinCrosswalkNote?: string;
  pinCrosswalkSource?: ExtSource;
  sources?: ExtSource[];
}
export interface SemiResearch {
  type: string;
  aka?: string[];
  category?: string;
  maker?: string;
  usedFor?: string;
  usedForKind?: SrcKind;
  summary?: { beginner?: string; technician?: string };
  ratings?: Record<string, string>;
  package?: string;
  pinout?: string;
  status?: string;
  replacements?: Replacement[];
  benchTest?: string;
  benchTestKind?: SrcKind;
  counterfeitNote?: string;
  sources?: ExtSource[];
  confidence?: Confidence;
  manualRefs?: { board?: string; refs?: string[] }[];
  yamahaPartNo?: string[];
}
export interface SemiResearchFile {
  searchedOn?: string;
  parts?: SemiResearch[];
}

export interface ChartCell {
  id: string;
  types?: string[];
  bbox?: Bbox;
  package?: string;
  packageProvenance?: { kind?: SrcKind; confidence?: Confidence; basis?: string };
  pinCount?: number;
  pinout?: string;
  plain?: string;
  plainProvenance?: { kind?: SrcKind; confidence?: Confidence; basis?: string };
  typeDetails?: { type: string; base?: string; ranks?: string[]; polarity?: string; whatItIs?: string | { text?: string } }[];
  uncertain?: boolean;
  caution?: string | { text: string; kind?: SrcKind; confidence?: Confidence; url?: string };
  /** Present where the manual's chart disagrees with the maker's data sheet (ic-02, ic-03). */
  discrepancy?: { text: string; kind?: SrcKind; confidence?: Confidence; url?: string; printed?: string; manufacturer?: string };
  note?: string;
}
export interface ChartFile {
  title?: { src?: SrcObject };
  groups?: { category: string; cells?: ChartCell[] }[];
  doubts?: { cell?: string; item?: string; severity?: string; note?: string }[];
}

/** Device type of a semiconductor row ("2SC5200 O,R" → "2SC5200"). */
export function deviceType(r: CatRow): string | undefined {
  if (!['transistor', 'diode', 'ic'].includes(r.cat)) return undefined;
  const t = r.xref?.deviceType ?? r.model ?? r.desc?.split(/\s+/)[0];
  return t && t !== 'CPU' ? t : undefined;
}

const short = (t: string) => norm(t).replace(/^2S/, '');

/** The names a candidate is known by: "onsemi 2SC5200OTU / FJL4315OTU" → 2SC5200OTU, FJL4315OTU; "KSC3503 (…the 2SC3503 type)" → KSC3503, 2SC3503. */
export function candidateNames(type: string): string[] {
  const out = new Set<string>();
  for (const w of type.split(/[\/,;()\s]+/)) {
    const n = short(w);
    if (n.length >= 4 && /\d/.test(n)) out.add(n);
  }
  return [...out];
}

/** Find the research entry for a device name typed by a person (original type, alias or replacement candidate). */
export function findResearchByName(file: SemiResearchFile | undefined, name: string): SemiResearch | undefined {
  const k = short(name);
  if (!k) return undefined;
  const parts = file?.parts ?? [];
  return (
    parts.find((p) => short(p.type) === k || (p.aka ?? []).some((a) => short(a) === k)) ??
    parts.find((p) => (p.replacements ?? []).some((x) => short(x.type) === k || candidateNames(x.type).includes(k)))
  );
}

export function findResearch(file: SemiResearchFile | undefined, r: CatRow): SemiResearch | undefined {
  const parts = file?.parts ?? [];
  if (r.ref) {
    const hit = parts.find((p) => p.manualRefs?.some((m) => (m.board ?? '').toUpperCase() === r.bk && (m.refs ?? []).includes(r.ref!)));
    if (hit) return hit;
  }
  const dt = deviceType(r);
  if (!dt) return undefined;
  return findResearchByName(file, dt);
}

export function findChartCell(file: ChartFile | undefined, r: CatRow): { cell: ChartCell; doubts: NonNullable<ChartFile['doubts']> } | undefined {
  const dt = deviceType(r);
  if (!dt || !file?.groups) return undefined;
  const k = norm(dt);
  for (const g of file.groups) {
    for (const c of g.cells ?? []) {
      const bases = [...(c.typeDetails ?? []).map((t) => t.base ?? t.type), ...(c.types ?? []).map((t) => t.split(/\s*\(/)[0] ?? t)];
      if (bases.some((b) => norm(b) === k)) return { cell: c, doubts: (file.doubts ?? []).filter((d) => d.cell === c.id) };
    }
  }
  return undefined;
}
