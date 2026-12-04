/*
 * Rear-panel data (data/manual/rear-panels.json) to unit coordinates. No three: safe for the main chunk.
 *
 * The R/T drawing (pdf p.3) is the only complete one; its page px map straight to rear mm (rearPx). The other
 * markets (pdf p.4) show only the right part of the panel, at a smaller scale. Each is aligned to R/T on the
 * IMPEDANCE SELECTOR box, which every drawing has: scale = R/T box width / that box width, origin = box corner.
 * Checked on U: the switched outlets land within 2 px of R/T (x 1908 vs 1910), the serial plate on B within 1 px.
 */
import { rearPx } from './measurements.ts';

type Pt = [number, number];
type Box = [number, number, number, number];

export interface RearFeatureLike {
  id?: string;
  label: string;
  at?: Pt;
  bbox?: Box;
  jacks?: { signal: string; at: Pt }[];
}

/** IMPEDANCE SELECTOR box on the R/T drawing, page px [x, y, w, h]. */
const RT_IMPEDANCE: Box = [1929, 2257, 213, 245];

export interface RearMapper {
  /** Page px of this market's drawing to rear mm [u, v] (u from the left seen from behind, v down from the top). */
  toMm(p: Pt): Pt;
  /** Page px per mm on this drawing (for sizes). */
  pxPerMm: number;
  /** True when the drawing covers the whole panel (R/T). */
  complete: boolean;
}

export function rearMapper(features: RearFeatureLike[], complete: boolean): RearMapper {
  if (complete) return { toMm: (p) => rearPx(p[0], p[1]), pxPerMm: 4.575, complete: true };
  const imp = features.find((f) => /^IMPEDANCE SELECTOR/.test(f.label))?.bbox;
  if (!imp) return { toMm: (p) => rearPx(p[0], p[1]), pxPerMm: 4.575, complete: false };
  const k = RT_IMPEDANCE[2] / imp[2];
  return {
    toMm: (p) => rearPx(RT_IMPEDANCE[0] + (p[0] - imp[0]) * k, RT_IMPEDANCE[1] + (p[1] - imp[1]) * k),
    pxPerMm: 4.575 / k,
    complete: false,
  };
}

/** Centre of a feature on its drawing: its point, or the middle of its box. */
export function featurePoint(f: RearFeatureLike): Pt | null {
  if (f.at) return f.at;
  if (f.bbox) return [f.bbox[0] + f.bbox[2] / 2, f.bbox[1] + f.bbox[3] / 2];
  return null;
}
