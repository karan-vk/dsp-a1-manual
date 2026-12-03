// bun run data
// Copies data/**/*.json into site/public/data/ (minified, same relative paths), tolerating missing and
// partial files, then generates:
//   data/index.json          list of available files (+ shape, counts, validation notes)  ← the app reads this first
//   data/derived/parts.json  all electrical parts-list rows merged, compact
//   data/refs.json           board-scoped designator index (parts + schematic/PCB/locator positions + IC ids)
//   data/search-index.json   MiniSearch index for the command palette
//   data/ocr/p-NN.json       compact OCR lines (+ word boxes for multi-word lines) per page
//   data/ocr/text.json       OCR line text only, for full-text search of the original scan
//   data/pages.json          printed-page overrides found in the extracted data
// Feature agents can add transformers as scripts/data/<feature>.ts (see CONTRIBUTING-AGENTS.md).
import { existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, relative } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import MiniSearch from 'minisearch';
import { boardKey, DESIGNATOR_FULL_RE, normRef, refKey, refKind } from '../src/lib/designators.ts';
import { SEARCH_OPTIONS } from '../src/lib/search-options.ts';
import type { DataIndexEntry, RefEntry, RefLocation, RefPartInfo, SearchDoc } from '../src/lib/types.ts';
import { pad2, FIRST_PAGE, LAST_PAGE, sectionOf } from './page-map.ts';
import { detectShape, validateFile } from './lib/rules.ts';
import { publicCopy } from './lib/public-text.ts';

const here = dirname(fileURLToPath(import.meta.url));
const ROOT = join(here, '..', '..');
const DATA = join(ROOT, 'data');
const OCR = join(ROOT, 'work', 'ocr');
const OUT = join(here, '..', 'public', 'data');
const t0 = Date.now();

type J = Record<string, unknown>;
const isObj = (v: unknown): v is J => typeof v === 'object' && v !== null && !Array.isArray(v);
const str = (v: unknown) => (typeof v === 'string' ? v : undefined);

function walkFiles(dir: string): string[] {
  if (!existsSync(dir)) return [];
  const out: string[] = [];
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    const p = join(dir, e.name);
    if (e.isDirectory()) out.push(...walkFiles(p));
    else if (e.name.endsWith('.json')) out.push(p);
  }
  return out;
}

rmSync(OUT, { recursive: true, force: true });
mkdirSync(OUT, { recursive: true });

const index: DataIndexEntry[] = [];
const files = new Map<string, unknown>(); // path (no ext) -> parsed json

function writeOut(path: string, data: unknown, meta: Partial<DataIndexEntry> = {}) {
  const file = join(OUT, `${path}.json`);
  mkdirSync(dirname(file), { recursive: true });
  const text = JSON.stringify(data);
  writeFileSync(file, text);
  index.push({ path, bytes: Buffer.byteLength(text), ...meta });
}

// ---------- 1. copy source data ----------
let invalid = 0;
for (const sub of ['manual', 'research', 'locator', 'synth']) {
  for (const f of walkFiles(join(DATA, sub))) {
    const path = relative(DATA, f).replace(/\\/g, '/').replace(/\.json$/, '');
    // The per-batch research files are merged into research/modern-parts.json; the app only needs the merged file.
    if (path.startsWith('research/modern-parts/')) continue;
    let data: unknown;
    try {
      data = JSON.parse(readFileSync(f, 'utf8'));
    } catch (e) {
      invalid++;
      console.warn(`  ! ${path}: invalid JSON (${(e as Error).message.slice(0, 80)}) (skipped, probably still being written)`);
      continue;
    }
    data = publicCopy(data); // no internal build paths in anything the app shows
    files.set(path, data);
    const meta = isObj(data) ? data : {};
    const shape = detectShape(path, data);
    const { problems, counts } = validateFile(path, data, shape);
    writeOut(path, data, {
      task: str(meta._task),
      doc: str(meta._doc)?.slice(0, 400),
      pages: Array.isArray(meta._pages) ? (meta._pages as number[]).filter((n) => typeof n === 'number') : undefined,
      shape,
      counts,
      problems: problems.length ? problems.slice(0, 30) : undefined,
    });
  }
}
console.log(`copied ${files.size} data files${invalid ? ` (${invalid} invalid, skipped)` : ''}`);

