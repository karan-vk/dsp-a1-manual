import { Link } from 'react-router';
import { Button, Callout, Card, EmptyState, Section, SourceChip } from '../../ui/index.ts';
import { useData } from '../../lib/data.ts';
import { openSource } from '../../lib/provenance.ts';
import { downloadText, toCsv } from '../../lib/utils.ts';
import type { Bbox, SrcObject } from '../../lib/types.ts';
import type { DspColumn, DspData, Program } from './data.ts';
import { AnchorTarget, CheckMark, DataNotice, FactText, PinButton, SpecsPage, useField } from './Shared.tsx';
import s from './Specs.module.css';

const valueOf = (program: Program, column: DspColumn) => program.values?.[column.key];
const programLabel = (program: Program) => `${program.group} · ${program.name}`;

function cellSource(program: Program, column: DspColumn): SrcObject {
  const row = program.src.bbox;
  const col = column.src.bbox;
  if (!row || !col || program.src.pdfPage !== column.src.pdfPage) return program.src;
  const bbox: Bbox = [row[0], col[1], row[2], col[3]];
  return { ...program.src, bbox };
}

export function Component() {
  const state = useData<DspData>('manual/dsp-programs');
  const data = state.data;
  const programs = data?.programs ?? [];
  const columns = data?.columns ?? [];
  const [leftId, setLeft] = useField('a', '');
  const [rightId, setRight] = useField('b', '');
  const [query, setQuery] = useField('q', '');
  const [sort, setSort] = useField('sort', 'manual');
  const left = programs.find((program) => String(program.no) === leftId);
  const right = programs.find((program) => String(program.no) === rightId);
  const reverse = sort.startsWith('-');
  const sortKey = reverse ? sort.slice(1) : sort;
  const sortColumn = columns.find((column) => column.key === sortKey);
  const ordering = (key: string) => sortKey === key ? (reverse ? 'descending' : 'ascending') : undefined;
  const toggleSort = (key: string) => setSort(key === sortKey && !reverse ? `-${key}` : key);
  const filtered = programs.filter((program) => programLabel(program).toLowerCase().includes(query.trim().toLowerCase()));
  const rows = [...filtered].sort((a, b) => {
    const av = sortColumn ? valueOf(a, sortColumn) : undefined;
    const bv = sortColumn ? valueOf(b, sortColumn) : undefined;
    if (sortColumn && (av == null || bv == null)) return Number(av == null) - Number(bv == null) || a.no - b.no;
    const order = sortColumn ? Number.parseFloat(av ?? '') - Number.parseFloat(bv ?? '') :
      sortKey === 'name' ? a.name.localeCompare(b.name) :
      sortKey === 'group' ? a.group.localeCompare(b.group) : a.no - b.no;
    return (reverse ? -order : order) || a.no - b.no;
  });

  const exportTable = () => downloadText('dsp-a1-dsp-presets.csv', toCsv(
    ['DSP program', 'Program type', ...columns.map((column) => column.label)],
    rows.map((row) => [row.group, row.name, ...columns.map((column) => valueOf(row, column))]),
  ));

  return (
    <SpecsPage title="DSP programs" lede="Look up factory sound-field presets, or compare two programs parameter by parameter."
      actions={<SourceChip src={data?.tableSrc} />}>
      <AnchorTarget ready={Boolean(data)} />
      {programs.length && columns.length && data ? <>
        <Section title="Compare programs" id="compare">
          <div className={s.filterbar} data-print="hide">
            <ProgramPicker label="Program A" programs={programs} program={left} onChange={setLeft} />
            <ProgramPicker label="Program B" programs={programs} program={right} onChange={setRight} />
          </div>
          {left && right ? <Comparison a={left} b={right} columns={columns} /> :
            <p className={s.caption}>Choose two programs here or use the A and B buttons in the table.</p>}
        </Section>
        <Section title="Factory preset table" id="presets" actions={<Button onClick={exportTable}>Export CSV</Button>}
          aside={<span aria-live="polite">{rows.length} programs · {columns.length} parameter columns</span>}>
          <div className={s.filterbar} data-print="hide">
            <label>Find a program
              <input type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Hall, Spectacle, Jazz…" />
            </label>
            <label>Sort by
              <select value={sortKey} onChange={(event) => setSort(event.target.value)}>
                <option value="manual">Manual row order</option>
                <option value="name">Program type</option>
                <option value="group">DSP program</option>
                {columns.map((column) => <option key={column.key} value={column.key}>{column.label}</option>)}
              </select>
            </label>
            <Button pressed={reverse} onClick={() => toggleSort(sortKey)}>{reverse ? 'Descending' : 'Ascending'}</Button>
          </div>
          <p className={s.caption}>Scroll the table to see all parameters. A dash marks an empty cell in the manual.
            {' '}<SourceChip src={data.tableSrc} /></p>
          {rows.length ? <div className={s.scrollTable} role="region" tabIndex={0} aria-label="Scrollable DSP factory preset table">
            <table className={`${s.table} ${s.matrix}`}>
              <thead><tr>
                <th scope="col" aria-sort={ordering('name')}>
                  <button onClick={() => toggleSort('name')}>Program type {orderMark(ordering('name'))}</button>
                </th>
                <th scope="col" aria-sort={ordering('group')}>
                  <button onClick={() => toggleSort('group')}>DSP program {orderMark(ordering('group'))}</button>
                </th>
                <th scope="col">Compare</th>
                {columns.map((column) => <th scope="col" key={column.key} aria-sort={ordering(column.key)}>
                  <button onClick={() => toggleSort(column.key)}>{column.label} {orderMark(ordering(column.key))}</button>
                </th>)}
                <th scope="col">Source</th>
              </tr></thead>
              <tbody>{rows.map((program) => (
                <tr key={program.no} data-selected={left === program || right === program}>
                  <th scope="row">{program.name}</th><td>{program.group}</td>
                  <td><div className={s.tableButtons}>
                    <button type="button" aria-label={`Compare ${programLabel(program)} as A`} aria-pressed={left === program}
                      onClick={() => setLeft(left === program ? '' : String(program.no))}>A</button>
                    <button type="button" aria-label={`Compare ${programLabel(program)} as B`} aria-pressed={right === program}
                      onClick={() => setRight(right === program ? '' : String(program.no))}>B</button>
                  </div></td>
                  {columns.map((column) => <td key={column.key}>
                    <button className={s.valueButton} aria-label={`Manual cell: ${program.name}, ${column.label}, ${valueOf(program, column) ?? 'blank'}`}
                      onClick={() => openCell(program, column)}>{valueOf(program, column) ?? 'n/a'}</button>
                  </td>)}
                  <td><SourceChip src={program.src} what={program.name} /></td>
                </tr>
              ))}</tbody>
            </table>
          </div> : <EmptyState compact title="No programs match this search"
            actions={<Button onClick={() => setQuery('')}>Clear search</Button>} />}
          {left && right && <a href="#compare">View the selected programs side by side</a>}
          <p className={s.caption}>The printed table does not assign numbers to these rows.
            {' '}<SourceChip src={data.tableSrc} /> <SourceChip kind="derived" basis="The two left columns contain group names and program types only."
              confidence="high" /></p>
        </Section>
        <Section title="What the parameters do" id="parameters">
          <div className={s.twoCol}>
            {columns.map((column) => (
              <Card key={column.key} className={s.parameter}>
                <div className={s.heading}><h3 className="mono">{column.label}</h3><SourceChip src={column.src} /></div>
                {column.key === 'P. LIVENESS' && <CheckMark fact={{ src: column.src, uncertain: true,
                  note: 'The condensed heading can look like “P. UVENESS”. Read as P. LIVENESS by comparison with S. LIVENESS.' }} />}
                {column.meaning && <p>{column.meaning} <SourceChip kind={column.meaningKind ?? 'general'}
                  confidence={column.confidence} basis="The service manual specifies values and limits. The explanation describes how the setting affects the sound." /></p>}
                <dl className={s.menuValues}>
                  <div><dt>Minimum</dt><dd>{column.min ?? 'n/a'}</dd></div>
                  <div><dt>Maximum</dt><dd>{column.max ?? 'n/a'}</dd></div>
                  <div><dt>Step</dt><dd>{column.step ?? 'n/a'}</dd></div>
                </dl>
              </Card>
            ))}
          </div>
          <details className={s.disclosure}><summary>Input signal types and patterns in the presets</summary>
            <div className={s.stack}>
              {data.inputSignals?.map((item) => <p key={item.label}><b className="mono">{item.label}</b> · {item.meaning}
                {' '}<SourceChip of={item} /></p>)}
              {data.observations?.map((item) => <FactText key={item.text} fact={item} />)}
              {data.groups?.map((item) => <p key={item.name}><b className="mono">{item.name}</b> · {item.explain}
                {' '}<SourceChip of={item} /></p>)}
            </div>
          </details>
        </Section>
        <VideoOverlay data={data} />
      </> : <DataNotice state={state} file="dsp-programs" title="DSP parameter table" />}
    </SpecsPage>
  );
}

