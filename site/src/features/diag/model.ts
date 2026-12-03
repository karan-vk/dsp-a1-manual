import { useMemo } from 'react';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import type { Ad9Field, CpuPin, DiagData, IcsFileLoose, Menu, Prov, SrcKind, SubMenu } from './types.ts';

/** manual/diag with this feature's loose types. */
export function useDiag() {
  return useData<DiagData>('manual/diag');
}

/** Main CPU (FUNCTION IC1, HD64F3337YF16) pins from manual/ics-a, keyed by pin number. */
export function useMainCpu() {
  const q = useData<IcsFileLoose>('manual/ics-a');
  const pins = useMemo(() => {
    const ic = q.data?.ics?.find((i) => i.id === 'function-ic1');
    const map = new Map<number, CpuPin>();
    for (const p of ic?.pins ?? []) map.set(p.pin, p);
    return map;
  }, [q.data]);
  const ic = q.data?.ics?.find((i) => i.id === 'function-ic1');
  return { ...q, pins, ic };
}

/** Provenance for a rewrite that sits next to a `…Kind` / `basis` / `confidence` field group. */
export function prov(o: (Prov & { basis?: string; confidence?: Prov['confidence'] }) | undefined, kind: SrcKind | undefined, src?: Prov['src']): Prov {
  return { kind: kind ?? 'derived', basis: o?.basis, confidence: o?.confidence, src: src ?? o?.src };
}

// ---------- IC links ----------