// ---------- 2. merged electrical parts ----------
interface PartRowLite {
  board: string; ref: string | null; partNo: string; type?: string; desc?: string; value?: string; rating?: string;
  remarks?: string; markets?: string[]; new?: boolean; safety?: boolean; notInAssy?: boolean; isAssembly?: boolean;
  uncertain?: boolean; src?: unknown; file: string;
}
const partRows: PartRowLite[] = [];
for (const [path, d] of files) {
  if (detectShape(path, d) !== 'parts' || !isObj(d) || !Array.isArray(d.rows)) continue;
  for (const r of d.rows as J[]) {
    if (!isObj(r) || typeof r.partNo !== 'string' || typeof r.board !== 'string') continue;
    partRows.push({
      board: r.board as string, ref: typeof r.ref === 'string' ? r.ref : null, partNo: r.partNo as string,
      type: str(r.type), desc: str(r.desc), value: str(r.value), rating: str(r.rating), remarks: str(r.remarks),
      markets: Array.isArray(r.markets) ? (r.markets as string[]) : undefined,
      new: r.new === true || undefined, safety: r.safety === true || undefined, notInAssy: r.notInAssy === true || undefined,
      isAssembly: r.isAssembly === true || undefined, uncertain: r.uncertain === true || undefined, src: r.src, file: path,
    });
  }
}
if (partRows.length) writeOut('derived/parts', { _doc: 'All electrical parts-list rows from data/manual/parts-*.json merged in file order. `file` names the source file.', rows: partRows }, { shape: 'parts', counts: { rows: partRows.length } });

// ---------- 3. refs.json ----------
const refs: Record<string, RefEntry> = {};
const boards: Record<string, { names: Set<string>; count: number }> = {};
function entry(ref: string, board: string): RefEntry {
  const key = refKey(ref, board);
  let e = refs[key];
  if (!e) {
    e = refs[key] = { ref: normRef(ref), board: boardKey(board), kind: refKind(ref) };
    const b = (boards[e.board] ??= { names: new Set(), count: 0 });
    b.count++;
  }
  boards[e.board]!.names.add(board);
  if (!e.boardName && /\(\d+\)/.test(board)) e.boardName = board;
  return e;
}
for (const r of partRows) {
  if (!r.ref || r.isAssembly) continue;
  for (const one of r.ref.split(/\s*[,/]\s*/)) {
    if (!DESIGNATOR_FULL_RE.test(normRef(one))) continue;
    const e = entry(one, r.board);
    const info: RefPartInfo = { partNo: r.partNo, type: r.type, desc: r.desc, value: r.value, rating: r.rating, remarks: r.remarks, markets: r.markets, safety: r.safety, new: r.new, src: r.src as RefPartInfo['src'] };
    (e.parts ??= []).push(info);
  }
}
// positions: walk every manual/locator object that has a designator and a position
function pageOf(o: J, ctx: { page?: number }): number | undefined {
  if (typeof o.pdfPage === 'number') return o.pdfPage;
  if (isObj(o.src) && typeof o.src.pdfPage === 'number') return o.src.pdfPage;
  if (Array.isArray(o.src) && typeof o.src[0] === 'number') return o.src[0];
  return ctx.page;
}
const isPoint = (v: unknown): v is [number, number] => Array.isArray(v) && v.length === 2 && v.every((n) => typeof n === 'number');
const isBox = (v: unknown): v is [number, number, number, number] => Array.isArray(v) && v.length === 4 && v.every((n) => typeof n === 'number');
let located = 0;
function walkPositions(node: unknown, ctx: { page?: number; board?: string; file: string }) {
  if (Array.isArray(node)) {
    for (const n of node) walkPositions(n, ctx);
    return;
  }
  if (!isObj(node)) return;
  const page = pageOf(node, ctx);
  const board = str(node.board) ?? ctx.board;
  const ref = str(node.ref);
  const at = isPoint(node.at) ? node.at : undefined;
  const bbox = isBox(node.bbox) ? node.bbox : undefined;
  if (ref && page && board && (at || bbox) && DESIGNATOR_FULL_RE.test(normRef(ref))) {
    const sec = sectionOf(page).id;
    if (sec === 'schematic' || sec === 'pcb') {
      const e = entry(ref, board);
      const loc: RefLocation = { pdfPage: page, at, bbox, board, from: ctx.file };
      const list = sec === 'schematic' ? (e.sch ??= []) : (e.pcb ??= []);
      if (!list.some((l) => l.pdfPage === loc.pdfPage && JSON.stringify(l.at ?? l.bbox) === JSON.stringify(loc.at ?? loc.bbox))) {
        list.push(loc);
        located++;
      }
      const role = str(node.role) ?? str(node.what) ?? str(node.function) ?? str(node.purpose);
      if (role && !e.role) e.role = role;
    }
  }
  for (const [k, v] of Object.entries(node)) {
    if (k === 'src' || k === '_doc') continue;
    if (typeof v === 'object' && v !== null) walkPositions(v, { ...ctx, page, board });
  }
}
for (const [path, d] of files) {
  if (!path.startsWith('manual/') && !path.startsWith('locator/')) continue;
  if (!isObj(d)) continue;
  const sheet = isObj(d.sheet) ? d.sheet : undefined;
  const page = typeof sheet?.pdfPage === 'number' ? sheet.pdfPage : undefined;
  const board = Array.isArray(sheet?.boards) && typeof sheet.boards[0] === 'string' ? (sheet.boards[0] as string) : undefined;
  walkPositions(d, { page, board, file: path });
}
// IC data ids
for (const [path, d] of files) {
  if (detectShape(path, d) !== 'ics' || !isObj(d)) continue;
  for (const ic of (d.ics as J[]) ?? []) {
    if (!isObj(ic) || typeof ic.ref !== 'string' || typeof ic.board !== 'string' || typeof ic.id !== 'string') continue;
    const e = entry(ic.ref, ic.board);
    e.ic = ic.id;
    if (!e.role && typeof ic.title === 'string') e.role = `${ic.partNumber ?? ''}: ${ic.title}`.trim();
  }
}
writeOut(
  'refs',
  {
    generated: new Date().toISOString(),
    boards: Object.fromEntries(Object.entries(boards).map(([k, v]) => [k, { names: [...v.names].sort(), count: v.count }])),
    refs,
  },
  { shape: 'refs', counts: { refs: Object.keys(refs).length, located } },
);
console.log(`refs: ${Object.keys(refs).length} designators on ${Object.keys(boards).length} boards, ${located} positions`);

