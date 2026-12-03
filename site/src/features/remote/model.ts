/*
 * Remote control (RAV160) data model: types for data/manual/remote.json plus the lookups the UI needs.
 * Every field is optional because the data is untrusted and may be partial.
 */
import type { Bbox, Provenanced, Src } from '../../lib/types.ts';

// ---------------------------------------------------------------- remote state (the sliders and the lid)

export type Cover = 'open' | 'closed';
export type Sw1 = 'PARAMETER' | 'SET MENU';
export type Bank = 'A' | 'B' | 'C';
export type MacroSpeed = 'OFF' | 'QUICK' | 'SLOW';

export interface RemoteState {
  cover: Cover;
  sw1: Sw1;
  sw2: Bank;
  sw3: MacroSpeed;
}

export const DEFAULT_STATE: RemoteState = { cover: 'open', sw1: 'SET MENU', sw2: 'A', sw3: 'OFF' };
export const BANKS: Bank[] = ['A', 'B', 'C'];
export const SPEEDS: MacroSpeed[] = ['OFF', 'QUICK', 'SLOW'];

/** Column id in the key-action table for the current switch positions. */
export const actionColumn = (s: RemoteState) => (s.cover === 'open' ? `OPEN/${s.sw2}` : `CLOSE/${s.sw3}`);
/** Column id in the fixed-code table. */
export const codeColumn = (s: Pick<RemoteState, 'sw1' | 'sw2'>) => `${s.sw1}/${s.sw2}`;

// ---------------------------------------------------------------- raw data types

export interface Prov extends Provenanced {
  src?: Src;
}

export interface Discrepancy extends Prov {
  id: string;
  text: string;
}

export interface KeyDef extends Prov {
  no: number;
  name: string;
  at: [number, number];
  atOpenView?: [number, number];
  atClosedView?: [number, number];
  legendOnRemote?: string;
  underCover?: boolean;
  nameSrc?: Src;
}

export interface FixedRow extends Prov {
  key: number;
  name: string;
  codes: Record<string, string>;
}

export interface LearnRow extends Prov {
  key: number;
  name: string;
  learn: string;
  macro: string;
}

export interface ActionRow extends Prov {
  key: number;
  name: string;
  cells: Record<string, string>;
}

export interface LegendEntry extends Prov {
  code?: string;
  meaning?: string;
  plain?: string;
  text?: string;
  group?: string;
  prefix?: string;
  note?: string;
}

export interface OpenLightRow extends Prov {
  key: number;
  name: string;
  printed: Record<string, string>;
  leds: Record<string, string[]>;
}

export interface CloseLightRow extends Prov {
  key: number;
  name: string;
  printed: string;
  leds?: { led: string; condition: string }[];
}

export interface CtrlRow extends Prov {
  key: number;
  name: string;
  cells: Record<string, string>;
}

export interface MacroRow extends Prov {
  key: number;
  name: string;
  order: string[];
  steps: string[];
  plain?: string;
}

export interface Component extends Prov {
  ref: string;
  type: string;
  value?: string;
  role?: string;
  region?: string;
  at?: [number, number];
  label?: string;
  scan?: string;
  sense?: string;
  common?: string;
  roleProvenance?: Provenanced;
}

export interface KeyComponent {
  ref: string;
  type?: string;
  role?: string;
  at?: [number, number];
}

export interface Region extends Prov {
  id: string;
  name: string;
  bbox: Bbox;
  category?: string;
  beginner?: string;
  technician?: string;
  keyComponents?: KeyComponent[];
}

export interface IcPin extends Prov {
  pin: number;
  label?: string;
  net?: string;
}

export interface Ic extends Prov {
  ref: string;
  type?: string;
  function?: string;
  bbox?: Bbox;
  at?: [number, number];
  region?: string;
  pins?: IcPin[];
  typeNote?: Prov & { text?: string };
}

export interface MatrixLine {
  line: string;
  pin: number;
  keys: number[];
  switchContact?: string;
}

export interface FailureMode extends Prov {
  symptom: string;
  suspects?: string[];
  why?: string;
  check?: string;
}

export interface PartRow {
  ref: string | null;
  partNo: string;
  desc: string;
  desc2?: string;
  remarks?: string | null;
  markets?: string | null;
  new?: boolean;
  isAssembly?: boolean;
  explain?: string;
  src?: Src;
}

