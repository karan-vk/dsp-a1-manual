/*
 * Pure model for the refurbish page: reads data/research/refurbishment.json (T22c) and turns it into
 *   - capacitor groups per board (counted from the parts lists, never invented)
 *   - plan tasks with parts, cost ranges, time, tools
 *   - tier presets and the totals of a selection
 * Nothing here knows about React. Every number comes from the data; where a figure is a sum or a
 * product of data figures it is labelled derived by the UI.
 */
import type { BomItem } from '../../lib/bom.ts';
import type { Confidence, Src, SrcKind } from '../../lib/types.ts';
import type { CapGroupRaw, RawPrice, RawSource, Range, RefurbData, TierId, WearRow } from './types.ts';

export const TIER_ORDER: TierId[] = ['essential', 'recommended', 'full'];

/* ------------------------------------------------------------------ formatting */

const n2 = (n: number) => n.toFixed(2);
const nShort = (n: number) => (n >= 10 ? String(Math.round(n)) : n2(n));
/** "$1.63", "$45". Under $10 two decimals, otherwise whole dollars. */
export const usd = (n: number) => `$${nShort(n)}`;
/** "$1.63–3.07", "$36–42", or a single figure when the ends match. */
export function usdRange(r: Range | null | undefined): string {
  if (!r) return 'not priced';
  const a = nShort(r.low);
  const b = nShort(r.high);
  return a === b ? `$${a}` : `$${a}–${b}`;
}
const hn = (n: number) => String(Math.round(n * 10) / 10);
export function hoursRange(r: Range | null | undefined): string {
  if (!r) return 'no estimate';
  const a = hn(r.low);
  const b = hn(r.high);
  return a === b ? `${a} h` : `${a}–${b} h`;
}
export const addRange = (a: Range, b: Range): Range => ({ low: a.low + b.low, high: a.high + b.high });
export const zero = (): Range => ({ low: 0, high: 0 });
export const scale = (r: Range, k: number): Range => ({ low: r.low * k, high: r.high * k });

/** Strip pointers to project data files from research prose: readers should not see file paths. */
export function clean(t: string | undefined | null): string {
  if (!t) return '';
  return t
    .replace(/\s*\u2014\s*see data\/[\w./-]+\s*\u2014\s*/g, ', ')
    .replace(/\s*\((?:see |per )?data\/[\w./-]+[^)]*\)/g, '')
    .replace(/,?\s*see data\/[\w./-]+/g, '')
    .replace(/\s*\(see [\w./-]+\.(?:json|md)\)/g, '')
    .replace(/data\/[\w./-]+\.(?:json|md)/g, 'the project data')
    .replace(/\s{2,}/g, ' ')
    .trim();
}

/** Host name of a web address without "www.", for chip labels. */
export function hostOf(url: string | undefined): string | undefined {
  if (!url) return undefined;
  try {
    return new URL(url).hostname.replace(/^www\./, '');
  } catch {
    return undefined;
  }
}

/* ------------------------------------------------------------------ chips */

export interface ChipSpec {
  kind: SrcKind;
  url?: string;
  basis?: string;
  confidence?: Confidence;
  sourceTitle?: string;
  quote?: string;
  src?: Src;
}

/** Only real web addresses make an external chip; project files become a derived chip. */
export function chipFromSource(s: RawSource, confidence?: Confidence): ChipSpec {
  const web = typeof s.url === 'string' && /^https?:\/\//.test(s.url);
  return web
    ? { kind: 'external', url: s.url, sourceTitle: s.title, quote: s.quote, confidence }
    : { kind: 'derived', basis: `${s.title ?? 'project file'}${s.url ? ` (${s.url})` : ''}`, confidence };
}

/* ------------------------------------------------------------------ prices */

export const isSnippet = (p: RawPrice) => (p.verification ?? '').startsWith('search-snippet');

export function priceMap(d: RefurbData): Map<string, RawPrice> {
  return new Map(d.prices.map((p) => [p.id, p]));
}

/** Low/high over several price rows (or the single row's own range). */
export function rangeOf(prices: Map<string, RawPrice>, ids: string[]): Range | null {
  const rows = ids.map((i) => prices.get(i)).filter((p): p is RawPrice => Boolean(p));
  if (rows.length === 0) return null;
  return { low: Math.min(...rows.map((p) => p.priceUSD.low)), high: Math.max(...rows.map((p) => p.priceUSD.high)) };
}

export function priceBasis(p: RawPrice): string {
  const how = isSnippet(p) ? 'Seen only in a search result, so indicative.' : 'Product page read.';
  return [`Accessed ${p.accessed ?? 'date not recorded'}. ${how}`, p.qtyBasis ? `Quantity prices: ${p.qtyBasis}.` : '', p.note ?? '']
    .filter(Boolean)
    .join(' ');
}

export function priceChip(p: RawPrice): ChipSpec {
  return {
    kind: 'external',
    url: p.url,
    sourceTitle: `${p.retailer ?? 'Retailer'}: ${p.item}${p.partNo ? ` (${p.partNo})` : ''}`,
    basis: priceBasis(p),
    confidence: isSnippet(p) ? 'low' : 'medium',
  };
}

/* ------------------------------------------------------------------ capacitor groups */

export type CapPlan = 'backup' | 'recommended' | 'rest' | 'reservoir';

export interface CapFlag {
  kind: 'fit' | 'price' | 'market';
  text: string;
}

