/*
 * Data model for the circuit-boards section.
 *
 * Everything is derived at runtime from whatever PCB files exist (manual/pcb-*.json, still being completed by
 * the extraction agents), plus internal-view (where each board sits), disassembly (how to reach it), the parts
 * list (counts, electrolytics), adjustments (idling current) and refs.json (positions from other passes).
 * Data is untrusted: every optional field is guarded.
 */
import { useEffect, useMemo, useState } from 'react';
import { loadAll, loadData, useDataFiles } from '../../lib/data.ts';
import { boardKey, loadRefs, normRef, refKind } from '../../lib/refs.ts';
import { slug } from '../../lib/links.ts';
import type { Bbox, Confidence, Levels, PartRow, PartsFile, Point, RefsFile, Src, SrcKind } from '../../lib/types.ts';

// ---------------------------------------------------------------- raw shapes (loose, guarded)

export interface DerivedSrc {
  kind?: SrcKind;
  basis?: string;
  confidence?: Confidence;
  src?: Src;
  url?: string;
}
export interface PcbConnection {
  label: string;
  direction?: string;
  otherBoard?: string;
  connectorRef?: string;
  at?: Point;
  labelAt?: Point;
  pins?: string[];
  pinsNote?: string;
  /** How to read `pins`: "foil lettering, verbatim" means the legend as printed, not verified net names. */
  pinsKind?: string;
  /** Electrical nets matched to the foil legend by position (derived; see `netMapSrc`). */
  netMap?: PcbNetMapRow[];
  netMapSrc?: DerivedSrc;
  /** The two ends of the cable number their contacts differently: match by signal name. */
  endNumberingNote?: string;
  carries?: string;
  carriesSrc?: DerivedSrc;
  plugLabel?: string;
  src?: Src;
}
export interface PcbNetMapRow {
  foilOrder: number;
  foilText: string;
  net: string;
  schematicPin?: number;
  role?: string;
}
export interface PcbLandmark {
  ref?: string;
  what?: string;
  at?: Point;
  bbox?: Bbox;
  part?: string;
  channel?: string;
  role?: string;
  uncertain?: boolean;
  note?: string;
  whatSrc?: DerivedSrc;
  src?: Src;
}
export interface PcbMeasure {
  ref: string;
  at?: Point;
  how?: string;
  probePoints?: Point[];
  refAsPrintedInAdjustmentTable?: string;
}
/** The printed trimmer procedure plus the corrected, safe order (steps) that replaces the old warm-up-then-adjust sentence. */
export interface PcbProcedure {
  /** As printed in the manual (scanned wording). */
  text?: string;
  textNote?: string;
  /** The corrected procedure as one numbered string ("1. ... 2. ..."). */
  plain?: string;
  steps?: string[];
  audience?: string;
  /** Where the shared version of the procedure lives. Internal path: never shown. */
  centralised?: string;
  src?: Src;
}
export interface PcbAdjustment {
  ref: string;
  label?: string;
  at?: Point;
  labelBbox?: Bbox;
  channel?: string;
  part?: string;
  measureAcross?: PcbMeasure[];
  rating?: string;
  procedure?: PcbProcedure;
  note?: string;
  src?: Src;
}
export interface PcbTestPoint {
  label: string;
  at?: Point;
  labelAt?: Point;
  describes?: string;
  ref?: string;
  where?: string;
  note?: string;
  src?: Src;
}
export interface PcbNote {
  text: string;
  plain?: string;
  at?: Point;
  bbox?: Bbox;
  appliesTo?: string;
  src?: Src;
}
export interface PcbView {
  id: string;
  board: string;
  bbox?: Bbox;
  side?: string;
  viewNote?: string;
  models?: string;
  modelsLabel?: string;
  variantOf?: string;
  differences?: { text?: string; src?: DerivedSrc | Src };
  labelBbox?: Bbox;
  layout?: { text?: string };
  connections?: PcbConnection[];
  landmarks?: PcbLandmark[];
  jackLabels?: { label: string; at?: Point; kind?: string }[];
  adjustments?: PcbAdjustment[];
  adjustmentsNote?: Levels & { src?: unknown };
  testPoints?: PcbTestPoint[];
  notes?: PcbNote[];
  src?: Src;
}
export interface PcbWaveform {
  id: string;
  where?: string;
  board?: string;
  settings?: Record<string, string>;
  settingsText?: string;
  figureBbox?: Bbox;
  captionBbox?: Bbox;
  description?: string;
  meaning?: Levels;
}
export interface PcbPage {
  pdfPage: number;
  manualPage?: string;
  title?: string;
  size?: [number, number];
  views: PcbView[];
  waveforms?: PcbWaveform[];
  notes?: PcbNote[];
}
export interface PcbBoardEntry {
  name: string;
  family?: string;
  function?: Levels & { src?: DerivedSrc };
  whereInUnit?: string | { text?: string; src?: DerivedSrc };
  views?: string[];
  connectsTo?: { board: string; via?: string; carries?: string; direction?: string }[];
  variants?: string | { text?: string };
  kind?: SrcKind;
  basis?: string;
  confidence?: Confidence;
}

