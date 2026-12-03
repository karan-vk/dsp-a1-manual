import { useEffect, useRef, useState, type ReactNode } from 'react';
import { Link } from 'react-router';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import { appliesToMarket } from '../../lib/markets.ts';
import { useMarket } from '../../lib/settings.ts';
import { downloadText, toCsv } from '../../lib/utils.ts';
import type { PartRow, Src } from '../../lib/types.ts';
import { Button, EmptyState, Explain, MarketTag, Skeleton, SourceChip } from '../../ui/index.ts';
import { parseOhms, resistorElements, type PartsExtra, type ChipResistor, type CarbonResistor } from './PartData.ts';
import { CaseAction, Check, Derived, Field, Formula, Result, fmt, useFields } from './shared.tsx';
import s from './Tools.module.css';

const digits = ['Black', 'Brown', 'Red', 'Orange', 'Yellow', 'Green', 'Blue', 'Violet', 'Grey', 'White'];
const multipliers = [...digits, 'Gold', 'Silver'];
const tolerances = { Brown: 1, Red: 2, Green: 0.5, Blue: 0.25, Violet: 0.1, Grey: 0.05, Gold: 5, Silver: 10 };
const toleranceColours = Object.keys(tolerances);

function ResistorPreview({ colors }: { colors: string[] }) {
  const ref = useRef<HTMLCanvasElement>(null);
  const key = colors.join(',');
  useEffect(() => {
    const canvas = ref.current;
    const cx = canvas?.getContext('2d');
    if (!canvas || !cx) return;
    const bands = key.split(',');
    cx.clearRect(0, 0, canvas.width, canvas.height);
    // These colours describe the physical component rather than the interface theme.
    cx.fillStyle = 'silver';
    cx.fillRect(0, 37, 480, 4);
    cx.beginPath();
    cx.roundRect(70, 9, 340, 60, 20);
    cx.fillStyle = 'wheat';
    cx.fill();
    cx.save();
    cx.clip();
    bands.forEach((color, index) => {
      const tolerance = index === bands.length - 1;
      cx.fillStyle = color.toLowerCase();
      cx.fillRect(tolerance ? 352 : 101 + index * (bands.length === 5 ? 57 : 71), 9, 26, 60);
    });
    cx.restore();
  }, [key]);
  return <div className={s.bandPreview}><canvas ref={ref} width={480} height={78} aria-hidden="true" /></div>;
}

function BandSelect({ label, value, options, onChange }: { label: string; value: string; options: string[]; onChange: (value: string) => void }) {
  return <Field label={label}><select value={value} onChange={(event) => onChange(event.target.value)}>
    {options.map((color) => <option key={color}>{color}</option>)}
  </select></Field>;
}

function selected(value: string, options: string[], fallback: string) {
  return options.find((color) => color.toLowerCase() === value.toLowerCase()) ?? fallback;
}

function formatOhms(ohms: number) {
  if (ohms >= 1e9) return fmt(ohms / 1e9) + ' GΩ';
  if (ohms >= 1e6) return fmt(ohms / 1e6) + ' MΩ';
  if (ohms >= 1e3) return fmt(ohms / 1e3) + ' kΩ';
  return fmt(ohms) + ' Ω';
}