export interface CapGroup extends CapGroupRaw {
  board: string;
  /** Refs that exist only on some markets (R/T). */
  marketOnlyRefs: string[];
  plan: CapPlan;
  unit: Range;
  flags: CapFlag[];
}

const uf = (v: string) => {
  const m = /^([\d.]+)\s*µF/i.exec(v);
  return m ? Number(m[1]) : Number.NaN;
};

export const fitted = (g: CapGroup, rt: boolean) => (rt ? g.count : g.count - g.marketOnlyRefs.length);

export function capGroups(d: RefurbData): CapGroup[] {
  const prices = priceMap(d);
  const only = d.bomCensus.marketOnly ?? [];
  const out: CapGroup[] = [];
  for (const b of d.bomCensus.byBoard) {
    for (const g of b.byValue) {
      const cls = d.priceClasses[g.priceClass];
      const unit: Range = cls ? { low: cls.low, high: cls.high } : { low: 0, high: 0 };
      const marketOnlyRefs = g.refs.filter((r) => only.some((o) => o.board === b.board && o.ref === r));
      let plan: CapPlan;
      if (b.board === 'FUNCTION' && g.refs.includes('C21')) plan = 'backup';
      else if (g.priceClass.startsWith('E')) plan = 'reservoir';
      else if (b.board === 'MAIN') plan = 'recommended';
      else plan = uf(g.value) >= 220 ? 'recommended' : 'rest';

      const flags: CapFlag[] = [];
      const notFitChecked = 'Pin count, pitch and head-room were not checked on the board drawings (research notes T22c, section 6).';
      if (plan === 'backup') {
        const note = prices.get('p-supercap')?.note;
        flags.push({ kind: 'fit', text: note ?? 'Check lead spacing and height before ordering.' });
      }
      if (plan === 'reservoir') {
        const tall = prices.get('p-27000u80-105')?.note;
        flags.push({
          kind: 'fit',
          text: `Reservoir height and snap-in pin layout are unverified. ${tall ?? ''} ${notFitChecked}`.replace(/\s+/g, ' ').trim(),
        });
      }
      if (b.board === 'MAIN' && g.priceClass.startsWith('D')) {
        const note = prices.get('p-4700u50-lgu')?.note;
        flags.push({
          kind: 'fit',
          text: `Snap-in pin layout is unverified. The priced replacement is 50 V, 22 × 47 mm, 10 mm spacing. ${note ?? ''} ${notFitChecked}`.replace(/\s+/g, ' ').trim(),
        });
      }
      if (b.board === 'MAIN' && g.priceClass.startsWith('B') && /100V$/.test(g.rating)) {
        flags.push({ kind: 'price', text: 'The 100 V small values were not priced individually; the price shown is the class range (research notes T22c, section 6).' });
      }
      if (marketOnlyRefs.length > 0) {
        flags.push({ kind: 'market', text: g.marketNote ?? `Fitted only on R and T units: ${marketOnlyRefs.join(', ')}.` });
      }
      out.push({ ...g, board: b.board, marketOnlyRefs, plan, unit, flags });
    }
  }
  return out;
}

export const sumQty = (gs: CapGroup[], rt: boolean) => gs.reduce((n, g) => n + fitted(g, rt), 0);

/* ------------------------------------------------------------------ plan model */

export type Difficulty = 'beginner' | 'intermediate' | 'advanced' | 'qualified person only';

/** True for work that mains or the amplifier rails make unsafe for anyone but a qualified person. */
export const isQualifiedOnly = (d: string | undefined) => /qualified/i.test(d ?? '');

export type BomInput = Omit<BomItem, 'added' | 'qty'> & { qty?: number };

export interface PartLine {
  key: string;
  label: string;
  detail?: string;
  qty: number;
  /** null = not priced in the research. */
  cost: Range | null;
  /** External price rows this figure comes from. */
  priceIds: string[];
  /** Set when cost = count × a price-class range. */
  derivedBasis?: string;
  caveat?: string;
  bom: BomInput[];
}

export interface ToolDef {
  id: string;
  name: string;
  why: string;
  priceIds: string[];
  /** Counted separately: it makes a job easier or safer but is not required. */
  optional?: boolean;
  note?: string;
}

export interface PlanTask {
  id: string;
  tier: TierId;
  conditional?: boolean;
  best?: boolean;
  title: string;
  /** Plain-language reason (beginner) and the terse version (technician). */
  plain: string;
  tech: string;
  impact: 'high' | 'medium' | 'low';
  difficulty: Difficulty;
  hours: Range | null;
  hoursNote: string;
  hoursKind: SrcKind;
  lines: PartLine[];
  tools: string[];
  optionalTools?: string[];
  chips: ChipSpec[];
  caution?: string;
  /** Where to read more inside the app. */
  more?: { label: string; to: string }[];
  /** A mains / stored-charge hazard: the UI shows the danger callout with this task. */
  mains?: boolean;
}

const sourceOf = (list: { url?: string }[] | undefined, i = 0) => list?.[i] as RawSource | undefined;

/** Skill level from the research's effort table, so 'qualified person only' is never softened to a default. */
function effortDifficulty(d: RefurbData, startsWith: string, fallback: Difficulty): Difficulty {
  const v = d.effort?.find((x) => x.task.startsWith(startsWith))?.difficulty?.trim().toLowerCase();
  return v === 'beginner' || v === 'intermediate' || v === 'advanced' || v === 'qualified person only' ? v : fallback;
}

