import { Link } from 'react-router';
import { judge } from '../../lib/case.ts';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import type { Confidence, Provenanced } from '../../lib/types.ts';
import { downloadText, toCsv } from '../../lib/utils.ts';
import { Button, Callout, EmptyState, Explain, FLDisplay, Kbd, Skeleton, SourceChip } from '../../ui/index.ts';
import { CaseAction, Check, Derived, Field, Formula, General, Result, fmt, number, useFields } from './shared.tsx';
import s from './Tools.module.css';

interface TextFact extends Provenanced {
  text?: string;
  plain?: string;
}
interface ProtectionMessage extends Provenanced {
  id: string;
  cause?: string;
  causeNote?: string;
  behaviour?: string;
  meaning?: string;
  showsPercent?: boolean;
  signal?: string;
}
interface StatusSub extends TextFact {
  status: number;
  bytes: number;
  name: string;
  flUncertain?: boolean;
  flNote?: string;
  headingAsPrinted?: string;
}
interface StatusByte extends TextFact {
  status: number;
  byte: number;
  name: string;
}
interface StatusBit extends TextFact {
  status: number;
  byte: number;
  bit: number;
  name?: string | null;
  meaning0?: string | null;
  meaning1?: string | null;
  sic?: boolean | string;
}
interface AdField extends TextFact {
  name: string;
  example?: string;
  protectionBelow?: number;
  protectionMessage?: string;
}
interface Standard extends TextFact {
  recOut?: string;
  key?: string;
  standardValue: string;
  percent: number | null;
}
interface StandardTable extends Provenanced {
  rows?: Standard[];
  keyNote?: TextFact;
}
interface AdTolerance extends TextFact {
  applies?: string[];
  tolerancePercent?: number;
  min?: number;
  max?: number;
}
interface Menu {
  no: number;
  subMenus?: StatusSub[];
  statusBytes?: StatusByte[];
  bits?: StatusBit[];
  hexFigure?: TextFact;
  pages?: { fields?: AdField[] }[];
  tolerances?: AdTolerance[];
  standardValues?: { recOut?: StandardTable; key?: StandardTable };
  abnormal?: (TextFact & { signals?: string[]; consequence?: string; protectionMessage?: string })[];
}
interface DiagData {
  protection?: { displays?: ProtectionMessage[]; history?: TextFact };
  start?: TextFact & { keys?: string[]; confidence?: Confidence };
  cancel?: (TextFact & { no?: number })[];
  menus?: Menu[];
}

const firstChecks: Record<string, string> = {
  'I PROTECTION': 'Write the message down before any memory reset. Switch off and unplug the amplifier, disconnect all speaker cables and check them for loose strands or shorts. Only a fresh, immediate shutdown with nothing connected points to a fault inside.',
  'PS PRT': 'Switch off and unplug the amplifier. Have a technician check the internal power supplies.',
  'DC PRT': 'Switch off and unplug the amplifier. Disconnect the speakers and have the amplifier checked before powering up again.',
  'TMP PRT': 'Switch off and let the amplifier cool. Clear any blocked ventilation before using it again.',
};

const summary: Record<string, string> = {
  'I PROTECTION': 'The power amplifier detected too much current. DIAG shows the last stored trip, which may be history rather than a present fault.',
  'PS PRT': 'One of the monitored supply voltages was abnormal.',
  'DC PRT': 'The amplifier detected a steady voltage at a speaker output.',
  'TMP PRT': 'The heat-sink sensing circuit reported an abnormal temperature.',
};

