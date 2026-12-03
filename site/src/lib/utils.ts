import { createContext, useCallback, useContext, useEffect, useState, useSyncExternalStore } from 'react';
import { PaneContext } from './split.ts';

/** Join class names, skipping falsy values. */
export function cx(...parts: (string | false | null | undefined)[]): string {
  return parts.filter(Boolean).join(' ');
}

export function clamp(n: number, lo: number, hi: number) {
  return Math.min(hi, Math.max(lo, n));
}

/**
 * Width of the split-view pane a component renders in (null outside split view). Split view provides it for
 * both panes, so width media queries can answer for the pane instead of the whole window.
 */
export interface PaneWidthStore {
  get: () => number;
  subscribe: (cb: () => void) => () => void;
}
export const PaneWidthContext = createContext<PaneWidthStore | null>(null);

/** Observe an element's inline size as a PaneWidthStore. */
export function paneWidthStore(el: HTMLElement): PaneWidthStore & { dispose: () => void } {
  let w = el.getBoundingClientRect().width;
  const subs = new Set<() => void>();
  const ro = new ResizeObserver(([e]) => {
    const nw = Math.round(e!.contentRect.width);
    if (nw === w) return;
    w = nw;
    subs.forEach((cb) => cb());
  });
  ro.observe(el);
  return {
    get: () => w,
    subscribe: (cb) => { subs.add(cb); return () => subs.delete(cb); },
    dispose: () => ro.disconnect(),
  };
}

/** The sidebar is visible whenever split view is (window ≥ 1100 px): a pane of width W lays out like a window W + sidebar wide. */
const SIDEBAR_W = 232;
const WIDTH_ONLY = /^\s*\((?:min|max)-width:\s*\d+(?:\.\d+)?px\)(?:\s+and\s+\((?:min|max)-width:\s*\d+(?:\.\d+)?px\))*\s*$/;

function matchesWidth(query: string, width: number): boolean {
  const re = /\((min|max)-width:\s*(\d+(?:\.\d+)?)px\)/g;
  let m: RegExpExecArray | null;
  let ok = true;
  while ((m = re.exec(query))) ok &&= m[1] === 'min' ? width >= Number(m[2]) : width <= Number(m[2]);
  return ok;
}

/** Subscribe to a media query. Inside a split-view pane, pure width queries are answered for the pane. */
export function useMediaQuery(query: string): boolean {
  const pane = useContext(PaneWidthContext);
  const byPane = Boolean(pane) && WIDTH_ONLY.test(query);
  const subscribe = useCallback(
    (cb: () => void) => {
      if (byPane && pane) return pane.subscribe(cb);
      const m = window.matchMedia(query);
      m.addEventListener('change', cb);
      return () => m.removeEventListener('change', cb);
    },
    [byPane, pane, query],
  );
  const snapshot = useCallback(
    () => (byPane && pane ? matchesWidth(query, pane.get() + SIDEBAR_W) : window.matchMedia(query).matches),
    [byPane, pane, query],
  );
  return useSyncExternalStore(subscribe, snapshot, () => false);
}

export const useReducedMotion = () => useMediaQuery('(prefers-reduced-motion: reduce)');

/** Debounced copy of a value. */
export function useDebounced<T>(value: T, ms = 150): T {
  const [v, setV] = useState(value);
  useEffect(() => {
    const t = setTimeout(() => setV(value), ms);
    return () => clearTimeout(t);
  }, [value, ms]);
  return v;
}

/** Download text as a file (CSV export etc.). */
export function downloadText(filename: string, text: string, mime = 'text/csv;charset=utf-8') {
  const blob = new Blob([text], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

/** RFC 4180 CSV. */
export function toCsv(header: string[], rows: (string | number | boolean | null | undefined)[][]): string {
  const esc = (v: string | number | boolean | null | undefined) => {
    const s = v == null ? '' : String(v);
    return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  return [header, ...rows].map((r) => r.map(esc).join(',')).join('\r\n');
}

/** Is the event target a text-entry element (so global shortcuts should not fire)? */
export function isTypingTarget(t: EventTarget | null): boolean {
  const el = t as HTMLElement | null;
  if (!el) return false;
  const tag = el.tagName;
  return tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || el.isContentEditable;
}

/** Set document.title for the current page. */
export function useDocumentTitle(title: string | undefined) {
  // the side pane of split view never takes over the window title
  const pane = useContext(PaneContext);
  useEffect(() => {
    if (!title || pane === 'side') return;
    const prev = document.title;
    document.title = `${title} · DSP-A1 Service Manual`;
    return () => {
      document.title = prev;
    };
  }, [title, pane]);
}

export const isMac = typeof navigator !== 'undefined' && /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);

/** True while the browser prints (beforeprint → afterprint): expand collapsed content so it prints. */
export function usePrinting(): boolean {
  return useSyncExternalStore(
    (cb) => {
      window.addEventListener('beforeprint', cb);
      window.addEventListener('afterprint', cb);
      return () => {
        window.removeEventListener('beforeprint', cb);
        window.removeEventListener('afterprint', cb);
      };
    },
    () => printingNow,
    () => false,
  );
}
let printingNow = false;
if (typeof window !== 'undefined') {
  window.addEventListener('beforeprint', () => (printingNow = true), { capture: true });
  window.addEventListener('afterprint', () => (printingNow = false), { capture: true });
}