export function Resistor() {
  const { get, has, set } = useFields();
  const five = get('bands') === '5';
  const one = selected(get('one'), digits.slice(1), 'Yellow');
  const two = selected(get('two'), digits, 'Violet');
  const three = selected(get('three'), digits, 'Black');
  const multiplier = selected(get('mult'), multipliers, five ? 'Brown' : 'Red');
  const tolerance = selected(get('tol'), toleranceColours, five ? 'Brown' : 'Gold') as keyof typeof tolerances;
  const colors = [one, two, ...(five ? [three] : []), multiplier, tolerance];
  const significant = Number((five ? colors.slice(0, 3) : colors.slice(0, 2)).map((color) => digits.indexOf(color)).join(''));
  const exponent = multiplier === 'Gold' ? -1 : multiplier === 'Silver' ? -2 : digits.indexOf(multiplier);
  const ohms = significant * 10 ** exponent;
  const percent = tolerances[tolerance];
  const answer = formatOhms(ohms);
  const query = get('value', String(ohms));
  return <div className={s.stack}>
    <div className={s.columns}>
      <div className={s.stack}>
        <Field label="Number of bands"><select value={five ? '5' : '4'} onChange={(event) => set({ bands: event.target.value })}>
          <option value="4">4 bands</option><option value="5">5 bands</option>
        </select></Field>
        <ResistorPreview colors={colors} />
        <div className={s.bandFields}>
          <BandSelect label="First digit" value={one} options={digits.slice(1)} onChange={(value) => set({ one: value })} />
          <BandSelect label="Second digit" value={two} options={digits} onChange={(value) => set({ two: value })} />
          {five && <BandSelect label="Third digit" value={three} options={digits} onChange={(value) => set({ three: value })} />}
          <BandSelect label="Multiplier" value={multiplier} options={multipliers} onChange={(value) => set({ mult: value })} />
          <BandSelect label="Tolerance" value={tolerance} options={toleranceColours} onChange={(value) => set({ tol: value })} />
        </div>
      </div>
      <div className={s.stack}>
        <Result label="Nominal resistance" value={answer}>
          <span className="mono">±{percent}%</span> · {formatOhms(ohms * (1 - percent / 100))} to {formatOhms(ohms * (1 + percent / 100))}
        </Result>
        <Formula><code>{significant} × 10^{exponent} Ω</code>
          <Explain reading={false} beginner="Read from the end opposite the tolerance stripe, which is usually set apart. Join the digit bands, then apply the multiplier."
            technician="R = significant digits × 10^multiplier. Limits are R × (1 ± tolerance / 100)." />
          <SourceChip kind="external" sourceTitle="Vishay resistor colour-code calculator" url="https://wwwlegacy.vishay.com/en/resistors/color-code-calculator/" />
        </Formula>
        <CaseAction label="Resistor colour-code result" note={colors.join(', ') + ' → ' + answer + ' ±' + percent + '%'} />
      </div>
    </div>
    <div className={`${s.stack} ${s.division}`}>
      <h3 className={s.subheading}>DSP-A1 resistor lookup</h3>
      <div className={s.fields}>
        <Field label="Resistance to find"><input type="search" value={query} placeholder="e.g. 4.7 kΩ or 4k7" onChange={(event) => set({ value: event.target.value })} /></Field>
      </div>
      {has('value') && <div><Button variant="secondary" onClick={() => set({ value: null })}>Use decoded resistance</Button></div>}
      <ResistorMatches query={query} />
    </div>
  </div>;
}

function ResultTable({ headers, rows, name, label }: {
  headers: string[];
  rows: { key: string; cells: ReactNode[]; csv: string[]; dim?: boolean }[];
  name: string;
  label: string;
}) {
  const [limit, setLimit] = useState(8);
  if (!rows.length) return null;
  return <div className={s.stack}>
    <div className={s.tableBox}>
      <table className={s.table} aria-label={label}>
        <thead><tr>{headers.map((head) => <th scope="col" key={head}>{head}</th>)}</tr></thead>
        <tbody>{rows.slice(0, limit).map((row) => <tr key={row.key} data-market-mismatch={row.dim || undefined}>
          {row.cells.map((cell, i) => <td key={headers[i]}>{cell}</td>)}
        </tr>)}</tbody>
      </table>
    </div>
    <div className={s.actions} data-print="hide">
      {rows.length > limit && <Button variant="secondary" onClick={() => setLimit(limit + 20)}>Show more ({rows.length - limit})</Button>}
      <Button variant="ghost" onClick={() => downloadText(name + '.csv', toCsv(headers, rows.map((row) => row.csv)), 'text/csv')}>Export CSV</Button>
    </div>
  </div>;
}

function printedPage(src: Src | undefined) {
  return src && !Array.isArray(src) ? String(src.manualPage ?? src.pdfPage) : src ? 'PDF ' + src[0] : '';
}

