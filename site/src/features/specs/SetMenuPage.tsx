import { Link } from 'react-router';
import { Button, Card, Explain, Figure, Section, SourceChip } from '../../ui/index.ts';
import { useData } from '../../lib/data.ts';
import { boxAround } from '../../lib/provenance.ts';
import { downloadText, toCsv } from '../../lib/utils.ts';
import type { MenuData, MenuRow } from './data.ts';
import { AnchorTarget, CheckMark, DataNotice, FactText, PinButton, SpecsPage, hasCheck, ownersManual } from './Shared.tsx';
import s from './Specs.module.css';

export function Component() {
  const state = useData<MenuData>('manual/set-menu');
  const data = state.data;
  const groups = new Map<string, MenuRow[]>();
  for (const row of data?.setMenu ?? []) {
    const previous = groups.get(row.group) ?? [];
    groups.set(row.group, [...previous, row]);
  }

  return (
    <SpecsPage title="SET MENU" lede="Check factory defaults and learn how each setting changes the amplifier."
      actions={<SourceChip src={data?.tableSrc} />}>
      <AnchorTarget ready={Boolean(data)} />
      {groups.size ? <>
        {data?.howToUse && <Card tone="quiet"><FactText fact={data.howToUse} />
          <Button to="/specs/front?control=set-menu">Find the front-panel buttons</Button></Card>}
        <Section title="Factory settings" actions={
          <Button variant="secondary" onClick={() => downloadText('dsp-a1-set-menu.csv', toCsv(
            ['Item', 'Group', 'Setting', 'Parameter', 'Preset as printed', 'Range as printed'],
            (data?.setMenu ?? []).map((row) => [row.no, row.group, row.item, row.param, row.preset, row.range]),
          ))}>Export CSV</Button>
        }>
          <nav aria-label="SET MENU items" className={s.jump}>
            {[...groups.entries()].map(([group, rows]) => {
              const no = rows[0]?.no;
              return <a key={group} href={`#menu-${no}`}>{no}{rows.some(hasCheck) && ' · Check'}</a>;
            })}
            {data?.dimensions?.length ? <a href="#dimensions">Dimensions</a> : null}
          </nav>
          <div className={s.stack}>
            {[...groups.entries()].map(([group, rows]) => {
              const id = `menu-${rows[0]?.no}`;
              return (
                <Card as="article" key={group} className={s.menuGroup}>
                  <div className={s.heading} id={id}><h3>{rows[0]?.no === '4' ? '4. DTS SET' : group}</h3><PinButton label={rows[0]?.no === '4' ? '4. DTS SET' : group}
                    kind="step" target={`/specs/set-menu#${id}`} /></div>
                  {rows[0]?.no === '4' && <p>The service table repeats “DOLBY DIGITAL SET” from item 3.
                    Yamaha’s owner’s manual confirms this is the DTS setting.
                    {' '}<SourceChip kind="external" url={ownersManual + '#page=36'} sourceTitle="Yamaha DSP-A1 owner’s manual · DTS SET"
                      confidence="high" />
                  </p>}
                  {rows.map((row) => <MenuItem key={`${row.no}-${row.param ?? row.item}`} row={row} />)}
                  {rows[0]?.no === '10' && <Link to="/specs/dsp-programs#superimposing">When the menus appear on a TV</Link>}
                </Card>
              );
            })}
          </div>
        </Section>
      </> : <DataNotice state={state} file="set-menu" title="SET MENU entries" />}
      {data?.dimensions?.length ? <Section id="dimensions" title="Cabinet dimensions"
        description="Use the drawings to check the space for the cabinet, feet, rear connectors and front knobs.">
        <div className={s.twoCol}>
          {data.dimensions.map((figure) => (
            <Card key={figure.models}>
              <h3>{figure.models}</h3>
              <Figure page={figure.src.pdfPage} bbox={figure.bbox} alt={`${figure.models} top and front dimension drawings`} maxHeight={440} />
              <dl className={s.facts}>
                {figure.values?.map((value) => (
                  <div key={value.what}><dt>{value.what} <SourceChip of={value.whatSrc} /></dt>
                    <dd className="mono">{value.asPrinted} <SourceChip src={{ ...figure.src, bbox: boxAround(value.at, 120) }} /></dd></div>
                ))}
                {figure.weight && <div><dt>Weight</dt><dd className="mono">{figure.weight.asPrinted}
                  {' '}<SourceChip src={figure.weight.src} /></dd></div>}
              </dl>
              {figure.differencesFromBlack && <p>{figure.differencesFromBlack} <SourceChip of={figure.differencesSrc} /></p>}
            </Card>
          ))}
        </div>
        {data.checks?.note && <p className={s.caption}>{data.checks.note} <SourceChip of={data.checks} /></p>}
        <PinButton label="DSP-A1 cabinet dimensions" target="/specs/set-menu#dimensions" />
      </Section> : <DataNotice state={state} file="set-menu" title="Dimension drawings" />}
    </SpecsPage>
  );
}

function MenuItem({ row }: { row: MenuRow }) {
  const value = row.presetInterpreted ?? row.preset;
  const range = row.rangeInterpreted ?? row.range;
  return (
    <div className={s.menuRow}>
      <div className={s.heading}>
        {!row.isGroupHeader && <h4><span className={s.menuNumber}>{row.no}</span> {row.param ?? row.item}</h4>}
        <SourceChip src={row.src} what={row.param ?? row.item} />
      </div>
      <CheckMark fact={row} />
      <Explain beginner={row.beginner} technician={row.technician} source={row.beginnerSrc}
        text={`${row.sublabel ?? row.item} | ${row.preset ?? 'n/a'} | ${row.range ?? 'n/a'}`} />
      {(value || range) && <dl className={s.menuValues}>
        {value && <div><dt>Factory preset</dt><dd>{value}</dd></div>}
        {range && <div><dt>Setting range</dt><dd>{range}</dd></div>}
      </dl>}
      {row.note && !hasCheck(row) && <p className={s.muted}>{row.note}</p>}
    </div>
  );
}
