/*
 * Search engine for the command palette: MiniSearch index (data/search-index.json, built by
 * `npm run data`), runtime docs from the registry (sections + feature.search()), page jumps,
 * and a substring scan of the original scan's OCR (data/ocr/text.json, loaded only when needed).
 */
import MiniSearch from 'minisearch';
import { asset } from '../../lib/base.ts';
import { loadDataIndex } from '../../lib/data.ts';
import { loadManifest, pdfPageForManual, type PageManifest } from '../../lib/pages.ts';
import { SEARCH_OPTIONS, SEARCH_QUERY_OPTIONS } from '../../lib/search-options.ts';
import type { SearchDoc, SearchType } from '../../lib/types.ts';
import { navGroups, runtimeSearchProviders } from '../registry.ts';

export interface Hit {
  id: string;
  group: string;
  title: string;
  subtitle?: string;
  url: string;
  type: SearchType | 'ocr' | 'command' | 'recent';
  /** For OCR hits: the matched text, for highlighting. */
  match?: string;
}

export const GROUP_LABEL: Record<string, string> = {
  section: 'Sections',
  region: 'Circuit blocks',
  part: 'Parts',
  pin: 'IC pins',
  ic: 'ICs',
  diag: 'DIAG mode',
  display: 'Display strings',
  symptom: 'Symptoms',
  glossary: 'Glossary',
  spec: 'Specifications',
  board: 'Circuit boards',
  procedure: 'Procedures',
  page: 'Original pages',
  other: 'Other',
  ocr: 'Text in the original scan',
};
export const GROUP_ORDER = ['command', 'page', 'section', 'part', 'symptom', 'diag', 'display', 'pin', 'ic', 'region', 'board', 'glossary', 'spec', 'procedure', 'other', 'ocr'];

let ms: Promise<MiniSearch<SearchDoc> | null> | null = null;
function loadIndex() {
  if (!ms) {
    ms = (async () => {
      const idx = await loadDataIndex();
      if (!idx.files.some((f) => f.path === 'search-index')) return null;
      const r = await fetch(asset('data/search-index.json'));
      if (!r.ok) return null;
      return MiniSearch.loadJSON<SearchDoc>(await r.text(), SEARCH_OPTIONS);
    })().catch(() => null);
  }
  return ms;
}

let runtime: Promise<SearchDoc[]> | null = null;
function loadRuntimeDocs() {
  if (!runtime) {
    const sections: SearchDoc[] = navGroups.flatMap((g) =>
      g.items.map((it) => ({ id: `section:${it.to}`, type: 'section' as const, title: it.label, subtitle: g.group, url: it.to, keywords: it.keywords })),
    );
    runtime = Promise.all(runtimeSearchProviders.map((p) => p().catch(() => [] as SearchDoc[]))).then((lists) => [...sections, ...lists.flat()]);
  }
  return runtime;
}

interface OcrText { pages: Record<string, string[]> }
let ocr: Promise<OcrText | null> | null = null;
export function loadOcrText() {
  if (!ocr) {
    ocr = (async () => {
      const idx = await loadDataIndex();
      if (!idx.files.some((f) => f.path === 'ocr/text')) return null;
      const r = await fetch(asset('data/ocr/text.json'));
      return r.ok ? ((await r.json()) as OcrText) : null;
    })().catch(() => null);
  }
  return ocr;
}

/** Warm the caches (called when the palette opens). */
export function preload() {
  void loadIndex();
  void loadRuntimeDocs();
  void loadManifest().catch(() => null);
}

const norm = (s: string) => s.toLowerCase().normalize('NFKD').replace(/[̀-ͯ]/g, '');

function pageJump(q: string, m: PageManifest | null): Hit[] {
  if (!m) return [];
  const out: Hit[] = [];
  const pdf = /^(?:pdf\s*p?\.?\s*|pdf\s+page\s+)(\d{1,2})$/i.exec(q);
  const man = /^(?:p\.?\s*|page\s+|manual\s+(?:page\s+)?)(\d{1,3})$/i.exec(q);
  if (pdf) {
    const n = Number(pdf[1]);
    const p = m.pages.find((x) => x.pdfPage === n);
    if (p) out.push({ id: `pdf:${n}`, group: 'page', type: 'page', title: `pdf page ${n}: ${p.title}`, subtitle: p.manualPage ? `manual p.${p.manualPage}` : undefined, url: `/original/${n}` });
  }
  if (man) {
    const n = Number(man[1]);
    const pdfN = pdfPageForManual(m, n);
    const p = pdfN ? m.pages.find((x) => x.pdfPage === pdfN) : undefined;
    if (p) out.push({ id: `man:${n}`, group: 'page', type: 'page', title: `Manual page ${n}: ${p.title}`, subtitle: `pdf p.${p.pdfPage}`, url: `/original/${p.pdfPage}` });
  }
  return out;
}

export async function searchAll(query: string, opts: { ocr?: boolean } = {}): Promise<Hit[]> {
  const q = query.trim();
  if (!q) return [];
  const [index, docs, manifest] = await Promise.all([loadIndex(), loadRuntimeDocs(), loadManifest().catch(() => null)]);
  const hits: Hit[] = [...pageJump(q, manifest)];
  const nq = norm(q);

  // runtime docs (sections etc.): simple contains match on title/subtitle
  for (const d of docs) {
    const hay = norm(`${d.title} ${d.subtitle ?? ''} ${d.keywords ?? ''}`);
    if (hay.includes(nq)) hits.push({ id: d.id, group: d.type, type: d.type, title: d.title, subtitle: d.subtitle, url: d.url });
  }

  if (index) {
    const res = index.search(q, SEARCH_QUERY_OPTIONS);
    const loose = res.length < 5 ? index.search(q, { ...SEARCH_QUERY_OPTIONS, combineWith: 'OR' }) : [];
    const seen = new Set<string>();
    for (const r of [...res, ...loose].slice(0, 120)) {
      if (seen.has(String(r.id))) continue;
      seen.add(String(r.id));
      const type = r.type as SearchType;
      hits.push({ id: String(r.id), group: type, type, title: r.title as string, subtitle: r.subtitle as string | undefined, url: r.url as string });
    }
  }

  if (opts.ocr !== false && q.length >= 3) {
    const text = await loadOcrText();
    if (text) {
      let n = 0;
      outer: for (const [page, lines] of Object.entries(text.pages)) {
        for (let i = 0; i < lines.length; i++) {
          if (norm(lines[i]!).includes(nq)) {
            const p = manifest?.pages.find((x) => x.pdfPage === Number(page));
            hits.push({
              id: `ocr:${page}:${i}`,
              group: 'ocr',
              type: 'ocr',
              title: lines[i]!,
              subtitle: `pdf p.${page}${p?.manualPage ? ` · manual p.${p.manualPage}` : ''} · ${p?.title ?? ''}`,
              url: `/original/${page}?q=${encodeURIComponent(q)}&line=${i}`,
              match: q,
            });
            if (++n >= 60) break outer;
          }
        }
      }
    }
  }
  return hits;
}
