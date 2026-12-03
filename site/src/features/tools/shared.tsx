import { useState, type ReactNode } from 'react';
import { Link, useLocation, useSearchParams } from 'react-router';
import { logMeasurement, pin } from '../../lib/case.ts';
import { links } from '../../lib/links.ts';
import { withoutSplit } from '../../lib/split.ts';
import type { Provenanced } from '../../lib/types.ts';
import { Badge, Button, SourceChip } from '../../ui/index.ts';
import s from './Tools.module.css';

export function useFields() {
  const [params, setParams] = useSearchParams();
  return {
    get: (name: string, initial = '') => params.get(name) ?? initial,
    has: (name: string) => params.has(name),
    set: (fields: Record<string, string | null>) => {
      const next = new URLSearchParams(params);
      for (const [name, value] of Object.entries(fields)) {
        if (value === null) next.delete(name);
        else next.set(name, value);
      }
      setParams(next, { replace: true, preventScrollReset: true });
    },
  };
}

export function Field({ label, children }: { label: string; children: ReactNode }) {
  return <label className={s.field}><span>{label}</span>{children}</label>;
}

export function Formula({ children }: { children: ReactNode }) {
  return <div className={s.formula}><div className="label">Formula</div>{children}</div>;
}

export function Result({ label, value, children }: { label: string; value: string; children?: ReactNode }) {
  return <div className={s.result}>
    <div className="label">{label}</div>
    <output className={s.reading} aria-label={label}>{value}</output>
    {children && <div className={s.resultDetail}>{children}</div>}
  </div>;
}

export function Check({ fact }: { fact: Provenanced & { sic?: boolean | string; discrepancy?: boolean | string } }) {
  if (!fact.uncertain && !fact.sic && !fact.discrepancy) return null;
  const reason = fact.note ?? [fact.sic, fact.discrepancy].find((entry) => typeof entry === 'string');
  return <span className={s.check}><Badge tone="warn">Check</Badge> {reason ?? 'Check the original wording.'}</span>;
}

export function CaseAction({ label, note, measurement }: {
  label: string;
  note?: string;
  measurement?: Parameters<typeof logMeasurement>[0];
}) {
  const { pathname, search } = useLocation();
  const url = pathname + withoutSplit(search);
  const signature = JSON.stringify([url, label, note, measurement?.node, measurement?.value]);
  const [saved, setSaved] = useState('');
  return <div className={s.actions} data-print="hide">
    <Button variant="secondary" disabled={saved === signature} onClick={() => {
      if (measurement) logMeasurement({ ...measurement, url });
      else pin({ kind: 'other', key: url + '#' + label, label, note, url });
      setSaved(signature);
    }}>{saved === signature ? 'Saved to case' : measurement ? 'Log measurement' : 'Add to case file'}</Button>
    {saved === signature && <Link className={s.inlineLink} to={links.caseFile()}>Open case</Link>}
  </div>;
}

export function General({ basis }: { basis: string }) {
  return <SourceChip kind="general" basis={basis} confidence="high" />;
}

export function Derived({ basis }: { basis: string }) {
  return <SourceChip kind="derived" basis={basis} confidence="high" />;
}

export const number = (raw: string) => {
  const text = raw.trim();
  if (!/^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i.test(text)) return null;
  const value = Number(text);
  return Number.isFinite(value) ? value : null;
};

export function fmt(value: number) {
  if (!Number.isFinite(value)) return 'Out of range';
  if (value !== 0 && (Math.abs(value) < 0.001 || Math.abs(value) >= 1e9)) return value.toExponential(4);
  return new Intl.NumberFormat('en', { maximumSignificantDigits: 6 }).format(value);
}
