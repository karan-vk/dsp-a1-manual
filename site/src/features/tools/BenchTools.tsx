import { Link } from 'react-router';
import { judge } from '../../lib/case.ts';
import { useData } from '../../lib/data.ts';
import { boardKey } from '../../lib/designators.ts';
import { links } from '../../lib/links.ts';
import { openSplit, SPLIT_MIN_WIDTH, usePane } from '../../lib/split.ts';
import type { Bbox, Provenanced, Src } from '../../lib/types.ts';
import { downloadText, toCsv, useMediaQuery } from '../../lib/utils.ts';
import { Badge, BiasOrder, Button, Callout, EmptyState, Explain, Skeleton, SourceChip } from '../../ui/index.ts';
import { parseOhms, resistorElements } from './PartData.ts';
import { CaseAction, Check, Derived, Field, Formula, Result, fmt, number, useFields } from './shared.tsx';
import s from './Tools.module.css';
import { SW701 } from '../../lib/safety-facts.ts';

interface IdleRow extends Provenanced {
  item: string;
  adjustBoard?: string;
  rating?: string;
  testPoint?: string;
  testRefs?: string[];
  testRefsCorrected?: string[];
  parts?: { testResistors?: { partNo?: string } };
}

interface Adjustments {
  idlingCurrent?: {
    rows?: IdleRow[];
    precondition?: string;
    preconditionPlain?: string;
    preconditionSrc?: Src;
  };
  testPointFigure?: { pdfPage: number; manualPage?: number; bbox: Bbox };
}

export function IdleCurrent() {
  const { get, has, set } = useFields();
  const wide = useMediaQuery(`(min-width: ${SPLIT_MIN_WIDTH}px)`);
  const pane = usePane();
  const adjustments = useData<Adjustments>('manual/adjustments');
  const parts = useData('derived/parts');
  const rows = adjustments.data?.idlingCurrent?.rows ?? [];
  const channel = rows.find((row) => row.item === get('channel')) ?? rows[0];
  if (adjustments.loading || parts.loading) return <Skeleton lines={5} label="Loading adjustment and parts tables" />;
  if (!channel || !parts.data?.rows) return <EmptyState title="Idling-current reference data unavailable"
    missing={[...(!channel ? ['data/manual/adjustments.json'] : []), ...(!parts.data?.rows ? ['data/derived/parts.json'] : [])]} />;

  const board = boardKey(channel.adjustBoard?.replace(/\s+P\.C\.B\.$/i, ''));
  const refs = channel.testRefsCorrected ?? channel.testRefs ?? [];
  const ref = refs.includes(get('ref')) ? get('ref') : refs[0];
  const printedPart = parts.data.rows.find((row) =>
    row.ref === ref && boardKey(row.board) === board && row.partNo === channel.parts?.testResistors?.partNo);
  const elements = printedPart ? resistorElements(printedPart) : [];
  const ohms = elements[0];
  const rating = channel.rating?.match(/([\d.]+)\s*mV\s*[~–-]\s*([\d.]+)\s*mV/i);
  const expected = rating ? { min: Number(rating[1]), max: Number(rating[2]), unit: 'mV' } : undefined;
  const reverse = get('mode') === 'ma';
  const raw = get('reading', reverse ? '20' : '4');
  const input = number(raw);
  const valid = input !== null && input >= 0 && ohms !== undefined && ohms > 0;
  const drop = valid ? (reverse ? input * ohms : input) : null;
  const current = valid ? (reverse ? input : input / ohms) : null;
  const output = reverse ? drop : current;
  const status = judge(drop !== null && Number.isFinite(drop) ? drop : null, expected);
  const statusLabel = { ok: 'Within range', low: 'Below range', high: 'Above range', unknown: 'Range comparison unavailable' }[status];
  const warmup = adjustments.data?.idlingCurrent;
  const diagram = adjustments.data?.testPointFigure;
  return <div className={s.stack}>
    <Callout tone="danger" title="Live power amplifier">
      Use a reading you already have. Before taking a new reading near live rails or mains, read <Link className={s.textLink} to={links.safety()}>Safety first</Link> and the <Link className={s.textLink} to={links.adjustments()}>adjustment procedure</Link>.
    </Callout>
    <div className={s.columns}>
      <div className={s.stack}>
        <div className={s.fields}>
          <Field label="Amplifier channel"><select value={channel.item} onChange={(event) => set({ channel: event.target.value, ref: null })}>
            {rows.map((row) => <option key={row.item}>{row.item}</option>)}
          </select></Field>
          {refs.length > 0 && <Field label="Test resistor"><select value={ref} onChange={(event) => set({ ref: event.target.value })}>
            {refs.map((item) => <option key={item} value={item}>{board} · {item}</option>)}
          </select></Field>}
        </div>
        <div className={s.fields}>
          <Field label="Convert"><select value={reverse ? 'ma' : 'mv'} onChange={(event) => set({ mode: event.target.value, reading: null })}>
            <option value="mv">mV → mA</option><option value="ma">mA → mV</option>
          </select></Field>
          <Field label={reverse ? 'Current (mA)' : 'Meter reading (mV)'}><input type="number" inputMode="decimal" step="any" min="0"
            value={raw} onChange={(event) => set({ reading: event.target.value })} /></Field>
        </div>
        {printedPart && ohms !== undefined ? <p className={s.help}>
          <Link className={`mono ${s.textLink}`} to={links.part(board, printedPart.ref!)}>{board} · {printedPart.ref}</Link>
          {' '}<span className="mono">{printedPart.partNo} · {printedPart.desc}</span> <SourceChip of={printedPart} />
          {elements.length > 1 && <> <span>One {fmt(ohms)} Ω element spans the centre leg and one outer leg.</span> {diagram && <SourceChip src={diagram} />}</>}
        </p> : <EmptyState compact title="Matching test-resistor value unavailable" missing={['data/derived/parts.json']} />}
        {channel.uncertain && <div><Check fact={channel} /> <SourceChip of={channel} /> {diagram && <SourceChip src={diagram}>Test point drawing</SourceChip>}</div>}
        {wide && pane === 'main' && <div data-print="hide"><Button variant="ghost" onClick={() => openSplit(links.adjustments())}>Show adjustments beside calculator</Button></div>}
      </div>
      <div className={s.stack}>
        <Result label={(has('reading') ? '' : 'Example · ') + (reverse ? 'Voltage across one element' : 'Idling current through one element')}
          value={output !== null && Number.isFinite(output) ? fmt(output) + (reverse ? ' mV' : ' mA') : 'n/a'}>
          {output === null && <div>Enter a non-negative reading and select a documented resistor.</div>}
          {expected && <div className={s.chips}>
            <span className="mono">{fmt(expected.min)}–{fmt(expected.max)} mV</span>
            <SourceChip of={channel} />
            {status !== 'unknown' && <Badge tone={status === 'ok' ? 'ok' : 'warn'}>{statusLabel}</Badge>}
          </div>}
          {expected && ohms !== undefined && ohms > 0 && <div>{fmt(expected.min / ohms)}–{fmt(expected.max / ohms)} mA for one {fmt(ohms)} Ω element. <Derived basis="Printed millivolt range divided by the resistance of one element in the parts list." /></div>}
        </Result>
        <Formula><code>I (mA) = V (mV) / R (Ω)</code><code>V (mV) = I (mA) × R (Ω)</code></Formula>
        {warmup?.precondition && <BiasOrder printed={warmup.precondition} printedSrc={warmup.preconditionSrc} />}
        {has('reading') && drop !== null && current !== null && Number.isFinite(current) && Number.isFinite(drop) && printedPart && <CaseAction label={`Idling current · ${channel.item} · ${ref}`}
          measurement={{
            node: `${board}:${ref}`, label: `Idling current · ${channel.item} · ${ref}`, value: drop, unit: 'mV', expected,
            note: `${fmt(current)} mA through one ${fmt(ohms!)} Ω element.`, src: channel.src,
          }} />}
      </div>
    </div>
  </div>;
}

