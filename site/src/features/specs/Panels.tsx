import { Link, useLocation, useSearchParams } from 'react-router';
import { Button, Callout, Card, Explain, Section, SourceChip } from '../../ui/index.ts';
import { useData } from '../../lib/data.ts';
import { slug } from '../../lib/links.ts';
import { useMarket } from '../../lib/settings.ts';
import { boxAround, normSrc } from '../../lib/provenance.ts';
import type { SrcObject } from '../../lib/types.ts';
import type { CoverFigure, OverviewData, PanelItem, RearData } from './data.ts';
import { AnchorTarget, CheckMark, DataNotice, FactText, PinButton, SpecsPage, hasCheck, ownersManual, useField } from './Shared.tsx';
import { ScanMap } from './ScanMap.tsx';
import { Rear3D } from './Rear3D.tsx';
import type { RearMarket } from '../../lib/three3d/unit/measurements.ts';
import s from './Specs.module.css';
import { AC_OUTLETS, SW701 } from '../../lib/safety-facts.ts';

const markets = ['U', 'C', 'RT', 'A', 'B', 'G'];
const panelMarket = (market?: string | null) => market === 'R' || market === 'T' ? 'RT' : (market ?? '');

export function FrontPage() {
  const state = useData<OverviewData>('manual/overview');
  const front = state.data?.coverFigures?.find((figure) => figure.id === 'front-panel');
  const remote = state.data?.coverFigures?.find((figure) => figure.id === 'remote-control');

  return (
    <SpecsPage title="Front panel" lede="Find a button, dial, or socket on the original cover drawing."
      actions={<SourceChip src={front?.src} />}>
      <AnchorTarget ready={Boolean(front || remote)} />
      {front ? <CoverMap figure={front} /> : <DataNotice state={state} file="overview" title="Front panel drawing" />}
      {remote && <Section id="remote" title="Remote control overview">
        {remote.note && <CheckMark fact={{ ...remote, uncertain: true }} />}
        <CoverMap figure={remote} />
      </Section>}
    </SpecsPage>
  );
}

function CoverMap({ figure }: { figure: CoverFigure }) {
  return <PanelExplorer source={figure.src} label={figure.id === 'front-panel' ? 'Front panel drawing' : 'Remote control drawing'}
    field={figure.id === 'front-panel' ? 'control' : 'remote'} features={figure.features ?? []}
    description={figure.description} tall={figure.id === 'remote-control'} />;
}