/** Provenance of a board entry's plain-language text (the files put it in two places). */
export function entrySource(e: PcbBoardEntry | undefined): DerivedSrc | undefined {
  if (!e) return undefined;
  if (e.function?.src) return e.function.src;
  if (e.kind || e.basis) return { kind: e.kind ?? 'derived', basis: e.basis, confidence: e.confidence };
  return { kind: 'derived', basis: 'Written by the extractor from the board drawing, schematic and parts list.' };
}
export function entryWhere(e: PcbBoardEntry | undefined): { text: string; src?: DerivedSrc } | undefined {
  const w = e?.whereInUnit;
  if (!w) return undefined;
  if (typeof w === 'string') return { text: w, src: entrySource(e) };
  return w.text ? { text: w.text, src: w.src ?? entrySource(e) } : undefined;
}
export function entryVariants(e: PcbBoardEntry | undefined): string | undefined {
  const v = (typeof e?.variants === 'string' ? e.variants : e?.variants?.text)?.trim();
  return v && !/^(none|n\/a|-)\b/i.test(v) ? v : undefined;
}
export interface PcbFileX {
  _doc?: string;
  _pages?: number[];
  pages?: PcbPage[];
  boards?: PcbBoardEntry[];
}

export interface InternalCallout {
  n: number;
  label: string;
  at?: Point;
  target?: Point;
  side?: string;
  where?: string;
  beginner?: string;
  technician?: string;
  kind?: SrcKind;
  basis?: string;
  confidence?: Confidence;
  src?: Src;
}
export interface InternalViewFile {
  figure?: { pdfPage: number; bbox: Bbox; description?: string };
  callouts?: InternalCallout[];
  unlabelled?: { name: string; bbox: Bbox; beginner?: string; src?: Src }[];
  viewingAssumption?: { text?: string };
  boardNaming?: { text?: string; kind?: SrcKind; basis?: string; confidence?: Confidence };
}
export interface DisassemblyProcedure {
  n: number;
  title: string;
  beginner?: string;
  steps?: { id: string; text?: string; plain?: string; removes?: string }[];
  prerequisites?: number[];
  minimumPrerequisites?: { procedures?: number[] | null; status?: string; kind?: SrcKind; basis?: string; confidence?: Confidence };
  src?: Src;
}
export interface DisassemblyFile {
  procedures?: DisassemblyProcedure[];
  coverage?: { text?: string; kind?: SrcKind; basis?: string; confidence?: Confidence };
  safety?: { plain: string }[];
}
export interface IdlingRow {
  item: string;
  itemMeaning?: string;
  testPoint?: string;
  testRefs?: string[];
  testRefsPrinted?: string[];
  testRefsCorrected?: string[];
  measureAcross?: string;
  testPlain?: string;
  adjust?: string;
  adjustBoard?: string;
  boardInInternalView?: string;
  rating?: string;
  ratingMin_mV?: number;
  ratingMax_mV?: number;
  location?: string;
  uncertain?: boolean;
  note?: string;
  idleCurrent_mA?: { min?: number; max?: number; kind?: SrcKind; basis?: string; confidence?: Confidence };
  src?: Src;
}
export interface AdjustmentsFileX {
  idlingCurrent?: {
    precondition?: string;
    preconditionPlain?: string;
    preconditionWhy?: string;
    preconditionSrc?: Src;
    /** Nine steps; key by `id` (access, discharge, meter, clip, power, stop, warm, adjust, next). */
    procedure?: { n: number; id?: string; title?: string; plain: string }[];
    rows?: IdlingRow[];
    tableSrc?: Src;
  };
  testPointFigure?: {
    pdfPage: number;
    bbox: Bbox;
    description?: string;
    labels?: { text: string; at?: Point; symbolAt?: Point; type?: string; board?: string; channel?: string }[];
  };
}