export interface RemoteData {
  model?: {
    partNo?: string;
    name?: string;
    type?: string;
    makerCode?: string;
    makerCodeNote?: Prov & { text?: string };
    typeSrc?: Src;
    batteries?: { text?: string; type?: string; src?: Src; typeSrc?: Src };
    src?: Src;
  };
  overview?: Prov & { beginner?: string; technician?: string; text?: string };
  schematic?: {
    pdfPage?: number;
    orientation?: string;
    summary?: Prov & { beginner?: string; technician?: string; text?: string };
    rails?: (Prov & { name: string; text?: string })[];
    ics?: Ic[];
    regions?: Region[];
    keyMatrix?: {
      note?: string;
      scanLines?: MatrixLine[];
      senseLines?: MatrixLine[];
      switchScanLine?: { line?: string; pin?: number; via?: string; note?: string };
      positionsNotDrawn?: { key: number; note?: string; uncertain?: boolean }[];
      testPoints?: { ref: string; on: string; at?: [number, number] }[];
    } & Prov;
    switchWiring?: (Prov & { ref: string; contacts?: Record<string, string>; common?: string; role?: string; at?: [number, number] })[];
    components?: Component[];
    testPoints?: { ref: string; on: string; at?: [number, number] }[];
    ledMap?: (Prov & { point: string; ref: string; resistor?: string; at?: [number, number] })[];
    notes?: { text: string; plain?: string; src?: Src }[];
    figures?: (Prov & { id: string; text?: string; plain?: string; note?: Prov & { text?: string } })[];
    signalPaths?: (Prov & { id: string; components?: string[]; text?: string })[];
    failureModes?: FailureMode[];
    src?: Src;
  };
  keyArrangement?: {
    description?: string;
    keys?: KeyDef[];
    switches?: (Prov & { name: string; positions?: string[]; plain?: string })[];
    ledPoints?: (Prov & { id: string; at?: [number, number]; uncertain?: boolean; note?: string })[];
    indicator?: { name?: string; at?: [number, number]; atOpenView?: [number, number]; legendOnRemote?: string };
    notes?: { text: string; plain?: string; src?: Src }[];
    annotations?: (Prov & { text?: string })[];
    src?: Src;
  };
  fixedCodes?: {
    rows?: FixedRow[];
    legend?: LegendEntry[];
    codeFormat?: Prov & { text?: string };
    codeFamilies?: LegendEntry[];
    notes?: (Prov & { text?: string })[];
    src?: Src;
  };
  learningMacro?: { rows?: LearnRow[]; legend?: LegendEntry[]; summary?: Prov & { text?: string }; src?: Src };
  keyActions?: { rows?: ActionRow[]; legend?: LegendEntry[]; summary?: Prov & { text?: string }; src?: Src };
  lightingPoint?: {
    intro?: Prov & { text?: string };
    coverOpen?: { rows?: OpenLightRow[] };
    coverClose?: { rows?: CloseLightRow[]; mergedCellNote?: string; mergedCellSrc?: Src };
    legend?: (Prov & { text?: string; plain?: string })[];
    summary?: Prov & { text?: string };
    src?: Src;
  };
  controlTransmission?: {
    text?: string;
    plain?: string;
    table?: { columns?: string[]; rows?: CtrlRow[] };
    legend?: (Prov & { text?: string; plain?: string })[];
    explain?: Prov & { text?: string };
    src?: Src;
  };
  allKeyLighting?: {
    text?: string;
    plain?: string;
    table?: { rows?: { label: string; cells: Record<string, string>; src?: Src }[] };
    explain?: Prov & { text?: string };
    src?: Src;
  };
  macroTransmission?: {
    text?: string;
    plain?: string;
    table?: { rows?: MacroRow[] };
    legend?: (Prov & { text?: string; plain?: string })[];
    explain?: Prov & { text?: string };
    src?: Src;
  };
  explodedView?: {
    description?: string;
    bbox?: Bbox;
    balloons?: { ref: string; at: [number, number]; src?: Src }[];
    balloonNote?: string;
    src?: Src;
  };
  partsTable?: { notes?: (Prov & { text?: string })[]; footnote?: { text?: string; plain?: string }; src?: Src };
  parts?: PartRow[];
  discrepancies?: Discrepancy[];
  crossReferences?: (Prov & { text: string; alsoSee?: number[] })[];
  stats?: Record<string, number>;
}

// ---------------------------------------------------------------- derived model

export interface KeyInfo {
  def: KeyDef;
  fixed?: FixedRow;
  learn?: LearnRow;
  action?: ActionRow;
  openLights?: OpenLightRow;
  closedLights?: CloseLightRow;
  macro?: MacroRow;
  /** Position in the key matrix (indices into scanLines / senseLines). */
  matrix?: { scn: MatrixLine; sen: MatrixLine };
  /** Does the key appear in the 58-row tables (keys 1–58)? */
  inTables: boolean;
}

