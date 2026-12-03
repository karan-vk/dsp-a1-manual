import { Fragment, useEffect, useMemo, useState, type ReactNode } from 'react';
import { loadGlossary, Term, type GlossaryEntry } from '../../ui/index.ts';

/** Words that are glossary entries but too common (or too ambiguous with board names) to underline in running text. */
const SKIP = new Set(['main', 'front', 'center', 'rear', 'small', 'large', 'status', 'reserved', 'preset', 'inhibit', 'coupler', 'diag', 'md', 'ld', 'mm', 'vcr', 'am', 'fm', 'ic', 'pcb', 'mute', 'macro', 'decoder']);
/** Plain-word concepts that read well underlined the first time they appear in a chapter. */
const PLAIN = new Set(['relay', 'rail', 'regulator', 'rectifier', 'heat sink', 'thermistor', 'idling current', 'decibel', 'op-amp', 'optocoupler', 'transformer', 'reservoir capacitor', 'impedance', 'oscillator', 'sample rate', 'line level', 'bit clock', 'word clock', 'master clock', 'dc offset', 'bass management', 'standby', 'microcontroller', 'power amplifier', 'subwoofer', 'protection history', 'speaker relay', 'mains relay']);

interface Matcher {
  re: RegExp;
  byText: Map<string, GlossaryEntry>;
}

function buildMatcher(entries: GlossaryEntry[]): Matcher | null {
  const byText = new Map<string, GlossaryEntry>();
  const alts: string[] = [];
  for (const e of entries) {
    const t = e.term;
    const lower = t.toLowerCase();
    const acronym = /[A-Z0-9]/.test(t) && t.length >= 3 && t === t.toUpperCase() ? true : /[A-Z]/.test(t.slice(1)) && /\d/.test(t);
    const plain = PLAIN.has(lower);
    if (!acronym && !plain) continue;
    if (SKIP.has(lower)) continue;
    byText.set(plain ? lower : t, e);
    alts.push(t.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&'));
  }
  if (alts.length === 0) return null;
  alts.sort((a, b) => b.length - a.length);
  // Acronyms are case-sensitive; plain words are matched by lower-casing the hit and checking the map.
  return { re: new RegExp(`(?<![\\w+/.-])(${alts.join('|')})(?![\\w/-])`, 'gi'), byText };
}

/** Glossary entries (deduplicated), once loaded. */
export function useGlossaryEntries(): GlossaryEntry[] {
  const [entries, setEntries] = useState<GlossaryEntry[]>([]);
  useEffect(() => {
    let live = true;
    loadGlossary().then((m) => {
      if (!live) return;
      const seen = new Map<string, GlossaryEntry>();
      for (const e of m.values()) if (!seen.has(e.id)) seen.set(e.id, e);
      setEntries([...seen.values()]);
    });
    return () => {
      live = false;
    };
  }, []);
  return entries;
}

/**
 * Returns a function that underlines the FIRST occurrence of each glossary term in a list of paragraphs
 * (one scope = one chapter at one reading level) with the shared <Term> definition popover.
 */
export function useLinkifier(entries: GlossaryEntry[]) {
  const matcher = useMemo(() => buildMatcher(entries), [entries]);
  return useMemo(
    () =>
      (texts: string[]): ReactNode[] => {
        const seen = new Set<string>();
        return texts.map((text, ti) => {
          if (!matcher) return text;
          const out: ReactNode[] = [];
          let last = 0;
          matcher.re.lastIndex = 0;
          for (const m of text.matchAll(matcher.re)) {
            const hit = m[1]!;
            const entry = matcher.byText.get(hit) ?? matcher.byText.get(hit.toLowerCase());
            // acronyms must match exactly; the "i" flag is only for plain words
            if (!entry) continue;
            if (matcher.byText.get(hit) == null && entry.term !== entry.term.toLowerCase() && hit !== entry.term) continue;
            if (seen.has(entry.id)) continue;
            seen.add(entry.id);
            const at = m.index ?? 0;
            out.push(text.slice(last, at));
            out.push(<Term key={`${ti}-${at}`} id={entry.id}>{hit}</Term>);
            last = at + hit.length;
          }
          out.push(text.slice(last));
          return <Fragment key={ti}>{out}</Fragment>;
        });
      },
    [matcher],
  );
}