export function Protection() {
  const { get, set } = useFields();
  const { data, loading } = useData<DiagData>('manual/diag');
  if (loading) return <Skeleton lines={4} label="Loading protection messages" />;
  const displays = data?.protection?.displays ?? [];
  if (!displays.length) return <EmptyState title="Protection messages unavailable" missing={['data/manual/diag.json']} />;
  const text = get('message', displays[0]!.id);
  const normalized = text.toUpperCase().trim().replace(/\s+/g, ' ').replace(/^(DSP-A1 SUM:[0-9A-F]+)\s*/, '');
  const chosen = displays.find((row) => {
    const heading = row.id.toUpperCase();
    return normalized === heading || normalized.startsWith(heading + ':') || normalized.startsWith(heading + ' ');
  });
  const percent = chosen?.showsPercent ? normalized.slice(chosen.id.length).match(/([0-9]+(?:\.[0-9]+)?)\s*%/)?.[1] : undefined;
  const line = chosen ? chosen.id + (percent === undefined ? '' : ' : ' + percent + '%') : '';
  const history = data?.protection?.history;
  return <div className={s.stack}>
    <Field label="Display message"><input type="search" value={text} onChange={(event) => set({ message: event.target.value })} placeholder="e.g. PS PRT : 2%" /></Field>
    <div className={s.actions} aria-label="Known protection messages">
      {displays.map((row) => <Button key={row.id} pressed={chosen?.id === row.id} variant="secondary" onClick={() => set({ message: row.id })}>{row.id}</Button>)}
    </div>
    {chosen ? <>
      <div className={s.fl}><FLDisplay rows={1} cols={Math.max(16, line.length)} lines={[line]} /></div>
      <Explain key={chosen.id} beginner={summary[chosen.id] ?? chosen.meaning ?? chosen.cause}
        technician={chosen.signal ? `${chosen.signal} · ${chosen.meaning ?? chosen.cause ?? chosen.id}` : chosen.meaning}
        text={[chosen.cause, chosen.behaviour].filter(Boolean).join(' ')}
        source={chosen} reading={false} />
      {chosen.causeNote && <details className={s.details}><summary>Check the service-manual wording</summary>
        <p>{chosen.causeNote} <SourceChip of={chosen} /></p></details>}
      {percent !== undefined && <p><span className="mono">{percent}%</span> is the recorded monitor reading at the time of the trip. <SourceChip of={chosen} /></p>}
      {firstChecks[chosen.id] && <Callout tone="warn" title="First check">
        {firstChecks[chosen.id]} <General basis="Conservative external checks based on the protection type printed in the service manual." />
      </Callout>}
      {history?.text && <p className={s.help}>The amplifier can show a stored shutdown from an earlier session. <SourceChip of={history} /></p>}
      <div className={s.actions}><Button to={links.protection(chosen.id)} variant="primary">Open protection guide</Button>
        <CaseAction label={`Protection · ${chosen.id}`} note={line} /></div>
    </> : <EmptyState compact title="No matching protection message" actions={<Link to={links.protection()}>Open the protection guide</Link>} />}
  </div>;
}

export function DiagKeys() {
  const { data, loading } = useData<DiagData>('manual/diag');
  if (loading) return <Skeleton lines={3} label="Loading DIAG key combination" />;
  const start = data?.start;
  if (!start?.keys || start.keys.length < 3) return <EmptyState title="DIAG start instructions unavailable" missing={['data/manual/diag.json']} />;
  const [first, second, power] = start.keys;
  const cancel = data?.cancel?.filter(({ no }) => no !== undefined) ?? [];
  return <div className={s.stack}>
    <div className={s.formula}>
      <div className="label">Hold together</div>
      <div className={s.keys}><Kbd>{first}</Kbd><span aria-hidden="true">+</span><Kbd>{second}</Kbd></div>
      <div className="label">While holding, press</div>
      <div className={s.keys}><Kbd>{power}</Kbd><SourceChip of={start} /></div>
    </div>
    <Explain beginner={start.plain} technician={start.text} text={start.text} reading={false} />
    {cancel.length > 0 && <div className={s.stack}>
      <h3 className={s.subheading}>Leave DIAG</h3>
      <ul>{cancel.map((row) => <li key={row.no}>{row.plain ?? row.text} <SourceChip of={row} /></li>)}</ul>
    </div>}
    <div className={s.actions}><Button to={links.diagMenu()} variant="secondary">Open DIAG simulator</Button>
      <CaseAction label="DIAG start keys" note={`Hold ${first} and ${second}, then press ${power}.`} /></div>
  </div>;
}

