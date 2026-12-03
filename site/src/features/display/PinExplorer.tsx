import { useState, type FormEvent } from 'react';
import { Bookmark } from 'lucide-react';
import { logMeasurement, pin, useCase } from '../../lib/case.ts';
import { links } from '../../lib/links.ts';
import type { Src } from '../../lib/types.ts';
import { Badge, Button, Callout, DataTable, EmptyState, Explain, Section, SourceChip, type Column } from '../../ui/index.ts';
import { displayBoard, displayFile, driverOutput, type DisplayData, type DisplaySchematic, type Selection, type TubePin } from './displayData.ts';
import s from './Display.module.css';

const pinKinds: Record<string, string> = {
  filament: 'Filament',
  noPin: 'No pin fitted',
  grid: 'Grid',
  anode: 'Anode',
  internalConnection: 'Internal connection',
  undefinedFd: 'Fd · not defined in the manual',
};

function pinKind(row: TubePin) {
  return row.connection === 'NP' ? pinKinds.noPin : pinKinds[row.type] ?? row.type;
}

const columns: Column<TubePin>[] = [
  { key: 'pin', header: 'Position', width: 90, mono: true },
  { key: 'connection', header: 'Marking', width: 'minmax(76px, 1fr)', mono: true },
  {
    key: 'type', header: 'Group', width: 'minmax(120px, 1.4fr)', value: pinKind, filter: 'select',
    render: (row) => row.type === 'filament' || row.connection === 'NP'
      ? <Badge tone={row.type === 'filament' ? 'signal' : 'neutral'}>{pinKind(row)}</Badge>
      : pinKind(row),
  },
  { key: 'edge', header: 'Edge', width: 92, filter: 'select', hideBelow: 600 },
];

export function PinExplorer({ data, schematic, active, choosePin, showSignal, pinUrl }: {
  data: DisplayData;
  schematic: DisplaySchematic | undefined;
  active?: number;
  choosePin: (pin: number) => void;
  showSignal: (selection: Selection) => void;
  pinUrl: (pin: number) => string;
}) {
  const pins = data.pinConnection ?? [];
  const selected = pins.find((item) => item.pin === active);
  const schPin = schematic?.display?.pins?.find((item) => item.pin === active);
  const output = selected && driverOutput(schematic, selected.connection);
  const grid = data.gridAssignment?.grids?.find((item) => item.grid === selected?.connection);
  const anode = selected?.type === 'anode' && data.anodeConnection?.some((table) =>
    table.rows?.some((item) => item.anode === selected.connection));
  const rowGrid = anode && data.gridAssignment?.grids?.find((item) =>
    item.row === (selected?.connection.endsWith('A') ? 'upper' : 'lower'));
  const note = selected && data.pinNotesExplained?.find((item) => item.code.split(', ').includes(selected.connection));
  const activeCase = useCase();
  const pinKey = `display:V901:${active}`;
  const saved = activeCase?.pins.some((item) => item.key === pinKey);
  return (
    <Section id="pins" title="V901 pin explorer"
      aside={pins.length ? `${pins.length} positions${data.pinSummary?.fittedPins != null ? ` · ${data.pinSummary.fittedPins} pins fitted` : ''}` : undefined}
      actions={<SourceChip src={data.pinConnectionTable?.src} what="V901 pin connection table" />}>
      <div className={s.orientation}>
        <div>
          <p className="label">Front view · glass tip at left</p>
          <div className={s.pinEdges}>
            <span>138 <span className={s.edgeLine} /> 70</span>
            <span>1 <span className={s.edgeLine} /> 69</span>
          </div>
        </div>
        {data.patternArea?.pinNumbering && <p>{data.patternArea.pinNumbering.text}{' '}
          <SourceChip of={data.patternArea.pinNumbering} src={data.patternArea.src} />{' '}
          <SourceChip of={data.pinSummary} />
        </p>}
      </div>
      <div className={s.pinLayout}>
        {pins.length ? <DataTable rows={pins} columns={columns} rowKey={(row) => String(row.pin)}
          label="V901 pin positions" activeKey={active == null ? null : String(active)} scrollToKey={active == null ? null : String(active)}
          rowHeight={44} height={438} exportName="dsp-a1-v901-pins" onRowClick={(row) => choosePin(row.pin)}
          rowTone={(row) => row.connection === 'NP' ? 'dim' : undefined} />
          : <EmptyState title="V901 pin positions are unavailable" missing={[displayFile + '.json → pinConnection']} />}
        <div className={s.pinDetail}>
          {selected ? (
            <>
              <div className={s.traceTitle}>
                <h3>Pin {selected.pin} · {selected.connection}</h3>
                {selected.connection === 'Fd' && <Badge tone="warn">Check</Badge>}
                <SourceChip of={selected} what={`V901 pin ${selected.pin}`} />
              </div>
              <p>{pinKind(selected)} · {selected.edge} edge</p>
              {note && <Explain reading={false} plain={note.plain} text={note.text}
                source={{ ...note, src: data.pinNotesSrc }} />}
              {output && <p className="mono">{output.driver.ref} pin {output.pin.pin}{' '}
                <SourceChip src={output.driver.src} /></p>}
              {schPin?.net && <p>{schPin.net} <SourceChip src={schematic?.display?.src} /></p>}
              <div className={s.toolbar}>
                {grid && <Button onClick={() => showSignal({ grid: grid.grid })}>Show grid</Button>}
                {rowGrid && <Button onClick={() => showSignal({ grid: rowGrid.grid, anode: selected.connection })}>Show dot</Button>}
                <Button icon={<Bookmark />} disabled={saved} onClick={() => pin({
                  kind: 'other', key: pinKey, label: `V901 pin ${selected.pin} · ${selected.connection}`, url: pinUrl(selected.pin),
                })}>{saved ? 'Added to case file' : 'Add to case file'}</Button>
              </div>
              {schPin?.voltage && schPin.voltage !== '~' && (
                <VoltageEntry key={pinKey} part="V901" number={selected.pin} signal={selected.connection}
                  voltage={schPin.voltage} src={schematic?.display?.src} url={pinUrl(selected.pin)} />
              )}
            </>
          ) : <p className={s.muted}>{active ? `Pin position ${active} is unavailable.` : 'Choose a pin to see its connection, schematic details and source.'}</p>}
        </div>
      </div>
      {data.pinNotesExplained?.length ? (
        <details className={s.disclosure}>
          <summary>Pin markings</summary>
          <dl className={s.disclosureBody}>
            {data.pinNotesExplained.map((entry) => (
              <div key={entry.code} className={s.pinNote}>
                <dt className="mono">{entry.code}</dt>
                <dd><Explain reading={false} plain={entry.plain} text={entry.text}
                  source={{ ...entry, src: data.pinNotesSrc }} /></dd>
              </div>
            ))}
          </dl>
        </details>
      ) : null}
    </Section>
  );
}

