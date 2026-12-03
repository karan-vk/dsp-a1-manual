import { useState } from 'react';
import { Button, Dialog } from '../../ui/index.ts';
import { logMeasurement, type Measurement } from '../../lib/case.ts';
import s from './Specs.module.css';

export function MeasurementButton({ record, exclusiveMin = false }: {
  record: Pick<Measurement, 'node' | 'label' | 'expected' | 'unit' | 'src' | 'url'>;
  exclusiveMin?: boolean;
}) {
  const [open, setOpen] = useState(false);
  const [saved, setSaved] = useState(false);
  const [value, setValue] = useState('');
  const [note, setNote] = useState('');
  const numeric = record.expected?.min != null || record.expected?.max != null;
  return (
    <span data-print="hide">
      <Button size="sm" variant="ghost" aria-label={`Log measurement for ${record.label}`}
        onClick={() => { setValue(''); setNote(''); setOpen(true); }}>
        {saved ? 'Log another' : 'Log reading'}
      </Button>
      {saved && <span className={s.muted} role="status"> Saved</span>}
      <Dialog open={open} onClose={() => setOpen(false)} title={`Log reading · ${record.label}`}>
        <form className={s.form} onSubmit={(event) => {
          event.preventDefault();
          const reading = value.trim();
          if (!reading || (numeric && !Number.isFinite(Number(reading)))) return;
          const measured = numeric ? Number(reading) : null;
          logMeasurement({ ...record, value: measured,
            status: exclusiveMin && measured === record.expected?.min ? 'low' : undefined,
            valueText: numeric ? undefined : reading, note: note.trim() || undefined });
          setOpen(false);
          setSaved(true);
        }}>
          {record.expected?.text && <p>Published reference <strong className="mono">{record.expected.text}</strong></p>}
          <label>{record.unit ? `Your reading (${record.unit})` : 'Your reading, including units'}
            <input required type={numeric ? 'number' : 'text'} step={numeric ? 'any' : undefined}
              min={record.unit === 'mA' ? 0 : undefined} value={value} onChange={(event) => setValue(event.target.value)} />
          </label>
          <label>Test conditions or notes
            <input value={note} onChange={(event) => setNote(event.target.value)} />
          </label>
          <Button type="submit" variant="primary">Save to case</Button>
        </form>
      </Dialog>
    </span>
  );
}