// ---------- 4. search docs ----------
const docs: SearchDoc[] = [];
const seenIds = new Set<string>();
function addDoc(d: SearchDoc) {
  if (!d.title || seenIds.has(d.id)) return;
  seenIds.add(d.id);
  docs.push(d);
}
const slug = (s: string) => s.toLowerCase().normalize('NFKD').replace(/[^\w\s-]/g, '').trim().replace(/[\s_]+/g, '-').replace(/-+/g, '-');
const q = (o: Record<string, string | undefined>) => {
  const s = new URLSearchParams();
  for (const [k, v] of Object.entries(o)) if (v) s.set(k, v);
  return `?${s}`;
};

partRows.forEach((r, i) => {
  const bk = boardKey(r.board);
  if (r.ref && !r.isAssembly) {
    addDoc({ id: `part:${bk}:${r.ref}:${i}`, type: 'part', title: `${bk} · ${r.ref}`, subtitle: `${r.partNo}  ${r.type ?? ''} ${r.desc ?? ''}`.trim(), keywords: `${r.ref} ${r.partNo} ${r.board}`, text: r.remarks, url: `/parts${q({ board: bk, ref: r.ref })}` });
  } else {
    addDoc({ id: `part:${bk}:asm:${i}`, type: 'part', title: `${r.type ?? ''} ${r.desc ?? ''}`.trim() || r.partNo, subtitle: `${r.partNo} · ${r.board}${r.remarks ? ` ${r.remarks}` : ''}`, keywords: r.partNo, url: `/parts${q({ q: r.partNo })}` });
  }
});
for (const [path, d] of files) {
  if (!isObj(d)) continue;
  const shape = detectShape(path, d);
  if (shape === 'mechanical' && Array.isArray(d.rows)) {
    (d.rows as J[]).forEach((r, i) => {
      if (!isObj(r) || typeof r.partNo !== 'string') return;
      addDoc({ id: `mech:${i}`, type: 'part', title: `${str(r.desc) ?? r.partNo}`, subtitle: `${r.partNo}${r.ref ? ` · ref ${r.ref}` : ''} · mechanical`, keywords: `${r.partNo} ${r.ref ?? ''}`, url: `/parts${q({ q: r.partNo as string })}` });
    });
  }
  if (shape === 'ics') {
    for (const ic of (d.ics as J[]) ?? []) {
      if (!isObj(ic)) continue;
      const id = str(ic.id) ?? '';
      addDoc({ id: `ic:${id}`, type: 'ic', title: `${boardKey(str(ic.board))} · ${ic.ref} ${ic.partNumber ?? ''}`, subtitle: str(ic.title), keywords: `${ic.ref} ${ic.partNumber}`, url: `/ics/${encodeURIComponent(id)}` });
      for (const p of (ic.pins as J[]) ?? []) {
        if (!isObj(p)) continue;
        addDoc({ id: `pin:${id}:${p.pin}`, type: 'pin', title: `${ic.ref} pin ${p.pin} ${p.name ?? ''}`, subtitle: `${boardKey(str(ic.board))} · ${ic.partNumber ?? ''}: ${str(p.function) ?? str(p.portName) ?? ''}`, keywords: `${p.name ?? ''} ${p.port ?? ''}`, text: str(p.explain), url: `/ics/${encodeURIComponent(id)}#pin-${p.pin}` });
      }
    }
  }
  if (shape === 'schematic' && isObj(d.sheet)) {
    const pg = d.sheet.pdfPage as number;
    for (const r of (d.regions as J[]) ?? []) {
      if (!isObj(r) || typeof r.name !== 'string') continue;
      const b = isBox(r.bbox) ? r.bbox.join(',') : undefined;
      addDoc({ id: `region:${pg}:${r.id}`, type: 'region', title: r.name, subtitle: `${str(d.sheet.title) ?? 'Schematic'} · ${str(r.board) ?? ''}`, keywords: `${str(r.printedLabel) ?? ''} ${str(r.category) ?? ''} ${str(r.channel) ?? ''}`, text: str(r.beginner), url: `/schematics/${pg}${q({ focus: b })}` });
    }
  }
  if (shape === 'pcb') {
    for (const b of (d.boards as J[]) ?? []) {
      if (!isObj(b) || typeof b.name !== 'string') continue;
      const fn = isObj(b.function) ? str(b.function.beginner) : undefined;
      addDoc({ id: `board:${b.name}`, type: 'board', title: `P.C.B. ${b.name}`, subtitle: fn?.slice(0, 120), keywords: `${b.family ?? ''} board`, url: `/boards${q({ board: b.name })}` });
    }
  }
  if (path === 'manual/diag') {
    for (const m of (d.menuTable as J[]) ?? []) {
      if (!isObj(m)) continue;
      addDoc({ id: `diag:${m.no}`, type: 'diag', title: `DIAG ${m.no}. ${m.menu}`, subtitle: Array.isArray(m.subMenus) ? (m.subMenus as string[]).join(' · ') : undefined, keywords: 'diag self diagnosis menu', url: `/diag/${m.no}` });
    }
    for (const m of (d.menus as J[]) ?? []) {
      if (!isObj(m)) continue;
      addDoc({ id: `diag:${m.no}`, type: 'diag', title: `DIAG ${m.no}. ${m.name}`, subtitle: str(m.title), text: str(m.beginner), url: `/diag/${m.no}` });
      for (const sm of (m.subMenus as J[]) ?? []) {
        if (!isObj(sm) || typeof sm.name !== 'string') continue;
        addDoc({ id: `diag:${m.no}:${sm.name}`, type: 'diag', title: `${m.name} → ${sm.name}`, subtitle: `DIAG menu ${m.no}`, text: str(sm.text), url: `/diag/${m.no}${q({ sub: sm.name })}` });
        if (Array.isArray(sm.flLines)) {
          const t = (sm.flLines as string[]).map((l) => l.trim()).filter(Boolean).join(' / ');
          addDoc({ id: `fl:${m.no}:${sm.name}`, type: 'display', title: t, subtitle: `Front display in DIAG ${m.no} ${m.name}`, url: `/diag/${m.no}${q({ sub: sm.name })}` });
        }
      }
    }
    const prot = isObj(d.protection) ? d.protection : undefined;
    for (const p of (prot?.displays as J[]) ?? []) {
      if (!isObj(p) || typeof p.id !== 'string') continue;
      addDoc({ id: `prot:${p.id}`, type: 'display', title: p.id, subtitle: str(p.meaning) ?? str(p.cause) ?? 'Protection message', keywords: `protection shuts off ${str(p.signal) ?? ''}`, text: str(p.beginner), url: `/protection#${slug(p.id)}` });
    }
    for (const t of (d.troubleCauses as J[]) ?? []) {
      if (!isObj(t) || typeof t.symptom !== 'string') continue;
      addDoc({ id: `sym:${slug(t.symptom)}`, type: 'symptom', title: t.symptom, subtitle: 'Troubleshooter (DIAG causes table)', url: `/troubleshoot${q({ symptom: slug(t.symptom) })}` });
    }
  }
  if (path === 'manual/specs') {
    for (const g of (d.groups as J[]) ?? []) {
      if (!isObj(g)) continue;
      ((g.items as J[]) ?? []).forEach((it, i) => {
        if (!isObj(it)) return;
        addDoc({ id: `spec:${slug(str(g.title) ?? '')}:${i}`, type: 'spec', title: `${it.label}: ${it.value}`, subtitle: str(g.title), url: '/specs' });
      });
    }
  }
  if (path === 'manual/disassembly') {
    for (const p of (d.procedures as J[]) ?? []) {
      if (!isObj(p)) continue;
      addDoc({ id: `proc:dis:${p.n}`, type: 'procedure', title: `${p.n}. ${p.title}`, subtitle: 'Disassembly', url: `/disassembly#procedure-${p.n}` });
    }
  }
  if (path === 'manual/adjustments' && isObj(d.idlingCurrent)) {
    for (const r of (d.idlingCurrent.rows as J[]) ?? []) {
      if (!isObj(r)) continue;
      addDoc({ id: `adj:${r.item}`, type: 'procedure', title: `Idling current ${r.item}`, subtitle: `${r.adjust ?? ''} · ${r.rating ?? ''} · ${r.testPoint ?? ''}`, keywords: `bias idle ${(r.testRefs as string[] | undefined)?.join(' ') ?? ''}`, url: '/adjustments' });
    }
  }
  if (path.startsWith('synth/') && /glossary/.test(path)) {
    const arr = (Array.isArray(d) ? d : (d.terms ?? d.entries ?? [])) as J[];
    for (const t of arr) {
      if (!isObj(t) || typeof t.term !== 'string') continue;
      addDoc({ id: `gl:${slug(t.term)}`, type: 'glossary', title: t.term, subtitle: str(t.short) ?? str(t.beginner)?.slice(0, 140), url: `/glossary#${str(t.id) ?? slug(t.term)}` });
    }
  }
  if (path === 'research/unit') {
    for (const f of (d.faultReports as J[]) ?? []) {
      if (!isObj(f) || typeof f.symptom !== 'string') continue;
      addDoc({ id: `fault:${f.id}`, type: 'symptom', title: f.symptom, subtitle: `Reported fault (external) · ${str(f.model) ?? ''}`, text: str(f.reportedCause), url: `/troubleshoot${q({ symptom: slug(f.symptom) })}` });
    }
  }
}