export function VoltageEntry({ part, number, signal, voltage, src, url }: {
  part: string;
  number: number;
  signal: string;
  voltage: string;
  src?: Src;
  url: string;
}) {
  const [value, setValue] = useState('');
  const [saved, setSaved] = useState(false);

  function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (value.trim() === '' || !Number.isFinite(Number(value))) return;
    logMeasurement({
      node: `DSP:${part}:pin-${number}`, label: `${displayBoard} · ${part} pin ${number} (${signal})`,
      expected: { nominal: Number(voltage), unit: 'V DC' }, value: Number(value), unit: 'V DC', src, url,
    });
    setValue('');
    setSaved(true);
  }

  return (
    <details className={s.disclosure}>
      <summary>Printed voltage <span className="mono">{voltage} V DC</span></summary>
      <div className={s.disclosureBody}>
        <Callout tone="danger" title="Mains voltage and stored charge" actions={<Button to={links.safety()}>Safety first</Button>}>
          Live measurements inside the amplifier are for technicians trained to work around mains and charged power-supply capacitors.
        </Callout>
        <p>The schematic gives a DC reading of <span className="mono">{voltage} V</span> with a 10 MΩ meter.{' '}
          <SourceChip src={src} />{' '}<SourceChip src={{ pdfPage: 58, manualPage: 70, bbox: [860, 4588, 1010, 45] }} what="Meter conditions" /></p>
        <form className={s.measurement} onSubmit={save}>
          <label>Measured voltage (V DC)
            <input type="number" step="any" required value={value} onChange={(event) => {
              setValue(event.target.value);
              setSaved(false);
            }} />
          </label>
          <Button type="submit">Log reading</Button>
        </form>
        {saved && <p role="status">Reading saved. <Button to={links.caseFile()}>Open case file</Button></p>}
      </div>
    </details>
  );
}