/** IC pages that exist in manual/ics-*.json. Anything else falls back to a parts search. */
const IC_PAGES: [RegExp, string][] = [
  [/YSS249/i, 'dsp-ic5'],
  [/YSS214|CDSP/i, 'dsp-ic2'],
  [/PM4007|DEM\b/i, 'dsp-ic6'],
  [/YM3436|\bDIR2?\b/i, 'dsp-ic8'],
  [/sub-?CPU|HD6473257/i, 'dsp-ic1'],
  [/HD64F3337|main CPU/i, 'function-ic1'],
];
export function icLink(name: string, pin?: number): string {
  for (const [re, id] of IC_PAGES) if (re.test(name)) return links.ic(id, pin);
  return links.partsQuery(name.replace(/\s*\(.*$/, ''));
}

// ---------- display text ----------

export interface Shown {
  lines: string[];
  /** The manual does not draw this screen; the text is a reasoned guess. */
  probable: boolean;
  /** The manual draws no display text for this step at all. */
  undrawn?: boolean;
  note?: string;
}
const pad16 = (s: string) => s.padEnd(16, ' ').slice(0, 16);

/** Exactly the text the manual prints for a menu step; guessed lines are flagged `probable`. */
export function displayFor(menu: Menu, sub: SubMenu | undefined): Shown {
  if (!sub) return { lines: ['', ''], probable: false, undrawn: true };
  if (sub.flLines?.length) return { lines: sub.flLines.map(pad16), probable: false, note: sub.flNote };
  if (sub.flLinesProbable?.length) return { lines: sub.flLinesProbable.map(pad16), probable: true, note: sub.flNote };
  if (sub.flLine2Probable) {
    const first = menu.subMenus?.find((s) => s.flLines?.length)?.flLines?.[0] ?? `${menu.no}. ${menu.name}`;
    return { lines: [pad16(first), pad16(sub.flLine2Probable)], probable: true, note: sub.flNote };
  }
  return { lines: ['', ''], probable: false, undrawn: true, note: sub.flNote };
}

/** Resolve `sameAs: "menu 4 EFFECT OFF"` style references to the real signal path. */
export function resolveSignalPath(menus: Menu[] | undefined, menu: Menu, sub: SubMenu | undefined) {
  const sp = sub?.signalPath;
  if (!sp) return undefined;
  if (sp.blocks?.length) return sp;
  if (sp.sameAs) {
    const m = /menu\s+(\d+)\s+(.+)/i.exec(sp.sameAs);
    const target = m ? menus?.find((x) => x.no === Number(m[1])) : undefined;
    const tsub = target?.subMenus?.find((s) => s.name.toLowerCase() === (m?.[2] ?? '').trim().toLowerCase()) ?? target?.subMenus?.[0];
    if (tsub?.signalPath?.blocks?.length) return { ...tsub.signalPath, note: sp.note ?? tsub.signalPath.note, sameAs: sp.sameAs };
  }
  void menu;
  return sp;
}

// ---------- decoding helpers ----------

export function hexToBits(hex: string): string | null {
  const h = hex.trim();
  if (!/^[0-9a-fA-F]{1,2}$/.test(h)) return null;
  return parseInt(h, 16).toString(2).padStart(8, '0');
}
export const bitsToHex = (bits: string) => parseInt(bits, 2).toString(16).toUpperCase().padStart(2, '0');

/** Right-align `value` in the display columns [from, to] (inclusive) of a 16-wide line. */
export function placeInLine(base: string, cols: [number, number] | undefined, value: string): string {
  const line = base.padEnd(16, ' ').split('');
  if (!cols) return line.join('');
  const width = cols[1] - cols[0] + 1;
  const v = value.slice(-width).padStart(width, ' ');
  for (let i = 0; i < width; i++) line[cols[0] + i] = v[i] ?? ' ';
  return line.join('');
}

export const MENU_NAMES_FALLBACK = [
  'ANALOG THR.', 'DSP RAM THR.', 'AC3/DTS THR.', 'PRO LOGIC', 'SPEAKERS SET', 'DISPLAY CHK', 'MANUAL TEST', 'PRESET', 'AD DATA CHK', 'STATUS', 'VER./EXIT',
];

// ---------- AD DATA verdicts (shared with /protection) ----------

export interface AdVerdict {
  tone: 'ok' | 'warn' | 'danger';
  head: string;
  body: string;
}
export const adVolts = (n: number) => `${(n * 0.05).toFixed(2)} V`;

/** What a THM / PRD / PRV reading (percent of 5 V) means, using the ranges menu 9 prints. */
export function judgeAd(name: 'THM' | 'PRD' | 'PRV', n: number, fld: Ad9Field | undefined): AdVerdict | null {
  if (!fld || fld.normalMin == null || fld.normalMax == null) return null;
  const range = `${fld.normalMin}–${fld.normalMax}`;
  if (n >= fld.normalMin && n <= fld.normalMax) {
    return { tone: 'ok', head: `${n}: normal`, body: `Inside the normal range ${range} (${adVolts(n)} at the CPU pin). No protection trip expected from this input.` };
  }
  if (name === 'THM') {
    const trip = fld.protectionBelow ?? 5;
    if (n < trip) return { tone: 'danger', head: `${n}: below ${trip}, the amplifier switches off`, body: `The reading falls as the heat sink gets hotter. Below ${trip} the amplifier stores TMP PRT and shuts down. It is either a real overheat, or a faulty sensor or wiring that reads like one.` };
    if (n < fld.normalMin) return { tone: 'warn', head: `${n}: just under the normal range`, body: `Normal is ${range}. The manual says protection works when the value is less than ${trip}; it does not describe the values in between. Treat it as very hot or a failing sensor circuit.` };
    return { tone: 'warn', head: `${n}: above ${fld.abnormalAbove ?? fld.normalMax}`, body: 'The manual says a reading above 40 means the temperature detection system may be abnormal: check the sensor circuit, its wiring and connector, and the measuring conditions. A high reading does not mean “cold”.' };
  }
  const msg = fld.protectionMessage ?? (name === 'PRD' ? 'DC PRT' : 'PS PRT');
  const example = name === 'PRD' ? '0%' : '2%';
  return {
    tone: 'danger',
    head: `${n}: outside the normal range ${range}`,
    body: `The manual says that when this value is abnormal the protection function turns the power off (${msg}). It does not say which side of the range is worse; its example ${msg} screen shows ${example}, which is below the range.`,
  };
}
