import { useEffect, useState } from 'react';

/**
 * Render a long list in slices so no single render blocks the main thread for long.
 *
 * Returns how many items to render now: `initial` on first paint, then `step` more each idle slot until `total`.
 * The whole list ends up in the DOM a moment later, so in-page find (Ctrl/Cmd+F) and anchor links keep working;
 * pass `ensure` (an item index) to include a link target at once. `resetKey` restarts the count (new filter).
 * Always renders everything when printing or when `total` is small.
 */
export function useProgressiveCount(total: number, opts: { initial?: number; step?: number; resetKey?: unknown; ensure?: number } = {}): number {
  const { initial = 40, step = 60, resetKey, ensure = -1 } = opts;
  const [n, setN] = useState(initial);
  useEffect(() => {
    setN(initial);
  }, [resetKey, initial]);
  useEffect(() => {
    if (n >= total) return;
    const idle = (globalThis as { requestIdleCallback?: (cb: () => void, o?: { timeout: number }) => number }).requestIdleCallback;
    const cancelIdle = (globalThis as { cancelIdleCallback?: (id: number) => void }).cancelIdleCallback;
    let id: number;
    const tick = () => setN((c) => Math.min(total, c + step));
    if (idle) id = idle(tick, { timeout: 200 });
    else id = window.setTimeout(tick, 16);
    return () => (idle && cancelIdle ? cancelIdle(id) : window.clearTimeout(id));
  }, [n, total, step]);
  // print everything
  useEffect(() => {
    const all = () => setN(Number.MAX_SAFE_INTEGER);
    window.addEventListener('beforeprint', all);
    return () => window.removeEventListener('beforeprint', all);
  }, []);
  return Math.max(Math.min(n, total), ensure >= 0 ? Math.min(total, ensure + 1) : 0);
}