// ---------------------------------------------------------------- static facts (labelled derived in the UI)

/** PDF pages of the printed-circuit-board section (manifest section "pcb"). */
export const PCB_FIRST = 42;
export const PCB_LAST = 53;
export const PCB_PAGES = Array.from({ length: PCB_LAST - PCB_FIRST + 1 }, (_, i) => PCB_FIRST + i);

/**
 * Which schematic sheet draws which board. Read from the sheet titles printed on pdfPages 54–61
 * ("SCHEMATIC DIAGRAM (DSP-5)" … "SCHEMATIC DIAGRAM (MAIN)").
 */
export const SCHEMATIC_SHEETS: { pdfPage: number; title: string; boards?: string[]; family?: string }[] = [
  { pdfPage: 54, title: 'DSP-5', boards: ['DSP (5)'] },
  { pdfPage: 55, title: 'DSP-2', boards: ['DSP (2)'] },
  { pdfPage: 56, title: 'DSP-1', boards: ['DSP (1)'] },
  { pdfPage: 57, title: 'FUNCTION', family: 'FUNCTION' },
  { pdfPage: 58, title: 'DSP-3, 4 & 6', boards: ['DSP (3)', 'DSP (4)', 'DSP (6)'] },
  { pdfPage: 59, title: 'TONE CON', family: 'TONE CONTROL' },
  { pdfPage: 60, title: 'VIDEO', family: 'VIDEO' },
  { pdfPage: 61, title: 'MAIN', family: 'MAIN' },
];
export const SCHEMATIC_BASIS = 'Sheet titles printed on pdfPages 54–61: SCHEMATIC DIAGRAM (DSP-5), (DSP-2), (DSP-1), (FUNCTION), (DSP-3, 4 & 6), (TONE CON), (VIDEO), (MAIN).';

export const normName = (s: string) => s.toUpperCase().replace(/^P\.?\s*C\.?\s*B\.?\s*/, '').replace(/\s+/g, ' ').replace(/\(\s*/g, '(').replace(/\s*\)/g, ')').trim();

export function schematicFor(board: string): (typeof SCHEMATIC_SHEETS)[number] | undefined {
  const n = normName(board);
  const fam = boardKey(board);
  return SCHEMATIC_SHEETS.find((s) => s.boards?.some((b) => normName(b) === n)) ?? SCHEMATIC_SHEETS.find((s) => s.family === fam);
}

export const FAMILY_ORDER = ['MAIN', 'VIDEO', 'FUNCTION', 'DSP', 'TONE CONTROL'];
export const FAMILY_TITLE: Record<string, string> = {
  MAIN: 'MAIN boards',
  VIDEO: 'VIDEO boards',
  FUNCTION: 'FUNCTION board',
  DSP: 'DSP boards',
  'TONE CONTROL': 'TONE CONTROL boards',
};

export const boardId = (name: string) => slug(normName(name).replace(/[()]/g, ' '));

// ---------------------------------------------------------------- component categories

export type Cat = 'electrolytic' | 'transistor' | 'ic' | 'connector' | 'trimmer' | 'testpoint' | 'other';
export const CATS: { id: Exclude<Cat, 'other'>; label: string; short: string }[] = [
  { id: 'electrolytic', label: 'Electrolytic capacitors', short: 'Electrolytics' },
  { id: 'transistor', label: 'Transistors', short: 'Transistors' },
  { id: 'ic', label: 'Integrated circuits', short: 'ICs' },
  { id: 'connector', label: 'Connectors and jacks', short: 'Connectors' },
  { id: 'trimmer', label: 'Trimmers', short: 'Trimmers' },
  { id: 'testpoint', label: 'Test points', short: 'Test points' },
];

