import { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate, useParams } from 'react-router';
import { Activity, CircuitBoard, ClipboardList, Search, Workflow } from 'lucide-react';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import { Badge, Button, EmptyState, Explain, Figure, Page, PageHeader, Ref, Section, Skeleton, SourceChip } from '../../ui/index.ts';
import { useChips, pinGroup, schematicPin, shortRoles, voltageLabel, type Chip, type CpuLine, type Pin, type PinItem } from './data.ts';
import { defaultSides, PackageDrawing } from './Package.tsx';
import { BenchSafety, MeasurementDialog, ProbeSheet } from './ProbeSheet.tsx';
import s from './Ics.module.css';

const diagMenus: Record<string, { no: number; sub?: string; label: string }[]> = {
  'function-ic1': [{ no: 9, label: 'AD DATA CHK' }, { no: 11, label: 'CPU version' }],
  'dsp-ic1': [{ no: 10, label: 'Communication status' }, { no: 11, label: 'CPU version' }],
  'dsp-ic2': [{ no: 7, label: 'Test tone' }, { no: 10, label: 'Communication status' }],
  'dsp-ic5': [{ no: 2, label: 'Decoder bypass' }, { no: 3, label: 'Dolby Digital path' }, { no: 10, label: 'Communication status' }],
  'dsp-ic6': [{ no: 10, label: 'Communication status' }],
  'dsp-ic8': [{ no: 10, label: 'Communication status' }],
};

const symptomNames: Record<string, string[]> = {
  'function-ic1': ['No response to the power button', 'Powers on, then shuts off', 'Powers on with no sound', 'Blank front display'],
  'dsp-ic1': ['Digital inputs or sound effects stop working', 'Main and sub controllers lose communication'],
  'dsp-ic2': ['Sound-field effects disappear', 'Test tone is missing from the DSP output'],
};

export function Component() {
  const { id } = useParams();
  const catalog = useChips();
  const chip = catalog.chips.find((c) => c.id === id);
  if (chip) return <ChipDetail key={chip.id} chip={chip} catalog={catalog} />;
  return (
    <Page>
      <PageHeader title="IC pinout" crumbs={[{ label: 'IC pinouts', to: '/ics' }]} />
      {catalog.loading ? <Skeleton lines={5} /> : (
        <EmptyState title="No pinout found for this chip" missing={catalog.unavailable.map((file) => `data/${file}.json`)}
          actions={<Button to="/ics">Browse chips</Button>} />
      )}
    </Page>
  );
}