export function Status() {
  const { get, set } = useFields();
  const { data, loading } = useData<DiagData>('manual/diag');
  if (loading) return <Skeleton lines={4} label="Loading STATUS definitions" />;
  const menu = data?.menus?.find(({ no }) => no === 10);
  const submenus = menu?.subMenus?.filter((sub) => sub.status && sub.bytes) ?? [];
  if (!submenus.length) return <EmptyState title="STATUS definitions unavailable" missing={['data/manual/diag.json']} />;
  const sub = submenus.find(({ status }) => String(status) === get('status')) ?? submenus[0]!;
  const bytes = Array.from({ length: sub.bytes }, (_, i) => i + 1);
  const byte = bytes.find((num) => num === Number(get('byte'))) ?? 1;
  const hex = get('hex', '00');
  const parsed = /^(?:0x)?[\da-f]{1,2}$/i.test(hex.trim()) ? Number.parseInt(hex.trim(), 16) : null;
  const description = menu?.statusBytes?.find((row) => row.status === sub.status && row.byte === byte);
  const bits = menu?.bits?.filter((row) => row.status === sub.status && row.byte === byte).sort((a, b) => b.bit - a.bit) ?? [];
  return <div className={s.stack}>
    <div className={s.fields}>
      <Field label="STATUS screen"><select value={sub.status} onChange={(event) => set({ status: event.target.value, byte: null })}>
        {submenus.map((row) => <option key={row.status} value={row.status}>{row.name}</option>)}
      </select></Field>
      <Field label="Byte position"><select value={byte} onChange={(event) => set({ byte: event.target.value })}>
        {bytes.map((i) => <option key={i} value={i}>Byte {i} of {sub.bytes}</option>)}
      </select></Field>
      <Field label="Hex byte"><input value={hex} onChange={(event) => set({ hex: event.target.value })} placeholder="e.g. 84" maxLength={6} /></Field>
    </div>
    <div className={s.result}>
      <div className="label">Bits 7 through 0</div>
      <div className={s.bits}>
        {Array.from({ length: 8 }, (_, i) => 7 - i).map((i) => {
          const on = parsed !== null && Boolean(parsed & (1 << i));
          return <div className={s.bit} key={i}><span className="mono">{i}</span>
            <Button pressed={on} aria-label={`Toggle bit ${i}`} variant="secondary" onClick={() => {
              const updated = (parsed ?? 0) ^ (1 << i);
              set({ hex: updated.toString(16).toUpperCase().padStart(2, '0') });
            }}>{parsed === null ? 'n/a' : on ? '1' : '0'}</Button></div>;
        })}
      </div>
      <div className={s.bitsGap}>{parsed === null ? 'Enter one or two hexadecimal digits (0–9 or A–F).' : `Decimal value ${parsed}`} {menu?.hexFigure && <SourceChip of={menu.hexFigure} />}</div>
    </div>
    {description && <Explain key={sub.status + ':' + byte} beginner={description.plain ?? description.name} technician={description.name} text={description.text} source={description} reading={false} />}
    {sub.flUncertain && <div><Check fact={{ uncertain: true, note: sub.flNote }} /> <SourceChip of={sub} /></div>}
    <Formula><code>Byte = 16 × left digit + right digit</code><code>Bit n = (byte shifted right by n) AND 1</code>
      {menu?.hexFigure && <SourceChip of={menu.hexFigure} />}
    </Formula>
    {bits.length > 0 ? <div className={s.stack}>
      <div className={s.tableBox}>
        <table className={s.table} aria-label="STATUS bit meanings">
          <thead><tr><th scope="col">Bit</th><th scope="col">Signal</th><th scope="col">Reading</th><th scope="col">Source</th></tr></thead>
          <tbody>{bits.map((row) => {
            const on = parsed !== null && Boolean(parsed & (1 << row.bit));
            const meaning = on ? row.meaning1 : row.meaning0;
            return <tr key={row.bit}><th scope="row">{row.bit}</th><td className="mono">{row.name ?? 'n/a'}</td>
              <td>{parsed === null ? row.text : <><span className="mono">{on ? 1 : 0}</span>{meaning ? ' · ' + meaning : ' · Meaning unspecified'}</>} {row.note && !row.uncertain && <p className={s.help}>{row.note}</p>} <Check fact={row} /></td>
              <td><SourceChip of={row} /></td></tr>;
          })}</tbody>
        </table>
      </div>
      <div className={s.actions} data-print="hide">
        <Button variant="ghost" onClick={() => downloadText('diag-status-bits.csv', toCsv(['Bit', 'Signal', 'Meaning at 0', 'Meaning at 1', 'Printed wording', 'Source note'], bits.map((row) =>
          [row.bit, row.name, row.meaning0, row.meaning1, row.text, row.note],
        )))}>Export CSV</Button>
      </div>
    </div> : <p className={s.help}>The service manual describes this byte as a whole. It leaves individual bit meanings unspecified. <SourceChip of={description ?? sub} /></p>}
    <div className={s.actions}>
      <Button to={links.diagMenu(10, sub.name)} variant="secondary">Open DIAG menu 10</Button>
      {parsed !== null && <CaseAction label={`${sub.name} · byte ${byte}`} note={`${hex.toUpperCase()} = ${parsed.toString(2).padStart(8, '0')}`} />}
    </div>
  </div>;
}