function boardRows(rows: PartRow[], market: ReturnType<typeof useMarket>) {
  return rows.map((row, i) => ({
    key: row.board + ':' + row.ref + ':' + row.partNo + ':' + i,
    dim: !appliesToMarket(row.markets, market),
    cells: [
      row.ref ? <Link className="mono" to={links.part(row.board, row.ref)}>{row.board} · {row.ref}</Link> : <span>{row.board}</span>,
      <span className="mono">{row.partNo}</span>,
      <><span className="mono">{row.type} {row.desc}</span> {row.safety && <span className={s.help}>Safety part</span>} <Check fact={row} /></>,
      row.markets?.length ? <MarketTag codes={row.markets} showAll /> : 'All',
      <SourceChip of={row} />,
    ],
    csv: [row.board + (row.ref ? ' · ' + row.ref : ''), row.partNo, [row.type, row.desc, row.safety ? 'Safety part' : '', row.note].filter(Boolean).join(' '), row.markets?.join('/') ?? 'All', printedPage(row.src)],
  }));
}

const boardHeaders = ['Board · ref', 'Part no.', 'Description', 'Markets', 'Source'];
const sameValue = (a: number, b: number) => Math.abs(a - b) <= 1e-9 * Math.max(Math.abs(a), Math.abs(b));

function chipRows(rows: ChipResistor[]) {
  return rows.map((row) => {
    const src = Array.isArray(row.src) && row.src.length === 5
      ? { pdfPage: row.src[0], manualPage: 91, bbox: [row.src[1], row.src[2], row.src[3], row.src[4]] as [number, number, number, number] }
      : row.src;
    return {
      key: row.partNo,
      cells: [<span className="mono">{row.partNo}</span>, <span className="mono">{row.type} {row.value} {row.rating}</span>, <><Check fact={row} /> <SourceChip src={src} /></>],
      csv: [row.partNo, [row.type, row.value, row.rating].filter(Boolean).join(' '), printedPage(src)],
    };
  });
}

function carbonRows(rows: CarbonResistor[]) {
  return rows.map((row) => ({
    key: row.value,
    cells: [
      <span className="mono">{row.value}</span>,
      <span className="mono">{row.partNo_quarterW ?? 'n/a'}</span>,
      <span className="mono">{row.partNo_sixthW ?? (row.sixthW_printed ? row.sixthW_printed + ' (no number printed)' : 'n/a')}</span>,
      <div className={s.chips}><SourceChip of={row} /><Check fact={row} /></div>,
    ],
    csv: [row.value, row.partNo_quarterW ?? '', row.partNo_sixthW ?? row.sixthW_printed ?? '', [printedPage(row.src), row.note].filter(Boolean).join(' · ')],
  }));
}

function ResistorMatches({ query }: { query: string }) {
  const parts = useData('derived/parts');
  const extras = useData<PartsExtra>('manual/parts-d');
  const market = useMarket();
  const data = extras.data;
  const resistance = parseOhms(query);
  if (resistance === null) return <p className={s.help}>Enter a resistance such as 4700, 4.7 kΩ or 4k7. Use uppercase M for megohms.</p>;
  if (parts.loading || extras.loading) return <Skeleton lines={2} label="Loading resistor lists" />;
  const fitted = (parts.data?.rows ?? []).filter((row) => resistorElements(row).some((value) => sameValue(value, resistance)));
  const chip = data?.chipResistors?.rows?.filter((row) => sameValue(row.ohms, resistance)) ?? [];
  const carbon = data?.carbonResistors?.rows?.filter((row) => sameValue(row.ohms, resistance)) ?? [];
  const carbonNote = data?.crossRefs?.find(({ pointsTo }) => pointsTo === 'carbonResistors');
  const incomplete = [!parts.data?.rows && 'data/derived/parts.json', (!data?.chipResistors?.rows || !data.carbonResistors?.rows) && 'data/manual/parts-d.json'].filter((file): file is string => Boolean(file));
  return <>
    {incomplete.length > 0 && <EmptyState compact title="Some resistor lists are unavailable" missing={incomplete} />}
    {!fitted.length && !chip.length && !carbon.length && incomplete.length === 0 && <EmptyState compact title={`No listed resistor at ${formatOhms(resistance)}`} />}
    {fitted.length > 0 && <div className={s.stack}>
      <h4 className={s.subheading}>Board parts · {fitted.length}</h4>
      <ResultTable key={resistance} name="board-resistors" label="Board resistors" headers={boardHeaders} rows={boardRows(fitted, market)} />
    </div>}
    {chip.length > 0 && <div className={s.stack}>
      <h4 className={s.subheading}>Chip resistor table · {chip.length}</h4>
      <ResultTable key={resistance} name="chip-resistors" label="Chip resistors" headers={['Part no.', 'Description', 'Source']} rows={chipRows(chip)} />
    </div>}
    {carbon.length > 0 && <div className={s.stack}>
      <h4 className={s.subheading}>Carbon resistor table · {carbon.length}</h4>
      <ResultTable key={resistance} name="carbon-resistors" label="Carbon resistors" headers={['Resistance', '1/4 W part no.', '1/6 W part no.', 'Source']} rows={carbonRows(carbon)} />
    </div>}
    {carbonNote && <p className={s.help}>The manual lists ordinary 1/4 W and 1/6 W carbon resistors in a separate order-number table. <SourceChip of={carbonNote} /></p>}
  </>;
}

