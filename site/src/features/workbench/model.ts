import { judge, type CaseFile, type Expected, type Measurement, type Pinned } from '../../lib/case.ts';
import { links } from '../../lib/links.ts';
import { marketName } from '../../lib/markets.ts';
import { uid } from '../../lib/persist.ts';
import type { Src } from '../../lib/types.ts';

export interface CaseDetails extends CaseFile {
  purchaseHistory?: string;
  repairHistory?: string;
}

export interface Target {
  node: string;
  label: string;
  unit: string;
  expected?: Expected;
  src?: Src;
  url?: string;
  check?: string;
  rangeUnverified?: boolean;
  aliases?: string[];
}

export const mainSymptom = 'Main left and right silent';
export const mainInObservation = 'Both main channels play through MAIN IN.';
export const mainInFailed = 'One or both main channels are silent through MAIN IN.';

export function expectedText(e?: Expected): string {
  if (!e) return 'Expected value not yet transcribed';
  if (e.min != null && e.max != null) return `${e.min}–${e.max} ${e.unit}`;
  if (e.min != null) return `≥ ${e.min} ${e.unit}`;
  if (e.max != null) return `≤ ${e.max} ${e.unit}`;
  if (e.nominal != null) {
    const tolerance = e.tol != null ? ` ± ${e.tol} ${e.unit}` : e.tolPct != null ? ` ± ${e.tolPct}%` : '';
    return `${e.nominal} ${e.unit}${tolerance}`;
  }
  return e.text ?? 'Expected value not yet transcribed';
}

export function measuredText(m: Measurement): string {
  return m.value == null ? m.valueText || 'No reading' : [m.value, m.unit].filter((x) => x !== '').join(' ');
}

export function result(m?: Measurement, e = m?.expected, unverified = false) {
  if (!m) return 'Not measured';
  if (!e || unverified) return 'Unrated';
  if (m.value != null) {
    if (m.unit.toLowerCase() !== e.unit.toLowerCase()) return 'Different units';
    const status = judge(m.value, e);
    if (status === 'unknown') return e.nominal == null ? 'Unrated' : 'No tolerance given';
    return { ok: 'In range', low: 'Below range', high: 'Above range' }[status];
  }
  if (!m.valueText || !e.text) return 'Unrated';
  const state = (text: string) => ({ 'h': 'high', 'l': 'low' })[text] ?? text;
  const expected = state(e.text.trim().toLowerCase());
  const recorded = state(m.valueText.trim().toLowerCase());
  if (expected === recorded) return 'Matches';
  if (['high', 'low'].includes(expected) && ['high', 'low'].includes(recorded)) return 'Differs';
  return 'Unrated';
}

export function flags(note?: string, ...values: unknown[]) {
  const descriptions = values.filter((value): value is string => typeof value === 'string' && !!value.trim());
  return note || descriptions.join(' ') || (values.some(Boolean) ? 'The transcription is flagged for checking against the original.' : undefined);
}

export function safeLink(path?: string) {
  if (!path?.startsWith('/') || /[\\\u0000-\u0020]/.test(path)) return undefined;
  return path.startsWith('//') ? undefined : path;
}

