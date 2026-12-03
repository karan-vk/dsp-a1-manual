import type { Confidence, PartRow, Provenanced } from '../../lib/types.ts';

export interface ChipResistor extends Provenanced {
  partNo: string;
  type?: string;
  value: string;
  ohms: number;
  rating?: string;
}

export interface CarbonResistor extends Provenanced {
  value: string;
  ohms: number;
  partNo_quarterW?: string;
  partNo_sixthW?: string | null;
  partNo_quarterW_compact?: string;
  partNo_sixthW_compact?: string | null;
  sixthW_printed?: string;
}

export interface Abbreviation extends Provenanced {
  abbr: string;
  meaning: string;
  explain?: string;
  explainConfidence?: Confidence;
}

export interface PartsExtra {
  rows?: PartRow[];
  chipResistors?: { rows?: ChipResistor[] };
  carbonResistors?: { rows?: CarbonResistor[]; partNoPattern?: { text?: string } };
  abbreviations?: Abbreviation[];
  crossRefs?: (Provenanced & { pointsTo?: string; plain?: string })[];
}

const resistanceNumber = '(\\d+(?:\\.\\d+)?|\\.\\d+)';
const resistanceUnit = /^(?:ohms?|ω)$/iu;
const metric: Record<string, number> = { k: 1e3, K: 1e3, M: 1e6, m: 1e-3, G: 1e9 };

export function parseOhms(value: string): number | null {
  const compact = value.replace(/\s+/g, '');
  const embedded = compact.match(/^(\d+)([RrKkMm])(\d+)(.*)$/);
  if (embedded && (!embedded[4] || resistanceUnit.test(embedded[4]))) {
    return Number(embedded[1] + '.' + embedded[3]) * (metric[embedded[2]!] ?? 1);
  }
  const match = compact.match(new RegExp('^' + resistanceNumber + '([kKMmG]?)(.*)$'));
  if (!match || (match[3] && !resistanceUnit.test(match[3]))) return null;
  const ohms = Number(match[1]) * (metric[match[2]!] ?? 1);
  return Number.isFinite(ohms) ? ohms : null;
}

/** A dual-element part prints one ohm symbol after the first element. */
export function resistorElements(row: PartRow): number[] {
  if (!row.type?.startsWith('R.')) return [];
  const raw = row.value ?? row.desc?.split(/\s+(?=\d|\()/)[0];
  if (!raw) return [];
  const values = raw.split('+').map(parseOhms);
  return values.filter((value): value is number => value !== null).length === values.length
    ? values as number[] : [];
}