const capUnits: Record<string, number> = { p: 1, n: 1e3, u: 1e6, m: 1e9, f: 1e12 };
const capSource = 'https://content.kemet.com/datasheets/F3101_MIL-PRF-20.pdf#page=8';
const capTolerance: Record<string, string> = { J: '±5%', K: '±10%', M: '±20%' };
const numeric = '(\\d+(?:\\.\\d+)?|\\.\\d+)';

function decodeCapacitor(raw: string) {
  const marking = raw.trim().replace(/[μµ]/g, 'u');
  const text = marking.replace(/\s+/g, '');
  const embedded = marking.match(/^(\d+)([pnu])(\d+)f?(?:\s+((?:\d+(?:\.\d+)?|\.\d+)\s*V))?$/i);
  if (embedded) {
    const pf = Number(embedded[1] + '.' + embedded[3]) * capUnits[embedded[2]!.toLowerCase()]!;
    return { pf, volts: embedded[4]?.replace(/\s+/g, '').toUpperCase(), tolerance: '' };
  }
  const literal = text.match(new RegExp('^' + numeric + '([pnum]f?|f)(' + numeric + 'V)?$', 'i'));
  if (literal) {
    const pf = Number(literal[1]) * capUnits[literal[2]!.toLowerCase()[0]!]!;
    return { pf, volts: literal[3]?.toUpperCase(), tolerance: '' };
  }
  const code = text.match(/^([1-9]\d)([0-79])([JKM])?((?:\d+(?:\.\d+)?|\.\d+)V)?$/i);
  if (!code) return null;
  const exponent = code[2] === '9' ? -1 : Number(code[2]);
  return { pf: Number(code[1]) * 10 ** exponent, volts: code[4]?.toUpperCase(), tolerance: capTolerance[code[3]?.toUpperCase() ?? ''], calculation: `${code[1]} × 10^${exponent} pF` };
}