// ---------- 5. feature transformers (scripts/data/*.ts) ----------
const featureDir = join(here, 'data');
const ctx = {
  dataDir: DATA,
  outDir: OUT,
  files,
  readJson: (path: string) => files.get(path.replace(/\.json$/, '')) ?? null,
  writeJson: (path: string, data: unknown) => writeOut(path.replace(/\.json$/, ''), data, { shape: 'generated' }),
  addSearchDocs: (list: SearchDoc[]) => list.forEach(addDoc),
};
if (existsSync(featureDir)) {
  for (const f of readdirSync(featureDir).filter((n) => /\.(ts|mjs|js)$/.test(n)).sort()) {
    try {
      const mod = (await import(pathToFileURL(join(featureDir, f)).href)) as { default?: (c: typeof ctx) => unknown };
      if (typeof mod.default === 'function') {
        await mod.default(ctx);
        console.log(`transformer ${f}: ok`);
      }
    } catch (e) {
      console.warn(`  ! transformer ${f} failed: ${(e as Error).message}`);
    }
  }
}

const ms = new MiniSearch<SearchDoc>(SEARCH_OPTIONS);
ms.addAll(docs);
writeOut('search-index', ms.toJSON(), { shape: 'search', counts: { docs: docs.length } });
console.log(`search index: ${docs.length} docs`);

