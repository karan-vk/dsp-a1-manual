/*
 * Parts catalogue model: loading, search normalisation, categories, flags and the electrolytic list.
 * Data: derived/parts-catalogue (built by scripts/data/parts.ts). Falls back to the four raw parts files.
 */
import { useEffect, useState } from 'react';
import { DataMissingError, loadAll, loadData } from '../../lib/data.ts';
import { boardKey, normRef, refKey } from '../../lib/refs.ts';
import { appliesToMarket } from '../../lib/markets.ts';
import type { Bbox, Confidence, Market, Point, SrcKind, SrcObject, SrcTuple } from '../../lib/types.ts';

export interface Labelled {
  text?: string;
  kind?: SrcKind;
  confidence?: Confidence;
  basis?: string;
}

export interface CatRow {
  id: string;
  bk: string;
  file: string;
  board: string;
  ref: string | null;
  partNo: string;
  type?: string;
  desc?: string;
  descPrinted?: string;
  value?: string;
  rating?: string;
  remarks?: string;
  markets?: string[];
  new?: boolean;
  safety?: boolean;
  notInAssy?: boolean;
  isAssembly?: boolean;
  model?: string;
  rank?: string;
  function?: string;
  pins?: number | string;
  taper?: string;
  size?: string;
  refBase?: string;
  refSuffix?: string;
  refAlsoOn?: string[];
  note?: string;
  noteKind?: SrcKind;
  noteConfidence?: Confidence;
  uncertain?: boolean;
  sic?: boolean | string;
  discrepancy?: boolean | string;
  manualErratum?: { printed?: string; probable?: string; corrected?: string; kind?: SrcKind; basis?: string; confidence?: Confidence; src?: SrcObject };
  /** Fuse rows: split rating, the schematic market-table marking, characteristics, part-number conflict and replacement rule. */
  ratingPrinted?: string;
  current?: string;
  voltage?: string;
  schematicMarking?: { text: string; code?: string; markets?: string[]; meaning?: string; meaningKind?: SrcKind; meaningConfidence?: Confidence; note?: string; src?: SrcObject };
  fuseCharacteristics?: { current?: string; voltage?: string; timeCharacteristic?: string; breakingCapacity?: string; kind?: SrcKind; confidence?: Confidence; basis?: string };
  partNoConflict?: { note: string; kind?: SrcKind; confidence?: Confidence; partsList?: { partNo: string }; schematic?: { code: string; src?: SrcObject } } | null;
  replacement?: { plain: string; kind?: SrcKind; confidence?: Confidence; basis?: string };
  xref?: { deviceType?: string; kind?: SrcKind; basis?: string; confidence?: Confidence };
  decoded?: { value?: string; rating?: string; tolerance?: string; kind?: SrcKind; confidence?: Confidence; basis?: string };
  derived?: { value?: string; rating?: string; tolerance?: string; kind?: SrcKind; confidence?: Confidence; basis?: string };
  explain?: Labelled;
  src?: SrcTuple;
  /** client-side: normalised search haystack */
  hay: string;
  /** client-side: category id */
  cat: CategoryId;
  /** client-side: number of rows sharing board + ref */
  siblings: number;
}

export interface TypeInfo {
  meaning?: string;
  explain?: string;
  kind?: SrcKind;
  confidence?: Confidence;
  src?: SrcObject;
  inTable?: boolean;
  note?: string;
}

export interface LegendItem {
  mark: string;
  field: string;
  text: string;
  plain?: string;
  plainKind?: SrcKind;
  basis?: string;
  confidence?: Confidence;
  note?: string;
  src?: SrcObject;
}

export interface PageNote {
  role?: string;
  text: string;
  plain?: string;
  src?: SrcObject;
}