export interface RemoteModel {
  keys: KeyInfo[];
  byNo: Map<number, KeyInfo>;
  /** Key-view coordinates for lamps Z1–Z19 (open view). Z11 has none in the drawing. */
  lamps: { id: string; at: [number, number] | null; uncertain?: boolean; note?: string }[];
  discrepancies: Map<string, Discrepancy>;
  legendAction: Map<string, LegendEntry>;
}

/** Discrepancy ids by key number, so the key panel can flag them in place. */
export const KEY_FLAGS: Record<number, string[]> = {
  2: ['lighting-cd'],
  10: ['z10-z11-drawing'],
  11: ['z10-z11-drawing'],
  27: ['undrawn-k27'],
  28: ['fixed-key-28'],
  41: ['action-41-42'],
  42: ['action-41-42'],
};

function fit(xs: number[], ys: number[]) {
  const n = xs.length;
  const mx = xs.reduce((a, b) => a + b, 0) / n;
  const my = ys.reduce((a, b) => a + b, 0) / n;
  let num = 0;
  let den = 0;
  xs.forEach((x, i) => {
    num += (x - mx) * (ys[i]! - my);
    den += (x - mx) ** 2;
  });
  const a = den ? num / den : 1;
  return { a, b: my - a * mx };
}

export function buildModel(d: RemoteData): RemoteModel {
  const defs = d.keyArrangement?.keys ?? [];
  const fixed = new Map((d.fixedCodes?.rows ?? []).map((r) => [r.key, r]));
  const learn = new Map((d.learningMacro?.rows ?? []).map((r) => [r.key, r]));
  const action = new Map((d.keyActions?.rows ?? []).map((r) => [r.key, r]));
  const open = new Map((d.lightingPoint?.coverOpen?.rows ?? []).map((r) => [r.key, r]));
  const close = new Map((d.lightingPoint?.coverClose?.rows ?? []).map((r) => [r.key, r]));
  const macro = new Map((d.macroTransmission?.table?.rows ?? []).map((r) => [r.key, r]));
  const scn = d.schematic?.keyMatrix?.scanLines ?? [];
  const sen = d.schematic?.keyMatrix?.senseLines ?? [];

  const keys: KeyInfo[] = defs.map((def) => {
    const s = scn.find((l) => l.keys.includes(def.no));
    const e = sen.find((l) => l.keys.includes(def.no));
    return {
      def,
      fixed: fixed.get(def.no),
      learn: learn.get(def.no),
      action: action.get(def.no),
      openLights: open.get(def.no),
      closedLights: close.get(def.no),
      macro: macro.get(def.no),
      matrix: s && e ? { scn: s, sen: e } : undefined,
      inTables: fixed.has(def.no) || action.has(def.no),
    };
  });

  // lamps are drawn in the numbered-key view; the open front view is the same drawing shifted a little
  const pairs = defs.filter((k) => k.atOpenView);
  const fx = fit(pairs.map((k) => k.at[0]), pairs.map((k) => k.atOpenView![0]));
  const fy = fit(pairs.map((k) => k.at[1]), pairs.map((k) => k.atOpenView![1]));
  const lamps = (d.keyArrangement?.ledPoints ?? []).map((l) => ({
    id: l.id,
    at: l.at ? ([l.at[0] * fx.a + fx.b, l.at[1] * fy.a + fy.b] as [number, number]) : null,
    uncertain: l.uncertain,
    note: l.note,
  }));

  return {
    keys,
    byNo: new Map(keys.map((k) => [k.def.no, k])),
    lamps,
    discrepancies: new Map((d.discrepancies ?? []).map((x) => [x.id, x])),
    legendAction: new Map((d.keyActions?.legend ?? []).filter((l) => l.code).map((l) => [l.code!, l])),
  };
}

// ---------------------------------------------------------------- action codes

export type SendKind = 'fixed' | 'fixedOrLearned' | 'learned' | 'source' | 'macro' | 'none';

/** What each printed action letter means (legend on PDF p.87), as flags the UI can use. */
export const ACTION_FLAGS: Record<string, { sends: SendKind; light: boolean; short: string }> = {
  A: { sends: 'fixed', light: false, short: 'Sends built-in code' },
  B: { sends: 'fixedOrLearned', light: false, short: 'Learned code, else built-in' },
  AS: { sends: 'fixed', light: true, short: 'Built-in code + lamps' },
  BS: { sends: 'fixedOrLearned', light: true, short: 'Learned or built-in + lamps' },
  CS: { sends: 'source', light: true, short: 'Follows the source + lamps' },
  G: { sends: 'learned', light: false, short: 'Learned code only' },
  GS: { sends: 'learned', light: true, short: 'Learned code only + lamps' },
  M: { sends: 'macro', light: false, short: 'Runs a macro' },
  MS: { sends: 'macro', light: true, short: 'Runs a macro + lamps' },
  NS: { sends: 'none', light: true, short: 'Lamps only' },
  '-': { sends: 'none', light: false, short: 'Nothing' },
};

