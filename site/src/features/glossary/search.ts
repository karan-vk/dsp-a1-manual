import type { GlossaryTerm } from '../how-it-works/types.ts';

export type CatKey = 'all' | 'concept' | 'usage' | 'abbr';

export const CATEGORIES: { key: CatKey; label: string; match: (t: GlossaryTerm) => boolean; hint: string }[] = [
  { key: 'all', label: 'All', match: () => true, hint: 'Every term' },
  { key: 'concept', label: 'Concepts', match: (t) => t.category === 'concept', hint: 'Electronics and bench vocabulary' },
  { key: 'usage', label: 'Used in this manual', match: (t) => t.category === 'manual usage', hint: 'Names, signals and chips as this manual uses them' },
  { key: 'abbr', label: 'Parts-list abbreviations', match: (t) => t.category === 'parts abbreviation', hint: 'Codes from the electrical parts list, with the printed expansion' },
];

export const norm = (s: string) => s.toLowerCase().normalize('NFKD').replace(/[̀-ͯ]/g, '');

/** A–Z bucket of a term; digits and symbols go to "#". */
export function letterOf(term: string): string {
  const c = norm(term.replace(/^[^a-z0-9]+/i, '')).charAt(0).toUpperCase();
  return c >= 'A' && c <= 'Z' ? c : '#';
}

export const LETTERS = ['#', ...'ABCDEFGHIJKLMNOPQRSTUVWXYZ'];

interface Indexed {
  t: GlossaryTerm;
  term: string;
  id: string;
  aka: string[];
  text: string;
  short: string;
  tech: string;
}

export function indexTerms(terms: GlossaryTerm[]): Indexed[] {
  return terms.map((t) => ({
    t,
    term: norm(t.term),
    id: norm(t.id),
    aka: (t.aka ?? []).map(norm),
    text: norm(t.text ?? ''),
    short: norm(t.short ?? ''),
    tech: norm(t.technician ?? ''),
  }));
}

function scoreToken(x: Indexed, q: string): number {
  if (x.term === q || x.id === q) return 100;
  if (x.aka.includes(q)) return 90;
  if (x.term.startsWith(q)) return 80;
  if (x.aka.some((a) => a.startsWith(q))) return 70;
  if (x.term.includes(q)) return 60;
  if (x.aka.some((a) => a.includes(q))) return 55;
  if (x.text.includes(q)) return 45;
  if (x.short.includes(q)) return 25;
  if (x.tech.includes(q)) return 12;
  return 0;
}

/** Ranked matches for a free-text query; every word must hit somewhere. */
export function searchTerms(idx: Indexed[], query: string): GlossaryTerm[] {
  const q = norm(query).trim();
  if (!q) return idx.map((x) => x.t);
  const words = q.split(/\s+/).filter(Boolean);
  const out: { t: GlossaryTerm; score: number }[] = [];
  for (const x of idx) {
    let total = scoreToken(x, q);
    let ok = total > 0;
    if (!ok || words.length > 1) {
      let sum = 0;
      let all = true;
      for (const w of words) {
        const sc = scoreToken(x, w);
        if (sc === 0) { all = false; break; }
        sum += sc;
      }
      if (all) { ok = true; total = Math.max(total, sum / words.length); }
    }
    if (ok) out.push({ t: x.t, score: total });
  }
  out.sort((a, b) => b.score - a.score || a.t.term.localeCompare(b.t.term, 'en', { numeric: true }));
  return out.map((o) => o.t);
}

export const byAlpha = (a: GlossaryTerm, b: GlossaryTerm) => a.term.localeCompare(b.term, 'en', { numeric: true, sensitivity: 'base' });
