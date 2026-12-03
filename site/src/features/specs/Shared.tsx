import { useEffect, type ReactNode } from 'react';
import { NavLink, useLocation, useSearchParams } from 'react-router';
import { Bookmark, AlertTriangle } from 'lucide-react';
import { Button, EmptyState, Explain, Page, PageHeader, Skeleton, SourceChip } from '../../ui/index.ts';
import { pin, useCase } from '../../lib/case.ts';
import type { DataState } from '../../lib/data.ts';
import type { Fact } from './data.ts';
import s from './Specs.module.css';

const pages = [
  ['', 'Specifications'],
  ['front', 'Front panel'],
  ['rear', 'Rear panel'],
  ['inside', 'Inside'],
  ['set-menu', 'SET MENU'],
  ['dsp-programs', 'DSP programs'],
  ['notices', 'Safety notices'],
] as const;

export function SpecsPage({ title, lede, actions, children }: {
  title: string; lede: string; actions?: ReactNode; children: ReactNode;
}) {
  return (
    <Page width="wide" className={s.page}>
      <PageHeader eyebrow="Reference / Know the unit" title={title} lede={lede} actions={actions} />
      <nav className={s.nav} aria-label="Know the unit">
        {pages.map(([path, label]) => (
          <NavLink key={path} end to={path ? `/specs/${path}` : '/specs'}>{label}</NavLink>
        ))}
      </nav>
      {children}
    </Page>
  );
}

export function DataNotice({ state, file, title }: {
  state: DataState<unknown>; file: string; title: string;
}) {
  if (state.loading) return <Skeleton height={128} label={`Loading ${title.toLowerCase()}`} />;
  return <EmptyState compact title={state.error && !state.missing ? `Could not load ${title.toLowerCase()}` : `${title} unavailable`}
    missing={[`data/manual/${file}.json`]} />;
}

export const hasCheck = (fact: Fact) => Boolean(fact.uncertain || fact.sic || fact.discrepancy || fact.read === 'poor');

export function CheckMark({ fact, fallback }: { fact: Fact; fallback?: string }) {
  if (!hasCheck(fact)) return null;
  const reason = fact.note ?? (typeof fact.sic === 'string' ? fact.sic : undefined)
    ?? (typeof fact.discrepancy === 'string' ? fact.discrepancy : undefined)
    ?? (typeof fact.discrepancy === 'object' ? fact.discrepancy.text : undefined)
    ?? fallback ?? 'This detail is hard to read in the scan.';
  const other = typeof fact.discrepancy === 'object' ? fact.discrepancy : undefined;
  return (
    <details className={s.check}>
      <summary><AlertTriangle aria-hidden="true" size={14} /> Check source</summary>
      <div>{reason} <SourceChip src={fact.src} />{other && <> <SourceChip of={other} /></>}</div>
    </details>
  );
}

export function FactText({ fact }: { fact: Fact }) {
  const provenance = fact.beginnerSrc ?? (fact.kind ? fact : fact.plain ? {
    kind: 'derived' as const, basis: 'Plain-language reading of the adjacent service-manual text.', confidence: 'high' as const,
  } : undefined);
  return (
    <>
      <Explain beginner={fact.beginner} technician={fact.technician} plain={fact.plain}
        text={fact.text} source={provenance} />
      {fact.src && <SourceChip src={fact.src} />}
      <CheckMark fact={fact} />
    </>
  );
}

export function useField<T extends string = string>(key: string, fallback: T) {
  const [params, setParams] = useSearchParams();
  return [params.get(key) ?? fallback, (value: string) => setParams((current) => {
    const next = new URLSearchParams(current);
    if (value) next.set(key, value);
    else next.delete(key);
    return next;
  }, { preventScrollReset: true })] as const;
}

export function AnchorTarget({ ready }: { ready: boolean }) {
  const { hash } = useLocation();
  useEffect(() => {
    if (!ready || !hash) return;
    const target = document.getElementById(hash.slice(1));
    if (!target) return;
    const parent = target.closest('details');
    if (parent) parent.open = true;
    target.scrollIntoView({ block: 'start' });
  }, [hash, ready]);
  return null;
}

export function PinButton({ label, target, kind = 'region' }: {
  label: string; target?: string; kind?: 'region' | 'page' | 'step';
}) {
  const { pathname, search, hash } = useLocation();
  const url = target ?? `${pathname}${search}${hash}`;
  const caseFile = useCase();
  const pinned = caseFile?.pins.some((entry) => entry.key === url && entry.kind === kind);
  return <span data-print="hide"><Button size="sm" icon={<Bookmark />} pressed={Boolean(pinned)}
    onClick={() => { if (!pinned) pin({ kind, key: url, label, url }); }}>
    {pinned ? 'Pinned to case' : 'Pin to case'}
  </Button></span>;
}

export const electricalSource = {
  kind: 'external' as const,
  url: 'https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333',
  confidence: 'high' as const,
};

export const ownersManual = 'https://data.yamaha.com/files/download/other_assets/6/313916/DSP-A1.pdf';
