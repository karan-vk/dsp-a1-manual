// Shape detection + non-fatal validation shared by build-data.ts and validate.ts.
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { pad2 } from '../page-map.ts';

type J = Record<string, unknown>;
const isObj = (v: unknown): v is J => typeof v === 'object' && v !== null && !Array.isArray(v);
const here = dirname(fileURLToPath(import.meta.url));
const OCR = join(here, '..', '..', '..', 'work', 'ocr');

const sizes = new Map<number, [number, number]>();
function pageSize(n: number): [number, number] | undefined {
  if (sizes.has(n)) return sizes.get(n);
  const f = join(OCR, `p-${pad2(n)}.json`);
  if (!existsSync(f)) return undefined;
  const raw = readFileSync(f, 'utf8').slice(0, 300);
  const w = /"width":\s*(\d+)/.exec(raw);
  const h = /"height":\s*(\d+)/.exec(raw);
  if (!w || !h) {
    const d = JSON.parse(readFileSync(f, 'utf8')) as { width: number; height: number };
    sizes.set(n, [d.width, d.height]);
  } else sizes.set(n, [Number(w[1]), Number(h[1])]);
  return sizes.get(n);
}

export function detectShape(path: string, d: unknown): string {
  if (!isObj(d)) return Array.isArray(d) ? 'array' : 'unknown';
  if (/^manual\/parts/.test(path) && Array.isArray(d.rows)) return 'parts';
  if (path === 'manual/mechanical') return 'mechanical';
  if (Array.isArray(d.ics) && (d.ics as J[]).some((i) => isObj(i) && Array.isArray(i.pins) && typeof i.partNumber === 'string')) return 'ics';
  if (isObj(d.sheet) && Array.isArray(d.regions)) return 'schematic';
  if (Array.isArray(d.pages) && (d.pages as J[]).some((p) => isObj(p) && Array.isArray(p.views))) return 'pcb';
  if (path.startsWith('research/')) return 'research';
  if (path.startsWith('locator/')) return 'locator';
  if (path.startsWith('synth/')) return 'synth';
  return path.replace(/^manual\//, '');
}

/** Check every `src` and bbox in the file; check the minimum fields per shape. Never throws. */
export function validateFile(path: string, d: unknown, shape: string): { problems: string[]; counts: Record<string, number> } {
  const problems: string[] = [];
  const counts: Record<string, number> = {};
  let srcCount = 0;
  const badSrc = new Set<string>();
  const checkBox = (page: number, b: number[], where: string) => {
    const sz = pageSize(page);
    if (!sz) return;
    const [x, y, w, h] = b as [number, number, number, number];
    if (w <= 0 || h <= 0 || x < -20 || y < -20 || x + w > sz[0] + 20 || y + h > sz[1] + 20) badSrc.add(`${where}: bbox [${b.join(',')}] outside page ${page} (${sz[0]}×${sz[1]})`);
  };
  // `cited`: an enclosing object already names its outside source (url, sources[] or source.url).
  const walk = (n: unknown, where: string, depth: number, cited = false) => {
    if (depth > 40) return;
    if (Array.isArray(n)) {
      n.forEach((c, i) => walk(c, `${where}[${i}]`, depth + 1, cited));
      return;
    }
    if (!isObj(n)) return;
    const src = n.src;
    if (src !== undefined) {
      srcCount++;
      const one = (s: unknown, at: string) => {
        if (Array.isArray(s)) {
          if (typeof s[0] !== 'number' || s[0] < 1 || s[0] > 91) badSrc.add(`${at}: bad pdfPage ${String(s[0])}`);
          else if (s.length === 5) checkBox(s[0], s.slice(1) as number[], at);
        } else if (isObj(s)) {
          if (s.pdfPage === undefined && (s.kind || s.basis || s.url)) { /* provenance note without a page: fine */ }
          else if (typeof s.pdfPage !== 'number' || s.pdfPage < 1 || s.pdfPage > 91) badSrc.add(`${at}: missing/bad pdfPage`);
          else if (Array.isArray(s.bbox) && s.bbox.length === 4) checkBox(s.pdfPage, s.bbox as number[], at);
        } else badSrc.add(`${at}: not a source`);
      };
      // A list of sources (several manual pages back one fact): [{pdfPage…}, {pdfPage…}] or [[p,x,y,w,h], …].
      if (Array.isArray(src) && src.length > 0 && typeof src[0] === 'object') src.forEach((s, i) => one(s, `${where}.src[${i}]`));
      else one(src, `${where}.src`);
    }
    const here = cited || Boolean(n.url) || Array.isArray(n.sources) || (isObj(n.source) && Boolean(n.source.url));
    if (n.kind === 'external' && !here) badSrc.add(`${where}: kind "external" without url`);
    for (const [k, v] of Object.entries(n)) if (typeof v === 'object' && v !== null && k !== 'src') walk(v, `${where}.${k}`, depth + 1, here);
  };
  walk(d, path, 0);
  counts.src = srcCount;
  if (!isObj(d)) {
    problems.push('top level is not an object');
    return { problems, counts };
  }
  if (!d._doc) problems.push('missing _doc');
  if (shape === 'parts') {
    const rows = (d.rows as J[]) ?? [];
    counts.rows = rows.length;
    const missing = rows.filter((r) => !isObj(r) || typeof r.partNo !== 'string' || typeof r.board !== 'string').length;
    if (missing) problems.push(`${missing} rows without partNo/board`);
    const noSrc = rows.filter((r) => isObj(r) && !r.src).length;
    if (noSrc) problems.push(`${noSrc} rows without src`);
  }
  if (shape === 'ics') {
    const ics = (d.ics as J[]) ?? [];
    counts.ics = ics.length;
    counts.pins = ics.reduce((s, i) => s + (((i as J).pins as unknown[])?.length ?? 0), 0);
    for (const ic of ics) {
      const pc = isObj(ic.package) ? (ic.package.pinCount as number | undefined) : undefined;
      const n = (ic.pins as unknown[])?.length ?? 0;
      if (pc && n !== pc) problems.push(`${String(ic.id)}: ${n} pins listed, package says ${pc}`);
    }
  }
  if (shape === 'schematic') {
    counts.regions = ((d.regions as unknown[]) ?? []).length;
    const sheet = d.sheet as J;
    if (typeof sheet.pdfPage !== 'number') problems.push('sheet.pdfPage missing');
  }
  if (shape === 'pcb') counts.views = ((d.pages as J[]) ?? []).reduce((s, p) => s + ((p.views as unknown[])?.length ?? 0), 0);
  problems.push(...[...badSrc].slice(0, 25));
  if (badSrc.size > 25) problems.push(`… ${badSrc.size - 25} more src problems`);
  return { problems, counts };
}
