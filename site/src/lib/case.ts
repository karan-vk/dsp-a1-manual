/*
 * Case file API (spec §11). The `workbench` feature owns the UI; every feature records into the case
 * through these functions so measurements and pins from anywhere end up in one place.
 *
 *   logMeasurement({ node: 'MAIN:R333', label: 'Idling MAIN L', expected: { min: 2.5, max: 6, unit: 'mV' }, value: 4.1, unit: 'mV', src })
 *   pin({ kind: 'part', key: 'MAIN:R333', label: 'MAIN · R333', url: links.part('MAIN', 'R333') })
 *   const c = useCase()  // active case (null until one exists; logMeasurement creates one on demand)
 */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { jsonStorage, uid } from './persist.ts';
import type { Market, Src } from './types.ts';
import type { JourneyProgress } from './journey.ts';

export interface Expected {
  /** Nominal value (e.g. printed schematic voltage). */
  nominal?: number;
  min?: number;
  max?: number;
  /** ± tolerance, absolute (same unit), used with nominal when min/max are absent. */
  tol?: number;
  /** ± tolerance in percent of nominal. */
  tolPct?: number;
  unit: string;
  /** Free text when the expectation is not numeric (e.g. "HIGH", "sine, 2 Vpp"). */
  text?: string;
}

export interface Measurement {
  id: string;
  at: string;               // ISO timestamp
  node: string;             // stable node id, e.g. "MAIN:R333", "rail:+B", "diag:9:THM", "sch61:Q381C-c"
  label: string;            // human label
  value: number | null;
  valueText?: string;
  unit: string;
  expected?: Expected;
  status: 'ok' | 'low' | 'high' | 'unknown';
  note?: string;
  src?: Src;
  url?: string;             // where in the app it was logged from
}

export interface Pinned {
  id: string;
  at: string;
  kind: 'part' | 'region' | 'page' | 'step' | 'note' | 'other';
  key: string;              // e.g. "MAIN:R333", "61:x,y,w,h"
  label: string;
  url?: string;
  note?: string;
}

export interface LogEntry { id: string; at: string; text: string }

export interface CaseFile {
  id: string;
  title: string;
  created: string;
  updated: string;
  unit: { market?: Market | null; finish?: string; serial?: string; firmwareMain?: string; firmwareSub?: string };
  /** Free text: when the unit was bought and what is known of previous owners (workbench). */
  purchaseHistory?: string;
  /** Free text: past repairs or parts already replaced (workbench). */
  repairHistory?: string;
  symptoms: string[];
  log: LogEntry[];
  measurements: Measurement[];
  pins: Pinned[];
  /** Guided journeys and wizard runs in this case (lib/journey.ts), keyed by journey id. Optional: older cases lack it. */
  journeys?: Record<string, JourneyProgress>;
}

interface CaseState {
  cases: Record<string, CaseFile>;
  activeId: string | null;
  createCase: (title?: string) => string;
  setActive: (id: string | null) => void;
  updateCase: (id: string, patch: Partial<Omit<CaseFile, 'id'>>) => void;
  deleteCase: (id: string) => void;
  importCase: (c: CaseFile) => void;
}

const now = () => new Date().toISOString();

export const useCaseStore = create<CaseState>()(
  persist(
    (set, get) => ({
      cases: {},
      activeId: null,
      createCase: (title) => {
        const id = uid();
        const c: CaseFile = { id, title: title ?? `Case ${Object.keys(get().cases).length + 1}`, created: now(), updated: now(), unit: {}, symptoms: [], log: [], measurements: [], pins: [] };
        set((s) => ({ cases: { ...s.cases, [id]: c }, activeId: id }));
        return id;
      },
      setActive: (activeId) => set({ activeId }),
      updateCase: (id, patch) =>
        set((s) => {
          const c = s.cases[id];
          if (!c) return s;
          return { cases: { ...s.cases, [id]: { ...c, ...patch, updated: now() } } };
        }),
      deleteCase: (id) =>
        set((s) => {
          const cases = { ...s.cases };
          delete cases[id];
          return { cases, activeId: s.activeId === id ? Object.keys(cases)[0] ?? null : s.activeId };
        }),
      importCase: (c) => set((s) => ({ cases: { ...s.cases, [c.id]: c }, activeId: c.id })),
    }),
    { name: 'dsp-a1-cases', version: 1, storage: jsonStorage() },
  ),
);

/** Compare a value with an expectation. */
export function judge(value: number | null, e?: Expected): Measurement['status'] {
  if (value == null || !e) return 'unknown';
  let lo = e.min;
  let hi = e.max;
  if (e.nominal != null && lo == null && hi == null) {
    const t = e.tol ?? (e.tolPct != null ? Math.abs(e.nominal * e.tolPct) / 100 : undefined);
    if (t == null) return 'unknown';
    lo = e.nominal - t;
    hi = e.nominal + t;
  }
  if (lo != null && value < lo) return 'low';
  if (hi != null && value > hi) return 'high';
  return lo == null && hi == null ? 'unknown' : 'ok';
}

/** The active case id, creating a case when there is none (what logMeasurement / pin do). */
export function ensureCase(): string {
  return activeOrNew();
}

function activeOrNew(): string {
  const st = useCaseStore.getState();
  if (st.activeId && st.cases[st.activeId]) return st.activeId;
  return st.createCase();
}

export function logMeasurement(m: Omit<Measurement, 'id' | 'at' | 'status'> & { status?: Measurement['status'] }): Measurement {
  const id = activeOrNew();
  const st = useCaseStore.getState();
  const c = st.cases[id]!;
  const rec: Measurement = { ...m, id: uid(), at: now(), status: m.status ?? judge(m.value, m.expected) };
  st.updateCase(id, { measurements: [...c.measurements, rec] });
  return rec;
}

export function pin(p: Omit<Pinned, 'id' | 'at'>): Pinned {
  const id = activeOrNew();
  const st = useCaseStore.getState();
  const c = st.cases[id]!;
  const rec: Pinned = { ...p, id: uid(), at: now() };
  if (!c.pins.some((x) => x.key === p.key && x.kind === p.kind)) st.updateCase(id, { pins: [...c.pins, rec] });
  return rec;
}

export function addLog(text: string) {
  const id = activeOrNew();
  const st = useCaseStore.getState();
  st.updateCase(id, { log: [...st.cases[id]!.log, { id: uid(), at: now(), text }] });
}

export const useCase = () => useCaseStore((s) => (s.activeId ? s.cases[s.activeId] ?? null : null));
/** Latest measurement for a node in the active case. */
export const useMeasurement = (node: string) =>
  useCaseStore((s) => {
    const c = s.activeId ? s.cases[s.activeId] : undefined;
    if (!c) return undefined;
    for (let i = c.measurements.length - 1; i >= 0; i--) if (c.measurements[i]!.node === node) return c.measurements[i];
    return undefined;
  });