const orderMark = (sort?: 'ascending' | 'descending') => sort === 'ascending' ? '↑' : sort === 'descending' ? '↓' : '↕';

function openCell(program: Program, column: DspColumn) {
  openSource(cellSource(program, column), `${program.name} · ${column.label}`);
}

function ProgramPicker({ label, programs, program, onChange }: {
  label: string; programs: Program[]; program?: Program; onChange: (value: string) => void;
}) {
  return <label className={s.programPicker}>{label}
    <select value={program?.no ?? ''} onChange={(event) => onChange(event.target.value)}>
      <option value="">Choose a program</option>
      {programs.map((row) => <option key={row.no} value={row.no}>{programLabel(row)}</option>)}
    </select>
  </label>;
}

function Comparison({ a, b, columns }: { a: Program; b: Program; columns: DspColumn[] }) {
  const [mode, setMode] = useField('differences', '');
  const comparable = columns.filter((column) => valueOf(a, column) != null || valueOf(b, column) != null);
  const changes = comparable.filter((column) => valueOf(a, column) !== valueOf(b, column));
  const shown = mode === 'only' ? changes : comparable;
  return <Card className={s.comparison}>
    <div className={s.heading}>
      <p aria-live="polite">{changes.length} differing parameters</p>
      <Button size="sm" pressed={mode === 'only'} onClick={() => setMode(mode === 'only' ? '' : 'only')}>Differences only</Button>
    </div>
    {shown.length ? <div className={s.scrollTable}>
      <table className={`${s.table} ${s.compareTable}`}>
        <thead><tr><th scope="col">Parameter</th>
          <th scope="col">A · {a.name} <SourceChip src={a.src} /></th>
          <th scope="col">B · {b.name} <SourceChip src={b.src} /></th></tr></thead>
        <tbody>{shown.map((column) => {
          const difference = valueOf(a, column) !== valueOf(b, column);
          return <tr key={column.key} data-different={difference}>
            <th scope="row">{column.label}{difference && <small>Differs</small>}</th>
            <td><button className={s.valueButton} onClick={() => openCell(a, column)}>{valueOf(a, column) ?? 'n/a'}</button></td>
            <td><button className={s.valueButton} onClick={() => openCell(b, column)}>{valueOf(b, column) ?? 'n/a'}</button></td>
          </tr>;
        })}</tbody>
      </table>
    </div> : <p>These programs have the same published presets.</p>}
    <PinButton label={`DSP comparison · ${a.name} / ${b.name}`} />
  </Card>;
}

