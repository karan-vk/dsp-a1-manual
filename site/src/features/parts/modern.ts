/*
 * Modern replacements: loads research/modern-parts once, indexes it by Yamaha part number and spec id, and
 * answers "what is the best thing to buy for this part?" for the parts pages, the BOM and /parts/modern.
 * Data is untrusted and may be missing: every helper tolerates an absent file and absent fields.
 */
import { useEffect, useSyncExternalStore } from 'react';
import { loadData } from '../../lib/data.ts';
import type { BomChoice } from '../../lib/bom.ts';
import type { ModernItem, ModernLink, ModernOption, ModernPartsFile, ModernSearch, ModernStatus } from '../../lib/types.ts';
import { norm } from './model.ts';

export interface ModernIndex {
  file: ModernPartsFile;
  items: ModernItem[];
  bySpec: Map<string, ModernItem>;
  /** norm(partNo) to item. */
  byPartNo: Map<string, ModernItem>;
}

type Snapshot = { index: ModernIndex | null; state: 'idle' | 'loading' | 'ready' | 'missing' };
let snap: Snapshot = { index: null, state: 'idle' };
const listeners = new Set<() => void>();
const publish = (s: Snapshot) => {
  snap = s;
  listeners.forEach((l) => l());
};

export function buildIndex(file: ModernPartsFile): ModernIndex {
  const items = Array.isArray(file.items) ? file.items : [];
  const bySpec = new Map(items.map((i) => [i.specId, i]));
  const byPartNo = new Map<string, ModernItem>();
  for (const [pn, spec] of Object.entries(file.byPartNo ?? {})) {
    const it = bySpec.get(spec);
    if (it) byPartNo.set(norm(pn), it);
  }
  for (const it of items) for (const pn of it.partNos ?? []) if (!byPartNo.has(norm(pn))) byPartNo.set(norm(pn), it);
  return { file, items, bySpec, byPartNo };
}

function start() {
  if (snap.state !== 'idle') return;
  snap = { index: null, state: 'loading' };
  loadData<ModernPartsFile>('research/modern-parts').then(
    (file) => publish({ index: buildIndex(file), state: 'ready' }),
    () => publish({ index: null, state: 'missing' }),
  );
}

/** The modern-parts index (starts loading on first use, shared by every consumer). */
export function useModern(): { index: ModernIndex | null; loading: boolean; missing: boolean } {
  const s = useSyncExternalStore(
    (cb) => {
      listeners.add(cb);
      return () => listeners.delete(cb);
    },
    () => snap,
  );
  useEffect(start, []);
  return { index: s.index, loading: s.state === 'idle' || s.state === 'loading', missing: s.state === 'missing' };
}

/** Items that cover any of the given Yamaha part numbers (deduplicated, in the order given). */
export function itemsFor(index: ModernIndex | null, partNos: (string | null | undefined)[]): ModernItem[] {
  if (!index) return [];
  const out: ModernItem[] = [];
  for (const pn of partNos) {
    if (!pn) continue;
    const it = index.byPartNo.get(norm(pn));
    if (it && !out.includes(it)) out.push(it);
  }
  return out;
}

// ---------- status ----------
export const STATUS_ORDER: ModernStatus[] = ['verified', 'candidate', 'common', 'none', 'unresolved'];

export const STATUS_INFO: Record<ModernStatus, { label: string; short: string; tone: 'ok' | 'signal' | 'neutral' | 'warn' | 'accent'; plain: string }> = {
  verified: { short: 'Verified link', label: 'Verified link', tone: 'ok', plain: 'A replacement is named and at least one shop page was opened and showed that exact part.' },
  candidate: { short: 'Candidate', label: 'Candidate', tone: 'signal', plain: 'A likely replacement is named, but no shop page was opened to confirm it. Check the datasheet before you buy.' },
  common: { short: 'Common part', label: 'Common part', tone: 'neutral', plain: 'A generic value that many makers sell. Measure the old part, then use the search links.' },
  none: { short: 'No equivalent', label: 'No modern equivalent', tone: 'warn', plain: 'No sound modern part was found. Use the Yamaha part, new old stock or a technician.' },
  unresolved: { short: 'Not identified', label: 'Not identified yet', tone: 'neutral', plain: 'The research did not pin this part down yet. Nothing here is a recommendation.' },
};

