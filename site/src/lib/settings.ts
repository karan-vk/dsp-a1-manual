/*
 * Global settings (persisted to localStorage, guarded). Use the hooks, not the raw store:
 *   const level = useLevel();               // 'beginner' | 'technician'
 *   const market = useMarket();             // 'U' | … | null
 *   const [done, toggle] = useCheck('disassembly-1', 'a');
 */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { jsonStorage } from './persist.ts';
import type { Market } from './types.ts';

/** 'amber' = high-contrast amber-on-black (a dark variant for the bench; resolves to 'dark'). */
export type ThemePref = 'system' | 'dark' | 'light' | 'amber';
export type Level = 'beginner' | 'technician';

export interface SettingsState {
  theme: ThemePref;
  level: Level;
  market: Market | null;
  /** Viewer default: false = theme-aware line art, true = original paper. */
  paper: boolean;
  /** Checklist progress: listId -> stepId -> ISO timestamp when checked. */
  checks: Record<string, Record<string, string>>;
  /** Bench mode: bigger type and targets for reading at arm's length; keeps the screen awake (if `wake`). */
  bench: boolean;
  /** Keep the screen awake while bench mode is on (Wake Lock API). */
  wake: boolean;
  /** Sidebar groups the reader collapsed (group name -> true). */
  navCollapsed: Record<string, boolean>;
  /** Split view: fraction of the width given to the main (left) pane, 0.3–0.7. */
  splitRatio: number;
  setBench: (b: boolean) => void;
  setWake: (w: boolean) => void;
  toggleNavGroup: (group: string, collapsed?: boolean) => void;
  setSplitRatio: (r: number) => void;
  setTheme: (t: ThemePref) => void;
  setLevel: (l: Level) => void;
  setMarket: (m: Market | null) => void;
  setPaper: (p: boolean) => void;
  toggleCheck: (listId: string, stepId: string, value?: boolean) => void;
  resetChecks: (listId: string) => void;
}

export const useSettings = create<SettingsState>()(
  persist(
    (set) => ({
      theme: 'system',
      level: 'beginner',
      market: null,
      paper: false,
      checks: {},
      bench: false,
      wake: true,
      navCollapsed: {},
      splitRatio: 0.5,
      setBench: (bench) => set({ bench }),
      setWake: (wake) => set({ wake }),
      toggleNavGroup: (group, collapsed) =>
        set((s) => ({ navCollapsed: { ...s.navCollapsed, [group]: collapsed ?? !s.navCollapsed[group] } })),
      setSplitRatio: (r) => set({ splitRatio: Math.min(0.7, Math.max(0.3, r)) }),
      setTheme: (theme) => set({ theme }),
      setLevel: (level) => set({ level }),
      setMarket: (market) => set({ market }),
      setPaper: (paper) => set({ paper }),
      toggleCheck: (listId, stepId, value) =>
        set((s) => {
          const list = { ...(s.checks[listId] ?? {}) };
          const next = value ?? !list[stepId];
          if (next) list[stepId] = new Date().toISOString();
          else delete list[stepId];
          return { checks: { ...s.checks, [listId]: list } };
        }),
      resetChecks: (listId) =>
        set((s) => {
          const checks = { ...s.checks };
          delete checks[listId];
          return { checks };
        }),
    }),
    {
      name: 'dsp-a1-settings',
      version: 1,
      storage: jsonStorage(),
      partialize: (s) => ({
        theme: s.theme, level: s.level, market: s.market, paper: s.paper, checks: s.checks,
        bench: s.bench, wake: s.wake, navCollapsed: s.navCollapsed, splitRatio: s.splitRatio,
      }),
    },
  ),
);

export const useLevel = () => useSettings((s) => s.level);
export const useMarket = () => useSettings((s) => s.market);
export const usePaperDefault = () => useSettings((s) => s.paper);
/** Bench mode on? (bigger type and targets; see Root for the wake lock). */
export const useBench = () => useSettings((s) => s.bench);

/** One checklist item: [checked, toggle]. */
export function useCheck(listId: string, stepId: string): [boolean, (v?: boolean) => void] {
  const done = useSettings((s) => Boolean(s.checks[listId]?.[stepId]));
  const toggle = useSettings((s) => s.toggleCheck);
  return [done, (v?: boolean) => toggle(listId, stepId, v)];
}

/** The theme actually applied ('dark' | 'light'), resolving 'system'. */
export function resolveTheme(pref: ThemePref): 'dark' | 'light' {
  if (pref === 'dark' || pref === 'light') return pref;
  if (pref === 'amber') return 'dark';
  if (typeof window !== 'undefined' && window.matchMedia?.('(prefers-color-scheme: light)').matches) return 'light';
  return 'dark';
}