function ChipDetail({ chip, catalog }: { chip: Chip; catalog: ReturnType<typeof useChips> }) {
  const { hash, search } = useLocation();
  const navigate = useNavigate();
  const [query, setQuery] = useState('');
  const [group, setGroup] = useState('');
  const [preview, setPreview] = useState<number>();
  const [measure, setMeasure] = useState<Pin>();
  const cpu = useData<{ cpuLines?: CpuLine[] }>(chip.id === 'function-ic1' ? 'manual/schematic-p57' : null);
  const rows = chip.pins ?? [];
  const pins = rows.map((row) => ({ row, group: pinGroup(chip, row), schematic: schematicPin(chip, row, cpu.data?.cpuLines?.find((line) => line.pin === row.pin)) }));
  const selected = Number(/^#pin-(\d+)$/.exec(hash)?.[1]) || rows[0]?.pin;
  const searchText = query.trim().toLowerCase();
  const numberSearch = /^\d+$/.test(searchText);
  const matching = pins.filter(({ row, group: name, schematic }) => {
    if (group && group !== name) return false;
    if (!searchText) return true;
    if (numberSearch) return row.pin === Number(searchText);
    return [row.name, row.signal, row.portName, row.nameOnDrawing, row.function, row.explain, schematic.net]
      .some((value) => value?.toLowerCase().includes(searchText));
  });
  const matchingPins = new Set(matching.map(({ row }) => row.pin));
  const current = matchingPins.has(selected ?? 0) ? selected : matching[0]?.row.pin;
  const active = matching.find(({ row }) => row.pin === (preview ?? current));
  const groups = [...new Set(pins.map((item) => item.group))].sort();
  const measurementItem = measure && pins.find(({ row }) => row.pin === measure.pin);
  const sheet = chip.schematicCrossRef ?? chip.schematicRef;
  const protection = catalog.crossLinks?.protection?.filter((item) => item.ic === chip.id) ?? [];
  const menus = diagMenus[chip.id] ?? [];
  const symptoms = catalog.signalChain?.symptomMap?.filter((item) => item.checkFirst.includes(chip.id)) ?? [];
  const diagnosticSymptoms = [...new Set(chip.diagnostics?.flatMap((d) => d.symptoms ?? []) ?? [])];
  const shownSymptoms = symptomNames[chip.id] ?? (symptoms.length ? symptoms.map((item) => item.symptom) : diagnosticSymptoms);
  const sharedNet = catalog.signalChain?.sharedNets?.find((net) => net.pins?.some((p) => p.ic === chip.id && p.pin === active?.row.pin));
  const related = catalog.relatedIcData?.items?.filter((item) => item.controlledBy?.some((control) => control.ic === chip.id));
  const pkg = chip.package;
  const count = pkg?.pinCount ?? rows.length;
  const sides = pkg?.sides ?? (count ? defaultSides(count, pkg?.type === 'QFP') : undefined);

  useEffect(() => {
    if (['#pinout', '#what-it-does', '#bench-checks', '#probe-sheet'].includes(hash)) {
      document.getElementById(hash.slice(1))?.scrollIntoView({ block: 'start' });
    }
  }, [hash]);

  function choose(pin: number) {
    setPreview(undefined);
    navigate(links.ic(chip.id, pin).replace('#', `${search}#`), { replace: true, preventScrollReset: true });
  }

  return (
    <Page width="wide" className={s.detail}>
      <div className={s.screen} data-print="hide">
        <PageHeader
          crumbs={[{ label: 'IC pinouts', to: '/ics' }, { label: chip.partNumber }]}
          title={<span className="mono">{chip.partNumber}</span>} docTitle={`${chip.partNumber} pinout`}
          lede={shortRoles[chip.id] ?? chip.title}
          actions={<><Ref board={chip.board} designator={chip.ref} showBoard /><SourceChip src={chip.headingSrc ?? chip.src} what={chip.partNumber} /></>}
        />
        <div className={s.detailNav}>
          <a href="#pinout" className={s.textLink}>Pinout</a>
          <a href="#what-it-does" className={s.textLink}>What it does</a>
          <a href="#bench-checks" className={s.textLink}>Bench checks</a>
          <a href="#probe-sheet" className={s.textLink}><ClipboardList size={16} aria-hidden="true" /> Probe sheet</a>
          {sheet && <Link className={s.circuitLink} to={links.schematic(sheet.pdfPage, { ref: chip.ref, board: chip.board, focus: sheet.bbox })}><Workflow size={16} aria-hidden="true" /> Schematic</Link>}
        </div>
        <Section id="pinout" title="Pinout" aside={pkg?.type && `${pkg.type} · ${count} pins`}>
          {rows.length > 0 && sides ? (
            <div className={s.workbench}>
              <div className={s.controls}>
                <label className={s.search}><Search size={17} aria-hidden="true" />
                  <input type="search" aria-label="Search pins" placeholder="Search pins by number, name, or function" value={query}
                    onChange={(event) => { setQuery(event.target.value); setPreview(undefined); }} />
                </label>
                <label className={s.filter}>
                  <span className="label">Function</span>
                  <select aria-label="Function group" value={group} onChange={(event) => { setGroup(event.target.value); setPreview(undefined); }}>
                    <option value="">All groups</option>
                    {groups.map((name) => <option key={name}>{name}</option>)}
                  </select>
                </label>
                <output className={s.matches}>{matching.length} / {rows.length} pins</output>
              </div>
              <div className={s.viewer}>
                <figure className={s.figure}>
                  <div className={s.figHead}><span className="label">Package · top view</span>
                    {pkg?.pdfPage && <SourceChip src={{ pdfPage: pkg.pdfPage, bbox: pkg.drawingBbox }} what={`${chip.partNumber} package drawing`} />}
                  </div>
                  <PackageDrawing sides={sides} label={`${count}-pin ${pkg?.type ?? 'IC'} package, top view`}
                    part={chip.partNumber} refLabel={`${chip.board} · ${chip.ref}`} notched={chip.id === 'video-ic12'} pins={rows} selected={current} preview={preview}
                    matches={matchingPins} onPick={choose} onPreview={setPreview} />
                  <figcaption className={s.figCaption}>{pkg?.pin1 ? `Pin 1 · ${pkg.pin1}` : 'Pin 1 is marked on the outline.'}</figcaption>
                  <div className={s.pinMenu}>
                    <label className={s.filter}>
                      <span className="label">Select pin</span>
                      <select aria-label="Select pin" value={selected && matchingPins.has(selected) ? selected : ''} onChange={(event) => choose(Number(event.target.value))} disabled={!matching.length}>
                        <option value="" disabled>{matching.length ? 'Choose a matching pin' : 'No matching pins'}</option>
                        {matching.map(({ row }) => <option key={row.pin} value={row.pin}>{row.pin} · {row.signal ?? row.name}</option>)}
                      </select>
                    </label>
                  </div>
                </figure>
                {active ? <PinDetail key={active.row.pin} chip={chip} item={active} onMeasure={setMeasure} /> : (
                  <div className={s.pinDetail}><EmptyState compact title="No matching pins" /></div>
                )}
              </div>
            </div>
          ) : <EmptyState compact title="Pin rows are unavailable for this chip" />}
          {active && <div className={s.crosslinks}>
            {sharedNet?.pins?.filter((p) => p.ic !== chip.id).map((p) => (
              <Button key={p.ic} to={links.ic(p.ic, p.pin)} icon={<CircuitBoard />}>{catalog.chips.find((c) => c.id === p.ic)?.partNumber ?? p.ic} · pin {p.pin}</Button>
            ))}
            {sharedNet && <SourceChip of={catalog.signalChain} />}
          </div>}
        </Section>
        <Section id="what-it-does" title="What this chip does">
          {chip.role ? <Explain {...chip.role} text={chip.heading} source={{ ...chip.role, src: chip.headingSrc }} /> : <EmptyState compact title="No role description is available" />}
          {chip.boardNote && <p>{chip.boardNote.text} <SourceChip of={chip.boardNote} /></p>}
          {!!related?.length && <div className={s.actions}>
            {related.map((item) => {
              const target = catalog.chips.find((c) => c.id === item.expectedId);
              return target && <Button key={target.id} to={links.ic(target.id)}>{target.partNumber}</Button>;
            })}
            <SourceChip of={catalog.relatedIcData} />
          </div>}
        </Section>
        {chip.blockDiagram && (
          <Section title="Block diagram">
            <div className={s.diagram}>
              <Figure page={chip.blockDiagram.pdfPage} bbox={chip.blockDiagram.bbox} alt={`Internal blocks of ${chip.partNumber}`} />
              <div>
                <Explain beginner={chip.blockDiagram.plain} technician={chip.blockDiagram.description}
                  source={{ kind: 'derived', confidence: chip.blockDiagram.readingConfidence, basis: 'Read from the original block diagram.', src: chip.blockDiagram }} />
                {chip.blockDiagram.readingNote && <p className={s.flag}>Check · {chip.blockDiagram.readingNote}</p>}
              </div>
            </div>
          </Section>
        )}
        <Section id="bench-checks" title="Symptoms and checks">
          {shownSymptoms.length > 0 && (
            <div className={s.symptoms}>
              {shownSymptoms.map((symptom) => <Badge key={symptom} tone="signal">{symptom}</Badge>)}
              <SourceChip of={symptoms.length ? catalog.signalChain : { kind: 'derived', basis: 'Summarized from the IC repair checks below.', src: chip.headingSrc }} />
            </div>
          )}
          {(menus.length > 0 || !!protection.length) && <div className={s.actions}>
            {menus.map((menu) => <Button key={menu.no} to={links.diagMenu(menu.no, menu.sub)} icon={<Activity />}>DIAG {menu.no} · {menu.label}</Button>)}
            {protection.map((item) => <Button key={item.pin} to={links.protection(item.display)}>{item.display} · {item.signal}</Button>)}
            <SourceChip src={{ pdfPage: 12 }} what="DIAG menu table" />
          </div>}
          {!!chip.diagnostics?.length && <>
            <BenchSafety />
            <ul className={s.checks}>
              {chip.diagnostics.map((check, index) => (
                <li key={index}>
                  {check.plain ? <Explain plain={check.plain} text={check.what} source={check} reading={false} /> : (
                    <p>{check.what} <SourceChip of={{ ...check, src: check.src ?? chip.headingSrc, basis: check.basis ?? 'Pin tables and schematic cross-reference.' }} /></p>
                  )}
                  <div className={s.actions}>{check.pins?.filter((number) => rows.some((row) => row.pin === number)).map((number) => (
                    <Link key={number} to={links.ic(chip.id, number)} className={s.pinCheck} replace preventScrollReset onClick={() => {
                      setQuery('');
                      setGroup('');
                      setPreview(undefined);
                      document.getElementById('pinout')?.scrollIntoView({ block: 'start' });
                    }}>Pin {number}</Link>
                  ))}</div>
                </li>
              ))}
            </ul>
          </>}
          {!!chip.notes?.length && <details className={s.disclosure}><summary>Manual notes</summary>
            <ul>{chip.notes.map((note, index) => <li key={index}>{note.text} <SourceChip of={{ ...note, src: note.src ?? chip.headingSrc }} /></li>)}</ul>
          </details>}
        </Section>
      </div>
      <ProbeSheet chip={chip} pins={pins} onMeasure={setMeasure} />
      {measurementItem && <MeasurementDialog chip={chip} item={measurementItem} onClose={() => setMeasure(undefined)} />}
    </Page>
  );
}

/** Discrepancies found in review that the IC table itself (kept as printed) cannot show. */
const REVIEW_NOTES: Record<string, Record<number, string>> = {
  'dsp-ic5': {
    45: 'Printed here as SDO2 = C/LFE (C/S in Pro Logic). The board wiring and the YSS214 input table on the DSP (1) schematic (manual p.68) agree with each other and are followed elsewhere in this site: the centre/LFE data reaches YSS214 SI1 through IC30 pins 5 → 7. For “no centre in Dolby Digital”, follow YSS249 pin 46 → IC30 pin 5 → 7 → YSS214 pin 36.',
    46: 'Printed here as SDO1 = LS/RS (Lt/Rt in Pro Logic). The board wiring and the YSS214 input table on the DSP (1) schematic (manual p.68) disagree with this label: pin 46 feeds IC30 pin 5 → 7 → YSS214 SI1 (pin 36), which carries C/LFE (C/S in Pro Logic). The table is kept as printed.',
  },
};

function PinDetail({ chip, item, onMeasure }: { chip: Chip; item: PinItem; onMeasure: (pin: Pin) => void }) {
  const { row, group, schematic } = item;
  const io = row.io || row.ioDerived;
  const legend = chip.ioLegend?.find((entry) => entry.code === io);
  const schematicDirection: Record<string, string> = { in: 'Input', out: 'Output', osc: 'Oscillator', supply: 'Power or ground', unused: 'Unused', 'in (A-D)': 'Analog input', 'out (D-A)': 'Analog output' };
  const fallbackDirection = schematic.direction ? schematicDirection[schematic.direction] : undefined;
  const flag = row.uncertain || row.sic || row.discrepancy || row.drawingNote || row.note || row.activeLowBasis;
  return (
    <aside className={s.pinDetail} aria-label="Pin inspector" id={`pin-${row.pin}`}>
      <div className={s.inspectorMeta}>
        <span className="label">Pin {row.pin} · {group}</span>
        <SourceChip src={row.src} what={`Pin ${row.pin} · ${row.name}`} />
      </div>
      <h3 className="mono">{row.signal ?? row.name}</h3>
      <dl className={s.facts}>
        {row.signal && row.signal !== row.name && <><dt>Terminal</dt><dd>{row.name}</dd></>}
        <dt>Direction</dt><dd>{legend?.meaning ?? io ?? fallbackDirection ?? 'Unspecified'}{legend && io !== legend.meaning && <> <span className="mono">({io})</span> <SourceChip of={legend} /></>}</dd>
        <dt>Schematic net</dt><dd><span>{schematic.net ?? 'No separate net label recorded'}</span>{schematic.net && <> <SourceChip of={schematic.source} /></>}</dd>
      </dl>
      {row.activeLow && <Badge tone="signal">Active low</Badge>}
      {(row.explain || row.function) && <Explain plain={row.explain} text={row.function} reading={false}
        source={row.explain ? { kind: 'derived', basis: 'Plain-language reading of the original pin row.', src: row.src } : undefined} />}
      <div className={s.voltage}>
        <div><span className="label">Schematic DC reference</span>
          <strong className="mono">{voltageLabel(schematic)}</strong>
        </div>
        {schematic.value && <SourceChip of={schematic.source} what={`Schematic voltage, pin ${row.pin}`} />}
        {schematic.nominal !== undefined && <Button onClick={() => onMeasure(row)}>Log reading</Button>}
      </div>
      {schematic.uncertain && <p className={s.flag}>Check · {schematic.uncertainNote ?? 'The printed reading is uncertain.'}</p>}
      {flag && <p className={s.flag}>Check · {[row.note, row.drawingNote, typeof row.sic === 'string' ? row.sic : undefined, typeof row.discrepancy === 'string' ? row.discrepancy : undefined, row.activeLowBasis].filter(Boolean).join(' ') || 'This pin’s transcription is flagged for review.'}</p>}
      {REVIEW_NOTES[chip.id]?.[Number(row.pin)] && <p className={s.flag}>Manual discrepancy · {REVIEW_NOTES[chip.id]![Number(row.pin)]}{' '}
        <SourceChip src={{ pdfPage: 56, manualPage: 68 }} what="YSS214 input table" /></p>}
      {row.connectsTo && <p className={s.caption}>{row.connectsTo} <SourceChip kind="derived" confidence={row.connectsConfidence} src={row.src} basis="Connections inferred from the IC data and circuit diagrams." /></p>}
      {!!row.links?.length && <div className={s.actions}>
        {row.links.map((link) => <Link key={`${link.ic}:${link.pin}`} className={s.circuitLink} to={links.ic(link.ic, link.pin)}>{link.ic.toUpperCase().replace('-', ' · ')} pin {link.pin}</Link>)}
      </div>}
      {row.diagStatus && <p className={s.caption}><Link className={s.circuitLink} to={links.diagMenu(10)}>{row.diagStatus.text}</Link> <SourceChip of={row.diagStatus} /></p>}
      {row.protection && <div className={s.caption}>
        <Link className={s.circuitLink} to={links.protection(row.protection.display)}>{row.protection.display}</Link> <SourceChip src={row.protection.srcDisplay} />
        <p>{row.protection.plain}</p>
        {row.protection.normalPercent && <p>Normal DIAG range <span className="mono">{row.protection.normalPercent.join('–')}%</span> <SourceChip src={row.protection.srcAd} /></p>}
      </div>}
      {row.adCheck && <details className={s.disclosure}>
        <summary>{row.adCheck.adItem} standard values</summary>
        <p><Link className={s.circuitLink} to={links.diagMenu(9)}>{row.adCheck.adItemText}</Link> <SourceChip src={row.adCheck.srcAd} /></p>
        <ul>{row.adCheck.standardValues?.map((value) => <li key={value.label}>{value.label} · <span className="mono">{value.percent}%</span></li>)}</ul>
        <SourceChip src={row.adCheck.srcStandardValues} />
      </details>}
    </aside>
  );
}
