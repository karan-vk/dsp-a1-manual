/*
 * Global split view (spec §11): any two routes side by side on wide screens, e.g. a schematic beside its
 * board, or a repair guide beside DIAG mode. The main route stays in the address bar; the side pane's route
 * is encoded as `?beside=<path>` so the pair can be bookmarked and shared:
 *
 *   /schematics/61?ref=R333&beside=%2Fboards%2F48%3Fref%3DR333
 *
 *   openSplit(links.board(48, { ref: 'R333', board: 'MAIN' }));  // open (or retarget) the side pane
 *   closeSplit();
 *   swapSplit();                                                  // exchange main and side
 *   const side = useSplit((s) => s.path);                         // null when closed
 *   const pane = usePane();                                       // 'main' | 'side', where this component renders
 *
 * The side pane renders below 1100 px as a "split view needs a wider window" bar. Links inside the side
 * pane navigate the side pane only.
 */
import { createContext, useContext } from 'react';
import { create } from 'zustand';

/** URL parameter of the side pane. Not `split`: the boards feature uses `split=1` for its own schematic split. */
export const SPLIT_PARAM = 'beside';
/** Minimum viewport width at which the two panes are shown side by side. */
export const SPLIT_MIN_WIDTH = 1100;

interface SplitState {
  /** Path (+ search + hash) of the side pane, or null when split view is closed. */
  path: string | null;
  /** Bumped when something asks the side pane to navigate (even to the same path). */
  nonce: number;
  /** Set by the shell: a function that navigates the main pane. */
  navigateMain: ((to: string) => void) | null;
}

export const useSplit = create<SplitState>()(() => ({ path: null, nonce: 0, navigateMain: null }));

/** Normalise to an in-app path: '/boards/48?ref=R333'. Rejects absolute / foreign URLs. */
export function normSplitPath(p: string | null | undefined): string | null {
  if (!p) return null;
  const t = p.trim();
  if (!t.startsWith('/') || t.startsWith('//')) return null;
  // never nest split params
  const u = new URL(t, 'http://x');
  u.searchParams.delete(SPLIT_PARAM);
  return u.pathname + u.search + u.hash;
}

export function openSplit(path: string) {
  const p = normSplitPath(path);
  if (!p) return;
  useSplit.setState((s) => ({ path: p, nonce: s.nonce + 1 }));
}

export function closeSplit() {
  useSplit.setState({ path: null });
}

/** Exchange the main page and the side pane. `currentMain` is the main pane's path + search. */
export function swapSplit(currentMain: string) {
  const { path, navigateMain } = useSplit.getState();
  if (!path || !navigateMain) return;
  const main = normSplitPath(currentMain);
  if (!main) return;
  useSplit.setState((s) => ({ path: main, nonce: s.nonce + 1 }));
  navigateMain(path);
}

/** Show the side pane's page as the main page and close split view. */
export function promoteSplit() {
  const { path, navigateMain } = useSplit.getState();
  if (!path || !navigateMain) return;
  useSplit.setState({ path: null });
  navigateMain(path);
}

/** Which pane a component renders in. The side pane has its own router (links stay inside it). */
export const PaneContext = createContext<'main' | 'side'>('main');
export const usePane = () => useContext(PaneContext);

/** Remove the side-pane param from a search string (for history, sharing a single page, etc.). */
export function withoutSplit(search: string): string {
  const sp = new URLSearchParams(search);
  sp.delete(SPLIT_PARAM);
  const s = sp.toString();
  return s ? `?${s}` : '';
}