export function RearPage() {
  const state = useData<RearData>('manual/rear-panels');
  const myMarket = useMarket();
  const [params, setParams] = useSearchParams();
  const requested = panelMarket(params.get('market') ?? myMarket);
  const data = state.data;
  const panels = data?.panels ?? [];
  const panel = panels.find((item) => item.models.join('') === requested)
    ?? panels.find((item) => item.models.join('') === 'RT') ?? panels[0];
  const market = panel?.models.join('') ?? '';
  const summary = data?.marketSummary?.find((item) => item.models.join('') === market);
  const rating = panel?.ratingPlate;
  const ratingSrc = panel && rating && { pdfPage: panel.pdfPage, bbox: rating.bbox };
  const chooseMarket = (value: string) => setParams((current) => {
    const next = new URLSearchParams(current);
    next.set('market', value);
    next.delete('jack');
    return next;
  }, { preventScrollReset: true });

  return (
    <SpecsPage title="Rear panel" lede="Trace a connection and identify your unit’s market version."
      actions={<SourceChip src={panel?.src} />}>
      <AnchorTarget ready={Boolean(panel)} />
      {panel && data ? <>
        {data.impedanceSelectorWarning && <Callout tone="warn" title="Switch off before moving the IMPEDANCE SELECTOR">
          {data.impedanceSelectorWarning.text} <SourceChip src={data.impedanceSelectorWarning.src} />
          {' '}<a href="#impedance">Read the impedance labels</a>
        </Callout>}
        <div className={s.filterbar} data-print="hide">
          <span id="rear-market-label" className="label">Rear panel market</span>
          <div className={s.actions} role="group" aria-labelledby="rear-market-label">
            {markets.filter((key) => panels.some((item) => item.models.join('') === key)).map((key) =>
              <Button key={key} pressed={market === key} onClick={() => chooseMarket(key)}>{key === 'RT' ? 'R/T' : key}</Button>)}
          </div>
        </div>
        <div className={s.caption}>
          <p>{panel.coverage} <SourceChip src={panel.src} /></p>
          {market !== 'RT' && <Button to="/specs/rear?market=RT">Open full R/T map</Button>}
        </div>
        <h2 className={s.mapHeading}>{panel.models.join('/')} rear panel model</h2>
        <Rear3D features={panel.features ?? []} market={market as RearMarket} data={data} />
        <h2 className={s.mapHeading}>{panel.models.join('/')} rear panel drawing</h2>
        <PanelExplorer key={market} source={panel.src} features={panel.features ?? []}
          field="jack" tall={market !== 'RT'} label={`${panel.models.join('/')} rear panel drawing`} stableQuery={`market=${market}`} />
        <Section title="Identify this version" id="market-rating">
          <div className={s.twoCol}>
            {summary && <Card>
              <div className={s.heading}><h3>{panel.models.join('/')} connections</h3>
                <SourceChip kind="derived" src={panel.src} basis="Rear-panel drawings and the specifications for power, video and outlets."
                  confidence="high" />
              </div>
              <dl className={s.facts}>
                <div><dt>Mains supply</dt><dd>{summary.mains}</dd></div>
                <div><dt>AC outlets</dt><dd>{summary.outlets} · {summary.outletType}</dd></div>
                <div><dt>Voltage selector</dt><dd>{summary.voltageSelector ? 'Present' : 'Absent'}</dd></div>
                <div><dt>PAL/NTSC switch</dt><dd>{summary.palNtscSwitch === null ? 'Outside the drawing crop' : summary.palNtscSwitch ? 'Shown' : 'Absent'}</dd></div>
              </dl>
              <p className={s.muted}>{AC_OUTLETS.text} <SourceChip src={AC_OUTLETS.src} what="AC outlets on the VIDEO sheet" /></p>
              {summary.palNtscSwitch === null && <p className={s.muted}>Check the video standard in the <Link to={`/specs?market=${market}#video`}>specifications</Link>.
                {' '}<SourceChip of={data.marketSummaryNote} /></p>}
            </Card>}
            {rating && <Card>
              <div className={s.heading}><h3>Rating plate</h3><SourceChip src={ratingSrc} /></div>
              <ul className={s.plate}>
                {rating.lines?.map((line) => <li key={line}>{rating.uncertain ? line.replace('450 WATTS', '4?0 WATTS') : line}</li>)}
              </ul>
              {rating.symbols?.map((symbol) => <p key={symbol}>{symbol} <SourceChip src={ratingSrc} /></p>)}
              <CheckMark fact={{ ...rating, src: ratingSrc }} />
              {rating.uncertain && <Link to={`/specs?market=${market}#power-consumption`}>Compare the published 500 W figure</Link>}
            </Card>}
          </div>
          {data.orientation && <p>{data.orientation.note} <SourceChip of={data.orientation} /></p>}
          <PinButton label={`Rear panel · ${panel.models.join('/')}`} target={`/specs/rear?market=${market}`} />
        </Section>
        <Impedance data={data} />
      </> : <DataNotice state={state} file="rear-panels" title="Rear panel drawings" />}
    </SpecsPage>
  );
}

const panelBeginner: Record<string, string> = {
  phono: 'Connect a turntable with a moving-magnet cartridge here. Its signal is much weaker than the signal from a CD player or tuner.',
  'pal-ntsc': 'Choose the video standard used by the source and TV. The switch is visible on the R/T drawing. This part of the panel falls outside the other drawings.',
  'coax-cd': 'Connect a CD player’s coaxial digital output with a coaxial RCA cable.',
};