export const statusInfo = (s: string | undefined) => (s && s in STATUS_INFO ? STATUS_INFO[s as ModernStatus] : STATUS_INFO.unresolved);

// ---------- families (for the filter) ----------
export const FAMILIES = [
  { id: 'cap', label: 'Capacitors', prefixes: ['C'] },
  { id: 'res', label: 'Resistors', prefixes: ['R', 'VR', 'RSNR'] },
  { id: 'semi', label: 'Transistors, FETs and thyristors', prefixes: ['TR', 'FET', 'SCR'] },
  { id: 'diode', label: 'Diodes', prefixes: ['DIODE'] },
  { id: 'ic', label: 'Integrated circuits', prefixes: ['IC'] },
  { id: 'conn', label: 'Connectors, jacks and terminals', prefixes: ['CN', 'PIN', 'SOCKET', 'JACK', 'TERM', 'JUMPER', 'HOLDER', 'CLIP'] },
  { id: 'sw', label: 'Switches and relays', prefixes: ['SW', 'RELAY'] },
  { id: 'magnetic', label: 'Coils, filters, transformers and crystals', prefixes: ['COIL', 'L', 'TRANS', 'FLTR', 'RESONATOR', 'POSISTOR'] },
  { id: 'fuse', label: 'Fuses', prefixes: ['FUSE'] },
] as const;
export type FamilyId = (typeof FAMILIES)[number]['id'] | 'other';

export function familyOf(type: string | undefined): FamilyId {
  const head = (type ?? '').split('.')[0]!.toUpperCase();
  return FAMILIES.find((f) => (f.prefixes as readonly string[]).includes(head))?.id ?? 'other';
}
export const familyLabel = (id: FamilyId) => FAMILIES.find((f) => f.id === id)?.label ?? 'Other (fans, heatsinks, displays, sheets)';

const SEMI_HEADS = new Set(['IC', 'TR', 'FET', 'SCR', 'DIODE']);
export const isSemiconductor = (type: string | undefined) => SEMI_HEADS.has((type ?? '').split('.')[0]!.toUpperCase());

// ---------- options and links ----------
export const isHttp = (u: string | undefined | null): u is string => typeof u === 'string' && /^https?:\/\//i.test(u);

/** "DigiKey (Canada site)" to "DigiKey": the shop name for a button. */
export const shopName = (d: string | undefined) => (d ?? '').replace(/\s*\(.*\)\s*$/, '').trim() || 'shop';

/** Best option: the lowest rank that has a verified link, else rank 1 (or the first listed). */
export function bestOption(item: ModernItem | undefined): ModernOption | undefined {
  const opts = [...(item?.options ?? [])].sort((a, b) => (a.rank ?? 99) - (b.rank ?? 99));
  return opts.find((o) => o.links?.some((l) => l.linkVerified && isHttp(l.url))) ?? opts[0];
}

const SHOP_PREF = ['digikey', 'mouser'];
/** The link to open for an option: a verified DigiKey/Mouser page, any verified page, then any page. */
export function bestLink(opt: ModernOption | undefined): ModernLink | undefined {
  const ls = (opt?.links ?? []).filter((l) => isHttp(l.url));
  const rank = (l: ModernLink) => {
    const i = SHOP_PREF.indexOf(shopName(l.distributor).toLowerCase());
    return (l.linkVerified ? 0 : 10) + (i < 0 ? 5 : i);
  };
  return [...ls].sort((a, b) => rank(a) - rank(b))[0];
}

/** Search links for an item, safe by construction: never AliExpress for a safety part. */
export function searchLinks(item: ModernItem, extra?: ModernSearch[]): ModernSearch[] {
  const list = [...(extra ?? []), ...(item.search ?? [])].filter((s) => isHttp(s.url));
  const seen = new Set<string>();
  return list.filter((s) => {
    if (item.safety && /aliexpress/i.test(s.site)) return false;
    if (seen.has(s.site)) return false;
    seen.add(s.site);
    return true;
  });
}

