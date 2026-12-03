import { useEffect, useState, type ReactNode } from 'react';
import { Link } from 'react-router';
import { loadData } from '../lib/data.ts';
import { links, slug } from '../lib/links.ts';
import { useLevel } from '../lib/settings.ts';
import { cx } from '../lib/utils.ts';
import { Popover } from './Popover.tsx';
import s from './Term.module.css';

export interface GlossaryEntry {
  id: string;
  term: string;
  short?: string;
  beginner?: string;
  technician?: string;
  definition?: string;
  /** Printed expansion (parts-list abbreviations, e.g. "Carbon resistor"). */
  text?: string;
  aka?: string[];
}

let glossary: Promise<Map<string, GlossaryEntry>> | null = null;
/** Glossary entries keyed by id and by slug(term). Tolerant of the (future) data/synth/glossary.json shape. */
export function loadGlossary(): Promise<Map<string, GlossaryEntry>> {
  if (!glossary) {
    glossary = loadData<unknown>('synth/glossary')
      .then((d) => {
        const arr = (Array.isArray(d) ? d : ((d as Record<string, unknown>).terms ?? (d as Record<string, unknown>).entries ?? [])) as GlossaryEntry[];
        const m = new Map<string, GlossaryEntry>();
        for (const e of arr) {
          if (!e?.term) continue;
          const id = e.id ?? slug(e.term);
          m.set(id, { ...e, id });
          m.set(slug(e.term), { ...e, id });
          for (const a of e.aka ?? []) m.set(slug(a), { ...e, id });
        }
        return m;
      })
      .catch(() => new Map());
  }
  return glossary;
}

export interface TermProps {
  /** Glossary id (or the term text itself). Defaults to the children text. */
  id?: string;
  children: ReactNode;
  className?: string;
}

/** A glossary term: dotted underline, hover/tap definition, links to the glossary. */
export function Term({ id, children, className }: TermProps) {
  const key = slug(id ?? (typeof children === 'string' ? children : ''));
  const level = useLevel();
  const [entry, setEntry] = useState<GlossaryEntry | null | undefined>(undefined);
  const [armed, setArmed] = useState(false);
  useEffect(() => {
    if (!armed) return;
    let live = true;
    loadGlossary().then((m) => live && setEntry(m.get(key) ?? null));
    return () => {
      live = false;
    };
  }, [armed, key]);
  // in the glossary data `technician` adds to `short`, it is not a standalone definition
  const tech = entry ? [entry.short, entry.technician].filter(Boolean).join(' ') || entry.definition : undefined;
  const def = entry ? (level === 'beginner' ? entry.beginner ?? entry.short ?? entry.definition : tech ?? entry.short) : null;
  return (
    <Popover
      openOn="hover"
      placement="bottom-start"
      width={320}
      label={typeof children === 'string' ? children : 'Glossary'}
      onOpenChange={(o) => o && setArmed(true)}
      trigger={(p) => (
        <button
          {...p}
          ref={p.ref as React.Ref<HTMLButtonElement>}
          type="button"
          className={cx(s.term, className)}
          onPointerEnter={(e) => {
            setArmed(true);
            p.onPointerEnter?.(e);
          }}
        >
          {children}
        </button>
      )}
    >
      <div className={s.card}>
        <span className="label">Glossary</span>
        <strong>{entry?.term ?? children}</strong>
        {entry?.text && entry.text !== entry.term && <span className={s.expansion}>{entry.text}</span>}
        <p className={s.def}>{entry === undefined ? 'Loading…' : def ?? 'Not in the glossary yet.'}</p>
        <Link to={links.glossary(entry?.id ?? key)} className={s.more}>Open in glossary</Link>
      </div>
    </Popover>
  );
}
