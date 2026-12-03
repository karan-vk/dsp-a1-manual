/*
 * Prefetch on intent: when a link (sidebar, palette entry, in-content route link) is hovered for ~80 ms with a mouse,
 * or keyboard-focused, load that route's lazy chunk and its main data file(s) so the click feels instant.
 *
 * - The chunk comes from the feature registry (each route's `lazy` import), so no feature needs to register anything.
 * - The data files come from ROUTE_DATA below (route path pattern -> data keys). `loadData` caches, so a later
 *   `useData` on the page resolves at once. Routes missing from the map still get their chunk.
 * - Touch never prefetches (scrolling fires pointer events on every link), and `Save-Data` / 2G connections skip it.
 */
import { matchPath } from 'react-router';
import { loadData } from '../lib/data.ts';
import { features } from './registry.ts';

/** Main data of each route (route path pattern as declared in feature.ts). Keep to the first file the page needs. */
export const ROUTE_DATA: Record<string, string[]> = {
  about: ['research/unit'],
  adjustments: ['manual/adjustments'],
  boards: ['manual/pcb-a', 'manual/pcb-b', 'manual/internal-view'],
  'boards/:page': ['manual/pcb-a', 'manual/pcb-b', 'manual/internal-view'],
  diag: ['manual/diag'],
  'diag/:menu': ['manual/diag'],
  disassembly: ['manual/disassembly'],
  display: ['synth/journeys'],
  glossary: ['synth/glossary'],
  guides: ['synth/journeys'],
  'guides/:id': ['synth/journeys', 'research/unit'],
  'how-it-works': ['synth/how-it-works'],
  'how-it-works/:topic': ['synth/how-it-works'],
  'ics/semiconductors': ['manual/semiconductors', 'research/semiconductors'],
  parts: ['derived/parts-catalogue'],
  'parts/bom': ['derived/parts-catalogue'],
  'parts/modern': ['research/modern-parts'],
  protection: ['synth/journeys'],
  refurbish: ['research/refurbishment', 'research/unit'],
  remote: ['manual/remote'],
  schematics: ['derived/schematics'],
  specs: ['manual/specs'],
  troubleshoot: ['synth/troubleshooting', 'synth/symptoms'],
  'troubleshoot/:node': ['synth/troubleshooting', 'synth/symptoms'],
};

const BASE = import.meta.env.BASE_URL.replace(/\/$/, '');
const HOVER_MS = 80;

interface Entry {
  pattern: string;
  lazy: () => Promise<unknown>;
}
let table: Entry[] | null = null;
const done = new Set<string>();

function routes(): Entry[] {
  if (table) return table;
  const list: Entry[] = [];
  const walk = (defs: typeof features[number]['routes'], prefix: string) => {
    for (const r of defs) {
      const pattern = r.index ? prefix : [prefix, r.path ?? ''].filter(Boolean).join('/');
      if (!r.index || !prefix) list.push({ pattern, lazy: r.lazy });
      if (r.children) walk(r.children, pattern);
    }
  };
  for (const f of features) walk(f.routes, '');
  // static routes before parameterised ones, so /ics/semiconductors never resolves to ics/:id
  list.sort((a, b) => Number(a.pattern.includes(':')) - Number(b.pattern.includes(':')));
  table = list;
  return list;
}

/** Warm one route: its chunk and its data. Safe to call repeatedly. */
export function prefetchPath(pathname: string): void {
  const path = BASE && pathname.startsWith(BASE) ? pathname.slice(BASE.length) || '/' : pathname;
  const clean = path.replace(/\/+$/, '') || '/';
  if (done.has(clean)) return;
  const hit = routes().find((r) => matchPath({ path: `/${r.pattern}`, end: true }, clean));
  if (!hit) return;
  done.add(clean);
  void Promise.resolve()
    .then(() => hit.lazy())
    .catch(() => done.delete(clean));
  for (const key of ROUTE_DATA[hit.pattern] ?? []) void loadData(key).catch(() => undefined);
}

function allowed(): boolean {
  const c = (navigator as Navigator & { connection?: { saveData?: boolean; effectiveType?: string } }).connection;
  return !(c?.saveData || (c?.effectiveType && /(^|-)2g$/.test(c.effectiveType)));
}

/** The in-app path an element leads to: a same-origin `<a href>`, or any element carrying `data-prefetch="/path"`. */
function targetOf(el: Element | null): string | null {
  const host = el?.closest<HTMLElement>('a[href], [data-prefetch]');
  if (!host) return null;
  const raw = host.getAttribute('data-prefetch') ?? (host.tagName === 'A' ? host.getAttribute('href') : null);
  if (!raw || raw.startsWith('#') || raw.startsWith('mailto:')) return null;
  if (host.tagName === 'A' && ((host as HTMLAnchorElement).target === '_blank' || host.hasAttribute('download'))) return null;
  try {
    const u = new URL(raw, window.location.href);
    return u.origin === window.location.origin ? u.pathname : null;
  } catch {
    return null;
  }
}

/** Install the delegated listeners once. Returns a cleanup function. */
export function installPrefetchOnIntent(): () => void {
  let timer = 0;
  let timerEl: Element | null = null;
  const clear = () => {
    window.clearTimeout(timer);
    timerEl = null;
  };
  const onOver = (e: PointerEvent) => {
    if (e.pointerType !== 'mouse' || !allowed()) return;
    const el = (e.target as Element | null)?.closest('a[href], [data-prefetch]') ?? null;
    if (!el || el === timerEl) return;
    clear();
    const path = targetOf(el);
    if (!path) return;
    timerEl = el;
    timer = window.setTimeout(() => prefetchPath(path), HOVER_MS);
  };
  const onOut = (e: PointerEvent) => {
    if (timerEl && !timerEl.contains(e.relatedTarget as Node | null)) clear();
  };
  const onFocus = (e: FocusEvent) => {
    const t = e.target as Element | null;
    if (!t || !allowed()) return;
    // keyboard focus only: a tap focuses too, and touch must not prefetch
    if (!t.matches?.(':focus-visible')) return;
    const path = targetOf(t);
    if (path) prefetchPath(path);
  };
  document.addEventListener('pointerover', onOver, { passive: true });
  document.addEventListener('pointerout', onOut, { passive: true });
  document.addEventListener('focusin', onFocus);
  return () => {
    clear();
    document.removeEventListener('pointerover', onOver);
    document.removeEventListener('pointerout', onOut);
    document.removeEventListener('focusin', onFocus);
  };
}
