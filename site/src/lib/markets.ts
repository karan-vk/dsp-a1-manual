import type { Market } from './types.ts';

/** Market codes as used throughout the manual (verify against data/manual/overview.json `markets`). */
export const MARKETS: { code: Market; name: string; short: string }[] = [
  { code: 'U', name: 'U.S.A. model', short: 'U.S.A.' },
  { code: 'C', name: 'Canadian model', short: 'Canada' },
  { code: 'R', name: 'General model', short: 'General' },
  { code: 'T', name: 'Chinese model', short: 'China' },
  { code: 'A', name: 'Australian model', short: 'Australia' },
  { code: 'B', name: 'British model', short: 'British' },
  { code: 'G', name: 'European model', short: 'European' },
];

export const marketName = (code: string | null | undefined) =>
  MARKETS.find((m) => m.code === code)?.short ?? code ?? 'All markets';

/**
 * Parse a printed market restriction such as "(UC)", "(RTABG)", "U, C models", "(U,C,R,T models only)"
 * into codes. Returns [] when the text is not a market list.
 */
export function parseMarkets(text: string | null | undefined): Market[] {
  if (!text) return [];
  const t = text.replace(/models?|only|\(|\)|,|\s|&|and/gi, '');
  if (!t || !/^[UCRTABGJ]+$/.test(t)) return [];
  return [...new Set(t.split(''))] as Market[];
}

/** True when an item restricted to `markets` applies to `mine` (no restriction or no unit chosen → true). */
export function appliesToMarket(markets: readonly string[] | null | undefined, mine: Market | null): boolean {
  if (!mine || !markets || markets.length === 0) return true;
  return markets.includes(mine);
}
