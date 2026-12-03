import { useState } from 'react';
import { logMeasurement, useMeasurement } from '../../lib/case.ts';
import type { Src } from '../../lib/types.ts';
import { Button } from '../../ui/index.ts';
import styles from './Signal.module.css';

export function Measurement({ node, label, url, src, expected, unit = 'V' }: {
  node: string; label: string; url: string; src?: Src; expected?: number; unit?: string;
}) {
  const last = useMeasurement(node);
  const [input, setInput] = useState('');
  const value = input.trim() ? Number(input) : undefined;
  return (
    <form className={styles.measurement} onSubmit={(event) => {
      event.preventDefault();
      if (value == null || !Number.isFinite(value)) return;
      logMeasurement({ node, label, value, unit, expected: expected == null ? undefined : { nominal: expected, unit }, src, url });
      setInput('');
    }}>
      <label>
        <span className="label">Measured ({unit})</span>
        <input aria-label={`Measured ${label} (${unit})`} type="number" step="any" required
          value={input} onChange={(event) => setInput(event.target.value)} />
      </label>
      <Button type="submit" disabled={value == null || !Number.isFinite(value)}>Log reading</Button>
      {last && <small role="status">Saved to case file · {last.value} {last.unit}</small>}
    </form>
  );
}
