import { useCallback, useEffect, useMemo, useState } from 'react';
import { useReducedMotion } from '../../lib/utils.ts';
import type { DiagData, Menu, SeqStep, SubMenu } from './types.ts';

export type Phase = 'off' | 'opening' | 'menu' | 'ended';
export type Preset = 'unknown' | 'INHIBIT' | 'RESERVED';

export interface SimState {
  phase: Phase;
  menu: number;
  sub: number;
  holdSet: boolean;
  holdNext: boolean;
  /** Protection id the amplifier "remembers" (shown during the opening), '' = none. */
  history: string;
  /** Index into menu 6's sequence (1..4) while DISPLAY CHECK runs, else 0. */
  seq: number;
  preset: Preset;
  /** One-line result of the last key press, for the live region. */
  said: string;
  /** Why the amp did not enter DIAG. */
  normalStart: boolean;
}

export const initialSim = (menu = 1, sub = 0, inDiag = false): SimState => ({
  phase: inDiag ? 'menu' : 'off',
  menu,
  sub,
  holdSet: false,
  holdNext: false,
  history: '',
  seq: 0,
  preset: 'unknown',
  said: inDiag ? 'Already inside DIAG (opened from a link).' : 'Amplifier is in standby.',
  normalStart: false,
});

export interface Sim {
  s: SimState;
  menus: Menu[];
  menu?: Menu;
  subMenu?: SubMenu;
  seqStep?: SeqStep;
  /** Both keys are down → pressing POWER enters DIAG. */
  canEnter: boolean;
  toggleHold: (k: 'set' | 'next') => void;
  power: () => void;
  skipOpening: () => void;
  setHistory: (id: string) => void;
  menuStep: (d: 1 | -1) => void;
  subStep: (d: 1 | -1) => void;
  /** Remote: PROGRAM key with a menu number. Same number again steps to the next sub-menu. */
  programKey: (n: number) => void;
  /** Jump directly (the list beside the simulator; not a key on the real unit). */
  goto: (menu: number, sub?: number) => void;
  seqNext: () => void;
  restart: () => void;
  say: (t: string) => void;
}