// ---------- 6. OCR ----------
interface OcrWord { t: string; x: number; y: number; w: number; h: number }
interface OcrLine extends OcrWord { words?: OcrWord[]; conf?: number }
const text: Record<string, string[]> = {};
let ocrLines = 0;
const squash = (s: string) => s.toLowerCase().replace(/\s+/g, '');
for (let n = FIRST_PAGE; n <= LAST_PAGE; n++) {
  const f = join(OCR, `p-${pad2(n)}.json`);
  if (!existsSync(f)) continue;
  const d = JSON.parse(readFileSync(f, 'utf8')) as { width: number; height: number; lines: OcrLine[] };
  // The site shows no em dashes: OCR reads printed dashes as "—"; show them as a plain hyphen.
  for (const l of d.lines) {
    l.t = l.t.replaceAll('—', '-');
    for (const w of l.words ?? []) w.t = w.t.replaceAll('—', '-');
  }
  // OCR ran several passes (rotations); drop lines whose box sits inside a kept line that already contains the text
  const lines = d.lines.filter((l) => l.t && l.t.trim().length >= 2).sort((a, b) => b.w * b.h - a.w * a.h);
  const kept: OcrLine[] = [];
  for (const l of lines) {
    const area = l.w * l.h;
    const t = squash(l.t);
    const dup = kept.some((k) => {
      const ix = Math.max(0, Math.min(l.x + l.w, k.x + k.w) - Math.max(l.x, k.x));
      const iy = Math.max(0, Math.min(l.y + l.h, k.y + k.h) - Math.max(l.y, k.y));
      return (ix * iy) / area > 0.7 && squash(k.t).includes(t);
    });
    if (!dup) kept.push(l);
  }
  kept.sort((a, b) => (Math.abs(a.y - b.y) < 12 ? a.x - b.x : a.y - b.y));
  const compact = kept.map((l) => {
    const row: (string | number | (string | number)[][])[] = [l.t.trim(), l.x, l.y, l.w, l.h];
    if (l.words && l.words.length > 1) row.push(l.words.map((w) => [w.t, w.x, w.y, w.w, w.h]));
    return row;
  });
  writeOut(`ocr/p-${pad2(n)}`, { page: n, width: d.width, height: d.height, lines: compact }, { shape: 'ocr', counts: { lines: compact.length } });
  text[String(n)] = kept.map((l) => l.t.trim());
  ocrLines += kept.length;
}
writeOut('ocr/text', { _doc: 'OCR line text per pdf page; index i matches lines[i] in ocr/p-NN.json.', pages: text }, { shape: 'ocr-text', counts: { lines: ocrLines } });
console.log(`ocr: ${ocrLines} lines on ${Object.keys(text).length} pages`);