export const ACTION_ORDER = ['A', 'B', 'AS', 'BS', 'CS', 'G', 'GS', 'M', 'MS', 'NS', '-'];

/** True for a lone em dash. Checked by code point so neither the source nor the bundle holds the literal character. Data may still use it for "no value". */
const isEmDash = (t: string) => t.length === 1 && t.charCodeAt(0) === 0x2014;

export function isDash(v: string | undefined | null) {
  return v == null || v.trim() === '' || isEmDash(v.trim()) || v.trim() === '-';
}

// ---------------------------------------------------------------- lamps for a key press

export interface Lamps {
  lit: string[];
  /** Lamps that light only when a code has been learned on another key (printed "K28-B"). */
  conditional: { led: string; cond: string }[];
  /** Plain note when the table gives no list for this press. */
  note?: string;
}

const splitLeds = (s: string) => s.split(/[,\s]+/).filter(Boolean);

export function lampsFor(info: KeyInfo, st: RemoteState, d: RemoteData): Lamps {
  const no = info.def.no;
  if (no === 62) {
    const row = d.allKeyLighting?.table?.rows?.[0];
    const txt = row?.cells[st.cover === 'open' ? 'OPEN' : 'CLOSE'] ?? '';
    const m = /Z(\d+)\s*~\s*Z(\d+)/.exec(txt);
    if (m) {
      const lit = Array.from({ length: Number(m[2]) - Number(m[1]) + 1 }, (_, i) => `Z${Number(m[1]) + i}`);
      return { lit, conditional: [] };
    }
    return { lit: [], conditional: [], note: 'The manual does not list which lamps the LIGHT key turns on.' };
  }
  if (st.cover === 'open') {
    const row = info.openLights;
    const leds = row?.leds?.[st.sw2];
    if (leds) return { lit: leds, conditional: [] };
    return { lit: [], conditional: [], note: 'The lighting table prints no lamps for this key.' };
  }
  const row = info.closedLights;
  if (row?.leds && row.leds.length) {
    const lit: string[] = [];
    const conditional: { led: string; cond: string }[] = [];
    for (const l of row.leds) {
      if (l.condition.trim() === '○') lit.push(l.led);
      else conditional.push({ led: l.led, cond: l.condition });
    }
    return { lit, conditional };
  }
  if (row) return { lit: [], conditional: [], note: row.printed };
  return { lit: [], conditional: [], note: 'The lighting table prints no lamps for this key.' };
}

/** All lamp ids a printed list can contain. */
export const allLampIds = (d: RemoteData) => (d.keyArrangement?.ledPoints ?? []).map((l) => l.id);
export { splitLeds };

// ---------------------------------------------------------------- macro / control step labels

/** "K28-A" -> { key: 28, bank: 'A' }; "K13" -> { key: 13 }; anything else -> null. */
export function parseStep(tok: string): { key: number; bank?: Bank } | null {
  const m = /^K(\d+)(?:-([ABC]))?$/.exec(tok.trim());
  if (!m) return null;
  return { key: Number(m[1]), bank: m[2] as Bank | undefined };
}

export function stepLabel(tok: string, model: RemoteModel): string {
  const p = parseStep(tok);
  if (!p) return tok;
  const k = model.byNo.get(p.key);
  const name = k?.def.name ?? `key ${p.key}`;
  return p.bank ? `${name} (key ${p.key}, bank ${p.bank})` : `${name} (key ${p.key})`;
}

// ---------------------------------------------------------------- key names and groups

export interface KeyGroup {
  id: string;
  name: string;
  keys: number[];
}