/** A located thing on a board page (union of landmarks, connectors, trimmers, test points, refs.json positions). */
export interface Comp {
  id: string;
  ref?: string;
  /** Display label: the ref, or a test point name such as "Point ⑧". */
  label: string;
  /** Printed board name, e.g. "MAIN (1)". */
  board: string;
  viewId?: string;
  pdfPage: number;
  cat: Cat;
  at?: Point;
  bbox?: Bbox;
  what?: string;
  whatSrc?: DerivedSrc;
  landmark?: PcbLandmark;
  connection?: PcbConnection;
  adjustment?: PcbAdjustment;
  testPoint?: PcbTestPoint;
  /** This resistor is the test point of an idling-current adjustment. */
  measureFor?: PcbAdjustment;
  partType?: string;
  partDesc?: string;
  src?: Src;
}

export const compCenter = (c: Pick<Comp, 'at' | 'bbox'>): Point | undefined =>
  c.at ?? (c.bbox ? [c.bbox[0] + c.bbox[2] / 2, c.bbox[1] + c.bbox[3] / 2] : undefined);

const inBox = (p: Point | undefined, b: Bbox | undefined, pad = 60) =>
  Boolean(p && b && p[0] >= b[0] - pad && p[0] <= b[0] + b[2] + pad && p[1] >= b[1] - pad && p[1] <= b[1] + b[3] + pad);

function catFor(ref: string | undefined, partType: string | undefined, what: string | undefined): Cat {
  if (!ref) return 'other';
  const k = refKind(ref);
  if (k === 'Q') return 'transistor';
  if (k === 'IC') return 'ic';
  if (k === 'VR') return 'trimmer';
  if (k === 'CB' || k === 'CN' || k === 'W' || k === 'PJ' || k === 'JK' || k === 'J') return 'connector';
  if (k === 'C' && (partType === 'C.EL' || /electrolytic/i.test(what ?? ''))) return 'electrolytic';
  return 'other';
}