interface SelectorTable {
  position: string;
  pdfPage: number;
  bbox?: Bbox;
  rows?: (Provenanced & { channel: string; min: string; asRead?: string })[];
}
interface RearPanels {
  impedanceSelector?: Provenanced & { tables?: SelectorTable[] };
  impedanceSelectorWarning?: Provenanced & { plain?: string; text?: string };
}
const ownerManual = 'https://data.yamaha.com/files/download/other_assets/6/313916/DSP-A1.pdf#page=22';

function tableSource(table: SelectorTable) {
  return { pdfPage: table.pdfPage, bbox: table.bbox };
}

export function SpeakerSelector() {
  const { get, set } = useFields();
  const { data, loading } = useData<RearPanels>('manual/rear-panels');
  if (loading) return <Skeleton lines={4} label="Loading impedance selector tables" />;
  const selector = data?.impedanceSelector;
  const tables = selector?.tables?.filter((table) => table.rows?.length) ?? [];
  if (!tables.length) return <EmptyState title="Impedance selector tables unavailable" missing={['data/manual/rear-panels.json']} />;
  const warning = data?.impedanceSelectorWarning;
  const channels = [...new Set(tables.flatMap((table) => table.rows?.map((row) => row.channel) ?? []))];
  const channel = channels.includes(get('channel')) ? get('channel') : channels[0]!;
  const singleCenter = channel === 'CENTER A OR B';
  const dualCenter = channel === 'CENTER A+B';
  const channelName = (name: string) => name === 'CENTER A OR B' ? 'CENTER A OR B · one speaker' : name === 'CENTER A+B' ? 'CENTER A+B · two speakers' : name;
  const speakerRaw = get('ohms', '8');
  const speakerTwoRaw = get('ohms2', '8');
  const first = parseOhms(speakerRaw);
  const second = dualCenter ? parseOhms(speakerTwoRaw) : first;
  const input = first !== null && first > 0 && second !== null && second > 0 ? Math.min(first, second) : null;
  const readings = tables.map((table) => {
    const row = table.rows?.find((item) => item.channel === channel);
    const left = table.position.startsWith('left');
    const external = left && channel === 'FRONT EFFECT' && row?.uncertain;
    const limits = external ? 6 : row ? parseOhms(row.min) : null;
    return { table, row, side: left ? 'Left' : 'Right', limits, external };
  });
  return <div className={s.stack}>
    <Callout tone="warn" title="Switch the amplifier off first">
      Moving the impedance selector with power on can damage the amplifier. {warning?.src && <SourceChip of={warning} />}
    </Callout>
    <p className={s.help}>{SW701.text} <SourceChip src={SW701.src} what="SW701 on the DSP (6) sheet" /></p>
    <Field label="Speaker terminals"><select value={channel} onChange={(event) => set({ channel: event.target.value })}>
      {channels.map((name) => <option key={name} value={name}>{channelName(name)}</option>)}
    </select></Field>
    <div className={s.fields}>
      <Field label={dualCenter ? 'CENTER A rating (Ω)' : singleCenter ? 'Center speaker rating (Ω)' : 'Lowest rating on these terminals (Ω)'}>
        <input inputMode="decimal" value={speakerRaw} onChange={(event) => set({ ohms: event.target.value })} />
      </Field>
      {dualCenter && <Field label="CENTER B rating (Ω)"><input inputMode="decimal" value={speakerTwoRaw} onChange={(event) => set({ ohms2: event.target.value })} /></Field>}
    </div>
    <p className={s.help}>Use the nominal rating written on the speaker. Check every speaker group you plan to connect against the same switch position.</p>
    <div className={s.columns}>
      {readings.map(({ table, row, side, limits, external }) => {
        const comparison = input !== null && limits !== null;
        const meets = comparison && input >= limits;
        return <Result key={table.position} label={side + ' position'} value={comparison ? (meets ? 'Meets minimum' : 'Below minimum') : 'n/a'}>
          {limits !== null ? <><span className="mono">{fmt(limits)} Ω minimum per speaker</span> <SourceChip src={tableSource(table)} />
            {external && <> <SourceChip kind="external" url={ownerManual} sourceTitle="Yamaha DSP-A1 owner’s manual, p. 19" />
              <div><Badge tone="warn">Check</Badge> The service scan reads {row?.min}. The owner’s manual specifies 6 Ω.</div></>}</>
            : row && <><span>{row.min}</span> <SourceChip src={tableSource(table)} /></>}
          {row && !external && <Check fact={row} />}
          {input === null && <div>Enter the speaker’s rating in ohms.</div>}
        </Result>;
      })}
    </div>
    <Formula><code>Speaker rating (Ω) ≥ minimum per speaker (Ω)</code>
      <Explain reading={false} beginner="A smaller ohm rating makes the amplifier supply more current. For two center speakers, compare both ratings separately with the CENTER A+B limit."
        technician="Compare each nominal impedance with the stated terminal-group limit. The table is specified per speaker."
        source={{ kind: 'derived', basis: 'Rear-panel table uses the label MIN./SPEAKER for each group.', confidence: 'high' }} />
    </Formula>
    <details className={s.details}>
      <summary>Rear-panel impedance tables</summary>
      {selector?.uncertain && <div className={s.check}><Check fact={selector} /> <SourceChip of={selector} /></div>}
      <div className={s.tableBox}>
        <table className={s.table} aria-label="Service-manual impedance limits">
          <thead><tr><th scope="col">Terminals</th>
            {readings.map(({ table, side }) => <th key={side} scope="col">{side} <SourceChip src={tableSource(table)} /></th>)}</tr></thead>
          <tbody>{channels.map((name) => <tr key={name}><th scope="row">{name}</th>
            {tables.map((table) => {
              const entry = table.rows?.find((row) => row.channel === name);
              return <td key={table.position}><span className="mono" title={entry?.asRead}>{entry?.min ?? 'n/a'}</span> {entry && <Check fact={entry} />}</td>;
            })}
          </tr>)}</tbody>
        </table>
      </div>
      <div className={s.actions} data-print="hide">
        <Button variant="ghost" onClick={() => downloadText('speaker-impedance-tables.csv', toCsv(
          ['Terminals', ...readings.map(({ side }) => side)],
          channels.map((name) => [name, ...tables.map((table) => table.rows?.find((entry) => entry.channel === name)?.min ?? '')]),
        ))}>Export CSV</Button>
      </div>
    </details>
    {input !== null && <CaseAction label={`Speaker impedance · ${channel}`}
      note={`${fmt(input)} Ω lowest speaker rating. ${readings.map(({ side, limits }) => side + ': ' + (limits === null ? 'unavailable' : input >= limits ? 'meets minimum' : 'below minimum')).join(', ')}.`} />}
  </div>;
}
