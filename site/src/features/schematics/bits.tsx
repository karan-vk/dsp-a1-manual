/* Small building blocks shared by the schematic pages: check markers, voltage tiles with measurement logging. */
import { useId, useState, type FormEvent, type ReactNode } from 'react';
import { AlertCircle } from 'lucide-react';
import { logMeasurement, useMeasurement, type Expected } from '../../lib/case.ts';
import type { Src } from '../../lib/types.ts';
import { cx } from '../../lib/utils.ts';
import { Button, Popover, SourceChip } from '../../ui/index.ts';
import { parseVolt, type SchFlag } from './model.ts';
import s from './bits.module.css';

const FLAG_NAME: Record<SchFlag['kind'], string> = {
  uncertain: 'Uncertain reading',
  sic: 'Printed like that (sic)',
  discrepancy: 'Discrepancy',
  'low-confidence': 'Low confidence',
};

/** The small "check" marker (DESIGN §9): opens the extractor's doubt. */
export function FlagMark({ flags, compact }: { flags: SchFlag[] | undefined; compact?: boolean }) {
  if (!flags?.length) return null;
  const first = flags[0]!;
  return (
    <Popover
      label="Why this needs checking"
      width={320}
      trigger={(p) => (
        <button type="button" {...p} className={cx(s.flag, compact && s.flagCompact)} aria-label={`Check: ${FLAG_NAME[first.kind]}. Show why.`}>
          <AlertCircle aria-hidden="true" />
          {!compact && <span>check</span>}
        </button>
      )}
    >
      <div className={s.flagPanel}>
        {flags.map((f, i) => (
          <div key={i}>
            <span className="label">{FLAG_NAME[f.kind]}</span>
            <p>{f.text}</p>
          </div>
        ))}
        <p className={s.dim}>Flagged by the transcriber. Open the source page to judge for yourself.</p>
      </div>
    </Popover>
  );
}

/** Bench allowance used to judge a measurement against a printed voltage. Not from the manual. Labelled as such. */
export function expectedFor(value: string, unit = 'V'): Expected | undefined {
  const n = parseVolt(value);
  if (n == null) return undefined;
  return { nominal: n, tol: Math.max(Math.abs(n) * 0.1, 0.1), unit, text: `printed ${value} ${unit}` };
}
export const ALLOWANCE_NOTE = 'In range = within ±10 % of the printed value (at least ±0.1 V). The manual gives no tolerance; this is a common bench allowance.';

export interface VoltTileProps {
  /** Short label: terminal, pin or place. */
  name: string;
  value: string;
  unit?: string;
  /** Stable case-file node id. */
  node: string;
  /** Long label for the case file. */
  label: string;
  src?: Src;
  url?: string;
  uncertain?: boolean;
}

/** A printed voltage as a tile, with the latest measurement from the case file and a "log" action. */
export function VoltTile({ name, value, unit = 'V', node, label, src, url, uncertain }: VoltTileProps) {
  const m = useMeasurement(node);
  return (
    <div className={cx(s.tile, m && (m.status === 'ok' ? s.ok : m.status === 'unknown' ? undefined : s.bad))}>
      <span className={s.tileName}>{name}</span>
      <span className={cx(s.tileVal, uncertain && s.uncertain)} title={uncertain ? 'Uncertain reading: check the source page' : undefined}>
        {value} {unit}
      </span>
      {m && (
        <span className={s.measured}>
          you: {m.value ?? m.valueText} {m.unit}
          {m.status !== 'unknown' && <> · {m.status === 'ok' ? 'in range' : m.status}</>}
        </span>
      )}
      <LogButton value={value} unit={unit} node={node} label={label} src={src} url={url} />
    </div>
  );
}

export function LogButton({ value, unit = 'V', node, label, src, url, children }: Omit<VoltTileProps, 'name' | 'uncertain'> & { children?: ReactNode }) {
  const [v, setV] = useState('');
  const [done, setDone] = useState<string | null>(null);
  const id = useId();
  const submit = (e: FormEvent, close: () => void) => {
    e.preventDefault();
    const n = parseVolt(v);
    if (n == null) return;
    const rec = logMeasurement({ node, label, value: n, unit, expected: expectedFor(value, unit), src, url });
    setDone(rec.status === 'ok' ? 'In range' : rec.status === 'unknown' ? 'Logged' : `Logged: ${rec.status}`);
    setV('');
    close();
  };
  return (
    <Popover
      label={`Log a measurement for ${label}`}
      width={300}
      trigger={(p) => (
        <button type="button" {...p} className={s.logBtn}>
          {children ?? (done ? done : 'Log')}
        </button>
      )}
    >
      {(close) => (
        <form className={s.logForm} onSubmit={(e) => submit(e, close)}>
          <label htmlFor={id} className={s.logLabel}>
            What did you measure at <strong>{label}</strong>? Printed: <span className="mono">{value} {unit}</span>
          </label>
          <div className={s.logRow}>
            <input id={id} inputMode="decimal" autoComplete="off" value={v} onChange={(e) => setV(e.target.value)} placeholder={`e.g. ${value}`} className={s.logInput} />
            <span className="mono">{unit}</span>
            <Button type="submit" variant="primary" size="sm" disabled={parseVolt(v) == null}>Save to case</Button>
          </div>
          <p className={s.dim}>
            {ALLOWANCE_NOTE} <SourceChip kind="general" basis={ALLOWANCE_NOTE} confidence="medium" />
          </p>
        </form>
      )}
    </Popover>
  );
}