/** Build the located components of one page, merged and de-duplicated per (view, ref). */
export function pageComps(page: PcbPage | undefined, refs: RefsFile | null): Comp[] {
  if (!page) return [];
  const out = new Map<string, Comp>();
  const views = page.views ?? [];
  const viewFor = (p: Point | undefined, board?: string) =>
    views.find((v) => (!board || normName(v.board) === normName(board)) && inBox(p, v.bbox)) ?? views.find((v) => inBox(p, v.bbox));
  const partOf = (ref: string, board: string) => refs?.refs[`${boardKey(board)}:${normRef(ref)}`]?.parts?.[0];

  const upsert = (key: string, base: Omit<Comp, 'id' | 'cat'> & { cat?: Cat }) => {
    const prev = out.get(key);
    if (prev) {
      // merge: keep the first position, add what is missing
      out.set(key, {
        ...prev,
        at: prev.at ?? base.at,
        bbox: prev.bbox ?? base.bbox,
        what: prev.what ?? base.what,
        whatSrc: prev.whatSrc ?? base.whatSrc,
        landmark: prev.landmark ?? base.landmark,
        connection: prev.connection ?? base.connection,
        adjustment: prev.adjustment ?? base.adjustment,
        testPoint: prev.testPoint ?? base.testPoint,
        measureFor: prev.measureFor ?? base.measureFor,
        cat: prev.cat === 'other' && base.cat ? base.cat : prev.cat,
      });
      return;
    }
    const pt = base.ref ? partOf(base.ref, base.board) : undefined;
    const partType = base.partType ?? pt?.type;
    out.set(key, {
      ...base,
      id: key,
      partType,
      partDesc: base.partDesc ?? pt?.desc,
      cat: base.cat ?? catFor(base.ref, partType, base.what),
    });
  };

  for (const v of views) {
    const board = v.board;
    const k = (ref: string) => `${v.id}:${normRef(ref)}`;
    for (const a of v.adjustments ?? []) {
      if (!a?.ref) continue;
      upsert(k(a.ref), { ref: normRef(a.ref), label: normRef(a.ref), board, viewId: v.id, pdfPage: page.pdfPage, at: a.at, what: a.label, adjustment: a, cat: 'trimmer', src: a.src });
      for (const m of a.measureAcross ?? []) {
        if (!m?.ref) continue;
        upsert(k(m.ref), {
          ref: normRef(m.ref), label: normRef(m.ref), board, viewId: v.id, pdfPage: page.pdfPage, at: m.at,
          what: `Idling-current test point for ${a.channel ?? a.ref}`, measureFor: a, cat: 'testpoint', src: a.src,
        });
      }
    }
    for (const t of v.testPoints ?? []) {
      if (!t?.label) continue;
      upsert(`${v.id}:tp:${t.label}`, {
        label: `Point ${t.label}`, board, viewId: v.id, pdfPage: page.pdfPage, at: t.at, what: t.describes, testPoint: t, cat: 'testpoint', src: t.src,
      });
    }
    for (const c of v.connections ?? []) {
      if (!c) continue;
      const ref = c.connectorRef && /^[A-Z]+\d/i.test(c.connectorRef) ? normRef(c.connectorRef) : undefined;
      const key = ref ? k(ref) : `${v.id}:conn:${c.label}:${c.at?.join(',') ?? ''}`;
      upsert(key, {
        ref, label: ref ?? c.label, board, viewId: v.id, pdfPage: page.pdfPage, at: c.at ?? c.labelAt,
        what: c.label, connection: c, cat: 'connector', src: c.src,
      });
    }
    for (const l of v.landmarks ?? []) {
      if (!l?.ref) continue;
      const ref = normRef(l.ref);
      upsert(k(ref), { ref, label: ref, board, viewId: v.id, pdfPage: page.pdfPage, at: l.at, bbox: l.bbox, what: l.what, whatSrc: l.whatSrc, landmark: l, src: l.src });
    }
  }

  // positions from other passes (refs.json pcb locations on this page)
  if (refs) {
    for (const e of Object.values(refs.refs)) {
      for (const loc of e.pcb ?? []) {
        if (loc.pdfPage !== page.pdfPage) continue;
        const at = loc.at ?? (loc.bbox ? ([loc.bbox[0] + loc.bbox[2] / 2, loc.bbox[1] + loc.bbox[3] / 2] as Point) : undefined);
        const v = viewFor(at, loc.board ?? e.boardName);
        const board = v?.board ?? loc.board ?? e.boardName ?? e.board;
        const key = `${v?.id ?? 'page'}:${e.ref}`;
        if (out.has(key)) {
          const prev = out.get(key)!;
          if (!prev.bbox && loc.bbox) out.set(key, { ...prev, bbox: loc.bbox });
          continue;
        }
        upsert(key, { ref: e.ref, label: e.ref, board, viewId: v?.id, pdfPage: page.pdfPage, at: loc.at, bbox: loc.bbox, what: e.role, src: { pdfPage: page.pdfPage } });
      }
    }
  }
  return [...out.values()].filter((c) => c.at || c.bbox);
}

// ---------------------------------------------------------------- the board summary

export interface BoardSummary {
  name: string;
  id: string;
  family: string;
  views: { view: PcbView; pdfPage: number }[];
  pages: number[];
  entry?: PcbBoardEntry;
  callout?: InternalCallout;
  access: { procedures: DisassemblyProcedure[]; explicit: boolean };
  connections: (PcbConnection & { pdfPage: number })[];
  sheet?: (typeof SCHEMATIC_SHEETS)[number];
  located: number;
}

const BOARD_IN_TITLE = /(DSP|MAIN|VIDEO|FUNCTION|TONE\s*CON\w*)\s*P\.?\s*C\.?\s*B\.?\s*((?:\(\d+\)\s*(?:&|,|and)?\s*)+)/gi;