/** Counterfeit warning shown next to AliExpress for semiconductors (the data's own caution is kept when it already says so). */
export const COUNTERFEIT_CAUTION =
  'Counterfeit risk: fake or relabelled semiconductors are common on marketplaces. Buy from an authorised distributor where you can, and test what arrives.';
export function cautionFor(item: ModernItem, s: ModernSearch): string | undefined {
  if (!/aliexpress/i.test(s.site)) return s.caution;
  if (isSemiconductor(item.type) && !/fake|counterfeit/i.test(s.caution ?? '')) return [s.caution, COUNTERFEIT_CAUTION].filter(Boolean).join(' ');
  return s.caution;
}

/** The first search link to fall back on (DigiKey, then Mouser, then whatever is first). */
export function firstSearch(item: ModernItem): ModernSearch | undefined {
  const l = searchLinks(item);
  return l.find((s) => /digikey/i.test(s.site)) ?? l.find((s) => /mouser/i.test(s.site)) ?? l[0];
}

// ---------- display ----------
/** "2026-12-03" to "3 Dec 2026". */
export function seenDate(iso: string | undefined | null): string | undefined {
  if (!iso || !/^\d{4}-\d{2}-\d{2}/.test(iso)) return undefined;
  const d = new Date(`${iso.slice(0, 10)}T00:00:00Z`);
  return Number.isNaN(d.getTime()) ? undefined : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
}

/** "USD 0.18", or undefined when no price was recorded. */
export function priceText(l: ModernLink): string | undefined {
  if (!l.price) return undefined;
  return `${l.currency ? `${l.currency} ` : ''}${l.price}${l.qty && l.qty > 1 ? ` each at ${l.qty}` : ''}`;
}

/** "Maker MPN" for an option. */
export const optionName = (o: ModernOption) => [o.maker, o.mpn ?? o.series].filter(Boolean).join(' ');

/** Report-title context for a parts-list row: "MAIN C21 0.047F 5.5V" (board, ref, value), or the part number when it has no ref. */
export function rowContext(r: { bk?: string; board?: string; ref?: string | null; partNo?: string; desc?: string; value?: string; rating?: string }): string {
  const where = r.ref ? `${r.bk ?? r.board ?? ''} ${r.ref}` : (r.partNo ?? '');
  const what = r.desc ?? [r.value, r.rating].filter(Boolean).join(' ');
  return `${where} ${what}`.replace(/\s+/g, ' ').trim();
}

export interface BuyChoice extends BomChoice {
  item: ModernItem;
  /** "Open at DigiKey" / "Search at DigiKey". */
  action: string;
  /** True when the link is a search page, not a product page. */
  isSearch: boolean;
}

/**
 * What a BOM line should offer: the best option's best link, or the first search link when the item has no
 * options. Undefined when the part is not in the modern-parts data or has nothing to open.
 */
export function choiceFor(index: ModernIndex | null, partNo: string | undefined): BuyChoice | undefined {
  if (!index || !partNo) return undefined;
  const items = itemsFor(index, partNo.split(/\s*\/\s*/));
  const item = items.find((i) => bestLink(bestOption(i))) ?? items[0];
  if (!item) return undefined;
  const opt = bestOption(item);
  const link = bestLink(opt);
  if (opt && link) {
    return {
      item, mpn: opt.mpn ?? undefined, maker: opt.maker ?? undefined, url: link.url, verified: Boolean(link.linkVerified),
      price: priceText(link), dateSeen: link.accessed ?? index.file.accessed, action: `Open at ${shopName(link.distributor)}`, isSearch: false,
    };
  }
  const search = firstSearch(item);
  if (!search) return opt ? { item, mpn: opt.mpn ?? undefined, maker: opt.maker ?? undefined, action: '', isSearch: false } : undefined;
  return { item, mpn: opt?.mpn ?? undefined, maker: opt?.maker ?? undefined, url: search.url, verified: false, action: `Search at ${shopName(search.site)}`, isSearch: true };
}
