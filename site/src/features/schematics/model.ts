/*
 * Schematic sheet model: turns one `data/manual/schematic-pNN.json` (work/tasks/SCHEMATIC_SCHEMA.md, which
 * each extractor extended in their own way) into a uniform shape the explorer can draw.
 *
 * Pure TypeScript, no React: also imported by scripts/data/schematics.ts (Node type-stripping), so keep it
 * free of enums / namespaces and import only pure modules.
 */
import { boardKey, DESIGNATOR_FULL_RE, normRef } from '../../lib/designators.ts';
import type { Bbox, Point, Src } from '../../lib/types.ts';

type J = Record<string, unknown>;
const isObj = (v: unknown): v is J => typeof v === 'object' && v !== null && !Array.isArray(v);
const str = (v: unknown): string | undefined => (typeof v === 'string' && v.trim() ? v : typeof v === 'number' ? String(v) : undefined);
const isPoint = (v: unknown): v is Point => Array.isArray(v) && v.length === 2 && v.every((n) => typeof n === 'number' && Number.isFinite(n));
const isBox = (v: unknown): v is Bbox => Array.isArray(v) && v.length === 4 && v.every((n) => typeof n === 'number' && Number.isFinite(n));
const arr = (v: unknown): J[] => (Array.isArray(v) ? v.filter(isObj) : []);
const strArr = (v: unknown): string[] => (Array.isArray(v) ? v.filter((x): x is string => typeof x === 'string') : []);

export type CompKind =
  | 'ic' | 'transistor' | 'diode' | 'connector' | 'jack' | 'relay' | 'fuse' | 'trimmer' | 'switch' | 'crystal'
  | 'inductor' | 'passive' | 'display' | 'jumper' | 'transformer' | 'other';

export const KIND_LABEL: Record<CompKind, string> = {
  ic: 'Integrated circuit', transistor: 'Transistor', diode: 'Diode', connector: 'Connector', jack: 'Socket / jack',
  relay: 'Relay', fuse: 'Fuse', trimmer: 'Trimmer / control', switch: 'Switch', crystal: 'Clock crystal / resonator',
  inductor: 'Coil', passive: 'Resistor / capacitor', display: 'Display tube', jumper: 'Jumper', transformer: 'Transformer', other: 'Component',
};

/** Top-level arrays that list components, and what they are. Unknown arrays of `{ref, at|bbox}` objects are picked up too. */
const ARRAY_KIND: Record<string, CompKind> = {
  ics: 'ic', transistors: 'transistor', diodes: 'diode', leds: 'diode', connectors: 'connector', wires: 'connector',
  jacks: 'jack', jackBlocks: 'jack', terminals: 'jack', relays: 'relay', fuses: 'fuse', trimmers: 'trimmer',
  switches: 'switch', crystals: 'crystal', inductors: 'inductor', coils: 'inductor', jumpers: 'jumper', display: 'display',
  displays: 'display', passives: 'passive', resistors: 'passive', capacitors: 'passive', transformers: 'transformer',
  thermistors: 'other', regulators: 'ic', testPoints: 'other',
};
/** Arrays that are never component lists. */
const NOT_COMPONENTS = new Set(['regions', 'notes', 'tables', 'symbols', 'signalPaths', 'crossSheet', 'waveforms', 'figures', 'insets',
  'icPinoutFigures', 'busLabels', 'pathLabels', 'netNames', 'marketVariants', 'cpuLines', 'bufferedLines', 'diagnostics', 'waveformNotes', '_pages']);

export function kindFromRef(ref: string): CompKind {
  const p = /^[A-Z]+/.exec(ref)?.[0] ?? '';
  if (p === 'IC') return 'ic';
  if (p === 'Q') return 'transistor';
  if (p === 'D' || p === 'LED') return 'diode';
  if (p === 'CB' || p === 'CN' || p === 'W') return 'connector';
  if (p === 'PJ' || p === 'JK' || p === 'J') return 'jack';
  if (p === 'RY') return 'relay';
  if (p === 'F') return 'fuse';
  if (p === 'VR') return 'trimmer';
  if (p === 'SW') return 'switch';
  if (p === 'X' || p === 'XL') return 'crystal';
  if (p === 'L') return 'inductor';
  if (p === 'R' || p === 'C') return 'passive';
  if (p === 'V') return 'display';
  if (p === 'T') return 'transformer';
  return 'other';
}

export interface SchFlag {
  kind: 'uncertain' | 'sic' | 'discrepancy' | 'low-confidence';
  text: string;
}
export interface FlagHit extends SchFlag {
  id: string;
  ref?: string;
  at?: Point;
  bbox?: Bbox;
  /** Where in the file (for the list), e.g. "connector CB404". */
  where: string;
}

export interface SchPin {
  pin: string;
  label?: string;
  net?: string;
  voltage?: string;
  at?: Point;
  extra?: string;
  flags?: SchFlag[];
}

