/*
 * Site-wide BOM cart (spec §11; the `parts` feature owns the BOM page). Add from anywhere:
 *   addToBom({ key: 'MAIN:C512', partNo: 'UR866470', ref: 'C512', board: 'MAIN', desc: 'C.EL 470µF 35V', qty: 1, source: 'refurbish:tier2' })
 */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { jsonStorage } from './persist.ts';

export interface BomItem {
  /** Unique key, usually "BOARD:REF" or a part number. */
  key: string;
  partNo?: string;
  ref?: string;
  board?: string;
  desc?: string;
  qty: number;
  /** Modern equivalent / substitute chosen by the user. */
  substitute?: string;
  note?: string;
  /** Where it was added from (feature id or "refurbish:tier2"). */
  source?: string;
  added: string;
}

interface BomState {
  items: BomItem[];
  add: (item: Omit<BomItem, 'added' | 'qty'> & { qty?: number }) => void;
  update: (key: string, patch: Partial<BomItem>) => void;
  remove: (key: string) => void;
  clear: () => void;
}

export const useBom = create<BomState>()(
  persist(
    (set) => ({
      items: [],
      add: (item) =>
        set((s) => {
          const i = s.items.findIndex((x) => x.key === item.key);
          if (i >= 0) {
            const items = [...s.items];
            items[i] = { ...items[i]!, qty: items[i]!.qty + (item.qty ?? 1) };
            return { items };
          }
          return { items: [...s.items, { ...item, qty: item.qty ?? 1, added: new Date().toISOString() }] };
        }),
      update: (key, patch) => set((s) => ({ items: s.items.map((x) => (x.key === key ? { ...x, ...patch } : x)) })),
      remove: (key) => set((s) => ({ items: s.items.filter((x) => x.key !== key) })),
      clear: () => set({ items: [] }),
    }),
    { name: 'dsp-a1-bom', version: 1, storage: jsonStorage() },
  ),
);

export const addToBom = (item: Omit<BomItem, 'added' | 'qty'> & { qty?: number }) => useBom.getState().add(item);
export const useBomCount = () => useBom((s) => s.items.reduce((n, x) => n + x.qty, 0));

/** The purchase choice shown on a BOM line and written to the CSV (resolved by the parts feature from the modern-parts data). */
export interface BomChoice {
  mpn?: string;
  maker?: string;
  /** Distributor page, or a search page when no option was found. */
  url?: string;
  /** True when the page was opened and named the exact part. */
  verified?: boolean;
  /** "USD 0.18" */
  price?: string;
  /** ISO date the price was seen. */
  dateSeen?: string;
}

export const BOM_CSV_HEADER = [
  'Board refs', 'Qty', 'Yamaha part no.', 'Description', 'Chosen MPN', 'Maker', 'Distributor URL', 'Verified', 'Price seen', 'Date seen',
  'Safety-critical', 'Your substitute', 'Note',
];

/** "MAIN C21" for one reference, "MAIN: C1 C2 C3" for a group. */
export const bomBoardRefs = (x: Pick<BomItem, 'board' | 'ref'>) => {
  const refs = (x.ref ?? '').trim();
  if (!refs) return x.board ?? '';
  return refs.includes(' ') ? `${x.board ? `${x.board}: ` : ''}${refs}` : `${x.board ? `${x.board} ` : ''}${refs}`;
};

/** CSV rows for the BOM: the columns of BOM_CSV_HEADER. */
export function bomCsvRows(items: BomItem[], choose: (x: BomItem) => BomChoice | undefined, isSafety: (x: BomItem) => boolean): (string | number)[][] {
  return items.map((x) => {
    const c = choose(x);
    return [
      bomBoardRefs(x), x.qty, x.partNo ?? '', x.desc ?? '', c?.mpn ?? '', c?.maker ?? '', c?.url ?? '',
      c?.url ? (c.verified ? 'yes' : 'no') : '', c?.price ?? '', c?.dateSeen ?? '',
      isSafety(x) ? 'yes' : '', x.substitute ?? '', x.note ?? '',
    ];
  });
}