function PanelExplorer({ source, features, field, label, description, stableQuery, tall }: {
  source: SrcObject; features: PanelItem[]; field: string; label: string; description?: string; stableQuery?: string; tall?: boolean;
}) {
  const [requested, select] = useField(field, '');
  const { pathname } = useLocation();
  const items = features.map((feature, index) => ({ ...feature, id: feature.id ?? (slug(feature.label) || `point-${index}`) }));
  const [id, jack] = requested.split(':');
  const current = items.find((item) => item.id === id);
  const currentJack = current?.jacks?.find((item) => slug(item.signal) === jack);
  const portOverlays = current?.jacks?.map((item) => ({
    id: `${current.id}:${slug(item.signal)}`, at: item.at, label: item.signal, kind: 'point' as const,
    tone: item === currentJack ? 'accent' as const : 'signal' as const,
  }));
  const allItems = items.map((item) => ({
    id: item.id, label: item.label, at: item.at, bbox: item.at ? undefined : item.bbox,
    focus: currentJack && current?.id === item.id ? boxAround(currentJack.at, 260) : normSrc(item.src)?.bbox ??
      (item.at ? boxAround(item.at, 270) : item.bbox),
  }));
  const itemSource = current && (currentJack ? { ...source, bbox: boxAround(currentJack.at, 100) }
    : current.src ?? { ...source, bbox: current.at ? boxAround(current.at, 160) : source.bbox });
  const pinParams = new URLSearchParams(stableQuery);
  if (current) pinParams.set(field, requested);

  return (
    <section aria-label={label} className={s.panelSection}>
      {items.length ? <ScanMap source={source} label={label} items={allItems} active={current?.id}
        onSelect={select} tall={tall} extra={portOverlays} controls={
          <label className={s.fullLabel}>{field === 'jack' ? 'Connection or label' : 'Find a control'}
            <select value={current?.id ?? ''} onChange={(event) => select(event.target.value)}>
              <option value="">Select a marked point</option>
              {items.map((item) => <option key={item.id} value={item.id}>
                {item.label}{hasCheck(item) ? ' · check source' : ''}
              </option>)}
            </select>
          </label>
        }>
        {current ? <>
          <div className={s.heading}><h3>{current.label}</h3><SourceChip src={itemSource} /></div>
          <CheckMark fact={{ ...current, src: itemSource }} />
          <Explain key={current.id} beginner={panelBeginner[current.id] ?? current.beginner}
            technician={<>{current.what} {current.type && <span className="mono">{current.type}{current.direction ? ` · ${current.direction}` : ''}</span>}</>}
            source={current.beginnerSrc ? { ...current.beginnerSrc, src: itemSource } : undefined} />
          {current.whatSrc && <SourceChip of={current.whatSrc} />}
          {current.labelNote && <p>{current.labelNote} <SourceChip src={itemSource} /></p>}
          {current.note && !hasCheck(current) && <p className={s.muted}>{current.note} <SourceChip src={itemSource} /></p>}
          {current.id === 'note-vcr3' && <Link to="/specs/set-menu#menu-10">SET MENU item 10</Link>}
          {current.jacks?.length ? <div className={s.actions} aria-label="Individual connections" role="group">
            {current.jacks.map((item) => (
              <Button key={item.signal} size="sm" pressed={currentJack === item}
                onClick={() => select(`${current.id}:${slug(item.signal)}`)}>{item.signal}</Button>
            ))}
          </div> : null}
          <PinButton label={currentJack ? `${current.label} · ${currentJack.signal}` : current.label}
            target={`${pathname}?${pinParams}`} />
        </> : <p className={s.muted}>Tap a marked point or choose its name to see what it does.</p>}
      </ScanMap> : <div className={s.stack}>
        <SourceChip src={source} /><DataNotice state={{ loading: false, missing: true, data: undefined, error: undefined }}
          file={field === 'jack' ? 'rear-panels' : 'overview'} title="Connection callouts" />
      </div>}
      {description && <p className={s.caption}>{description} <SourceChip src={source} /></p>}
    </section>
  );
}

function Impedance({ data }: { data: RearData }) {
  const selector = data.impedanceSelector;
  if (!selector) return null;
  return (
    <Section title="Impedance selector labels" id="impedance">
      <Callout tone="warn" title="Verify every figure on the unit">
        The scan is too faint to use these transcribed numbers as a speaker wiring reference.
        {' '}<SourceChip src={selector.src} />
      </Callout>
      <p>Yamaha’s owner’s manual confirms <strong className="mono">6 Ω</strong> for front-effect speakers in the left position.
        It also confirms the other entries shown here.
        {' '}<SourceChip kind="external" url={ownersManual + '#page=22'} sourceTitle="Yamaha DSP-A1 owner’s manual · Impedance selector"
          basis="The printed left and right position instructions list the minimum impedance for each speaker." confidence="high" />
      </p>
      <FactText fact={selector} />
      {selector.technicianSrc && <SourceChip of={selector.technicianSrc} />}
      <Callout tone="info" title={SW701.title}>
        {SW701.text} <SourceChip src={SW701.src} what="SW701 on the DSP (6) sheet" />
      </Callout>
      <div className={s.twoCol}>
        {selector.tables?.map((table) => {
          const source = { pdfPage: table.pdfPage, bbox: table.bbox };
          return (
            <Card key={table.position}>
              <div className={s.heading}><h3>{table.position}</h3><SourceChip src={source} /></div>
              <dl className={s.facts}>{table.rows?.map((row) => (
                <div key={row.channel}><dt>{row.channel}</dt><dd className="mono">{row.min}</dd>
                  <CheckMark fact={{ ...row, src: source, uncertain: true }}
                    fallback="The minimum impedance is a provisional reading of tiny lettering. Confirm on the actual unit." />
                </div>
              ))}</dl>
            </Card>
          );
        })}
      </div>
      <PinButton label="Rear panel impedance selector" target="/specs/rear#impedance" />
    </Section>
  );
}