export function pinIdentity(item: Pick<Pinned, 'url' | 'key'> | Pick<Measurement, 'url' | 'node'>) {
  const urlMatch = item.url?.match(/^\/ics\/([\w-]+)(?:\?[^#]*)?#pin-(\d+)$/);
  const key = 'key' in item ? item.key : item.node;
  const keyMatch = key.match(/^ic:([\w-]+):(?:pin-)?(\d+)$/i);
  const match = urlMatch ?? keyMatch;
  return match ? { id: match[1]!, pin: Number(match[2]), node: `ic:${match[1]}:${Number(match[2])}` } : undefined;
}

export function matches(target: Target, m: Measurement) {
  if (target.node === m.node || target.node === pinIdentity(m)?.node) return true;
  return m.unit.toLowerCase() === target.unit.toLowerCase() && !!target.aliases?.includes(m.node);
}

export function latest(target: Target, measurements: Measurement[]) {
  return measurements.findLast((m) => matches(target, m));
}

export function suggestion(c: CaseFile, readings: { target: Target; measurement?: Measurement }[]) {
  const mainIn = c.log.findLast(({ text }) => text === mainInObservation || text === mainInFailed);
  if (c.symptoms.some((symptom) => symptom.toLowerCase() === mainSymptom.toLowerCase()) && mainIn?.text === mainInObservation) {
    return {
      text: 'Both main channels play through MAIN IN. Look earlier in the signal path, starting with the PRE OUT / MAIN IN jumpers and then the circuits shared by both channels.',
      basis: 'Your symptom and MAIN IN result, together with the block diagram showing MAIN IN feeding the main power amplifiers.',
      src: { pdfPage: 41, bbox: [2180, 455, 380, 460] } satisfies Src,
      to: links.signalFlow({ stage: 'power-amp' }),
      action: 'Follow the main signal path',
    };
  }
  const outlier = readings.find(({ measurement, target }) =>
    ['Above range', 'Below range'].includes(result(measurement, target.expected ?? measurement?.expected, target.rangeUnverified)),
  );
  if (outlier) {
    const { target } = outlier;
    return {
      text: `${target.label} is outside its recorded range. Review the measurement conditions and test point against the manual before deciding what to change.`,
      basis: 'The latest reading compared with the limits for this test point.',
      src: target.src,
      to: safeLink(target.url) ?? links.safety(),
      action: 'Review the reference',
    };
  }
  // Otherwise point back to the guide or wizard run the reader left part-way through, newest first.
  const open = journeyList(c).find((j) => !j.finished && safeLink(j.url) && (j.kind === 'guide' || j.kind === 'wizard'));
  if (open) {
    const guide = open.kind === 'guide';
    return {
      text: guide
        ? `Carry on with the repair guide “${open.title ?? 'repair guide'}”: ${journeyProgressText(open)}.`
        : `Finish the diagnosis wizard for “${open.title ?? 'your symptom'}”: ${journeyProgressText(open)}.`,
      basis: 'Your saved progress in this case.',
      src: undefined,
      to: safeLink(open.url)!,
      action: guide ? 'Continue the guide' : 'Resume the wizard',
    };
  }
  return undefined;
}

/** Guide and wizard runs saved in the case, most recently updated first. */
export function journeyList(c: CaseFile) {
  return Object.values(c.journeys ?? {}).sort((a, b) => Date.parse(b.updated) - Date.parse(a.updated));
}

export function journeyProgressText(j: NonNullable<CaseFile['journeys']>[string]): string {
  const done = Object.keys(j.done ?? {}).length;
  const stuck = Object.keys(j.stuck ?? {}).length;
  const parts: string[] = [];
  if (j.kind === 'wizard') {
    const n = j.answers?.length ?? 0;
    parts.push(j.finished ? `finished after ${n} answer${n === 1 ? '' : 's'}` : `${n} answer${n === 1 ? '' : 's'} so far`);
  } else {
    parts.push(j.total ? `${done} of ${j.total} steps done` : `${done} step${done === 1 ? '' : 's'} done`);
    if (j.finished) parts.push('finished');
  }
  if (stuck) parts.push(`stuck on ${stuck} step${stuck === 1 ? '' : 's'}`);
  return parts.join(', ');
}

export const dateLabel = (iso: string) => new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' });

export function timeline(c: CaseFile) {
  return [
    ...c.log.map((entry) => ({ ...entry, type: 'note' as const })),
    ...c.measurements.map((entry) => ({ ...entry, type: 'measurement' as const })),
  ].sort((a, b) => Date.parse(b.at) - Date.parse(a.at));
}

function required(ok: unknown, message: string): asserts ok {
  if (!ok) throw new Error(message);
}

const record = (x: unknown): x is Record<string, unknown> => !!x && typeof x === 'object' && !Array.isArray(x);
const string = (x: unknown): x is string => typeof x === 'string';
const number = (x: unknown): x is number => typeof x === 'number' && Number.isFinite(x);
const time = (x: unknown): x is string => string(x) && Number.isFinite(Date.parse(x));
const optionalText = (x: unknown) => x === undefined || string(x);
const pdfPage = (x: unknown) => number(x) && Number.isInteger(x) && x >= 2 && x <= 91;
const coordinates = (x: unknown, n: number) => Array.isArray(x) && x.length === n && x.every(number);
const hasSource = (x: unknown) => Array.isArray(x)
  ? (x.length === 1 || coordinates(x, 5)) && pdfPage(x[0])
  : record(x) && pdfPage(x.pdfPage) && (x.bbox === undefined || coordinates(x.bbox, 4)) &&
    (x.at === undefined || coordinates(x.at, 2)) &&
    (x.manualPage == null || string(x.manualPage) || number(x.manualPage));

function validExpected(e: unknown) {
  return record(e) && string(e.unit) && optionalText(e.text) &&
    ['nominal', 'min', 'max', 'tol', 'tolPct'].every((key) => e[key] === undefined || number(e[key])) &&
    (!number(e.min) || !number(e.max) || e.min <= e.max) &&
    (!number(e.tol) || e.tol >= 0) && (!number(e.tolPct) || e.tolPct >= 0);
}

/** Accept case files made by the shared store or exported by this page. */
export function parseCase(text: string, existing: Record<string, CaseFile>): CaseDetails {
  let c: unknown;
  try {
    c = JSON.parse(text);
  } catch {
    throw new Error('This file is not valid JSON.');
  }
  required(record(c) && string(c.id) && string(c.title) && c.title.trim() && time(c.created) && time(c.updated),
    'This file is missing a case name, identifier or date.');
  required(record(c.unit) && ['finish', 'serial', 'firmwareMain', 'firmwareSub'].every((key) =>
    optionalText((c.unit as Record<string, unknown>)[key])) &&
    (c.unit.market == null || (string(c.unit.market) && /^[UCRTABGJ]$/.test(c.unit.market))),
  'The unit details have an invalid format.');
  required(optionalText(c.purchaseHistory) && optionalText(c.repairHistory), 'The case history has an invalid format.');
  required(Array.isArray(c.symptoms) && c.symptoms.every(string), 'The symptom list has an invalid format.');
  const entries = (x: unknown, check: (row: Record<string, unknown>) => boolean) =>
    Array.isArray(x) && x.every((row) => record(row) && string(row.id) && time(row.at) && check(row)) &&
    new Set(x.map((row) => row.id)).size === x.length;
  required(entries(c.log, (row) => string(row.text)), 'The timeline has an invalid entry.');
  required(entries(c.pins, (row) => ['part', 'region', 'page', 'step', 'note', 'other'].includes(String(row.kind)) &&
    string(row.key) && string(row.label) && optionalText(row.note) && optionalText(row.url)), 'The case has an invalid pin.');
  required(entries(c.measurements, (row) => string(row.node) && string(row.label) && string(row.unit) &&
    (row.value === null || number(row.value)) && optionalText(row.valueText) && optionalText(row.note) && optionalText(row.url) &&
    ['ok', 'low', 'high', 'unknown'].includes(String(row.status)) &&
    (row.expected === undefined || validExpected(row.expected)) && (row.src === undefined || hasSource(row.src))),
  'The case has an invalid measurement.');
  const file = c as unknown as CaseDetails;
  return {
    id: /^[\w-]+$/.test(file.id) && !Object.hasOwn(existing, file.id) && !(file.id in Object.prototype) ? file.id : uid(),
    title: file.title.trim(),
    created: file.created,
    updated: file.updated,
    unit: file.unit,
    symptoms: [...new Set(file.symptoms)],
    purchaseHistory: file.purchaseHistory,
    repairHistory: file.repairHistory,
    log: file.log,
    pins: file.pins.map((p) => ({ ...p, url: safeLink(p.url) })),
    measurements: file.measurements.map((m) => ({ ...m, url: safeLink(m.url) })),
  };
}

export function unitFields(c: CaseDetails) {
  return [
    ['Market', c.unit.market ? `${c.unit.market} · ${marketName(c.unit.market)}` : 'Unrecorded'],
    ['Serial', c.unit.serial || 'Unrecorded'],
    ['Finish', c.unit.finish || 'Unrecorded'],
    ['Main firmware (M:)', c.unit.firmwareMain || 'Unrecorded'],
    ['Sub firmware (S:)', c.unit.firmwareSub || 'Unrecorded'],
  ] as const;
}
