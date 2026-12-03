/* Small shared pieces of the boards section. */
import { useState, type FormEvent, type ReactNode } from 'react';
import { CircleAlert } from 'lucide-react';
import { logMeasurement, useMeasurement, type Expected } from '../../lib/case.ts';
import type { Src } from '../../lib/types.ts';
import { cx } from '../../lib/utils.ts';
import { Badge, Button, Tooltip } from '../../ui/index.ts';
import type { BoardSummary, PcbPage, PcbWaveform } from './model.ts';
import s from './bits.module.css';

/** The small "check" marker for uncertain / sic / discrepancy flags, with the reason. */
export function Check({ reason, label = 'check' }: { reason: string; label?: string }) {
  return (
    <Tooltip content={reason}>
      <button type="button" className={s.check} aria-label={`${label}: ${reason}`}>
        <CircleAlert aria-hidden="true" size={13} />
        {label}
      </button>
    </Tooltip>
  );
}

export type Hazard = 'mains' | 'rails' | null;

/** Which safety warning a board needs. Mains: the AC primary side. Rails: the power-amplifier supply. */
export function hazardFor(b: BoardSummary | undefined): Hazard {
  if (!b) return null;
  const text = [b.callout?.beginner, ...b.connections.map((c) => `${c.label} ${c.otherBoard ?? ''}`)].join(' ');
  if (/POWER CORD|VOLTAGE SELECTOR|full mains voltage|mains electricity/i.test(text)) return 'mains';
  const lm = b.views.flatMap((v) => v.view.landmarks ?? []);
  if (b.family === 'MAIN' || lm.some((l) => /output transistor|power amplifier/i.test(`${l.role ?? ''} ${l.what ?? ''}`))) return 'rails';
  return null;
}

export const HAZARD_TEXT: Record<Exclude<Hazard, null>, { title: string; body: string }> = {
  mains: {
    title: 'Mains voltage',
    body: 'This board carries full mains voltage whenever the plug is in. Unplug and wait several minutes before touching it, and never probe it live unless you are trained for live mains work.',
  },
  rails: {
    title: 'Power-amplifier supply',
    body: 'The output stages run from high-current supply rails, and the big filter capacitors stay charged after switch-off. One slip of a probe across two pins can destroy several transistors. Use insulated, sprung probe clips and connect them with the power off.',
  },
};

/** "Log a measurement" against a node of the case file, comparing it with the expected range. */
export function MeasureInput({ node, label, expected, src, url, compact }: { node: string; label: string; expected: Expected; src?: Src; url?: string; compact?: boolean }) {
  const last = useMeasurement(node);
  const [v, setV] = useState('');
  const submit = (e: FormEvent) => {
    e.preventDefault();
    const n = Number(v.replace(',', '.'));
    if (!v.trim() || !Number.isFinite(n)) return;
    logMeasurement({ node, label, value: n, unit: expected.unit, expected, src, url });
    setV('');
  };
  return (
    <form className={cx(s.measure, compact && s.measureCompact)} onSubmit={submit}>
      <label className={s.measureLabel}>
        <span className="visually-hidden">Your reading for {label} in {expected.unit}</span>
        <input inputMode="decimal" value={v} onChange={(e) => setV(e.target.value)} placeholder={compact ? expected.unit : `Reading (${expected.unit})`} className={s.measureInput} />
      </label>
      <Button type="submit" size="sm" variant="secondary">Log</Button>
      {last && (
        <Badge tone={last.status === 'ok' ? 'ok' : last.status === 'unknown' ? 'neutral' : 'danger'} mono>
          {last.value ?? 'n/a'} {last.unit} · {last.status === 'ok' ? 'in range' : last.status === 'low' ? 'too low' : last.status === 'high' ? 'too high' : 'logged'}
        </Badge>
      )}
    </form>
  );
}

/** Waveform figures printed for a test point label ("⑧") anywhere in the PCB pages. */
export function waveformsFor(pages: PcbPage[], label: string | undefined): (PcbWaveform & { pdfPage: number })[] {
  if (!label) return [];
  const out: (PcbWaveform & { pdfPage: number })[] = [];
  for (const p of pages) for (const w of p.waveforms ?? []) if (w?.id && w.id.includes(label)) out.push({ ...w, pdfPage: p.pdfPage });
  return out;
}

/** Definition-list row that renders nothing without a value. */
export function Row({ k, children }: { k: string; children: ReactNode }) {
  if (children == null || children === '' || children === false) return null;
  return (
    <>
      <dt>{k}</dt>
      <dd>{children}</dd>
    </>
  );
}