/** Boards that a disassembly procedure title names, e.g. "Removal of DSP P.C.B. (1) & (2)" → DSP (1), DSP (2). */
export function boardsInProcedure(title: string): string[] {
  const out: string[] = [];
  for (const m of title.matchAll(BOARD_IN_TITLE)) {
    const fam = m[1]!.toUpperCase().replace(/\s+/g, ' ');
    for (const n of m[2]!.matchAll(/\((\d+)\)/g)) out.push(normName(`${fam} (${n[1]})`));
  }
  return out;
}

export function buildBoards(pages: PcbPage[], files: PcbFileX[], iv: InternalViewFile | undefined, dis: DisassemblyFile | undefined, refs: RefsFile | null): BoardSummary[] {
  const map = new Map<string, BoardSummary>();
  const entries = files.flatMap((f) => f.boards ?? []);
  const get = (name: string) => {
    const n = normName(name);
    let b = map.get(n);
    if (!b) {
      b = {
        name: name.replace(/^P\.?\s*C\.?\s*B\.?\s*/i, '').trim(),
        id: boardId(name),
        family: boardKey(name),
        views: [],
        pages: [],
        access: { procedures: [], explicit: false },
        connections: [],
        located: 0,
      };
      map.set(n, b);
    }
    return b;
  };
  for (const p of pages) {
    for (const v of p.views ?? []) {
      if (!v?.board) continue;
      const b = get(v.board);
      b.views.push({ view: v, pdfPage: p.pdfPage });
      if (!b.pages.includes(p.pdfPage)) b.pages.push(p.pdfPage);
      for (const c of v.connections ?? []) {
        if (!c) continue;
        const dup = b.connections.some((x) => x.label === c.label && (x.connectorRef ?? '') === (c.connectorRef ?? ''));
        if (!dup) b.connections.push({ ...c, pdfPage: p.pdfPage });
      }
    }
    const comps = pageComps(p, refs);
    for (const c of comps) {
      const b = map.get(normName(c.board));
      if (b) b.located++;
    }
  }
  for (const e of entries) if (e?.name) get(e.name).entry = e;
  for (const c of iv?.callouts ?? []) {
    if (!/P\.?\s*C\.?\s*B/i.test(c.label)) continue;
    get(c.label).callout = c;
  }
  const procs = dis?.procedures ?? [];
  for (const b of map.values()) {
    const named = procs.filter((p) => boardsInProcedure(p.title).includes(normName(b.name)));
    if (named.length) {
      const last = named[named.length - 1]!;
      const need = last.minimumPrerequisites?.procedures ?? last.prerequisites ?? [];
      b.access = { procedures: [...procs.filter((p) => need.includes(p.n)), ...named], explicit: true };
    } else {
      b.access = { procedures: procs.filter((p) => p.n === 1), explicit: false };
    }
    b.sheet = schematicFor(b.name);
  }
  const famIdx = (f: string) => {
    const i = FAMILY_ORDER.indexOf(f);
    return i < 0 ? 99 : i;
  };
  const num = (n: string) => Number(/\((\d+)\)/.exec(n)?.[1] ?? 0);
  return [...map.values()].sort((a, b) => famIdx(a.family) - famIdx(b.family) || num(a.name) - num(b.name) || a.name.localeCompare(b.name));
}

// ---------------------------------------------------------------- loading

export interface BoardsModel {
  loading: boolean;
  files: { path: string; data: PcbFileX }[];
  pages: PcbPage[];
  boards: BoardSummary[];
  refs: RefsFile | null;
  iv?: InternalViewFile;
  dis?: DisassemblyFile;
  adj?: AdjustmentsFileX;
  /** pdfPages any PCB file claims to cover (`_pages`). */
  covered: Set<number>;
}

let cachedModel: Promise<Omit<BoardsModel, 'loading'>> | null = null;
let cachedPaths = '';