function effortHours(d: RefurbData, startsWith: string): { range: Range | null; kind: SrcKind; note: string } {
  const e = d.effort?.find((x) => x.task.startsWith(startsWith));
  if (!e) return { range: null, kind: 'general', note: 'The research gives no time for this job.' };
  return { range: e.hours, kind: e.kind ?? 'general', note: `${e.task}${e.confidence ? `, ${e.confidence} confidence` : ''}${e.note ? `. ${e.note}` : ''}` };
}

export interface PlanModel {
  groups: CapGroup[];
  tasks: PlanTask[];
  tools: Map<string, ToolDef>;
  prices: Map<string, RawPrice>;
  /** Count the planner treats as fitted (359, or 361 on R/T units). */
  totalFitted: number;
  /** Electrolytics counted by our rule vs the researcher's tier total: any mismatch is shown as a check. */
  recommendedCount: number;
  recommendedExpected: number | null;
  rt: boolean;
}

export function buildPlan(d: RefurbData, rt: boolean): PlanModel {
  const prices = priceMap(d);
  const groups = capGroups(d);
  const price = (id: string) => prices.get(id)?.priceUSD;
  const range = (ids: string[]) => rangeOf(prices, ids);
  const byPlan = (p: CapPlan) => groups.filter((g) => g.plan === p);

  const bomFor = (gs: CapGroup[], taskId: string): BomInput[] =>
    gs
      .filter((g) => fitted(g, rt) > 0)
      .map((g) => {
        const refs = g.refs.filter((r) => rt || !g.marketOnlyRefs.includes(r));
        return {
          key: `refurbish:${g.board}:${g.value}:${g.rating}`,
          partNo: g.partNos && g.partNos.length > 0 ? g.partNos.join(' / ') : undefined,
          ref: refs.join(', '),
          board: g.board,
          desc: `C.EL ${g.value} ${g.rating}`,
          qty: fitted(g, rt),
          source: `refurbish:${taskId}`,
          note: 'Yamaha part number is the original. Buy a modern equivalent: same value, same or next-higher voltage, 105 °C, same can size and lead spacing.',
        };
      });

  /** One line per price class so the shopping list stays readable. */
  const capLines = (gs: CapGroup[], taskId: string, labelPrefix: string): PartLine[] => {
    const classes = new Map<string, CapGroup[]>();
    for (const g of gs) classes.set(g.priceClass, [...(classes.get(g.priceClass) ?? []), g]);
    return [...classes.entries()]
      .map(([cls, list]) => {
        const qty = sumQty(list, rt);
        const c = d.priceClasses[cls];
        if (!c || qty === 0) return null;
        const line: PartLine = {
          key: `${taskId}:${cls}`,
          label: `${labelPrefix}: ${c.what}`,
          qty,
          cost: { low: qty * c.low, high: qty * c.high },
          priceIds: (c.anchor ?? []).slice(0, 2),
          derivedBasis: `${qty} parts counted from the factory parts list × the price class “${c.what}” ($${n2(c.low)}–${n2(c.high)} each). ${c.basis ?? ''}`.trim(),
          bom: bomFor(list, taskId),
        };
        return line;
      })
      .filter((l): l is PartLine => l !== null);
  };

  const recGroups = byPlan('recommended');
  const restGroups = byPlan('rest');
  const resGroups = byPlan('reservoir');
  const c21Group = byPlan('backup')[0];
  const recQty = sumQty(recGroups, rt);
  const restQty = sumQty(restGroups, rt);
  const recTier = d.tiers.find((t) => t.id === 'recommended');
  const recExpectedRaw = (recTier as unknown as { parts?: { total?: number }[] } | undefined)?.parts?.find((p) => typeof p.total === 'number')?.total;
  const perCap = effortHours(d, 'Electrolytic replacement rate');

  const c21Price = price('p-supercap');
  const c21: PartLine = {
    key: 'c21',
    label: 'Memory back-up capacitor 0.047 F 5.5 V (FUNCTION C21)',
    detail: prices.get('p-supercap')?.partNo ? `Example: ${prices.get('p-supercap')?.partNo}` : undefined,
    qty: 1,
    cost: c21Price ? { low: c21Price.low, high: c21Price.high } : null,
    priceIds: ['p-supercap'],
    caveat: prices.get('p-supercap')?.note,
    bom: [
      {
        key: 'FUNCTION:C21',
        partNo: c21Group?.partNos?.[0] ?? 'VU545000',
        ref: 'C21',
        board: 'FUNCTION',
        desc: 'C.EL 47000µF 5.5V (0.047 F memory back-up)',
        qty: 1,
        source: 'refurbish:c21',
        note: `Example replacement: ${prices.get('p-supercap')?.partNo ?? 'Cornell Dubilier EDC473Z5R5V'} (price seen ${prices.get('p-supercap')?.accessed ?? 'on an unrecorded date'}). Check lead spacing and height first.`,
      },
    ],
  };
  const d5Ids = ['p-deoxit-d5-dk', 'p-deoxit-d5-ifixit'];
  const d5: PartLine = {
    key: 'deoxit-d5',
    label: 'Contact cleaner, DeoxIT D5 (5 oz spray)',
    qty: 1,
    cost: range(d5Ids),
    priceIds: d5Ids,
    bom: [{ key: 'refurbish:deoxit-d5', partNo: 'DeoxIT D5', desc: 'Contact cleaner, DeoxIT D5, 5 oz spray', qty: 1, source: 'refurbish:clean', note: 'For metal contacts only. Carbon pots need D100S or F5 (see the cleaning section).' }],
  };
  const ipa: PartLine = {
    key: 'ipa',
    label: '99.9 % isopropyl alcohol',
    detail: prices.get('p-ipa')?.note,
    qty: 1,
    cost: range(['p-ipa']),
    priceIds: ['p-ipa'],
    bom: [{ key: 'refurbish:ipa', partNo: '99.9 % isopropyl alcohol', desc: '99.9 % isopropyl alcohol, electronics grade', qty: 1, source: 'refurbish:clean' }],
  };

  const relayRows = (d.wearParts.relays?.rows ?? []).filter((r) => /^RY30\d$/.test(r.ref));
  const relayPrice = price('p-relay-g2r');
  const relays: PartLine = {
    key: 'relays',
    label: `Speaker relays RY301–RY304 (×${relayRows.length || 4})`,
    detail: 'Price-class example only (24 V DPDT PCB relay).',
    qty: relayRows.length || 4,
    cost: relayPrice ? scale({ low: relayPrice.low, high: relayPrice.high }, relayRows.length || 4) : null,
    priceIds: ['p-relay-g2r'],
    caveat: prices.get('p-relay-g2r')?.note,
    bom: relayRows.map((r) => ({
      key: `${r.board}:${r.ref}`,
      partNo: r.partNo,
      ref: r.ref,
      board: r.board,
      desc: `RELAY ${r.desc ?? ''}`.trim(),
      qty: 1,
      source: 'refurbish:relays',
      note: 'The priced relay is only a price-class example, not a verified drop-in. Read coil voltage, contact rating and pin layout from the old relay and the board first.',
    })),
  };
  const fanPrice = price('p-fan-60');
  const fanPart = d.wearParts.fan?.count?.match(/part printed (\S+)/)?.[1]?.replace(/,$/, '');
  const fan: PartLine = {
    key: 'fan',
    label: 'DC fan, 60 × 25 mm 24 V (candidate)',
    detail: 'Only if the original is confirmed 60 mm / 24 V.',
    qty: 1,
    cost: fanPrice ? { low: fanPrice.low, high: fanPrice.high } : null,
    priceIds: ['p-fan-60'],
    caveat: [d.wearParts.fan?.sizeInference?.text, prices.get('p-fan-60')?.note].filter(Boolean).join(' '),
    bom: [
      {
        key: 'MECHANICAL:fan',
        partNo: fanPart ?? 'V2063800',
        ref: '18',
        board: 'MECHANICAL',
        desc: 'DC FAN MOTOR DC MMS-06D24DU-ROE (exploded-view ref 18)',
        qty: 1,
        source: 'refurbish:fan',
        note: 'Printed part number may read VZ063800. Size (60 mm?) and voltage (24 V?) are inferred from the type code, not confirmed. Measure the frame and read the label before buying.',
      },
    ],
  };

  const reservoirQty = sumQty(resGroups, rt);
  const reservoirClass = resGroups[0] ? d.priceClasses[resGroups[0].priceClass] : undefined;
  const reservoirs: PartLine[] =
    reservoirClass && reservoirQty > 0
      ? [
          {
            key: 'reservoirs',
            label: `Main reservoir capacitors 27,000 µF 80 V snap-in (MAIN C111, C112) ×${reservoirQty}`,
            detail: 'Replace only on evidence: bulging, leaking, running warm, or measuring low.',
            qty: reservoirQty,
            cost: { low: reservoirQty * reservoirClass.low, high: reservoirQty * reservoirClass.high },
            priceIds: reservoirClass.anchor ?? [],
            derivedBasis: `${reservoirQty} reservoirs × the price class “${reservoirClass.what}” ($${n2(reservoirClass.low)}–${n2(reservoirClass.high)} each). ${reservoirClass.basis ?? ''}`.trim(),
            caveat: groups.find((g) => g.plan === 'reservoir')?.flags[0]?.text,
            bom: bomFor(resGroups, 'reservoirs'),
          },
        ]
      : [];

  const ry101 = d.wearParts.relays?.rows?.filter((r) => r.ref === 'RY101') ?? [];
  const idle = d.idlingCurrent;
  const power = sourceOf(d.practices?.find((p) => p.id === 'dim-bulb-tester')?.sources, 0);
  const c21Src = d.capacitorGuide?.find((c) => c.use.startsWith('memory back-up'))?.sources?.[0];
  const cleanPractice = d.practices?.find((p) => p.id === 'clean-pots-switches');
  const chemi = d.agingMechanisms?.find((a) => a.id === 'electrolytic-drying')?.sources?.[0];

  const tasks: PlanTask[] = [
    {
      id: 'powerup',
      tier: 'essential',
      title: 'Bring it up safely after storage',
      plain: 'An old light bulb wired in series with the mains lead (a “dim-bulb tester”) limits the current. If something inside is shorted the bulb glows bright instead of parts burning. Look inside first, then switch on gently.',
      tech: 'Incandescent lamp in series with line, 60–100 W first, then 150–200 W. Unit rated 500 W (spec p.5). Look for bulged caps, check fuses, then measure DC offset before any speaker is connected.',
      impact: 'high',
      difficulty: effortDifficulty(d, 'Dim-bulb tester build', 'beginner'),
      ...(() => {
        const h = effortHours(d, 'Dim-bulb tester build');
        return { hours: h.range, hoursNote: h.note, hoursKind: h.kind };
      })(),
      lines: [],
      tools: ['multimeter', 'dimbulb'],
      chips: power ? [chipFromSource(power, 'high')] : [{ kind: 'general', confidence: 'high', basis: 'General bench practice for a unit that has been stored; not from the Yamaha manual.' }],
      more: [{ label: 'Steps in order', to: '#order' }],
      mains: true,
    },
    {
      id: 'access',
      tier: 'essential',
      title: 'Open it up and reach the FUNCTION and DSP (3) boards',
      plain: 'The two cheap repairs below are on boards behind the front panel. Take the bottom and side panels off first, then the front.',
      tech: 'Bottom panel off before the front panel; side panel hooks the front. One front-panel screw is not in the service manual; one behind the front enters the DSP (3) board. Do not unplug the far end of the FUNCTION ribbon cable that is hard to refit.',
      impact: 'medium',
      difficulty: 'intermediate',
      ...(() => {
        const h = effortHours(d, 'Disassembly');
        return { hours: h.range, hoursNote: h.note, hoursKind: h.kind };
      })(),
      lines: [],
      tools: ['hand'],
      chips: [{ kind: 'external', url: 'https://www.youtube.com/watch?v=i4gIRO4OwXs&t=38s', sourceTitle: 'Bughunter: disassembly chapters', confidence: 'low', basis: 'First-hand repair video on a DSP-A1; the real time is longer than the video chapter.' }],
      more: [{ label: 'Disassembly procedures', to: '/disassembly' }],
    },
    {
      id: 'c21',
      tier: 'essential',
      best: true,
      title: 'Replace the memory back-up capacitor C21 and clean around IC5',
      plain: 'C21 keeps your settings while the amplifier is unplugged. When it ages it can leak onto the chip next to it (IC5). On one DSP-A1 that killed the main left and right channels and the second display line. The part costs a few dollars; the damaged chip is hard to find.',
      tech: 'FUNCTION C21 47000 µF 5.5 V (VU545000), the CPU memory back-up. Leaked electrolyte corrodes IC5 (LC78213, analog function switch), which shares the serial bus with the display driver. Remove, clean with IPA ≥ 99 %, inspect IC5 pins, fit the new part with the right polarity.',
      impact: 'high',
      difficulty: 'beginner',
      ...(() => {
        const h = effortHours(d, 'C21 replacement');
        return { hours: h.range, hoursNote: h.note, hoursKind: h.kind };
      })(),
      lines: [c21, ipa],
      tools: ['iron', 'braid', 'hand'],
      chips: [
        ...(c21Src ? [chipFromSource(c21Src, 'medium')] : []),
        { kind: 'derived', basis: 'Owner fault reports and the Bughunter video both describe this leak. See “Why this matters”.', confidence: 'high' },
      ],
      more: [{ label: 'Evidence', to: '#why' }],
    },
    {
      id: 'display',
      tier: 'essential',
      title: 'Re-solder the display pins on the DSP (3) board',
      plain: 'Years of warming and cooling crack the solder where the display tube plugs into its board, so the display flickers or loses characters. Re-melting those joints costs only solder.',
      tech: 'Both rows of V901 pins on DSP (3), 138 joints. Fine iron, a little fresh solder, no bridges. If it still fails, check the ribbon and the two push-in connectors to the display board.',
      impact: 'high',
      difficulty: 'intermediate',
      ...(() => {
        const h = effortHours(d, 'Re-solder 138');
        return { hours: h.range, hoursNote: h.note, hoursKind: h.kind };
      })(),
      lines: [],
      tools: ['iron', 'braid'],
      chips: [{ kind: 'derived', basis: 'Six or more independent owner reports (2005–2023) plus the Bughunter video. Solder is not priced.', confidence: 'high' }],
      more: [{ label: 'Evidence', to: '#why' }],
    },
    {
      id: 'clean',
      tier: 'essential',
      title: 'Clean switches, jacks, pots and connectors',
      plain: 'Dirty contacts cause dropouts and crackle that look like bigger faults. Cleaning almost costs nothing, so it comes before any part is replaced. The tone pots need a different product from the switches: see the warning in “Cleaning”.',
      tech: 'D5 on metal contacts (switches, encoder, rear jacks, speaker terminals). D100S or F5 on carbon pots VR801–VR803. IPA for residue. Reseat board-to-board connectors one at a time. Never spray trimmers, sealed relays, the display or the fan.',
      impact: 'high',
      difficulty: 'beginner',
      ...(() => {
        const h = effortHours(d, 'Cleaning controls');
        return { hours: h.range, hoursNote: h.note, hoursKind: h.kind };
      })(),
      lines: [d5, ipa],
      tools: ['hand'],
      chips: (cleanPractice?.sources ?? []).slice(0, 2).map((s) => chipFromSource(s, 'high')),
      caution: 'Carbon pots: do not use D5. See the cleaning section.',
      more: [{ label: 'Cleaning guide', to: '#cleaning' }],
    },
    {
      id: 'check',
      tier: 'essential',
      title: 'Check the fan, the fuses and the fusible resistors',
      plain: 'Spin the fan by hand to see it moves freely. Check the fuses are the rating printed for your market. Fusible resistors are built to open when overloaded; a meter shows if one has.',
      tech: 'Fan frame/voltage unconfirmed (type MMS-06D24DU, reads like 60 mm / 24 V). MAIN F101/F102: R/T/A/B/G T4.0AL250 (time-delay, low breaking, per the MAIN schematic market table; parts list VT943100 vs schematic code KB00079, confirm with Yamaha); U/C 4 A 125 V (VU079100; the list misprints “4A 125A”). 36 R.FUS: meter with power off; replace only with the same R.FUS type.',
      impact: 'medium',
      difficulty: 'beginner',
      hours: null,
      hoursNote: 'The research gives no time for this check.',
      hoursKind: 'general',
      lines: [],
      tools: ['multimeter'],
      chips: [{ kind: 'derived', basis: 'Counts and ratings from the factory parts list; the check itself is general practice.', confidence: 'medium' }],
      more: [{ label: 'Parts that wear', to: '#wear' }],
    },
    {
      id: 'caps-rec',
      tier: 'recommended',
      title: `Replace the ${recQty} electrolytic capacitors where heat and ripple are`,
      plain: 'Electrolytic capacitors slowly dry out, and heat speeds it up. The MAIN board carries the power amplifiers, so every electrolytic on it (except the two big reservoirs) is on this list, plus the supply-size ones on the other four boards.',
      tech: `MAIN all electrolytics except C111/C112; ≥ 220 µF on FUNCTION, DSP, VIDEO and TONE CONTROL. ${recQty} parts, fitted in all markets. 105 °C low-impedance radial of the same value, same or next-higher voltage, same can size and lead spacing.`,
      impact: 'medium',
      difficulty: 'intermediate',
      hours: perCap.range ? scale(perCap.range, recQty) : null,
      hoursNote: `${recQty} parts × ${perCap.range ? `${hoursRange(perCap.range)} each` : 'no rate'} (${perCap.note}). Board removal is not included.`,
      hoursKind: 'derived',
      lines: capLines(recGroups, 'caps-rec', 'Electrolytics'),
      tools: ['iron', 'braid', 'pump'],
      optionalTools: ['esr'],
      chips: [...(chemi ? [chipFromSource(chemi, 'high')] : []), { kind: 'derived', basis: d.bomCensus.basis ?? 'Counted from the parts lists', confidence: 'high' }],
      more: [{ label: 'Capacitor list per board', to: '#capacitors' }],
    },
    {
      id: 'relays',
      tier: 'recommended',
      conditional: true,
      title: 'Replace the four speaker relays only if cleaning does not cure dropouts',
      plain: 'The relays that connect your speakers can get dirty or pitted contacts. Try a clean first. The replacement shown is only a price example: no data sheet for the original was found, so it is not a verified fit.',
      tech: 'MAIN RY301, RY302, RY304 DH24D2-OT/M (KC002020); RY303 DH24D2-OT/M2 (VK438300), difference unexplained. Sealed relays: do not spray. Pitted contacts mean replacement.',
      impact: 'low',
      difficulty: 'intermediate',
      hours: null,
      hoursNote: 'The research gives no time for this job.',
      hoursKind: 'general',
      lines: [relays],
      tools: ['iron', 'pump'],
      chips: [{ kind: 'general', confidence: 'medium', basis: 'Forum consensus: clean or exercise first, replace if pitted. No data sheet for DH24D2-OT/M was found.' }],
      caution: 'Not a verified drop-in. Read the old relay and the board first.',
    },
    {
      id: 'fan',
      tier: 'recommended',
      conditional: true,
      title: 'Replace the fan if it is noisy or slow',
      plain: 'If the fan stops, the amplifier runs hotter. Check size and voltage on the old fan before buying: the type code only suggests 60 mm and 24 V.',
      tech: 'Exploded-view ref 18, printed V2063800 (may read VZ063800), DC MMS-06D24DU-ROE. Control voltage not checked; the new fan must start at the reduced voltage the control circuit gives when cool.',
      impact: 'low',
      difficulty: 'beginner',
      hours: null,
      hoursNote: 'The research gives no time for this job.',
      hoursKind: 'general',
      lines: [fan],
      tools: ['hand'],
      chips: [{ kind: 'derived', basis: d.wearParts.fan?.sizeInference?.basis ?? 'Type-code pattern', confidence: d.wearParts.fan?.sizeInference?.confidence ?? 'low' }],
      caution: 'Size and voltage unconfirmed.',
    },
    {
      id: 'caps-rest',
      tier: 'full',
      title: `Replace the other ${restQty} small electrolytics`,
      plain: 'Everything left: small coupling and decoupling capacitors that see little heat. The research would not do this by default. It makes sense if the unit shows hum, noise or measured high resistance, or if you want one long session instead of opening it again.',
      tech: `All remaining electrolytics except C21 and the reservoirs: ${restQty} parts (FUNCTION, DSP, VIDEO, TONE CONTROL). About 720 joints in total across five boards for a full recap. Afterwards, bring it up once through a current limiter (a dim-bulb tester; a variac only with its own current limit or together with the lamp), then do the normal-voltage checks.`,
      impact: 'low',
      difficulty: 'advanced',
      hours: perCap.range ? scale(perCap.range, restQty) : null,
      hoursNote: `${restQty} parts × ${perCap.range ? `${hoursRange(perCap.range)} each` : 'no rate'} (${perCap.note}).`,
      hoursKind: 'derived',
      lines: capLines(restGroups, 'caps-rest', 'Electrolytics'),
      tools: ['iron', 'braid', 'pump', 'dimbulb'],
      optionalTools: ['variac', 'esr', 'solderstation', 'scope'],
      chips: [{ kind: 'derived', basis: d.bomCensus.basis ?? 'Counted from the parts lists', confidence: 'high' }],
      more: [{ label: 'Capacitor list per board', to: '#capacitors' }],
    },
    {
      id: 'reservoirs',
      tier: 'full',
      title: 'Replace the two 27,000 µF reservoir capacitors (only on evidence)',
      plain: 'These two big cans store the power for the amplifier. They usually survive and cost the most. Replace them if they bulge, leak, run warm or measure low.',
      tech: 'MAIN C111, C112 27000 µF 71 V. 80 V snap-in of the same diameter (50 mm) and pin pattern. The 105 °C option is 107 mm tall: check head-room. Discharge through a resistor before touching the power board.',
      impact: 'low',
      difficulty: 'advanced',
      hours: perCap.range ? scale(perCap.range, reservoirQty) : null,
      hoursNote: `${reservoirQty} parts × ${perCap.range ? hoursRange(perCap.range) : 'no rate'} each.`,
      hoursKind: 'derived',
      lines: reservoirs,
      tools: ['iron', 'pump', 'dimbulb'],
      optionalTools: ['variac'],
      chips: (d.capacitorGuide?.find((c) => c.use.startsWith('main reservoir'))?.sources ?? []).slice(0, 1).map((s) => chipFromSource(s, 'medium')),
      caution: 'Height and pin layout unverified.',
      mains: true,
    },
    {
      id: 'ry101',
      tier: 'full',
      conditional: true,
      title: 'Power relay RY101 (market-specific type, not priced)',
      plain: 'The relay that switches the power transformer. Its type depends on your market. The research did not price it, so no figure is shown.',
      tech: ry101.length ? ry101.map((r) => `${r.desc ?? ''} (${r.partNo ?? ''}) for ${r.markets ?? ''}`).join('; ') + '. Safety-marked.' : 'VIDEO RY101.',
      impact: 'low',
      difficulty: 'intermediate',
      hours: null,
      hoursNote: 'The research gives no time for this job.',
      hoursKind: 'general',
      lines: [],
      tools: ['iron', 'pump'],
      chips: [{ kind: 'derived', basis: 'Types and part numbers from the factory parts list.', confidence: 'high' }],
      caution: 'Not priced.',
      mains: true,
    },
    {
      id: 'idle',
      tier: 'essential',
      title: 'Re-set the idling current on all seven channels (do this last)',
      plain: 'Each power amplifier needs a small standing current to sound clean without running hot. After any work near the power amplifiers, check it and turn the little trimmers until the meter reads between 2.5 and 6 millivolts.',
      tech: `${idle?.target ?? '2.5–6 mV DC across the test resistor'}. Safe order: discharge, clip the meter on with the power off, watch at switch-on, stop on 0 mV or a fast rise, then warm up 10 minutes and adjust. MAIN VR301–VR305, VIDEO VR301/VR302 (the same names on two boards are different channels).`.trim(),
      impact: 'high',
      difficulty: effortDifficulty(d, 'Idling current', 'beginner'),
      ...(() => {
        const h = effortHours(d, 'Idling current');
        return { hours: h.range, hoursNote: h.note, hoursKind: h.kind };
      })(),
      lines: [],
      tools: ['multimeter', 'hand'],
      chips: idle?.src ? [{ kind: 'manual', src: { pdfPage: idle.src.pdfPage, manualPage: idle.src.manualPage } }] : [],
      more: [{ label: 'Adjustments page', to: '/adjustments' }],
      mains: true,
    },
  ];

  const toolList: ToolDef[] = [
    { id: 'multimeter', name: 'Multimeter with a 200 mV DC range', why: 'Idling current, DC offset, fuses, fusible resistors, discharge check.', priceIds: ['p-ut33b'], note: 'Any meter with a 200 mV DC range (0.1 mV resolution) will do.' },
    { id: 'dimbulb', name: 'Dim-bulb tester (home-built)', why: 'Safe first power-up.', priceIds: [], note: 'Hardware-store parts: not priced in the research.' },
    { id: 'hand', name: 'Screwdrivers, insulated trimmer tool, cotton buds, soft brush', why: 'Disassembly, trimmer adjustment, cleaning.', priceIds: [], note: 'Not priced in the research.' },
    { id: 'iron', name: 'Temperature-controlled soldering iron', why: 'C21, display pins, capacitor swaps.', priceIds: ['p-pinecil', 'p-hakko'], note: 'The low end is a USB-C iron whose power supply is not included in that price.' },
    { id: 'braid', name: 'Desoldering braid', why: 'Clearing through-holes without lifting pads.', priceIds: ['p-braid'] },
    { id: 'pump', name: 'Desoldering pump', why: 'Clearing through-holes on the many capacitor joints.', priceIds: ['p-pump'] },
    { id: 'esr', name: 'In-circuit ESR meter', why: 'Test first, then replace only what measures badly.', priceIds: ['p-esr70'], optional: true },
    { id: 'variac', name: 'Variac (variable autotransformer)', why: 'Optional slow bring-up after a recap or reservoir change, only together with the dim-bulb tester or its own current limit: a plain variac does not limit fault current.', priceIds: ['p-variac', 'p-variac-staco'], optional: true, note: 'The research tier list names it for the full recap. A 3 A hobby unit is enough for idle bring-up only.' },
    { id: 'solderstation', name: 'Desoldering station (vacuum gun)', why: 'Saves time on a full recap.', priceIds: [], optional: true, note: 'Not priced in the research.' },
    { id: 'scope', name: 'Oscilloscope, signal generator and 8 Ω dummy loads', why: 'Check for oscillation and clipping after power-amp work.', priceIds: [], optional: true, note: 'Not priced in the research.' },
  ];

  return {
    groups,
    tasks,
    tools: new Map(toolList.map((t) => [t.id, t])),
    prices,
    totalFitted: groups.reduce((n, g) => n + fitted(g, rt), 0),
    recommendedCount: recQty,
    recommendedExpected: typeof recExpectedRaw === 'number' ? recExpectedRaw : null,
    rt,
  };
}