export function AdData() {
  const { get, has, set } = useFields();
  const { data, loading } = useData<DiagData>('manual/diag');
  if (loading) return <Skeleton lines={4} label="Loading AD DATA CHK standards" />;
  const menu = data?.menus?.find(({ no }) => no === 9);
  const fields = menu?.pages?.flatMap((page) => page.fields ?? []) ?? [];
  const field = fields.find(({ name }) => name === get('signal')) ?? fields[0];
  if (!field) return <EmptyState title="AD DATA CHK values unavailable" missing={['data/manual/diag.json']} />;
  const table = field.name === 'REC' ? menu?.standardValues?.recOut : field.name === 'KEY' ? menu?.standardValues?.key : undefined;
  const isTableSignal = ['REC', 'KEY'].includes(field.name);
  const label = (row: Standard) => row.recOut ?? row.key ?? '';
  const standards = table?.rows ?? [];
  const standard = standards.find((row) => label(row) === get('setting')) ?? standards.find((row) => row.standardValue === field.example) ?? standards[0];
  const tolerance = menu?.tolerances?.find(({ applies }) => applies?.includes(field.name));
  const abnormal = menu?.abnormal?.find(({ signals }) => signals?.includes(field.name));
  const raw = get('value', field.example ?? '');
  const reading = number(raw);
  const valid = reading !== null && reading >= 0 && reading <= 100;
  const tolerancePoints = tolerance?.tolerancePercent;
  const nominal = standard?.percent;
  const expected = nominal != null && tolerancePoints !== undefined ? { nominal, tol: tolerancePoints, unit: '%' }
    : tolerance?.min !== undefined && tolerance.max !== undefined ? { min: tolerance.min, max: tolerance.max, unit: '%' } : undefined;
  const delta = valid && nominal != null ? reading - nominal : null;
  const boundary = delta !== null && Math.abs(delta) === tolerancePoints;
  const comparison = valid ? judge(reading, expected) : 'unknown';
  const status = boundary ? 'At the caution threshold' : { ok: 'Within range', low: 'Below range', high: 'Above range', unknown: 'Comparison unavailable' }[comparison];
  const thresholdText = expected && ('nominal' in expected ? `${expected.nominal}% ± ${expected.tol} points` : `${expected.min}–${expected.max}%`);
  const showAbnormal = valid && (boundary || comparison === 'low' || comparison === 'high');
  const sensorTrip = field.protectionBelow === undefined || (valid && reading < field.protectionBelow);
  const protection = field.protectionMessage ?? (field.protectionBelow !== undefined && sensorTrip ? abnormal?.protectionMessage : undefined);
  return <div className={s.stack}>
    <div className={s.columns}>
      <div className={s.stack}>
        <Field label="Display field"><select value={field.name} onChange={(event) => set({ signal: event.target.value, setting: null, value: null })}>
          {fields.map((entry) => <option key={entry.name}>{entry.name}</option>)}
        </select></Field>
        {standards.length > 0 && <Field label={field.name === 'REC' ? 'REC OUT position' : 'Front-panel key'}>
          <select value={standard ? label(standard) : ''} onChange={(event) => set({ setting: event.target.value })}>
            {standards.map((entry) => <option key={label(entry)} value={label(entry)}>{label(entry)}</option>)}
          </select>
        </Field>}
        {isTableSignal && !standards.length && <EmptyState compact title="Standard values table unavailable" missing={['data/manual/diag.json']} />}
        <Field label="Displayed reading (%)"><input type="number" min="0" max="100" step="any" inputMode="decimal" value={raw} onChange={(event) => set({ value: event.target.value })} /></Field>
        <Explain key={field.name} beginner={field.plain ?? field.text} technician={field.text} text={field.text} source={field} reading={false} />
      </div>
      <div className={s.stack}>
        <Result label={has('value') ? 'Comparison with manual' : 'Example · Comparison with manual'} value={valid && expected ? status : 'n/a'}>
          {thresholdText && <div className={s.chips}><span className="mono">{thresholdText}</span> <SourceChip of={standard ?? tolerance} />
            {standard && tolerance && <SourceChip of={tolerance} what="Comparison tolerance" />}</div>}
          {delta !== null && <div>{fmt(delta)} percentage points from the selected standard. <Derived basis="Displayed percent minus the manual's standard percentage." /></div>}
          {!valid && <div>Enter a number from 0 to 100.</div>}
          {!expected && <div>No numeric standard for this selection. <SourceChip of={standard ?? field} /></div>}
        </Result>
        <Formula><code>{standard ? 'Difference = reading − standard' : 'Normal minimum ≤ reading ≤ normal maximum'}</code>
          {boundary && <>The manual flags a deviation of {tolerancePoints} percentage points. <SourceChip of={tolerance} /></>}
        </Formula>
        {has('value') && valid && expected && <CaseAction label={`AD DATA CHK · ${field.name}`} measurement={{
          node: `diag:9:${field.name}`, label: `AD DATA CHK · ${field.name}${standard ? ' · ' + label(standard) : ''}`,
          value: reading, unit: '%', expected, status: boundary ? 'unknown' : comparison, src: (standard ?? tolerance ?? field).src,
          note: boundary ? 'At the manual caution threshold.' : undefined,
        }} />}
      </div>
    </div>
    {standard?.note && <p>{standard.note} <SourceChip of={standard} /></p>}
    {standard?.percent === null && table?.keyNote && <p>{table.keyNote.plain ?? table.keyNote.text} <SourceChip of={table.keyNote} /> <Check fact={table.keyNote} /></p>}
    {showAbnormal && abnormal && <Callout tone="warn" title="Manual fault conditions">{abnormal.text} <SourceChip of={abnormal} /></Callout>}
    <div className={s.actions}>
      <Button to={links.diagMenu(9)} variant="secondary">Open DIAG menu 9</Button>
      {showAbnormal && protection && <Button to={links.protection(protection)} variant="secondary">Open {protection}</Button>}
    </div>
  </div>;
}