export interface ConnInfo {
  label?: string;
  toBoard?: string;
  toRef?: string;
  /** Printed manual page of the mating sheet (E-number from "P-E73/J71"). */
  printedPage?: number;
  /** pdf page of the mating sheet when the data says so. */
  toPdf?: number;
  grid?: string;
  cable?: string;
}

export interface SchComponent {
  id: string;
  ref: string;
  board: string;
  kind: CompKind;
  type?: string;
  fullType?: string;
  value?: string;
  role?: string;
  polarity?: string;
  package?: string;
  label?: string;
  at?: Point;
  bbox?: Bbox;
  bboxes?: Bbox[];
  region?: string;
  pins: SchPin[];
  /** Terminal voltages printed beside the part, e.g. {E: "11.3", B: "10.6", C: "11.3"}. */
  terminals: { name: string; value: string }[];
  conn?: ConnInfo;
  /** Extra facts worth showing (as printed / as recorded), label → value. */
  facts: [string, string][];
  notes: string[];
  flags: SchFlag[];
  src?: Src;
  /** Only known from the designator index / a region's key-component list, not described on its own. */
  thin?: boolean;
}

export interface SchVoltage {
  id: string;
  where: string;
  value: string;
  unit: string;
  num: number | null;
  at?: Point;
  ref?: string;
  region?: string;
  note?: string;
  uncertain?: boolean;
}

export interface NetHit {
  kind: 'connector-pin' | 'cpu-pin' | 'ic-pin' | 'label' | 'region' | 'voltage' | 'line';
  text: string;
  ref?: string;
  pin?: string;
  at?: Point;
  bbox?: Bbox;
  region?: string;
}
export interface SchNet {
  name: string;
  meaning?: string;
  hits: NetHit[];
  /** Connector pins that carry this net off the board. */
  exits: { ref: string; pin: string; board: string; conn: ConnInfo }[];
  supply?: boolean;
}

export interface SchRegion {
  id: string;
  name: string;
  printedLabel?: string;
  bbox: Bbox;
  board: string;
  category?: string;
  channel?: string;
  beginner?: string;
  technician?: string;
  keyComponents: { ref: string; type?: string; role?: string; at?: Point }[];
  signalsIn: { name: string; from?: string }[];
  signalsOut: { name: string; to?: string }[];
  supplies: string[];
  adjustments: { ref: string; purpose?: string; at?: Point }[];
  failureModes: { symptom: string; suspects: string[]; why?: string; check?: string; kind?: string; confidence?: string; basis?: string }[];
  notes: string[];
  flags: SchFlag[];
  src?: Src;
  kind?: string;
  confidence?: string;
  basis?: string;
}

export interface SheetModel {
  pdfPage: number;
  title: string;
  /** Board-ish short name for headings: "DSP (5)", "FUNCTION", "DSP (3), DSP (4), DSP (6)". */
  short: string;
  manualPage?: string;
  printedPage?: string;
  size?: [number, number];
  boards: string[];
  summary: { beginner?: string; technician?: string };
  gridRefs?: { cols?: string; rows?: string; colEdges?: number[]; rowEdges?: number[] };
  regions: SchRegion[];
  components: SchComponent[];
  voltages: SchVoltage[];
  nets: SchNet[];
  flags: FlagHit[];
  notes: { text: string; plain?: string; bbox?: Bbox; src?: Src }[];
  symbols: { symbol: string; meaning: string; kind?: string; basis?: string; confidence?: string }[];
  tables: { id: string; title: string; bbox?: Bbox; columns: string[]; rows: string[][]; explains?: string; note?: string; uncertain?: boolean; legend?: string }[];
  waveforms: { id: string; where?: string; at?: Point; figureBbox?: Bbox; settings: [string, string][]; description?: string; beginner?: string; src?: Src }[];
  signalPaths: { id: string; name: string; beginner?: string; steps: { region: string; what?: string; refs: string[] }[] }[];
  crossSheet: { signal: string; leavesVia?: string; goesTo?: string; pdf?: number; direction?: string; note?: string }[];
  /** Plain notes about the sheet as a whole (board notes, cross-sheet notes). */
  sheetNotes: { text: string; kind?: string; basis?: string; confidence?: string }[];
}

// ---------------------------------------------------------------- helpers

/** Normalise a net / signal name: "(OUT1)" -> "OUT1", " +5bu " -> "+5BU". */
export function normNet(s: string): string {
  return s.trim().replace(/^\((.*)\)$/, '$1').replace(/\s+/g, ' ').toUpperCase();
}
/** True for a lone em dash (checked by code point so neither the source nor the bundle holds the literal character). */
const isEmDash = (t: string) => t.length === 1 && t.charCodeAt(0) === 0x2014;
const SKIP_NETS = new Set(['', '-', 'NC', 'N.C.', 'N.C', 'NP', '?', 'NO CONNECTION', 'NOT CONNECTED']);
const isNetName = (n: string) => !SKIP_NETS.has(n) && !isEmDash(n) && n.length <= 18 && !/\s.*\s/.test(n) && /[A-Z0-9]/.test(n);