export function Capacitor() {
  const { get, set } = useFields();
  const query = get('code', '104');
  const decoded = decodeCapacitor(query);
  const valid = decoded && Number.isFinite(decoded.pf) && decoded.pf > 0;
  const answer = valid ? (decoded.pf >= 1e6 ? fmt(decoded.pf / 1e6) + ' µF' : decoded.pf >= 1e3 ? fmt(decoded.pf / 1e3) + ' nF' : fmt(decoded.pf) + ' pF') : 'n/a';
  const parts = useData('derived/parts');
  const abbrevs = useData<PartsExtra>('manual/parts-a');
  const example = parts.data?.rows?.find((row) => row.board === 'FUNCTION' && row.ref === 'C20' && row.type === 'C.EL');
  const meaning = abbrevs.data?.abbreviations?.find(({ abbr }) => abbr === example?.type);
  return <div className={s.stack}>
    <div className={s.columns}>
      <div className={s.stack}>
        <Field label="Capacitor marking"><input value={query} onChange={(event) => set({ code: event.target.value })} placeholder="e.g. 104 or 47µ 50V" /></Field>
        <div className={s.actions}>{['104', '47µ 50V', '4n7', '223K'].map((sample) =>
          <Button key={sample} variant="secondary" onClick={() => set({ code: sample })}>{sample}</Button>)}</div>
      </div>
      <div className={s.stack}>
        <Result label="Capacitance" value={answer}>
          {valid ? <><div>{fmt(decoded.pf)} pF · {fmt(decoded.pf / 1e3)} nF · {fmt(decoded.pf / 1e6)} µF</div>
            <div>{decoded.volts ? decoded.volts.replace(/V$/, ' V') : 'Voltage rating not supplied'}{decoded.tolerance ? ' · ' + decoded.tolerance : ''}</div></>
            : 'Enter a three-digit code or a value with a unit. Other markings can depend on the manufacturer.'}
        </Result>
        <Formula><code>{decoded?.calculation ?? '1 µF = 1,000 nF = 1,000,000 pF'}</code>
          <p>For common ceramic codes, the first two digits are the value and the third is the power of ten in pF. A final 9 as the multiplier means divide by 10.</p>
          <SourceChip kind="external" sourceTitle="KEMET ceramic capacitor marking" url={capSource} />
        </Formula>
        {valid && <CaseAction label="Capacitor code result" note={query + ' → ' + answer + (decoded.volts ? ', ' + decoded.volts : '')} />}
      </div>
    </div>
    <div className={`${s.stack} ${s.division}`}>
      <h3 className={s.subheading}>How the Yamaha list describes capacitors</h3>
      {parts.loading || abbrevs.loading ? <Skeleton lines={2} /> : example ?
        <>
          <p><span className="mono">{example.board} · {example.ref}</span> is listed as <span className="mono">{example.partNo} · {example.type} {example.desc}</span>. The description gives the capacitance and rated voltage. <SourceChip of={example} /></p>
          {meaning ? <Explain reading={false} beginner={`${meaning.abbr} means electrolytic capacitor.`} technician={meaning.meaning} text={meaning.meaning} source={meaning} />
            : <EmptyState compact title="Capacitor type legend unavailable" missing={['data/manual/parts-a.json']} />}
          <Link className={s.inlineLink} to={links.part(example.board, example.ref!)}>Open the parts row</Link>
        </> : <EmptyState compact title="Capacitor example unavailable" missing={['data/derived/parts.json']} />}
    </div>
  </div>;
}

const normalizePart = (text: string) => text.replace(/\s+/g, '').toLowerCase();