/** Our grouping of the 62 keys by where they sit on the drawing (page 86). */
export const KEY_GROUPS: KeyGroup[] = [
  { id: 'source', name: 'Source and effect keys', keys: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12] },
  { id: 'power', name: 'Power keys', keys: [13, 14, 15, 16] },
  { id: 'ring', name: 'Operation-control ring', keys: [17, 18, 19, 20] },
  { id: 'volume', name: 'Volume and mute', keys: [21, 22, 23] },
  { id: 'setup', name: 'Level, test, sleep, on-screen', keys: [24, 25, 26, 27] },
  { id: 'tape', name: 'Tape section', keys: [28, 29, 30, 31, 32, 33, 34, 35] },
  { id: 'disc', name: 'Disc section', keys: [36, 37, 38, 39, 40, 41, 42, 43] },
  { id: 'tuner', name: 'Tuner and presets', keys: [44, 45, 46] },
  { id: 'numbers', name: 'Number keys (sound fields)', keys: [47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58] },
  { id: 'learn', name: 'Learn, macro and clear', keys: [59, 60, 64] },
  { id: 'side', name: 'Side key', keys: [62] },
];

/** Short two-line labels for the keys drawn on the face. */
export const SHORT_LABEL: Record<number, string> = {
  1: 'TAPE',
  2: 'CD',
  3: 'TUNER',
  4: 'VCR 1',
  5: 'LD',
  6: 'TV/ DBS',
  7: 'VCR 2',
  8: 'DVD/ VCR 3',
  9: 'V-AUX',
  10: 'TAPE 2 MON',
  11: 'PHONO',
  12: 'EFFECT',
  13: 'SYSTEM POWER',
  14: 'POWER OFF',
  15: 'TV POWER',
  16: 'VCR POWER',
  17: '∧',
  18: '+ ▷▷|',
  19: '− |◁◁',
  20: '∨',
  21: 'VOL +',
  22: 'VOL −',
  23: 'MUTE',
  24: 'LEVEL',
  25: 'TEST',
  26: 'SLEEP',
  27: 'ON SCREEN',
  28: '▷',
  29: '▷▷',
  30: '◁◁',
  31: '□',
  32: 'A/B',
  33: 'REC/ PAUSE',
  34: 'DIR A',
  35: 'DIR B',
  36: '▷',
  37: '▷▷|',
  38: '|◁◁',
  39: '▯▯/□',
  40: 'DISC',
  41: 'STOP',
  42: '▷▷',
  43: '◁◁',
  44: 'A–E',
  45: 'PRESET +',
  46: 'PRESET −',
  59: 'MACRO',
  60: 'LEARN',
  64: 'CLEAR',
  62: 'LIGHT',
};

export const keyLabel = (k: KeyDef) => SHORT_LABEL[k.no] ?? k.name;

/** Display name used in lists: "28 · PLAY (tape)" so repeated names (PLAY ×2, STOP ×2) are distinguishable. */
export function keyTitle(k: KeyDef): string {
  const g = KEY_GROUPS.find((x) => x.keys.includes(k.no));
  const dup = g && (g.id === 'tape' || g.id === 'disc' || g.id === 'ring') ? ` · ${g.id === 'tape' ? 'tape' : g.id === 'disc' ? 'disc' : 'ring'}` : '';
  return `${k.name}${dup}`;
}

// ---------------------------------------------------------------- URL state

const SW1_PARAM: Record<string, Sw1> = { set: 'SET MENU', param: 'PARAMETER' };

export function stateFromParams(sp: URLSearchParams): RemoteState {
  const cover = sp.get('cover') === 'closed' ? 'closed' : 'open';
  const sw1 = SW1_PARAM[sp.get('sw1') ?? ''] ?? DEFAULT_STATE.sw1;
  const b = sp.get('sw2')?.toUpperCase();
  const sw2: Bank = b === 'B' || b === 'C' ? b : 'A';
  const m = sp.get('sw3')?.toUpperCase();
  const sw3: MacroSpeed = m === 'QUICK' || m === 'SLOW' ? m : 'OFF';
  return { cover, sw1, sw2, sw3 };
}

export function stateToParams(s: RemoteState, sp: URLSearchParams) {
  const set = (k: string, v: string | null) => (v == null ? sp.delete(k) : sp.set(k, v));
  set('cover', s.cover === DEFAULT_STATE.cover ? null : s.cover);
  set('sw1', s.sw1 === DEFAULT_STATE.sw1 ? null : s.sw1 === 'PARAMETER' ? 'param' : 'set');
  set('sw2', s.sw2 === DEFAULT_STATE.sw2 ? null : s.sw2);
  set('sw3', s.sw3 === DEFAULT_STATE.sw3 ? null : s.sw3.toLowerCase());
}

export type TabId = 'keys' | 'how' | 'fix' | 'circuit' | 'parts';
export const TAB_IDS: TabId[] = ['keys', 'how', 'fix', 'circuit', 'parts'];
export const parseTab = (v: string | null): TabId => (TAB_IDS.includes(v as TabId) ? (v as TabId) : 'keys');
