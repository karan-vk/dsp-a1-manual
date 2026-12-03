import { useLayoutEffect, useState, type RefObject } from 'react';

export type Placement = 'top' | 'bottom' | 'left' | 'right' | 'top-start' | 'bottom-start' | 'bottom-end' | 'top-end';

export interface Pos { top: number; left: number; placement: Placement; maxHeight: number }

/** Compute a fixed position for a floating element next to an anchor, flipping to stay in the viewport. */
export function computePosition(anchor: DOMRect, floating: { width: number; height: number }, placement: Placement, gap = 8): Pos {
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  const m = 8;
  let p = placement;
  const side = p.split('-')[0] as 'top' | 'bottom' | 'left' | 'right';
  // flip vertically / horizontally when there is no room
  if (side === 'bottom' && anchor.bottom + gap + floating.height > vh - m && anchor.top - gap - floating.height > m) p = p.replace('bottom', 'top') as Placement;
  else if (side === 'top' && anchor.top - gap - floating.height < m && anchor.bottom + gap + floating.height < vh - m) p = p.replace('top', 'bottom') as Placement;
  else if (side === 'right' && anchor.right + gap + floating.width > vw - m) p = 'left';
  else if (side === 'left' && anchor.left - gap - floating.width < m) p = 'right';
  const [s2, align] = p.split('-') as [string, string | undefined];
  let top = 0;
  let left = 0;
  if (s2 === 'bottom' || s2 === 'top') {
    top = s2 === 'bottom' ? anchor.bottom + gap : anchor.top - gap - floating.height;
    left = align === 'start' ? anchor.left : align === 'end' ? anchor.right - floating.width : anchor.left + anchor.width / 2 - floating.width / 2;
  } else {
    left = s2 === 'right' ? anchor.right + gap : anchor.left - gap - floating.width;
    top = anchor.top + anchor.height / 2 - floating.height / 2;
  }
  left = Math.max(m, Math.min(left, vw - floating.width - m));
  top = Math.max(m, Math.min(top, vh - floating.height - m));
  const maxHeight = s2 === 'bottom' ? vh - (anchor.bottom + gap) - m : s2 === 'top' ? anchor.top - gap - m : vh - 2 * m;
  return { top, left, placement: p, maxHeight: Math.max(160, maxHeight) };
}

/** Keep a floating element positioned next to its anchor while open. */
export function useAnchoredPosition(
  anchorRef: RefObject<HTMLElement | null>,
  floatingRef: RefObject<HTMLElement | null>,
  open: boolean,
  placement: Placement,
  gap?: number,
): Pos | null {
  const [pos, setPos] = useState<Pos | null>(null);
  useLayoutEffect(() => {
    if (!open) {
      setPos(null);
      return;
    }
    const update = () => {
      const a = anchorRef.current;
      const f = floatingRef.current;
      if (!a || !f) return;
      setPos(computePosition(a.getBoundingClientRect(), { width: f.offsetWidth, height: f.offsetHeight }, placement, gap));
    };
    update();
    const ro = new ResizeObserver(update);
    if (floatingRef.current) ro.observe(floatingRef.current);
    window.addEventListener('scroll', update, true);
    window.addEventListener('resize', update);
    return () => {
      ro.disconnect();
      window.removeEventListener('scroll', update, true);
      window.removeEventListener('resize', update);
    };
  }, [open, placement, gap, anchorRef, floatingRef]);
  return pos;
}