export function PartNumbers() {
  const { get, set } = useFields();
  const search = get('part', 'iC');
  const query = normalizePart(search);
  const abbrevQuery = get('type').trim().toLowerCase();
  const parts = useData('derived/parts');
  const a = useData<PartsExtra>('manual/parts-a');
  const d = useData<PartsExtra>('manual/parts-d');
  const market = useMarket();
  const boardMatches = query ? (parts.data?.rows ?? []).filter((row) => normalizePart(row.partNo).startsWith(query)) : [];
  const chip = query ? (d.data?.chipResistors?.rows ?? []).filter((row) => normalizePart(row.partNo).startsWith(query)) : [];
  const carbon = query ? (d.data?.carbonResistors?.rows ?? []).filter((row) => [row.partNo_quarterW_compact, row.partNo_sixthW_compact].some((code) => code && normalizePart(code).startsWith(query))) : [];
  const types = new Set(boardMatches.map(({ type }) => type).filter(Boolean));
  const representative = boardMatches.filter((row, index, rows) => rows.findIndex((other) => other.type === row.type) === index).slice(0, 3);
  const sample = query === 'v' ? 'The V prefix occurs on several kinds of parts in this manual. Use the complete order number and the description to identify a component.'
    : query === 'ic' ? 'The entries beginning with lowercase iC are listed as transistors in this manual. Their descriptions give the device numbers beginning with 2SC.'
      : query === 'hj' ? 'The HJ prefix appears in the carbon resistor order table, including many entries in its 1/4 W column.' : null;
  const heading = sample && (boardMatches.length > 0 || carbon.length > 0);
  const abbreviations = a.data?.abbreviations?.filter((item) => [item.abbr, item.meaning, item.explain].some((entry) => entry?.toLowerCase().includes(abbrevQuery))) ?? [];
  return <div className={s.stack}>
    <div className={s.fields}>
      <Field label="Order number or prefix"><input type="search" value={search} onChange={(event) => set({ part: event.target.value })} placeholder="e.g. Vi845600 or HJ" /></Field>
    </div>
    <div className={s.actions}>{['V', 'iC', 'HJ', 'HF', 'RD25'].map((prefix) => <Button key={prefix} pressed={search === prefix} variant="secondary" onClick={() => set({ part: prefix })}>{prefix}</Button>)}</div>
    {parts.loading || d.loading ? <Skeleton lines={3} label="Loading parts tables" /> : <>
      {(!parts.data?.rows || !d.data?.carbonResistors?.rows || !d.data?.chipResistors?.rows) && <EmptyState compact title="Some part-number tables are unavailable"
        missing={[...(!parts.data?.rows ? ['data/derived/parts.json'] : []), ...(!d.data?.carbonResistors?.rows || !d.data?.chipResistors?.rows ? ['data/manual/parts-d.json'] : [])]} />}
      {heading && <div className={s.formula}>
        <p>{sample} <Derived basis="Pattern observed in the matching service manual rows." /></p>
        <div className={s.chips}>{(query === 'hj' ? carbon.slice(0, 1) : representative).map((row, i) => <SourceChip of={row} key={i} />)}</div>
        {query === 'hj' && d.data?.carbonResistors?.partNoPattern?.text && <p className={s.help}>{d.data.carbonResistors.partNoPattern.text} <Derived basis="Digit pattern observed in the printed carbon resistor table. Check the exact printed row before ordering." /></p>}
      </div>}
      {!query && <p className={s.help}>Enter a complete Yamaha order number or its first few characters.</p>}
      {query && !boardMatches.length && !chip.length && !carbon.length && <EmptyState compact title="No part number matches this search" />}
      {boardMatches.length > 0 && <div className={s.stack}>
        <h3 className={s.subheading}>Board parts · {boardMatches.length} {boardMatches.length === 1 ? 'row' : 'rows'} · {types.size} {types.size === 1 ? 'type' : 'types'}</h3>
        <ResultTable key={query} name="part-number-matches" label="Matching board parts" headers={boardHeaders} rows={boardRows(boardMatches, market)} />
      </div>}
      {carbon.length > 0 && <div className={s.stack}><h3 className={s.subheading}>Carbon table · {carbon.length}</h3>
        <ResultTable key={query} name="carbon-part-numbers" label="Matching carbon parts" headers={['Resistance', '1/4 W part no.', '1/6 W part no.', 'Source']} rows={carbonRows(carbon)} /></div>}
      {chip.length > 0 && <div className={s.stack}><h3 className={s.subheading}>Chip table · {chip.length}</h3>
        <ResultTable key={query} name="chip-part-numbers" label="Matching chip parts" headers={['Part no.', 'Description', 'Source']} rows={chipRows(chip)} /></div>}
      {boardMatches.length + carbon.length + chip.length > 0 && <CaseAction label={`Part number lookup · ${search}`} note={`${boardMatches.length} board rows, ${carbon.length} carbon rows, ${chip.length} chip rows`} />}
    </>}
    <div className={`${s.stack} ${s.division}`}>
      <h3 className={s.subheading}>Description abbreviations</h3>
      <Field label="Search type abbreviations"><input type="search" value={get('type')} onChange={(event) => set({ type: event.target.value })} placeholder="e.g. C.EL or ceramic" /></Field>
      {a.loading ? <Skeleton lines={2} /> : !a.data?.abbreviations?.length ? <EmptyState compact title="Abbreviation table unavailable" missing={['data/manual/parts-a.json']} />
        : abbreviations.length === 0 ? <EmptyState compact title="No matching abbreviation" /> : <>
          <p className={s.help}>{abbreviations.length} of {a.data.abbreviations.length} manual abbreviations</p>
          <ResultTable key={abbrevQuery} name="manual-abbreviations" label="Description abbreviations" headers={['Code', 'Meaning', 'Source']} rows={abbreviations.map((item) => ({
            key: item.abbr,
            cells: [<span className="mono">{item.abbr}</span>, item.explain ? <Explain reading={false} beginner={item.explain} technician={item.meaning} text={item.meaning}
              source={{ kind: 'general', basis: 'Plain-language explanation of the printed type abbreviation.', confidence: item.explainConfidence }} /> : item.meaning, <><SourceChip of={item} /><Check fact={item} /></>],
            csv: [item.abbr, item.meaning, printedPage(item.src)],
          }))} />
        </>}
    </div>
  </div>;
}