export interface MechRow {
  id: string;
  ref?: string;
  refPrinted?: string;
  partNo?: string;
  desc?: string;
  spec?: string;
  remarks?: string;
  markets?: string;
  marketsParsed?: string[];
  finishCodes?: string[];
  new?: boolean;
  safety?: boolean;
  notInAssy?: boolean;
  section?: string;
  uncertain?: boolean;
  note?: string;
  src?: SrcTuple;
}
export interface MechWhere {
  figure?: string;
  at?: Point;
  pdfPage?: number;
  bbox?: Bbox;
}
export interface Mechanical {
  files: string[];
  rows: MechRow[];
  figures: { id: string; title?: string; pdfPage: number; bbox?: Bbox; description?: string; marketsParsed?: string[]; finishCodes?: string[] }[];
  where: Record<string, MechWhere[]>;
}

export interface CarbonRow {
  value: string;
  ohms?: number;
  partNo_quarterW?: string | null;
  partNo_sixthW?: string | null;
  partNo_quarterW_compact?: string | null;
  partNo_sixthW_compact?: string | null;
  sixthW_printed?: string;
  sameForBoth?: boolean;
  uncertain?: boolean;
  note?: string;
  expectedByPattern_quarterW?: string;
  src?: SrcTuple;
}
export interface ChipRow {
  partNo: string;
  type: string;
  value: string;
  ohms?: number;
  rating?: string;
  uncertain?: boolean;
  note?: string;
  src?: SrcTuple;
}
export interface ResistorTables {
  chip?: { title?: string; src?: SrcObject; rows?: ChipRow[]; groups?: { type: string; meaning?: string; rating?: string; partNoPattern?: Labelled }[]; explain?: { beginner?: string; technician?: string } };
  carbon?: {
    title?: string; src?: SrcObject; rows?: CarbonRow[]; partNoPattern?: Labelled; explain?: { beginner?: string; technician?: string };
    notesDetail?: (Labelled & { plain?: string; src?: SrcObject })[];
    sizeFigure?: { bbox?: Bbox; src?: SrcObject; description?: string };
  };
}

export interface Catalogue {
  rows: CatRow[];
  types: Record<string, TypeInfo>;
  legend: LegendItem[];
  notes: PageNote[];
  resistors?: ResistorTables;
  mechanical?: Mechanical;
  boards: string[];
  byPartNo: Map<string, CatRow[]>;
  byRef: Map<string, CatRow[]>;
}

// ---------- normalisation ----------
/**
 * Search normalisation: case-insensitive (the manual prints capital I as a dotted lower-case i, e.g. Vi845900),
 * letter O ≡ digit 0 (same glyph in the manual's typeface), µ ≡ u, "ohm" ≡ Ω, full-width punctuation removed.
 */