export function useSim(diag: DiagData | undefined, initial: { menu?: number; sub?: number; inDiag?: boolean }): Sim {
  const menus = useMemo(() => diag?.menus ?? [], [diag]);
  const [s, setS] = useState<SimState>(() => initialSim(initial.menu ?? 1, initial.sub ?? 0, !!initial.inDiag));
  const reduced = useReducedMotion();
  const openingSeconds = diag?.opening?.durationSeconds ?? 2;

  const menu = menus.find((m) => m.no === s.menu);
  const subMenu = menu?.subMenus?.[s.sub];
  const seqSteps = useMemo(() => menus.find((m) => m.no === 6)?.sequence ?? [], [menus]);
  const seqStep = s.seq > 0 ? seqSteps[s.seq] : undefined;

  // Opening message lasts 2 seconds, then menu 1 (manual p.9).
  useEffect(() => {
    if (s.phase !== 'opening') return;
    const t = window.setTimeout(() => setS((p) => (p.phase === 'opening' ? { ...p, phase: 'menu', menu: 1, sub: 0, said: 'Opening message done. Menu 1, sub-menu MAIN BYPASS.' } : p)), openingSeconds * 1000);
    return () => window.clearTimeout(t);
  }, [s.phase, openingSeconds]);

  // DISPLAY CHK sequence: runs by itself unless the reader prefers reduced motion (then "Next step").
  useEffect(() => {
    if (s.phase !== 'menu' || s.menu !== 6 || s.seq === 0 || reduced) return;
    const secs = seqSteps[s.seq]?.durationSeconds ?? 2;
    const t = window.setTimeout(() => setS((p) => advanceSeq(p, seqSteps.length)), secs * 1000);
    return () => window.clearTimeout(t);
  }, [s.phase, s.menu, s.seq, reduced, seqSteps]);

  const arrive = useCallback(
    (p: SimState, menuNo: number, subIdx: number, said?: string): SimState => {
      const m = menus.find((x) => x.no === menuNo);
      const sm = m?.subMenus?.[subIdx];
      const next: SimState = { ...p, menu: menuNo, sub: subIdx, seq: 0 };
      if (m?.no === 8 && sm) next.preset = sm.name === 'RESERVED' ? 'RESERVED' : 'INHIBIT';
      if (m?.no === 6 && subIdx === 1 && seqSteps.length > 1) next.seq = 1;
      if (m?.no === 11 && sm?.name === 'EXIT') {
        next.phase = 'ended';
        next.said = 'EXIT chosen: DIAG ends and normal operation returns.';
        return next;
      }
      next.said = said ?? (sm ? `Menu ${menuNo} ${m?.name ?? ''}, sub-menu ${sm.name}.` : `Menu ${menuNo}.`);
      return next;
    },
    [menus, seqSteps],
  );

  const sim: Sim = {
    s,
    menus,
    menu,
    subMenu,
    seqStep,
    canEnter: s.holdSet && s.holdNext,
    toggleHold: (k) => setS((p) => (p.phase !== 'off' ? p : k === 'set' ? { ...p, holdSet: !p.holdSet, normalStart: false } : { ...p, holdNext: !p.holdNext, normalStart: false })),
    power: () =>
      setS((p) => {
        if (p.phase === 'off') {
          if (p.holdSet && p.holdNext) return { ...p, phase: 'opening', said: 'DIAG starts. The opening message shows for 2 seconds.', normalStart: false };
          return { ...p, normalStart: true, said: 'Normal power-on: DIAG did not start because SET MENU + and NEXT were not both held.' };
        }
        if (p.phase === 'opening' || p.phase === 'menu') return { ...initialSim(), preset: p.preset, said: 'POWER pressed: DIAG cancelled, amplifier back in standby (cancel method 1).' };
        return p;
      }),
    skipOpening: () => setS((p) => (p.phase === 'opening' ? { ...p, phase: 'menu', menu: 1, sub: 0, said: 'Menu 1, sub-menu MAIN BYPASS.' } : p)),
    setHistory: (id) => setS((p) => ({ ...p, history: id })),
    menuStep: (d) =>
      setS((p) => {
        if (p.phase !== 'menu') return p;
        const n = p.menu + d;
        if (n < 1 || n > Math.max(menus.length, 11)) return { ...p, said: d > 0 ? 'Already at the last menu. The manual does not say whether it wraps round.' : 'Already at menu 1. The manual does not say whether it wraps round.' };
        return arrive(p, n, 0);
      }),
    subStep: (d) =>
      setS((p) => {
        if (p.phase !== 'menu') return p;
        const count = menus.find((m) => m.no === p.menu)?.subMenus?.length ?? 1;
        const n = p.sub + d;
        if (n < 0 || n >= count) return { ...p, said: 'No further sub-menu in that direction. The manual does not say whether it wraps round.' };
        return arrive(p, p.menu, n);
      }),
    programKey: (n) =>
      setS((p) => {
        if (p.phase !== 'menu') return p;
        if (n === p.menu) {
          const count = menus.find((m) => m.no === p.menu)?.subMenus?.length ?? 1;
          return p.sub + 1 < count ? arrive(p, p.menu, p.sub + 1) : { ...p, said: 'Last sub-menu reached. The manual does not say whether pressing the same number again wraps round.' };
        }
        return arrive(p, n, 0);
      }),
    goto: (menuNo, subIdx = 0) => setS((p) => (p.phase === 'menu' ? arrive(p, menuNo, subIdx) : { ...arrive(p, menuNo, subIdx), phase: 'menu', holdSet: false, holdNext: false })),
    seqNext: () => setS((p) => advanceSeq(p, seqSteps.length)),
    restart: () => setS((p) => ({ ...initialSim(), history: p.history, preset: p.preset })),
    say: (t) => setS((p) => ({ ...p, said: t })),
  };
  return sim;
}

/** After the last step (lattice) the display returns to the initial screen. The manual's arrow is read that way (flagged uncertain). */
function advanceSeq(p: SimState, len: number): SimState {
  if (p.seq === 0) return p;
  if (p.seq + 1 >= len) return { ...p, seq: 0, sub: 0, said: 'Display check finished: back to the initial screen (EFFECT OFF).' };
  return { ...p, seq: p.seq + 1 };
}
