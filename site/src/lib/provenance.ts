/*
 * Provenance helpers. Data carries `src` either as {pdfPage, manualPage?, bbox?} or as the compact
 * parts-row tuple [pdfPage, x, y, w, h]. Normalise with `normSrc`, render with <SourceChip>.
 * Open the global source drawer from anywhere with `openSource({ pdfPage, bbox })`.
 */
import { create } from 'zustand';
import type { Bbox, Point, Provenanced, Src, SrcKind, SrcObject } from './types.ts';


export interface NormSrc {
  pdfPage: number;
  manualPage?: string | null;
  bbox?: Bbox;
  at?: Point;
}

/** One source, a parts-row tuple, or a list of sources (several pages back one fact). */
export type SrcLike = Src | readonly Src[];

const isSrcList = (src: SrcLike): src is readonly Src[] => Array.isArray(src) && src.length > 0 && typeof src[0] !== 'number';

/** Every source in `src`, normalised, without duplicates (same page and box). */
export function normSrcList(src: SrcLike | null | undefined): NormSrc[] {
  if (!src) return [];
  const list = isSrcList(src) ? src : [src as Src];
  const out: NormSrc[] = [];
  for (const one of list) {
    const n = normSrc(one);
    if (n && !out.some((o) => o.pdfPage === n.pdfPage && String(o.bbox) === String(n.bbox))) out.push(n);
  }
  return out;
}

/** The first source in `src` (a list is accepted; use normSrcList for all of them). */
export function normSrc(src: SrcLike | null | undefined): NormSrc | null {
  if (!src) return null;
  if (isSrcList(src)) return normSrc(src[0]);
  if (Array.isArray(src)) {
    const [pdfPage, x, y, w, h] = src as number[];
    if (typeof pdfPage !== 'number') return null;
    if (typeof x === 'number' && typeof y === 'number' && typeof w === 'number' && typeof h === 'number') {
      return { pdfPage, bbox: [x, y, w, h] };
    }
    return { pdfPage };
  }
  const o = src as SrcObject;
  if (typeof o.pdfPage !== 'number') return null;
  return {
    pdfPage: o.pdfPage,
    manualPage: o.manualPage == null ? undefined : String(o.manualPage),
    bbox: o.bbox,
    at: o.at,
  };
}

/** Effective kind of a fact (default 'manual'). */
export function kindOf(x: Pick<Provenanced, 'kind'> | null | undefined): SrcKind {
  return x?.kind ?? 'manual';
}

/** A box around a point, for focusing viewers on `at` positions. */
export function boxAround(at: Point, size = 360): Bbox {
  return [Math.round(at[0] - size / 2), Math.round(at[1] - size / 2), size, size];
}

/** Grow a bbox by a margin (page px), for nicer framing. */
export function padBox(b: Bbox, pad: number): Bbox {
  return [b[0] - pad, b[1] - pad, b[2] + pad * 2, b[3] + pad * 2];
}

export const boxParam = (b: Bbox) => b.map((n) => Math.round(n)).join(',');
export function parseBox(s: string | null | undefined): Bbox | undefined {
  if (!s) return undefined;
  const n = s.split(',').map(Number);
  if (n.length !== 4 || n.some((v) => !Number.isFinite(v))) return undefined;
  return n as Bbox;
}

// ---- global source drawer state ----
interface SourceDrawerState {
  open: boolean;
  src: NormSrc | null;
  label?: string;
  show: (src: NormSrc, label?: string) => void;
  close: () => void;
}
export const useSourceDrawer = create<SourceDrawerState>((set) => ({
  open: false,
  src: null,
  show: (src, label) => set({ open: true, src, label }),
  close: () => set({ open: false }),
}));

/** Open the original page in the source drawer, focused on `bbox`. */
export function openSource(src: Src | NormSrc, label?: string) {
  const n = 'pdfPage' in (src as object) && !Array.isArray(src) ? (src as NormSrc) : normSrc(src as Src);
  if (n) useSourceDrawer.getState().show(n, label);
}