// ---------- 7. printed-page overrides ----------
const overrides: Record<string, { manualPage?: string; title?: string }> = {};
for (const [path, d] of files) {
  if (!isObj(d)) continue;
  if (isObj(d.sheet) && typeof d.sheet.pdfPage === 'number') {
    overrides[String(d.sheet.pdfPage)] = { manualPage: str(d.sheet.manualPage), title: str(d.sheet.title) };
  }
  if (detectShape(path, d) === 'pcb') {
    for (const p of (d.pages as J[]) ?? []) {
      if (isObj(p) && typeof p.pdfPage === 'number' && typeof p.manualPage === 'string') overrides[String(p.pdfPage)] = { manualPage: p.manualPage, title: str(p.title) };
    }
  }
}
writeOut('pages', { overrides }, { shape: 'pages', counts: { overrides: Object.keys(overrides).length } });

// ---------- index ----------
index.sort((a, b) => a.path.localeCompare(b.path));
const idxText = JSON.stringify({ generated: new Date().toISOString(), files: index }, null, 1);
writeFileSync(join(OUT, 'index.json'), idxText);
const total = index.reduce((s, f) => s + f.bytes, 0);
const problems = index.filter((f) => f.problems?.length);
console.log(`\npublic/data: ${index.length} files, ${(total / 1e6).toFixed(1)} MB · ${problems.length} files with notes (bun run validate) · ${((Date.now() - t0) / 1000).toFixed(1)} s`);
void statSync;