function tokens(text: string): Set<string> {
  const out = new Set<string>();
  for (const t of text.toUpperCase().split(/[\s,;:()[\]"'=]+/)) {
    if (!t) continue;
    out.add(t.replace(/[.]+$/, ''));
    if (t.includes('/') && !t.startsWith('/')) for (const p of t.split('/')) if (p) out.add(p);
  }
  return out;
}

/** First designator in a free-text "where" field: "Q381C collector" -> "Q381C". */
export function firstRef(text: string | undefined): string | undefined {
  if (!text) return undefined;
  for (const t of text.split(/[\s,;:()/]+/)) {
    const n = normRef(t);
    if (DESIGNATOR_FULL_RE.test(n)) return n;
  }
  return undefined;
}

export function parseVolt(v: string | undefined): number | null {
  if (v == null) return null;
  const m = /([+\-−–]?\s*\d+(?:\.\d+)?)/.exec(String(v));
  if (!m) return null;
  const n = Number(m[1]!.replace(/[−–]/, '-').replace(/\s+/g, ''));
  return Number.isFinite(n) ? n : null;
}

const center = (b: Bbox): Point => [b[0] + b[2] / 2, b[1] + b[3] / 2];
export const posOf = (o: { at?: Point; bbox?: Bbox }): Point | undefined => o.at ?? (o.bbox ? center(o.bbox) : undefined);

/** The smallest block whose outline contains the point. */
export function regionAtPoint<R extends { bbox: Bbox }>(regions: R[], p: Point | undefined): R | undefined {
  if (!p) return undefined;
  let best: R | undefined;
  for (const r of regions) {
    const [x, y, w, h] = r.bbox;
    if (p[0] >= x && p[0] <= x + w && p[1] >= y && p[1] <= y + h && (!best || w * h < best.bbox[2] * best.bbox[3])) best = r;
  }
  return best;
}

function flagsOf(o: J): SchFlag[] {
  const out: SchFlag[] = [];
  const reason = str(o.uncertainNote) ?? str(o.note) ?? str(o.reason) ?? str(o.basis) ?? str(o.typeNote) ?? str(o.labelNote);
  if (o.uncertain === true) out.push({ kind: 'uncertain', text: reason ?? 'The extractor marked this reading as uncertain.' });
  if (str(o.sic)) out.push({ kind: 'sic', text: `Printed like that (sic): ${str(o.sic)}` });
  if (str(o.discrepancy)) out.push({ kind: 'discrepancy', text: str(o.discrepancy)! });
  for (const k of ['note', 'typeNote', 'labelNote', 'valueNote']) {
    const t = str(o[k]);
    if (!t) continue;
    if (/\(sic\)|\bsic\b/i.test(t) && !out.some((f) => f.kind === 'sic')) out.push({ kind: 'sic', text: t });
    else if (/discrepan|contradict|misprint|does not match|disagree/i.test(t) && !out.some((f) => f.kind === 'discrepancy')) out.push({ kind: 'discrepancy', text: t });
  }
  if (o.confidence === 'low' && !out.length) out.push({ kind: 'low-confidence', text: reason ?? 'Recorded with low confidence.' });
  return out;
}

function gridLetters(range: string | undefined): string[] {
  const m = /^\s*([A-Z])\s*[-–]\s*([A-Z])\s*$/.exec(range ?? '');
  if (!m) return [];
  const out: string[] = [];
  for (let c = m[1]!.charCodeAt(0); c <= m[2]!.charCodeAt(0); c++) out.push(String.fromCharCode(c));
  return out;
}

/** Page box of a printed margin-grid square ("A-4"), when the sheet's grid edges are known. */
export function gridBox(grid: SheetModel['gridRefs'] | undefined, square: string | undefined): Bbox | undefined {
  if (!grid || !square) return undefined;
  const m = /([A-Z])\s*[-–]\s*(\d{1,2})/.exec(square.toUpperCase());
  if (!m || !grid.colEdges || !grid.rowEdges) return undefined;
  const letters = gridLetters(grid.cols);
  const ci = letters.indexOf(m[1]!);
  const ri = Number(m[2]) - 1;
  const x0 = grid.colEdges[ci];
  const x1 = grid.colEdges[ci + 1];
  const y0 = grid.rowEdges[ri];
  const y1 = grid.rowEdges[ri + 1];
  if (ci < 0 || x0 == null || x1 == null || y0 == null || y1 == null) return undefined;
  return [x0, y0, x1 - x0, y1 - y0];
}

function connInfo(o: J): ConnInfo {
  const label = str(o.label);
  const toSheet = isObj(o.toSheet) ? o.toSheet : undefined;
  const mate = isObj(o.mate) ? o.mate : undefined;
  const pageM = /P-?E\s*-?(\d{2,3})/i.exec(label ?? '') ?? /P-?E\s*-?(\d{2,3})/i.exec(str(o.mateSheetRef) ?? '');
  const gridM = /\b([A-Z])\s*-\s*(\d{1,2})\b(?![^[]*\/)/.exec((label ?? '').replace(/P-?E\d+\/J\d+/gi, ''));
  const pdfFrom = (s: string | undefined) => {
    const m = /pdf\s*page\s*(\d{2})/i.exec(s ?? '');
    return m ? Number(m[1]) : undefined;
  };
  const toRefRaw = str(o.toRef) ?? str(mate?.ref);
  const toRef = toRefRaw && DESIGNATOR_FULL_RE.test(normRef(toRefRaw)) ? normRef(toRefRaw) : undefined;
  return {
    label,
    toBoard: str(o.toBoard),
    toRef,
    printedPage: pageM ? Number(pageM[1]) : undefined,
    toPdf: (typeof toSheet?.pdfPage === 'number' ? toSheet.pdfPage : undefined) ?? pdfFrom(str(mate?.sheet)) ?? pdfFrom(str(o.toRef)),
    grid: str(o.mateGrid) ?? str(toSheet?.grid) ?? (gridM ? `${gridM[1]}-${gridM[2]}` : undefined),
    cable: str(o.cable) ?? (/#(\d+)/.exec(label ?? '')?.[0]),
  };
}

function pinsOf(o: J): SchPin[] {
  return arr(o.pins).map((p) => {
    const pin = str(p.pin) ?? '';
    const name = str(p.label) ?? str(p.signal) ?? str(p.name) ?? str(p.icPinName);
    const extra = [str(p.icPinName) && str(p.label) ? `IC pin name ${str(p.icPinName)}` : undefined, str(p.note)].filter(Boolean).join(' · ') || undefined;
    const fl = flagsOf(p);
    return { pin, label: name, net: str(p.net) ?? str(p.goesTo), voltage: str(p.voltage), at: isPoint(p.at) ? p.at : undefined, extra, flags: fl.length ? fl : undefined };
  });
}

const FACT_KEYS: [string, string][] = [
  ['partNo', 'Part no. (as recorded)'], ['partsListName', 'Parts-list name'], ['partsList', 'Parts list'], ['marking', 'Marking'],
  ['mark', 'Mark beside it'], ['marketCode', 'Market code'], ['fittedFor', 'Fitted for markets'], ['pinCount', 'Pins'],
  ['typeCode', 'Connector type'], ['series', 'Connector series'], ['cable', 'Cable'], ['direction', 'Direction'],
  ['printedLabel', 'Printed label'], ['pinNumbering', 'Pin numbering'], ['signal', 'Signal'], ['carries', 'Carries'],
];

/** Heading name of a sheet: its board ("DSP (5)"), boards of one family ("DSP (3, 4 & 6)"), or the printed title's bracket. */
export function shortName(boards: string[], title: string): string {
  if (boards.length === 1) return boards[0]!;
  if (boards.length > 1) {
    const m = boards.map((b) => /^(.*?)\s*\(([^)]+)\)$/.exec(b));
    const fam = m[0]?.[1];
    if (fam && m.every((x) => x && x[1] === fam)) {
      const nums = m.map((x) => x![2]!);
      return `${fam} (${nums.slice(0, -1).join(', ')} & ${nums.at(-1)})`;
    }
    return boards.join(', ');
  }
  const t = /\(([^)]*)\)\s*$/.exec(title);
  return t ? t[1]!.trim() : title;
}

// ---------------------------------------------------------------- build

export function buildSheet(raw: unknown, pdfFallback?: number): SheetModel {
  const d: J = isObj(raw) ? raw : {};
  const sheet: J = isObj(d.sheet) ? d.sheet : {};
  const pdfPage = typeof sheet.pdfPage === 'number' ? sheet.pdfPage : pdfFallback ?? 0;
  const boards = strArr(sheet.boards);
  const defBoard = boards[0] ?? '';
  const title = str(sheet.title) ?? `Schematic sheet (pdf ${pdfPage})`;
  const short = shortName(boards, title);

  // regions
  const regions: SchRegion[] = arr(d.regions)
    .filter((r) => isBox(r.bbox) && str(r.id))
    .map((r) => ({
      id: str(r.id)!,
      name: str(r.name) ?? str(r.id)!,
      printedLabel: str(r.printedLabel),
      bbox: r.bbox as Bbox,
      board: str(r.board) ?? defBoard,
      category: str(r.category),
      channel: str(r.channel),
      beginner: str(r.beginner),
      technician: str(r.technician),
      keyComponents: arr(r.keyComponents).filter((k) => str(k.ref)).map((k) => ({ ref: normRef(str(k.ref)!), type: str(k.type), role: str(k.role), at: isPoint(k.at) ? k.at : undefined })),
      signalsIn: arr(r.signalsIn).filter((x) => str(x.name)).map((x) => ({ name: str(x.name)!, from: str(x.from) })),
      signalsOut: arr(r.signalsOut).filter((x) => str(x.name)).map((x) => ({ name: str(x.name)!, to: str(x.to) })),
      supplies: strArr(r.supplies),
      adjustments: arr(r.adjustments).filter((a) => str(a.ref)).map((a) => ({ ref: normRef(str(a.ref)!), purpose: str(a.purpose), at: isPoint(a.at) ? a.at : undefined })),
      failureModes: arr(r.failureModes).filter((f) => str(f.symptom)).map((f) => ({
        symptom: str(f.symptom)!, suspects: strArr(f.suspects), why: str(f.why), check: str(f.check),
        kind: str(f.kind), confidence: str(f.confidence), basis: str(f.basis),
      })),
      notes: [str(r.note), str(r.voltagesNote), str(r.componentNote)].filter((x): x is string => Boolean(x)),
      flags: flagsOf(r),
      src: (r.src as Src | undefined) ?? { pdfPage, bbox: r.bbox as Bbox },
      kind: str(r.kind),
      confidence: str(r.confidence),
      basis: str(r.basis),
    }));
  const regionById = new Map(regions.map((r) => [r.id, r]));
  const regionAt = (p: Point | undefined): SchRegion | undefined => regionAtPoint(regions, p);

  // components
  const comps = new Map<string, SchComponent>();
  const add = (o: J, kind: CompKind, thin = false) => {
    const refRaw = str(o.ref);
    if (!refRaw) return;
    const ref = normRef(refRaw);
    if (!DESIGNATOR_FULL_RE.test(ref)) return;
    const at = isPoint(o.at) ? o.at : undefined;
    const bbox = isBox(o.bbox) ? o.bbox : undefined;
    const bboxes = Array.isArray(o.bboxes) ? o.bboxes.filter(isBox) : undefined;
    const regionId = str(o.region);
    const region = (regionId ? regionById.get(regionId) : undefined) ?? regionAt(at ?? (bbox ? center(bbox) : undefined));
    const board = str(o.board) ?? region?.board ?? defBoard;
    const id = `${boardKey(board)}:${ref}`;
    const facts: [string, string][] = [];
    for (const [k, label] of FACT_KEYS) {
      const v = o[k];
      if (typeof v === 'string' || typeof v === 'number') facts.push([label, String(v)]);
    }
    if (isObj(o.partByMarket)) facts.push(['Part by market', Object.entries(o.partByMarket).map(([m, p]) => `${m}: ${String(p)}`).join(' · ')]);
    const terminals = isObj(o.voltages) ? Object.entries(o.voltages).filter(([, v]) => typeof v === 'string' || typeof v === 'number').map(([name, v]) => ({ name, value: String(v) })) : [];
    const c: SchComponent = {
      id,
      ref,
      board,
      kind,
      type: str(o.type),
      fullType: str(o.fullType),
      value: str(o.value),
      role: str(o.role) ?? str(o.function) ?? str(o.purpose) ?? str(o.what) ?? str(o.connects),
      polarity: str(o.polarity),
      package: str(o.package),
      label: kind === 'connector' || kind === 'jack' ? str(o.label) : undefined,
      at,
      bbox,
      bboxes: bboxes && bboxes.length > 1 ? bboxes : undefined,
      region: region?.id,
      pins: pinsOf(o),
      terminals,
      conn: kind === 'connector' ? connInfo(o) : undefined,
      facts,
      notes: [str(o.note), str(o.typeNote), str(o.labelNote), str(o.valueNote), str(o.pinOrderNote)].filter((x): x is string => Boolean(x)),
      flags: flagsOf(o),
      src: (o.src as Src | undefined) ?? { pdfPage, bbox: bbox ?? (at ? [at[0] - 60, at[1] - 60, 120, 120] : undefined) },
      thin,
    };
    const prev = comps.get(id);
    if (!prev) {
      comps.set(id, c);
      return;
    }
    // merge: keep the richer description, fill gaps
    if (prev.thin && !thin) {
      comps.set(id, { ...c, at: c.at ?? prev.at, bbox: c.bbox ?? prev.bbox, region: c.region ?? prev.region });
      return;
    }
    prev.at ??= c.at;
    prev.bbox ??= c.bbox;
    prev.type ??= c.type;
    prev.role ??= c.role;
    prev.region ??= c.region;
    if (!prev.pins.length) prev.pins = c.pins;
  };
  for (const [key, val] of Object.entries(d)) {
    if (NOT_COMPONENTS.has(key) || !Array.isArray(val)) continue;
    const known = ARRAY_KIND[key];
    for (const o of arr(val)) {
      const ref = str(o.ref);
      if (!ref) continue;
      if (!known && !(isPoint(o.at) || isBox(o.bbox))) continue;
      add(o, known ?? kindFromRef(normRef(ref)));
    }
  }
  for (const r of regions) {
    for (const k of r.keyComponents) add({ ref: k.ref, type: k.type, role: k.role, at: k.at, region: r.id, board: r.board }, kindFromRef(k.ref), true);
    for (const a of r.adjustments) add({ ref: a.ref, purpose: a.purpose, at: a.at, region: r.id, board: r.board }, 'trimmer', true);
  }

  // IC pin lists given separately (FUNCTION sheet: cpuLines for IC1)
  const cpuLines = arr(d.cpuLines);
  if (cpuLines.length) {
    const host = arr(d.ics).find((ic) => /cpuLines/.test(str(ic.pinsRef) ?? ''));
    const hostComp = host && str(host.ref) ? [...comps.values()].find((c) => c.ref === normRef(str(host.ref)!)) : undefined;
    if (hostComp && !hostComp.pins.length) {
      hostComp.pins = cpuLines.map((l) => ({
        pin: str(l.pin) ?? '',
        label: str(l.name),
        net: str(l.goesTo) ?? str(l.function),
        voltage: str(l.voltage),
        at: isPoint(l.at) ? l.at : undefined,
        extra: [str(l.port) && `port ${str(l.port)}`, str(l.function), l.protection === true ? 'protection line' : undefined, str(l.note)].filter(Boolean).join(' · ') || undefined,
        flags: flagsOf(l).length ? flagsOf(l) : undefined,
      }));
    }
  }
  const components = [...comps.values()];
  const compByRef = new Map<string, SchComponent>();
  for (const c of components) if (!compByRef.has(c.ref)) compByRef.set(c.ref, c);

  // voltages (positioned, printed on the sheet)
  const voltages: SchVoltage[] = [];
  const seenV = new Set<string>();
  const addV = (v: Omit<SchVoltage, 'id' | 'num'>) => {
    const key = v.at ? `${Math.round(v.at[0] / 20)}:${Math.round(v.at[1] / 20)}:${v.value}` : `${v.where}:${v.value}`;
    if (seenV.has(key)) return;
    seenV.add(key);
    voltages.push({ ...v, id: `v${voltages.length}`, num: parseVolt(v.value) });
  };
  for (const r of arr(d.regions)) {
    for (const v of arr(r.voltages)) {
      const value = str(v.value);
      if (!value) continue;
      const where = str(v.where) ?? '';
      addV({ where, value, unit: str(v.unit) ?? 'V', at: isPoint(v.at) ? v.at : undefined, ref: firstRef(where), region: str(r.id), note: str(v.note), uncertain: v.uncertain === true });
    }
  }
  for (const c of components) {
    for (const p of c.pins) {
      if (!p.voltage || !p.at) continue;
      addV({ where: `${c.ref} pin ${p.pin}${p.label ? ` (${p.label})` : ''}`, value: p.voltage, unit: 'V', at: p.at, ref: c.ref, region: c.region, uncertain: p.flags?.some((f) => f.kind === 'uncertain') });
    }
  }
  for (const t of arr(d.trimmers)) {
    for (const x of arr(t.extras)) {
      const value = str(x.voltage);
      if (value && isPoint(x.at)) addV({ where: `${str(t.ref) ?? ''} ${str(x.what) ?? ''}`.trim(), value, unit: 'V', at: x.at, ref: str(t.ref), region: str(t.region) });
    }
  }
  for (const v of voltages) v.region ??= regionAt(v.at)?.id;

  // nets
  const nets = new Map<string, SchNet>();
  const net = (name: string): SchNet | undefined => {
    const n = normNet(name);
    if (!isNetName(n)) return undefined;
    let e = nets.get(n);
    if (!e) nets.set(n, (e = { name: n, hits: [], exits: [] }));
    return e;
  };
  for (const c of components) {
    if (c.kind === 'connector') {
      for (const p of c.pins) {
        if (!p.label) continue;
        const e = net(p.label);
        if (!e) continue;
        e.hits.push({ kind: 'connector-pin', text: `${c.ref} pin ${p.pin}`, ref: c.ref, pin: p.pin, at: p.at ?? posOf(c), region: c.region });
        if (c.conn) e.exits.push({ ref: c.ref, pin: p.pin, board: c.board, conn: c.conn });
      }
    }
  }
  const cpuHost = components.find((c) => c.kind === 'ic' && c.pins.some((p) => p.extra?.includes('port')));
  for (const l of cpuLines) {
    const name = str(l.name);
    const e = name ? net(name) : undefined;
    if (e) e.hits.push({ kind: 'cpu-pin', text: `${cpuHost?.ref ?? 'CPU'} pin ${str(l.pin) ?? ''}`, ref: cpuHost?.ref, pin: str(l.pin), at: isPoint(l.at) ? l.at : undefined, region: regionAt(isPoint(l.at) ? l.at : undefined)?.id });
  }
  for (const b of arr(d.busLabels)) {
    const name = str(b.name);
    const e = name ? net(name) : undefined;
    if (e) e.hits.push({ kind: 'label', text: str(b.meaning) ?? 'net label', at: isPoint(b.at) ? b.at : undefined, region: regionAt(isPoint(b.at) ? b.at : undefined)?.id });
  }
  for (const n of arr(d.netNames)) {
    const names = (str(n.name) ?? '').split(/\s*\/\s*|\s*,\s*/);
    for (const nm of names) {
      const e = net(nm);
      if (e && !e.meaning) e.meaning = str(n.meaning);
    }
  }
  for (const b of arr(d.bufferedLines)) {
    const e = str(b.line) ? net(str(b.line)!) : undefined;
    if (e) {
      e.hits.push({ kind: 'line', text: [str(b.from), str(b.buffer) && `buffer ${str(b.buffer)}`, str(b.to)].filter(Boolean).join(' → '), ref: str(b.buffer) });
      e.meaning ??= str(b.drives);
    }
  }
  // supplies are nets too
  for (const r of regions) for (const sname of r.supplies) {
    const e = net(sname);
    if (e) e.supply = true;
  }
  // IC pins whose label is a known net name
  for (const c of components) {
    if (c.kind === 'connector') continue;
    for (const p of c.pins) {
      if (!p.label) continue;
      const e = nets.get(normNet(p.label));
      if (e && !e.hits.some((h) => h.ref === c.ref && h.pin === p.pin)) e.hits.push({ kind: c.pins === cpuHost?.pins ? 'cpu-pin' : 'ic-pin', text: `${c.ref} pin ${p.pin}`, ref: c.ref, pin: p.pin, at: p.at, region: c.region });
    }
  }
  // text mentions: regions (signals in/out, supplies) and printed voltages
  const mentionable = [...nets.values()].filter((e) => e.name.length >= 3 || /[0-9+\-/]/.test(e.name));
  if (mentionable.length) {
    for (const r of regions) {
      const tk = tokens([...r.signalsIn.map((x) => x.name), ...r.signalsOut.map((x) => x.name), ...r.supplies].join(' ; '));
      for (const e of mentionable) {
        if (tk.has(e.name)) e.hits.push({ kind: 'region', text: r.name, bbox: r.bbox, region: r.id });
      }
    }
    for (const v of voltages) {
      if (!v.at) continue;
      const tk = tokens(v.where);
      for (const e of mentionable) if (tk.has(e.name)) e.hits.push({ kind: 'voltage', text: `${v.value} ${v.unit} at ${v.where}`, at: v.at, region: v.region });
    }
  }
  const netList = [...nets.values()].filter((e) => e.hits.length > 0 || e.meaning).sort((a, b) => a.name.localeCompare(b.name, 'en', { numeric: true }));

  // flags: walk everything
  const flags: FlagHit[] = [];
  const walk = (node: unknown, where: string, ctx: { ref?: string; at?: Point; bbox?: Bbox }) => {
    if (Array.isArray(node)) {
      node.forEach((n) => walk(n, where, ctx));
      return;
    }
    if (!isObj(node)) return;
    const ref = str(node.ref) ? normRef(str(node.ref)!) : ctx.ref;
    const at = isPoint(node.at) ? node.at : ctx.at;
    const bbox = isBox(node.bbox) ? node.bbox : isObj(node.src) && isBox(node.src.bbox) ? node.src.bbox : ctx.bbox;
    const label = str(node.ref) ?? str(node.id) ?? str(node.name) ?? str(node.title) ?? (str(node.pin) ? `pin ${str(node.pin)}` : undefined);
    const here = label ? `${where}${where ? ' · ' : ''}${label}` : where;
    for (const f of flagsOf(node)) {
      if (f.kind === 'low-confidence') continue;
      flags.push({ ...f, id: `f${flags.length}`, ref, at, bbox, where: here || 'sheet' });
    }
    for (const [k, v] of Object.entries(node)) {
      if (k === 'src' || k === '_doc' || typeof v !== 'object' || v === null) continue;
      walk(v, Array.isArray(v) && !label ? (where ? `${where} · ${k}` : k) : here, { ref, at, bbox });
    }
  };
  for (const [k, v] of Object.entries(d)) if (k !== 'sheet' && k !== '_doc') walk(v, k === 'regions' ? 'block' : k.replace(/s$/, ''), {});

  // the rest
  const notes = arr(d.notes).filter((n) => str(n.text)).map((n) => ({ text: str(n.text)!, plain: str(n.plain), bbox: isBox(n.bbox) ? n.bbox : undefined, src: (n.src as Src | undefined) ?? (isBox(n.bbox) ? { pdfPage, bbox: n.bbox } : undefined) }));
  const symbols = arr(d.symbols).filter((x) => str(x.symbol) && str(x.meaning)).map((x) => ({ symbol: str(x.symbol)!, meaning: str(x.meaning)!, kind: str(x.kind), basis: str(x.basis), confidence: str(x.confidence) }));
  const tables = arr(d.tables).filter((t) => Array.isArray(t.rows)).map((t, i) => ({
    id: str(t.id) ?? `table-${i}`,
    title: str(t.title) ?? `Table ${i + 1}`,
    bbox: isBox(t.bbox) ? t.bbox : undefined,
    columns: strArr(t.columns),
    rows: (t.rows as unknown[]).filter(Array.isArray).map((row) => (row as unknown[]).map((c) => (c == null ? '' : String(c)))),
    explains: str(t.explains),
    note: str(t.note),
    uncertain: t.uncertain === true,
    legend: str(t.legend),
  }));
  const waveforms = arr(d.waveforms).map((w, i) => ({
    id: str(w.id) ?? `Point ${i + 1}`,
    where: str(w.where),
    at: isPoint(w.at) ? w.at : undefined,
    figureBbox: isBox(w.figureBbox) ? w.figureBbox : undefined,
    settings: isObj(w.settings) ? Object.entries(w.settings).map(([k, v]) => [k, String(v)] as [string, string]) : [],
    description: str(w.description),
    beginner: str(w.beginner),
    src: (w.src as Src | undefined) ?? (isBox(w.figureBbox) ? { pdfPage, bbox: w.figureBbox } : undefined),
  }));
  const signalPaths = arr(d.signalPaths).filter((p) => str(p.id)).map((p) => ({
    id: str(p.id)!,
    name: str(p.name) ?? str(p.id)!,
    beginner: str(p.beginner),
    steps: arr(p.steps).map((s) => ({ region: str(s.region) ?? '', what: str(s.what), refs: strArr(s.refs) })),
  }));
  const crossSheet = arr(d.crossSheet).filter((c) => str(c.signal)).map((c) => {
    const goesTo = str(c.goesTo);
    const m = /pdf\s*page\s*(\d{2})/i.exec(goesTo ?? '');
    return { signal: str(c.signal)!, leavesVia: str(c.leavesVia), goesTo, pdf: m ? Number(m[1]) : undefined, direction: str(c.direction), note: str(c.note) };
  });
  const sheetNotes: SheetModel['sheetNotes'] = [];
  for (const [k, v] of Object.entries(d)) {
    if (/Note$/.test(k) && isObj(v) && str(v.text)) sheetNotes.push({ text: str(v.text)!, kind: str(v.kind), basis: str(v.basis), confidence: str(v.confidence) });
  }
  if (isObj(sheet.boardNote) && str(sheet.boardNote.text)) {
    const b = sheet.boardNote;
    sheetNotes.unshift({ text: str(b.text)!, kind: str(b.kind), basis: str(b.basis), confidence: str(b.confidence) });
  }
  const summary = isObj(d.summary) ? { beginner: str(d.summary.beginner), technician: str(d.summary.technician) } : {};
  const size = Array.isArray(sheet.size) && sheet.size.length === 2 ? (sheet.size as [number, number]) : undefined;
  const gr = isObj(sheet.gridRefs) ? sheet.gridRefs : undefined;

  return {
    pdfPage,
    title,
    short,
    manualPage: str(sheet.manualPage),
    printedPage: str(sheet.printedPage) ?? str(sheet.manualPagePrinted) ?? str(sheet.sheetCode),
    size,
    boards,
    summary,
    gridRefs: gr ? { cols: str(gr.cols), rows: str(gr.rows), colEdges: Array.isArray(gr.colEdges) ? (gr.colEdges as number[]) : undefined, rowEdges: Array.isArray(gr.rowEdges) ? (gr.rowEdges as number[]) : undefined } : undefined,
    regions,
    components,
    voltages,
    nets: netList,
    flags,
    notes,
    symbols,
    tables,
    waveforms,
    signalPaths,
    crossSheet,
    sheetNotes,
  };
}

// ---------------------------------------------------------------- compact index (for /schematics and cross-sheet following)

export interface SheetSummary {
  pdfPage: number;
  title: string;
  short: string;
  manualPage?: string;
  boards: string[];
  summary: { beginner?: string; technician?: string };
  counts: { regions: number; components: number; voltages: number; nets: number; connectors: number; flags: number };
  regions: { id: string; name: string; category?: string; board: string; bbox: Bbox }[];
  connectors: { ref: string; board: string; at?: Point; bbox?: Bbox; toBoard?: string; toRef?: string; printedPage?: number; toPdf?: number; grid?: string; signals: string[] }[];
  /** Net names with how many places they appear on the sheet. */
  nets: Record<string, number>;
  /** Board-scoped keys of every component drawn ("FUNCTION:IC1"). */
  refs: string[];
  gridRefs?: SheetModel['gridRefs'];
}

export function summarize(m: SheetModel): SheetSummary {
  const connectors = m.components.filter((c) => c.kind === 'connector');
  return {
    pdfPage: m.pdfPage,
    title: m.title,
    short: m.short,
    manualPage: m.manualPage,
    boards: m.boards,
    summary: m.summary,
    counts: { regions: m.regions.length, components: m.components.length, voltages: m.voltages.length, nets: m.nets.length, connectors: connectors.length, flags: m.flags.length },
    regions: m.regions.map((r) => ({ id: r.id, name: r.name, category: r.category, board: r.board, bbox: r.bbox })),
    connectors: connectors.map((c) => ({
      ref: c.ref, board: c.board, at: c.at, bbox: c.bbox, toBoard: c.conn?.toBoard, toRef: c.conn?.toRef, printedPage: c.conn?.printedPage,
      toPdf: c.conn?.toPdf, grid: c.conn?.grid, signals: c.pins.map((p) => (p.label ? normNet(p.label) : '')),
    })),
    nets: Object.fromEntries(m.nets.map((n) => [n.name, n.hits.length])),
    refs: m.components.map((c) => c.id),
    gridRefs: m.gridRefs,
  };
}