function VideoOverlay({ data }: { data: DspData }) {
  const table = data.otherTables?.[0];
  if (!table) return null;
  return (
    <Section title="On-screen display over video" id="superimposing" actions={<SourceChip src={table.src} />}>
      <p>“Superimposing” means the amplifier adds its menus and status text to the TV picture.
        The table shows which output carries that text for each input and monitor connection.
        {' '}<SourceChip kind={table.explainsKind ?? 'derived'} src={table.src} basis={table.basis} confidence={table.confidence} /></p>
      <div className={s.scrollTable} role="region" tabIndex={0} aria-label="Scrollable superimposing table">
        <table className={s.table}>
          <thead><tr><th scope="col">Case</th>{table.columns?.map((column) =>
            <th scope="col" key={column.key}>{column.label}</th>)}<th scope="col">Source</th></tr></thead>
          <tbody>{table.rows?.map((row) => <tr key={`${row.case}-${row.cells[0]}`}>
            <th scope="row">{row.case}</th>
            {row.cells.map((cell, index) => <td key={index}>{cell}</td>)}
            <td><SourceChip src={row.src} /><CheckMark fact={row} /></td>
          </tr>)}</tbody>
        </table>
      </div>
      <Callout title="Check source · case 5, composite output" tone="warn">
        The V row prints <span className="mono">X (On screen)</span>. The scan keeps the X visible. The table’s other rows suggest
        an O may have been intended.
        {' '}<SourceChip src={table.rows?.find((row) => row.case === 5 && row.uncertain)?.src} />
        {' '}<SourceChip kind="derived" basis="The other cells naming a display mode use O." confidence="medium" />
      </Callout>
      <details className={s.disclosure}><summary>How to read the six cases</summary>
        <div className={s.stack}>{table.columns?.map((column) => <p key={column.key}><b>{column.label}</b> · {column.meaning}
          {' '}<SourceChip kind="derived" src={table.src} basis="Interpretation of the table header and legend." /></p>)}
          {table.cases?.map((item) => <div key={item.case}><h3>Case {item.case}</h3><FactText fact={item} /></div>)}</div>
      </details>
      <div className={s.stack}>{data.legend?.map((item) => <div key={item.text}>
        <FactText fact={item} />
        {item.note && <CheckMark fact={{ ...item, uncertain: true }} />}
      </div>)}</div>
      <div className={s.actions}><Link to="/specs/set-menu#menu-10">SET MENU item 10</Link>
        <PinButton label="On-screen display routing" target="/specs/dsp-programs#superimposing" /></div>
    </Section>
  );
}
