import { useRef, useState } from 'react';
import { Download, Pin as PinIcon, Printer } from 'lucide-react';
import { logMeasurement, pin, useCase, useMeasurement } from '../../lib/case.ts';
import { links } from '../../lib/links.ts';
import { useCheck } from '../../lib/settings.ts';
import { downloadText, toCsv } from '../../lib/utils.ts';
import { Badge, Button, Callout, Dialog, EmptyState, Section, SourceChip } from '../../ui/index.ts';
import { schematicSource, voltageLabel, type Chip, type Pin, type PinItem } from './data.ts';
import s from './Ics.module.css';

const nodeId = (chip: Chip, pin: number) => `ic:${chip.id}:${pin}`;

export function BenchSafety({ print = false }: { print?: boolean }) {
  return <Callout tone="warn" title="Live bench measurements" actions={print ? undefined : <Button to={links.safety()}>Safety first</Button>}>
    Parts of the open amplifier carry dangerous voltages. Unplug it before moving boards or attaching clips. Powered measurements are for experienced technicians. <span data-print="hide"><SourceChip kind="general" /></span>
  </Callout>;
}

export function ProbeSheet({ chip, pins, onMeasure }: { chip: Chip; pins: PinItem[]; onMeasure: (pin: Pin) => void }) {
  const values = pins.filter(({ schematic }) => schematic.nominal !== undefined);
  const notes = values.filter(({ schematic }) => schematic.uncertain);
  const key = `ics:${chip.id}:probe-sheet`;
  const url = `${links.ic(chip.id)}#probe-sheet`;
  const label = `${chip.partNumber} probe sheet`;
  const added = useCase()?.pins.some((entry) => entry.key === key);
  const sheet = chip.schematicRef ?? chip.schematicCrossRef;

  if (!values.length) return (
    <Section id="probe-sheet" title="Probe sheet"><EmptyState compact title="No numerical DC voltages recorded for this chip" /></Section>
  );

  return (
    <Section id="probe-sheet" title={label} className={s.probe}>
      <p className={s.probeMeta}><span className="mono">{chip.board} · {chip.ref}</span> · {values.length} pins with printed DC values
        {sheet && <> · Schematic PDF page {sheet.pdfPage} <span data-print="hide"><SourceChip src={schematicSource(chip)} /></span></>}
      </p>
      <BenchSafety print />
      <p className={s.caption}>These are the DC readings printed on the schematic. Use the circuit’s operating state when comparing readings. “Check” marks a doubtful reading.</p>
      <div className={s.actions} data-print="hide">
        <Button variant="primary" icon={<Printer />} onClick={() => window.print()}>Print probe sheet</Button>
        {added ? <Button to={links.caseFile()} icon={<PinIcon />}>View in case file</Button> : (
          <Button icon={<PinIcon />} onClick={() => pin({ kind: 'other', key, label, url })}>Add to case file</Button>
        )}
        <Button icon={<Download />} onClick={() => downloadText(`${chip.id}-probe-sheet.csv`, toCsv(['Pin', 'Name', 'Net', 'Schematic DC (V)', 'Note'],
          values.map(({ row, schematic }) => [row.pin, row.signal ?? row.name, schematic.net ?? '', schematic.value ?? '', schematic.uncertainNote ?? ''])), 'text/csv')}>Export CSV</Button>
      </div>
      <div className={s.tableFrame}>
        <table className={s.probeTable}>
          <thead><tr><th scope="col">Done</th><th scope="col">Pin</th><th scope="col">Signal</th><th scope="col">Expected DC</th><th scope="col">Measured DC</th></tr></thead>
          <tbody>{values.map((item) => <ProbeRow key={item.row.pin} chip={chip} item={item} onMeasure={onMeasure} />)}</tbody>
        </table>
      </div>
      {notes.length > 0 && <ul className={s.probeNotes}>{notes.map(({ row, schematic }) => (
        <li key={row.pin}><strong>Check pin {row.pin}.</strong> {schematic.uncertainNote ?? 'The printed reading is uncertain.'} <span data-print="hide"><SourceChip of={schematic.source} /></span></li>
      ))}</ul>}
    </Section>
  );
}

function ProbeRow({ chip, item, onMeasure }: { chip: Chip; item: PinItem; onMeasure: (pin: Pin) => void }) {
  const { row, schematic } = item;
  const [checked, setChecked] = useCheck(`ic-probe-${chip.id}`, String(row.pin));
  const last = useMeasurement(nodeId(chip, row.pin));
  return <tr>
    <td>
      <label data-print="hide" className={s.checkHit}>
        <input type="checkbox" checked={checked} onChange={(event) => setChecked(event.target.checked)} aria-label={`Pin ${row.pin} checked`} />
      </label>
      <span className={s.printCheck} aria-hidden="true">{checked ? '✓' : ''}</span>
    </td>
    <th scope="row" className="mono">{row.pin}</th>
    <td className="mono">{row.signal ?? row.name}</td>
    <td className="mono">{voltageLabel(schematic)} {schematic.uncertain && <Badge tone="warn">Check</Badge>}</td>
    <td>
      {last?.value != null && <span className={s.loggedValue}>{last.value} V</span>}
      <Button data-print="hide" variant="ghost" onClick={() => onMeasure(row)} aria-label={`Log reading for pin ${row.pin}`}>Log</Button>
    </td>
  </tr>;
}

export function MeasurementDialog({ chip, item, onClose }: { chip: Chip; item: PinItem; onClose: () => void }) {
  const [saved, setSaved] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  const { row, schematic } = item;
  const label = `${chip.board} · ${chip.ref} pin ${row.pin} · ${row.signal ?? row.name}`;
  return (
    <Dialog open onClose={onClose} title="Log pin voltage">
      <form className={s.measureForm} onSubmit={(event) => {
        event.preventDefault();
        const value = input.current?.valueAsNumber;
        if (saved || value === undefined || !Number.isFinite(value)) return;
        logMeasurement({
          node: nodeId(chip, row.pin), label, value, unit: 'V', src: schematic.src, url: links.ic(chip.id, row.pin),
          expected: schematic.uncertain ? undefined : { nominal: schematic.nominal, unit: 'V' },
          note: schematic.uncertain ? `Schematic prints ${voltageLabel(schematic)}. ${schematic.uncertainNote ?? 'Uncertain reference.'}` : undefined,
        });
        setSaved(true);
      }}>
        <p className="mono">{label}</p>
        <p>Printed DC reference <strong className="mono">{voltageLabel(schematic)}</strong> <SourceChip of={schematic.source} /></p>
        {schematic.uncertain && <p className={s.flag}>Check · {schematic.uncertainNote ?? 'The printed reading is uncertain.'}</p>}
        <BenchSafety print />
        {saved ? (
          <div className={s.actions}><span role="status">Reading saved to the case file.</span><Button to={links.caseFile()} onClick={onClose}>Open case file</Button></div>
        ) : (
          <div className={s.actions}>
            <label className={s.filter}>Measured DC (V) <input ref={input} type="number" step="any" required /></label>
            <Button type="submit" variant="primary">Save reading</Button>
          </div>
        )}
      </form>
    </Dialog>
  );
}
