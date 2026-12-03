import { useMemo } from 'react';
import s from './Diag.module.css';

/**
 * The display-check "lattice" step: every 5×7 character lit as a checkerboard (alternate dots).
 * FLDisplay has no such mode, so this draws the same dot grid itself (upper row 15 characters, lower row 16).
 */
export function Lattice({ cols = 16, rows = 2, upper = 15 }: { cols?: number; rows?: number; upper?: number }) {
  const { on, off, w, h } = useMemo(() => {
    const CW = 5, CH = 7, GAP = 1, LINE_GAP = 3;
    const w = cols * (CW + GAP) - GAP;
    const h = rows * (CH + LINE_GAP) - LINE_GAP;
    const size = 0.78, o = (1 - size) / 2;
    let on = '', off = '';
    for (let r = 0; r < rows; r++) {
      const n = r === 0 ? upper : cols;
      for (let c = 0; c < cols; c++) {
        for (let gx = 0; gx < CW; gx++) {
          for (let gy = 0; gy < CH; gy++) {
            const x = c * (CW + GAP) + gx + o;
            const y = r * (CH + LINE_GAP) + gy + o;
            const d = `M${x.toFixed(2)} ${y.toFixed(2)}h${size}v${size}h-${size}z`;
            if (c < n && (gx + gy) % 2 === 0) on += d;
            else off += d;
          }
        }
      }
    }
    return { on, off, w, h };
  }, [cols, rows, upper]);
  return (
    <div className={s.lattice} role="img" aria-label="Front display: every dot of every character lit in an alternating checkerboard pattern">
      <svg viewBox={`-1 -1 ${w + 2} ${h + 2}`} style={{ maxWidth: (w + 2) * 4 }} className={s.latticeSvg} aria-hidden="true" shapeRendering="crispEdges">
        <path d={off} className={s.latOff} />
        <path d={on} className={s.latOn} />
      </svg>
    </div>
  );
}
