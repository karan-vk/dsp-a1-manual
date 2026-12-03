import { useMemo } from 'react';
import { cx } from '../lib/utils.ts';
import { glyph } from './flfont.ts';
import s from './FLDisplay.module.css';

export interface FLDisplayProps {
  /** One string per display line (leading spaces matter). Longer lines are cut at `cols`. */
  lines: string[];
  /** Characters per line (DSP-A1: 16). */
  cols?: number;
  /** Number of lines (DSP-A1: 2). */
  rows?: number;
  /** Max rendered dot pitch in px (the SVG scales down to fit its container). Default 4. */
  dot?: number;
  /** 0..1 brightness (DIAG display-check dimmer steps). */
  brightness?: number;
  /** Light every dot (display test). */
  allOn?: boolean;
  /** Display-check "lattice": alternate dots of every character lit as a checkerboard. */
  lattice?: boolean;
  /** With allOn / lattice: how many character cells per row take part (e.g. [15, 16]: the DSP-A1's upper row has 15). */
  litCells?: number[];
  /** Blink lit dots. */
  blink?: boolean;
  /** Accessible description; defaults to the text. */
  label?: string;
  /** Drop the bezel frame (when embedding in a larger panel drawing). */
  bare?: boolean;
  className?: string;
}

const CW = 5; // glyph columns
const CH = 7; // glyph rows
const GAP = 1; // dot columns between characters
const LINE_GAP = 3; // dot rows between lines

/**
 * The amplifier's 2-line × 16-character 5×7 dot-matrix fluorescent display, in amber with faint
 * unlit dots. Characters without a glyph render as all-unlit cells.
 *   <FLDisplay lines={['DSP-A1 SUM:FD80', '  I PROTECTION']} />
 */
export function FLDisplay({ lines, cols = 16, rows = 2, dot = 4, brightness = 1, allOn, lattice, litCells, blink, label, bare, className }: FLDisplayProps) {
  const litKey = litCells?.join(',');
  const { on, off, w, h } = useMemo(() => {
    const w = cols * (CW + GAP) - GAP;
    const h = rows * (CH + LINE_GAP) - LINE_GAP;
    let on = '';
    let off = '';
    const size = 0.78; // dot fill within its pitch cell
    const o = (1 - size) / 2;
    for (let r = 0; r < rows; r++) {
      const text = (lines[r] ?? '').slice(0, cols).padEnd(cols, ' ');
      const n = litCells?.[r] ?? cols;
      for (let c = 0; c < cols; c++) {
        const pattern = allOn || lattice;
        const g = pattern ? (c < n ? [0x7f, 0x7f, 0x7f, 0x7f, 0x7f] : [0, 0, 0, 0, 0]) : glyph(text[c]!) ?? [0, 0, 0, 0, 0];
        for (let gx = 0; gx < CW; gx++) {
          const col = g[gx] ?? 0;
          for (let gy = 0; gy < CH; gy++) {
            const x = c * (CW + GAP) + gx + o;
            const y = r * (CH + LINE_GAP) + gy + o;
            const d = `M${x.toFixed(2)} ${y.toFixed(2)}h${size}v${size}h-${size}z`;
            if (col & (1 << gy) && (!lattice || (gx + gy) % 2 === 0)) on += d;
            else off += d;
          }
        }
      }
    }
    return { on, off, w, h };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [lines, cols, rows, allOn, lattice, litKey]);
  const text =
    label ??
    (lattice
      ? 'every character lit in an alternating checkerboard'
      : allOn
        ? 'every dot lit'
        : lines.slice(0, rows).map((l) => l.trim()).filter(Boolean).join(' / '));
  return (
    <div className={cx(s.fl, bare && s.bare, className)} role="img" aria-label={`Front display: ${text || 'blank'}`}>
      <svg viewBox={`-1 -1 ${w + 2} ${h + 2}`} style={{ maxWidth: (w + 2) * dot }} className={s.svg} aria-hidden="true" shapeRendering="crispEdges">
        <path d={off} className={s.off} />
        <path d={on} className={cx(s.on, blink && s.blink)} style={{ opacity: Math.max(0.12, Math.min(1, brightness)) }} />
      </svg>
    </div>
  );
}
