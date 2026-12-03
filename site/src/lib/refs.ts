/*
 * Board-scoped designator index (data/refs.json, built by `npm run data` from the parts lists,
 * schematic files, PCB files and locator files).
 *
 * Designators repeat across boards (C101 exists on several), so a ref is always resolved WITH its board:
 *   const r = useRef('R333', 'MAIN (1)')     -> RefEntry | undefined   (board name normalised to "MAIN")
 *   const all = await findRefs('C101')       -> every board's C101
 *   boardKey('MAIN (1)') === 'MAIN'
 * Display as `MAIN · R333` (see <Ref>).
 */
import { useEffect, useState } from 'react';
import { loadData } from './data.ts';
import type { RefEntry, RefsFile } from './types.ts';

import { normRef, refKey, refKind } from './designators.ts';
export { boardKey, normRef, refKey, refKind, DESIGNATOR_RE, DESIGNATOR_FULL_RE } from './designators.ts';

/** Human name of a designator prefix. */
export const REF_KIND_NAMES: Record<string, string> = {
  R: 'Resistor', C: 'Capacitor', L: 'Inductor / coil', Q: 'Transistor', D: 'Diode', IC: 'Integrated circuit',
  VR: 'Trimmer / variable resistor', CB: 'Connector', CN: 'Connector', W: 'Wire / cable', RY: 'Relay', F: 'Fuse',
  T: 'Transformer', X: 'Crystal / resonator', XL: 'Crystal', SW: 'Switch', J: 'Jack', JK: 'Jack', PJ: 'Jack', V: 'Display tube',
  TH: 'Thermistor', LED: 'LED', U: 'Unit / module', K: 'Jumper', FL: 'Filter', BT: 'Battery', ST: 'Terminal',
};

/** Coarse part category of a designator (same ids as the schematics overlay, so features can share colours/filters). */
export type RefCategory =
  | 'ic' | 'transistor' | 'diode' | 'connector' | 'jack' | 'relay' | 'fuse' | 'trimmer' | 'switch' | 'crystal'
  | 'inductor' | 'passive' | 'display' | 'transformer' | 'other';

/**
 * Part category from a designator: kindFromRef('IC2') === 'ic', kindFromRef('Q382C') === 'transistor',
 * kindFromRef('R333') === 'passive'. Use refKindName() for the human label ("Resistor").
 */
export function kindFromRef(ref: string): RefCategory {
  const p = refKind(ref);
  if (p === 'IC' || p === 'U') return 'ic';
  if (p === 'Q') return 'transistor';
  if (p === 'D' || p === 'LED') return 'diode';
  if (p === 'CB' || p === 'CN' || p === 'W' || p === 'ST') return 'connector';
  if (p === 'PJ' || p === 'JK' || p === 'J') return 'jack';
  if (p === 'RY') return 'relay';
  if (p === 'F') return 'fuse';
  if (p === 'VR') return 'trimmer';
  if (p === 'SW') return 'switch';
  if (p === 'X' || p === 'XL') return 'crystal';
  if (p === 'L' || p === 'FL') return 'inductor';
  if (p === 'R' || p === 'C' || p === 'TH') return 'passive';
  if (p === 'V') return 'display';
  if (p === 'T') return 'transformer';
  return 'other';
}

/** Human name of a designator's kind: refKindName('VR304') === 'Trimmer / variable resistor' ('Part' when unknown). */
export const refKindName = (ref: string): string => REF_KIND_NAMES[refKind(ref)] ?? 'Part';

let refsPromise: Promise<RefsFile | null> | null = null;
export function loadRefs(): Promise<RefsFile | null> {
  if (!refsPromise) refsPromise = loadData('refs').catch(() => null);
  return refsPromise;
}

export function lookupRef(refs: RefsFile | null, ref: string, board?: string | null): RefEntry | undefined {
  if (!refs) return undefined;
  if (board) return refs.refs[refKey(ref, board)];
  const hits = findRefsSync(refs, ref);
  return hits.length === 1 ? hits[0] : undefined;
}

export function findRefsSync(refs: RefsFile | null, ref: string): RefEntry[] {
  if (!refs) return [];
  const n = normRef(ref);
  return Object.values(refs.refs).filter((r) => r.ref === n);
}

export async function findRefs(ref: string): Promise<RefEntry[]> {
  return findRefsSync(await loadRefs(), ref);
}

export async function resolveRef(ref: string, board?: string | null): Promise<RefEntry | undefined> {
  return lookupRef(await loadRefs(), ref, board);
}

/** Resolve a ref in a component. `enabled=false` defers loading refs.json (e.g. until hover). */
export function useRef_(ref: string, board?: string | null, enabled = true): { entry: RefEntry | undefined; candidates: RefEntry[]; loading: boolean } {
  const [refs, setRefs] = useState<RefsFile | null | undefined>(undefined);
  useEffect(() => {
    if (!enabled) return;
    let live = true;
    loadRefs().then((r) => live && setRefs(r));
    return () => {
      live = false;
    };
  }, [enabled]);
  const candidates = refs ? (board ? [] : findRefsSync(refs, ref)) : [];
  const entry = refs ? lookupRef(refs, ref, board) : undefined;
  return { entry, candidates, loading: enabled && refs === undefined };
}
/** Alias with a friendlier name (React's `useRef` is a different thing). */
export const useDesignator = useRef_;