export function norm(s: string | null | undefined): string {
  if (!s) return '';
  return s
    .toUpperCase()
    .replace(/[µμ]/g, 'U')
    .replace(/OHMS?/g, 'Ω')
    .replace(/O/g, '0')
    .replace(/[,·]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}
export const queryTokens = (q: string) => norm(q).split(' ').filter(Boolean);
export function matches(row: { hay: string }, tokens: string[]): boolean {
  for (const t of tokens) if (!row.hay.includes(t)) return false;
  return true;
}
/** Order form of a printed part number: upper-case (Vi845900 → VI845900). */
export const orderForm = (partNo: string) => partNo.toUpperCase();

// ---------- categories ----------
export type CategoryId =
  | 'assembly' | 'cap-el' | 'cap-film' | 'cap-ceramic' | 'cap-other' | 'resistor' | 'pot' | 'transistor' | 'diode' | 'ic'
  | 'magnetic' | 'connector' | 'switch' | 'protection' | 'clock' | 'opto' | 'hardware';

export const CATEGORIES: { id: CategoryId; label: string; plain: string }[] = [
  { id: 'cap-el', label: 'Electrolytic capacitors', plain: 'Can-shaped capacitors that store a lot of charge. They age and dry out; the usual refurbishment part.' },
  { id: 'cap-film', label: 'Film capacitors', plain: 'Plastic-film capacitors (Mylar, polyester, polypropylene…). Very long-lived.' },
  { id: 'cap-ceramic', label: 'Ceramic & mica capacitors', plain: 'Small non-polarised capacitors for small values and noise filtering.' },
  { id: 'cap-other', label: 'Other capacitors', plain: 'Trimmer and other special capacitors.' },
  { id: 'resistor', label: 'Resistors', plain: 'Only the special (fire-proof, fusible, wire-wound, metal) resistors are listed per board.' },
  { id: 'pot', label: 'Volume controls & trimmers', plain: 'Variable resistors: knobs and screwdriver presets.' },
  { id: 'transistor', label: 'Transistors', plain: 'Three-legged amplifying / switching parts.' },
  { id: 'diode', label: 'Diodes & rectifiers', plain: 'One-way valves for current, zeners and bridge rectifiers.' },
  { id: 'ic', label: 'Integrated circuits', plain: 'Chips: processors, op-amps, regulators, converters.' },
  { id: 'magnetic', label: 'Coils & transformers', plain: 'Wound parts: inductors, filters and transformers.' },
  { id: 'connector', label: 'Connectors, jacks & terminals', plain: 'Plugs, sockets and terminals.' },
  { id: 'switch', label: 'Switches & relays', plain: 'Mechanical and electrically operated switches.' },
  { id: 'protection', label: 'Fuses & protection', plain: 'Fuses, their holders and over-temperature sensors.' },
  { id: 'clock', label: 'Crystals & resonators', plain: 'Set the clock frequency of the digital chips.' },
  { id: 'opto', label: 'Displays & optical', plain: 'The front display, remote sensor and optical digital connectors.' },
  { id: 'hardware', label: 'Hardware', plain: 'Screws, pins, supports, heat sink.' },
  { id: 'assembly', label: 'Board assemblies', plain: 'Complete circuit boards with all parts fitted (shaded rows).' },
];
export const categoryLabel = (id: CategoryId) => CATEGORIES.find((c) => c.id === id)?.label ?? id;

export function categoryOf(type: string | undefined): CategoryId {
  const t = (type ?? '').toUpperCase();
  if (t === 'P.C.B.') return 'assembly';
  if (/^C\.(A\.)?EL|^C\.TNTL/.test(t)) return 'cap-el';
  if (/^C\.(MYLAR|POL|PP|PLS|ML\.FLM|MP|PAPER)/.test(t)) return 'cap-film';
  if (/^C\.(CE|MICA)/.test(t)) return 'cap-ceramic';
  if (/^C\./.test(t)) return 'cap-other';
  if (/^R\./.test(t)) return 'resistor';
  if (/^VR/.test(t)) return 'pot';
  if (/^(TR|FET)/.test(t)) return 'transistor';
  if (/^DIOD/.test(t)) return 'diode';
  if (/^IC/.test(t)) return 'ic';
  if (/^(COIL|TRANS|FLTR|FER)/.test(t)) return 'magnetic';
  if (/^(CN|JACK|TERM|SOCKET|JUMPER|PIN|GND)/.test(t)) return 'connector';
  if (/^(SW|RELAY)/.test(t)) return 'switch';
  if (/^(FUSE|HOLDER\.FUS|CLIP\.FUSE|POSISTOR|IC\.PRTCT|SURG)/.test(t)) return 'protection';
  if (/^(RSNR|RESONATOR|DSCR)/.test(t)) return 'clock';
  if (/^(L\.|FL\.|LED|PHOT)/.test(t)) return 'opto';
  return 'hardware';
}

// ---------- flags ----------
export interface CheckReason {
  label: string;
  text: string;
  kind?: SrcKind;
  confidence?: Confidence;
  basis?: string;
}
const ODDITY = /misprint|truncat|cut off|not the |third consecutive|redundant|indistinguishable|printed '15p'|odd|\bsic\b|not 'TRANS\.PWR'|although/i;

/** Reasons to double-check a row: extractor `uncertain`/`sic`/`discrepancy` flags, errata and printing oddities. */
export function checkReasons(r: CatRow): CheckReason[] {
  const out: CheckReason[] = [];
  if (r.uncertain) out.push({ label: 'Uncertain reading', text: r.note ?? 'The extractor marked this row as uncertain.' });
  if (r.sic) out.push({ label: 'Printed as shown (sic)', text: typeof r.sic === 'string' ? r.sic : r.note ?? 'Transcribed exactly as printed, although it looks wrong.' });
  if (r.discrepancy) out.push({ label: 'Disagrees with another page', text: typeof r.discrepancy === 'string' ? r.discrepancy : r.note ?? 'This row disagrees with another part of the manual.' });
  if (r.manualErratum) {
    const confirmed = r.manualErratum.corrected;
    out.push({
      label: confirmed ? 'Misprint in the manual' : 'Probable misprint in the manual',
      text: confirmed
        ? `Printed “${r.manualErratum.printed ?? '?'}”; another page of the manual gives “${confirmed}”.${r.note ? ` ${r.note}` : ''}`
        : `Printed “${r.manualErratum.printed ?? '?'}”, probably meant “${r.manualErratum.probable ?? '?'}”.`,
      kind: r.manualErratum.kind ?? 'derived', confidence: r.manualErratum.confidence, basis: r.manualErratum.basis,
    });
  }
  if (r.partNoConflict) {
    out.push({ label: 'Two part numbers in the manual', text: r.partNoConflict.note, kind: r.partNoConflict.kind ?? 'derived', confidence: r.partNoConflict.confidence });
  }
  if (r.xref?.deviceType) {
    out.push({
      label: 'Description cut short in the print',
      text: `Printed “${r.desc ?? ''}”. The schematic and pin chart name the device ${r.xref.deviceType}. Order by the Yamaha part number.`,
      kind: r.xref.kind ?? 'derived', confidence: r.xref.confidence, basis: r.xref.basis,
    });
  }
  if (!out.length && r.note && ODDITY.test(r.note)) out.push({ label: 'Printing oddity', text: r.note });
  return out;
}
export const hasCheck = (r: CatRow) => checkReasons(r).length > 0;

// ---------- plain language ----------
/** Short friendly name of a type code (beginner wording, general knowledge). */
const FRIENDLY: Record<string, string> = {
  'C.EL': 'Electrolytic capacitor', 'C.A.EL.CHP': 'Surface-mount electrolytic capacitor', 'C.TNTL': 'Tantalum capacitor',
  'C.CE': 'Ceramic capacitor', 'C.CE.M.CHP': 'Surface-mount ceramic capacitor', 'C.CE.TUBLR': 'Tubular ceramic capacitor',
  'C.CE.SMI': 'Semiconductive ceramic capacitor', 'C.CE.SAFTY': 'Mains-rated safety ceramic capacitor', 'C.MICA': 'Mica capacitor',
  'C.MYLAR': 'Mylar (polyester) film capacitor', 'C.MYLAR.ML': 'Stacked Mylar film capacitor', 'C.POL': 'Polyester film capacitor',
  'C.POLY': 'Polyethylene film capacitor', 'C.PP': 'Polypropylene film capacitor', 'C.TRIM': 'Trimmer capacitor',
  'R.CAR.FP': 'Fire-proof carbon-film resistor (not fusible)', 'R.FUS': 'Fusible resistor', 'R.MTL.OXD': 'Metal-oxide resistor', 'R.MTL.FLM': 'Metal-film resistor',
  'R.MTL.PLAT': 'Metal-plate power resistor', 'R.WW': 'Wire-wound power resistor', 'R.CAR': 'Carbon resistor', 'R.CAR.CHP': 'Chip resistor', 'R.MTL.CHP': 'Chip metal-film resistor',
  VR: 'Potentiometer (knob)', 'VR.TRIM': 'Trimmer (screwdriver preset)', 'VR.MTR': 'Motor-driven volume control',
  TR: 'Transistor', 'TR.CHP': 'Surface-mount transistor', 'TR.DGT': 'Digital transistor (built-in resistors)', FET: 'Field-effect transistor',
  DIODE: 'Diode', 'DIODE.ZENR': 'Zener diode', 'DIODE.BRG': 'Bridge rectifier', 'DIODE.SHOT': 'Schottky diode',
  IC: 'Integrated circuit (chip)', COIL: 'Coil (inductor)', 'TRANS.PWR': 'Power transformer', TRANS: 'Transformer', 'FLTR.LC': 'Coil-and-capacitor filter',
  'CN.BS.PIN': 'Pin header (board connector)', CN: 'Connector', 'CN.DIN': 'DIN socket', 'CN.OUTLET': 'AC outlet', 'JACK.PIN': 'RCA (phono) socket block', 'JACK.PHONE': 'Headphone jack',
  'TERM.WRAP': 'Wire terminal', 'TERM.SP': 'Speaker terminal', 'TERM.GND': 'Ground terminal', 'SOCKET.IC': 'IC socket',
  'SW.TACT': 'Push-button (tact) switch', 'SW.SLIDE': 'Slide switch', 'SW.PUSH': 'Push switch', 'SW.RT': 'Rotary switch', 'SW.RT.ENC': 'Rotary encoder', RELAY: 'Relay',
  FUSE: 'Fuse', 'HOLDER.FUS': 'Fuse holder', 'CLIP.FUSE': 'Fuse clip', POSISTOR: 'Posistor (PTC temperature sensor)',
  'RSNR.CRYS': 'Quartz crystal', 'RSNR.CE': 'Ceramic resonator', RESONATOR: 'Resonator',
  'L.DTCT': 'Light-receiving module', 'L.EMIT': 'Light-emitting module', 'FL.DSPLY': 'Fluorescent display tube',
  'P.C.B.': 'Complete circuit-board assembly', 'HEAT.SINK': 'Heat sink', 'SCR.TERM': 'Screw terminal', 'SCR.BND.HD': 'Screw', PIN: 'Contact pin',
  SUPRT: 'Support', SHEET: 'Insulating sheet', 'JUMPER.TST': 'Test-point jumper',
};

export function friendlyType(type: string | undefined, info?: TypeInfo): string {
  if (!type) return 'Part';
  if (FRIENDLY[type]) return FRIENDLY[type]!;
  if (info?.meaning) return info.meaning.charAt(0) + info.meaning.slice(1).toLowerCase();
  return type;
}

const withSpace = (v: string) => v.replace(/(\d)\s*(µF|pF|nF|F|V|Ω|kΩ|KΩ|MΩ|W|A|mA|MHz|kHz|µH|mH|H)\b/g, '$1 $2').replace(/(\d)(KΩ|kΩ|MΩ|Ω)/g, '$1 $2');

/** One plain sentence: "Electrolytic capacitor, 47 µF, rated 50 V." */
export function describe(r: CatRow, types: Record<string, TypeInfo>): string {
  const name = r.isAssembly ? `Complete ${r.board} circuit-board assembly` : friendlyType(r.type, r.type ? types[r.type] : undefined);
  const bits: string[] = [];
  const value = r.value ?? r.decoded?.value ?? r.derived?.value;
  const rating = r.rating ?? r.decoded?.rating ?? r.derived?.rating;
  const cat = r.cat;
  if (cat === 'transistor' || cat === 'diode' || cat === 'ic') {
    const model = r.xref?.deviceType ?? r.model ?? r.desc;
    if (model && model !== 'CPU') bits.push(`type ${model}`);
    if (r.desc === 'CPU') bits.push('the programmed system microprocessor');
    if (cat === 'diode' && value && /V$/.test(value)) bits.push(`holds ${withSpace(value)}`);
  } else if (!r.isAssembly) {
    if (value) bits.push(withSpace(value));
    if (rating) bits.push(/V$/.test(rating) ? `rated ${withSpace(rating)}` : withSpace(rating));
    if (!value && !rating && r.desc) bits.push(r.desc);
  }
  return `${name}${bits.length ? `, ${bits.join(', ')}` : ''}.`;
}

export interface ValueNote {
  term: string;
  text: string;
}
/** Beginner explanations of the numbers on a row (general electronics knowledge). */
export function valueNotes(r: CatRow): ValueNote[] {
  const out: ValueNote[] = [];
  const value = r.value ?? r.decoded?.value ?? r.derived?.value;
  const rating = r.rating ?? r.decoded?.rating ?? r.derived?.rating;
  const cap = r.cat.startsWith('cap');
  if (cap && value) {
    out.push({ term: withSpace(value), text: 'Capacitance: how much electric charge it can store. µF = microfarad (a millionth of a farad); pF = picofarad (a millionth of a µF). A replacement must have the same capacitance.' });
  }
  if (cap && rating && /V$/.test(rating)) {
    out.push({ term: withSpace(rating), text: 'Voltage rating: the highest voltage the capacitor is built to withstand. A replacement may have the same or a higher rating, never lower (and must fit the space).' });
  }
  if (r.cat === 'cap-el') {
    out.push({ term: 'Polarity', text: 'Electrolytic capacitors have a + and a − leg. Fit the new one the same way round as the old one: the stripe on the can marks the − side.' });
  }
  if ((r.cat === 'resistor' || r.cat === 'pot') && value) {
    out.push({ term: withSpace(value), text: 'Resistance: how strongly it limits current, in ohms (Ω). kΩ = thousand ohms, MΩ = million ohms.' });
  }
  if (r.cat === 'resistor' && rating && /W$/.test(rating)) {
    out.push({ term: withSpace(rating), text: 'Power rating: how much heat it can get rid of safely. The replacement must be the same type and at least the same wattage.' });
  }
  if (r.cat === 'protection' && value && /A$/.test(value)) {
    out.push({ term: withSpace(value), text: 'Current rating: the fuse blows above this current. Never fit a bigger fuse; a blown fuse means something else has failed.' });
  }
  if (r.type === 'DIODE.ZENR' && value) {
    out.push({ term: withSpace(value), text: 'Zener voltage: the fixed voltage this diode holds across itself.' });
  }
  if (r.rank) {
    out.push({ term: r.rank, text: 'Gain classes (hFE rank): the letters the maker stamps after the type to sort parts by gain. A replacement should carry one of these letters; matched pairs should share the same letter.' });
  }
  if (r.type === 'CN.BS.PIN' || r.type === 'TERM.WRAP' || r.type === 'JACK.PIN') {
    const m = /(\d+)P\b/.exec(r.desc ?? '');
    if (m) out.push({ term: `${m[1]}P`, text: `${m[1]} pins / contacts.` });
  }
  return out;
}

// ---------- market + BOM helpers ----------
export const appliesTo = (r: { markets?: string[] }, market: Market | null) => appliesToMarket(r.markets, market);

/** BOM key: "BOARD:REF" (same as the inspector) or "BOARD:REF@PARTNO" when the ref has market variants. */
export function bomKeyFor(r: CatRow): string {
  if (!r.ref) return r.partNo;
  const k = refKey(r.ref, r.board);
  return r.siblings > 1 ? `${k}@${r.partNo}` : k;
}
export const bomDesc = (r: CatRow) => `${r.type ?? ''} ${r.desc ?? ''}${r.remarks ? ` ${r.remarks}` : ''}`.trim();

// ---------- electrolytic capacitor list ----------
export interface CapGroup {
  value: string;
  rating: string;
  uf: number;
  volts: number;
  rows: CatRow[];
  partNos: string[];
}
const parseUf = (v: string) => {
  const m = /([\d.]+)\s*(µF|uF|pF|nF|F)/i.exec(v);
  if (!m) return 0;
  const n = Number(m[1]);
  const u = m[2]!.toLowerCase();
  return u === 'pf' ? n / 1e6 : u === 'nf' ? n / 1e3 : u === 'f' ? n * 1e6 : n;
};
export const isElectrolytic = (r: CatRow) => r.cat === 'cap-el' && !r.isAssembly && !!r.ref;

export function electrolyticGroups(rows: CatRow[], board: string | null, market: Market | null): CapGroup[] {
  const map = new Map<string, CapGroup>();
  for (const r of rows) {
    if (!isElectrolytic(r)) continue;
    if (board && r.bk !== board) continue;
    if (!appliesTo(r, market)) continue;
    const value = r.value ?? r.desc ?? '?';
    const rating = r.rating ?? '';
    const k = `${value}|${rating}`;
    let g = map.get(k);
    if (!g) {
      g = { value, rating, uf: parseUf(value), volts: Number.parseFloat(rating) || 0, rows: [], partNos: [] };
      map.set(k, g);
    }
    g.rows.push(r);
    if (!g.partNos.includes(r.partNo)) g.partNos.push(r.partNo);
  }
  return [...map.values()].sort((a, b) => a.uf - b.uf || a.volts - b.volts);
}

// ---------- loading ----------
interface RawCatalogue {
  rows: Omit<CatRow, 'hay' | 'cat' | 'siblings'>[];
  types?: Record<string, TypeInfo>;
  legend?: LegendItem[];
  notes?: PageNote[];
  resistors?: ResistorTables;
  mechanical?: Mechanical;
}
interface RawPartsFile {
  rows?: Omit<CatRow, 'hay' | 'cat' | 'siblings' | 'id' | 'bk' | 'file'>[];
  abbreviations?: { abbr: string; meaning?: string; explain?: string; explainKind?: SrcKind; explainConfidence?: Confidence; src?: SrcObject }[];
  markLegend?: LegendItem[];
  chipResistors?: ResistorTables['chip'];
  carbonResistors?: ResistorTables['carbon'];
}

/** Fallback when derived/parts-catalogue has not been generated: read the four raw files. */
async function loadRaw(): Promise<RawCatalogue> {
  const files = await loadAll<RawPartsFile>(['manual/parts-a', 'manual/parts-b', 'manual/parts-c', 'manual/parts-d']);
  if (!files.length) throw new DataMissingError('manual/parts-a');
  const out: RawCatalogue = { rows: [], types: {}, legend: [] };
  for (const { path, data } of files) {
    (data.rows ?? []).forEach((r, i) => out.rows.push({ ...r, id: `${path.slice(-1)}${i}`, bk: boardKey(r.board), file: path }));
    for (const a of data.abbreviations ?? []) out.types![a.abbr] ??= { meaning: a.meaning, explain: a.explain, kind: a.explainKind ?? 'general', confidence: a.explainConfidence, src: a.src, inTable: true };
    out.legend!.push(...(data.markLegend ?? []));
    if (data.chipResistors || data.carbonResistors) out.resistors = { chip: data.chipResistors, carbon: data.carbonResistors };
  }
  return out;
}

function enrich(raw: RawCatalogue): Catalogue {
  const types = raw.types ?? {};
  const counts = new Map<string, number>();
  for (const r of raw.rows) if (r.ref) counts.set(`${r.bk}:${normRef(r.ref)}`, (counts.get(`${r.bk}:${normRef(r.ref)}`) ?? 0) + 1);
  const rows: CatRow[] = raw.rows.map((r) => {
    const t = r.type ? types[r.type] : undefined;
    const hay = norm([r.ref, r.refBase, r.partNo, r.type, t?.meaning, r.desc, r.descPrinted, r.value, r.rating, r.model, r.remarks, r.bk].filter(Boolean).join(' '));
    return { ...r, hay, cat: categoryOf(r.type), siblings: r.ref ? counts.get(`${r.bk}:${normRef(r.ref)}`) ?? 1 : 1 };
  });
  const byPartNo = new Map<string, CatRow[]>();
  const byRef = new Map<string, CatRow[]>();
  const boards: string[] = [];
  for (const r of rows) {
    const pk = norm(r.partNo);
    (byPartNo.get(pk) ?? byPartNo.set(pk, []).get(pk)!).push(r);
    if (r.ref) {
      const rk = `${r.bk}:${normRef(r.ref)}`;
      (byRef.get(rk) ?? byRef.set(rk, []).get(rk)!).push(r);
    }
    if (!boards.includes(r.bk)) boards.push(r.bk);
  }
  return { rows, types, legend: raw.legend ?? [], notes: raw.notes ?? [], resistors: raw.resistors, mechanical: raw.mechanical, boards, byPartNo, byRef };
}

let catPromise: Promise<Catalogue> | null = null;
export function loadCatalogue(): Promise<Catalogue> {
  if (!catPromise) {
    catPromise = loadData<RawCatalogue>('derived/parts-catalogue')
      .catch((e: unknown) => (e instanceof DataMissingError ? loadRaw() : Promise.reject(e)))
      .then(enrich);
    catPromise.catch(() => (catPromise = null));
  }
  return catPromise;
}

export function useCatalogue(): { cat: Catalogue | undefined; loading: boolean; missing: boolean; error: Error | undefined } {
  const [st, setSt] = useState<{ cat: Catalogue | undefined; loading: boolean; missing: boolean; error: Error | undefined }>({ cat: undefined, loading: true, missing: false, error: undefined });
  useEffect(() => {
    let live = true;
    loadCatalogue().then(
      (cat) => live && setSt({ cat, loading: false, missing: false, error: undefined }),
      (error: Error) => live && setSt({ cat: undefined, loading: false, missing: error instanceof DataMissingError, error }),
    );
    return () => {
      live = false;
    };
  }, []);
  return st;
}

/** Rows for a board-scoped designator. */
export const rowsForRef = (cat: Catalogue, ref: string, board: string) => cat.byRef.get(`${boardKey(board)}:${normRef(ref)}`) ?? [];

// ---------- hazards ----------
export interface Hazard {
  title: string;
  text: string;
  kind: 'derived' | 'general';
  basis: string;
}
const refNum = (ref: string | null) => Number(/\d+/.exec(ref ?? '')?.[0] ?? NaN);
/** Mains / stored-charge warnings for the parts where they apply (shown before any action). */
export function hazardFor(r: CatRow): Hazard | undefined {
  const n = refNum(r.ref);
  if (r.bk === 'VIDEO' && n >= 101 && n <= 109) {
    return {
      title: 'Mains voltage',
      text: 'This part sits in the mains-entry and standby-supply section of the VIDEO board, which is at mains potential whenever the amplifier is plugged in. Unplug it and wait before touching anything here.',
      kind: 'derived',
      basis: 'Reference numbers 101–109 on the VIDEO board are the mains entry and standby supply (sub transformer T101, relay RY101, mains fuses F101/F102, across-the-line capacitor C104, AC outlet TE101): parts list pdf 75–77 and the SUB POWER SUPPLY block of the VIDEO schematic (pdf 60).',
    };
  }
  if (r.cat === 'cap-el') {
    const v = r.value ?? '';
    const m = /([\d.]+)\s*µF/.exec(v);
    const uf = m ? Number(m[1]) : 0;
    const volts = Number.parseFloat(r.rating ?? '0');
    if (uf >= 1000 && volts >= 25) {
      return {
        title: 'Stored charge',
        text: `A ${v} ${r.rating ?? ''} supply capacitor can hold a charge long after the amplifier is unplugged. Discharge it through a suitable resistor and confirm 0 V with a meter before touching or desoldering it.`,
        kind: 'general',
        basis: 'General electronics safety practice for large electrolytic capacitors (1000 µF or more at 25 V or more).',
      };
    }
  }
  return undefined;
}