/* ------------------------------------------------------------------ presets and totals */

export function presetIds(model: PlanModel, tier: TierId): string[] {
  const rank = TIER_ORDER.indexOf(tier);
  return model.tasks
    .filter((t) => {
      const r = TIER_ORDER.indexOf(t.tier);
      if (t.conditional) return tier === 'full';
      return r <= rank;
    })
    .map((t) => t.id);
}

export function activeTier(model: PlanModel, selected: string[]): TierId | 'custom' {
  const set = new Set(selected);
  for (const t of TIER_ORDER) {
    const p = presetIds(model, t);
    if (p.length === set.size && p.every((id) => set.has(id))) return t;
  }
  return 'custom';
}

export interface ToolRow {
  tool: ToolDef;
  cost: Range | null;
  owned: boolean;
  needed: boolean;
}

export interface PlanTotals {
  tasks: PlanTask[];
  lines: PartLine[];
  parts: Range;
  unpriced: PartLine[];
  hours: Range;
  noHours: PlanTask[];
  toolRows: ToolRow[];
  toolsCost: Range;
  optionalToolsCost: Range;
  unpricedTools: ToolRow[];
}

export function totalsFor(model: PlanModel, selected: string[], owned: Record<string, boolean>): PlanTotals {
  const set = new Set(selected);
  const tasks = model.tasks.filter((t) => set.has(t.id));
  const seen = new Map<string, PartLine>();
  for (const t of tasks) for (const l of t.lines) if (!seen.has(l.key)) seen.set(l.key, l);
  const lines = [...seen.values()];
  let parts = zero();
  const unpriced: PartLine[] = [];
  for (const l of lines) {
    if (l.cost) parts = addRange(parts, l.cost);
    else unpriced.push(l);
  }
  let hours = zero();
  const noHours: PlanTask[] = [];
  for (const t of tasks) {
    if (t.hours) hours = addRange(hours, t.hours);
    else noHours.push(t);
  }
  const needed = new Map<string, boolean>(); // id -> optional?
  for (const t of tasks) {
    for (const id of t.tools) needed.set(id, false);
  }
  for (const t of tasks) {
    for (const id of t.optionalTools ?? []) if (!needed.has(id)) needed.set(id, true);
  }
  const toolRows: ToolRow[] = [];
  for (const [id, optional] of needed) {
    const tool = model.tools.get(id);
    if (!tool) continue;
    toolRows.push({ tool: { ...tool, optional: optional || tool.optional }, cost: rangeOf(model.prices, tool.priceIds), owned: Boolean(owned[id]), needed: true });
  }
  let toolsCost = zero();
  let optionalToolsCost = zero();
  const unpricedTools: ToolRow[] = [];
  for (const r of toolRows) {
    if (r.owned) continue;
    if (!r.cost) {
      unpricedTools.push(r);
      continue;
    }
    if (r.tool.optional) optionalToolsCost = addRange(optionalToolsCost, r.cost);
    else toolsCost = addRange(toolsCost, r.cost);
  }
  return { tasks, lines, parts, unpriced, hours, noHours, toolRows, toolsCost, optionalToolsCost, unpricedTools };
}

/** Plain-text summary of a plan (for the case file and the CSV export header). */
export function planSummary(model: PlanModel, selected: string[], owned: Record<string, boolean>, searchedOn: string | undefined, label: string): string {
  const t = totalsFor(model, selected, owned);
  const lines = [
    `Refurbish plan: ${label}`,
    `Tasks (${t.tasks.length}): ${t.tasks.map((x, i) => `${i + 1}. ${x.title}`).join(' | ')}`,
    `Parts: about ${usdRange(t.parts)} (${t.lines.length} lines${t.unpriced.length ? `, ${t.unpriced.length} not priced` : ''}). Prices are USD snapshots from US retailers, accessed ${searchedOn ?? 'on an unrecorded date'}, shipping excluded; they change.`,
    `Time: about ${hoursRange(t.hours)} from per-task estimates${t.noHours.length ? ` (${t.noHours.length} task${t.noHours.length === 1 ? '' : 's'} with no estimate)` : ''}; low-confidence general estimates.`,
    `Tools still to buy: ${t.toolRows.filter((r) => !r.owned).map((r) => `${r.tool.name}${r.tool.optional ? ' (optional)' : ''}`).join('; ') || 'none'}.`,
  ];
  return lines.join('\n');
}

export type { WearRow };