async function loadModel(paths: string[]): Promise<Omit<BoardsModel, 'loading'>> {
  const [files, refs, iv, dis, adj] = await Promise.all([
    loadAll<PcbFileX>(paths),
    loadRefs(),
    loadData<InternalViewFile>('manual/internal-view').catch(() => undefined),
    loadData<DisassemblyFile>('manual/disassembly').catch(() => undefined),
    loadData<AdjustmentsFileX>('manual/adjustments').catch(() => undefined),
  ]);
  const byPage = new Map<number, PcbPage>();
  const covered = new Set<number>();
  for (const f of files) {
    for (const n of f.data._pages ?? []) covered.add(n);
    for (const p of f.data.pages ?? []) {
      if (typeof p?.pdfPage !== 'number') continue;
      covered.add(p.pdfPage);
      const prev = byPage.get(p.pdfPage);
      // pdfPage 53 is split between two files: merge the views
      if (prev) byPage.set(p.pdfPage, { ...prev, views: [...prev.views, ...(p.views ?? [])], waveforms: [...(prev.waveforms ?? []), ...(p.waveforms ?? [])] });
      else byPage.set(p.pdfPage, { ...p, views: Array.isArray(p.views) ? p.views.filter((v) => v && v.id && v.board) : [] });
    }
  }
  const pages = [...byPage.values()].sort((a, b) => a.pdfPage - b.pdfPage);
  const boards = buildBoards(pages, files.map((f) => f.data), iv, dis, refs);
  return { files, pages, boards, refs, iv, dis, adj, covered };
}

export function useBoardsModel(): BoardsModel {
  const { files: idx, loading: idxLoading } = useDataFiles(/^manual\/pcb-[a-z0-9]+$/);
  const paths = idx.map((f) => f.path).sort();
  const key = paths.join('|');
  const [state, setState] = useState<BoardsModel>({ loading: true, files: [], pages: [], boards: [], refs: null, covered: new Set() });
  useEffect(() => {
    if (idxLoading) return;
    let live = true;
    if (!cachedModel || cachedPaths !== key) {
      cachedPaths = key;
      cachedModel = loadModel(paths);
    }
    cachedModel.then((m) => {
      if (m.files.length < paths.length) cachedModel = null; // a file failed (e.g. data being rebuilt): retry next time
      if (live) setState({ ...m, loading: false });
    });
    return () => {
      live = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, idxLoading]);
  return state;
}

// ---------------------------------------------------------------- parts list helpers

export interface FamilyParts {
  total: number;
  byCat: Record<string, number>;
  electrolytics: PartRow[];
}

export function familyParts(parts: PartsFile | undefined): Map<string, FamilyParts> {
  const m = new Map<string, FamilyParts>();
  const seenBy = new Map<string, Set<string>>();
  for (const r of parts?.rows ?? []) {
    if (!r?.ref || r.isAssembly) continue;
    const fam = boardKey(r.board);
    let f = m.get(fam);
    if (!f) {
      f = { total: 0, byCat: {}, electrolytics: [] };
      m.set(fam, f);
    }
    let seen = seenBy.get(fam);
    if (!seen) seenBy.set(fam, (seen = new Set()));
    if (r.type === 'C.EL') f.electrolytics.push(r);
    if (seen.has(r.ref)) continue;
    seen.add(r.ref);
    f.total++;
    const k = refKind(r.ref);
    f.byCat[k] = (f.byCat[k] ?? 0) + 1;
  }
  return m;
}

export function useParts(enabled = true) {
  const [parts, setParts] = useState<PartsFile | undefined>(undefined);
  const [missing, setMissing] = useState(false);
  useEffect(() => {
    if (!enabled) return;
    let live = true;
    loadData('derived/parts').then(
      (p) => live && setParts(p),
      () => live && setMissing(true),
    );
    return () => {
      live = false;
    };
  }, [enabled]);
  const fam = useMemo(() => familyParts(parts), [parts]);
  return { parts, fam, missing, loading: enabled && !parts && !missing };
}

/** Numeric µF value of a printed capacitance ("4700µF" → 4700, "0.47µF" → 0.47). */
export function microfarads(v: string | undefined): number {
  if (!v) return 0;
  const m = /([\d.]+)\s*(µ|u|μ|n|p)?F/i.exec(v);
  if (!m) return 0;
  const n = Number(m[1]);
  const unit = (m[2] ?? 'µ').toLowerCase();
  return unit === 'n' ? n / 1000 : unit === 'p' ? n / 1e6 : n;
}
