import { Link } from 'react-router';
import { Button, Callout, Card, EmptyState, Explain, Section, SourceChip } from '../../ui/index.ts';
import { useData, type DataState } from '../../lib/data.ts';
import { links, slug } from '../../lib/links.ts';
import { appliesToMarket, MARKETS } from '../../lib/markets.ts';
import { useMarket } from '../../lib/settings.ts';
import { downloadText, toCsv } from '../../lib/utils.ts';
import type { OverviewData, RearData, SpecGroup, SpecsData } from './data.ts';
import { AnchorTarget, CheckMark, DataNotice, FactText, PinButton, SpecsPage, useField } from './Shared.tsx';
import { MeasurementButton } from './Measurement.tsx';
import s from './Specs.module.css';

const categories = [
  { label: 'Amplifier power', titles: ['Minimum RMS Output Power Per Channel', 'Maxmum Power Per Channel', 'Dynamic Power Per Channel', 'DIN Standard Output Power Per Channel', 'Dynamic Headroom', 'IEC Power', 'Damping Factor'] },
  { label: 'Connections and levels', titles: ['Input Sensitivity/Impedance', 'Maximum Input Signal', 'Output Level/Impedance', 'Maximum Voltage Output', 'Headphone Jack Rated Output/Impedance'] },
  { label: 'Sound and noise', titles: ['Frequency Response', 'RIAA Equalization Deviation', 'Total Harmonic Distortion', 'Signal-to-Noise Ratio', 'Residual Noise', 'Channel Separation'] },
  { label: 'Tone and video', titles: ['Tone Control Characteristics', 'Center Graphic Equalizer', 'Cinema Equalizer', 'Low Pass Filter Characteristics', 'BASS EXTENSION', 'AUDIO MUTING', 'Video'] },
  { label: 'Mains and outlets', titles: ['Power Supply', 'Power Consumption', 'AC Outlets'] },
  { label: 'Size and weight', titles: ['Dimensions', 'Weight'] },
];

const marketOptions = [
  { value: 'U', label: 'U · U.S.A.' },
  { value: 'C', label: 'C · Canada' },
  { value: 'RT', label: 'R/T · General / China' },
  { value: 'A', label: 'A · Australia' },
  { value: 'B', label: 'B · British' },
  { value: 'G', label: 'G · European' },
];

export function Component() {
  const state = useData<SpecsData>('manual/specs');
  const overview = useData<OverviewData>('manual/overview');
  const rear = useData<RearData>('manual/rear-panels');
  const myMarket = useMarket();
  const [requestedMarket, setMarket] = useField('market', myMarket === 'R' || myMarket === 'T' ? 'RT' : myMarket ?? 'all');
  const [query, setQuery] = useField('q', '');
  const isRt = ['R', 'T', 'RT'].includes(requestedMarket);
  const market = isRt ? 'R' : MARKETS.find((item) => item.code === requestedMarket)?.code ?? null;
  const matchesMarket = (models: string[] | null | undefined) =>
    appliesToMarket(models, market) || (isRt && appliesToMarket(models, 'T'));
  const groups = state.data?.groups ?? [];
  const term = query.trim().toLowerCase();
  const filtered = groups.flatMap((group) => {
    if (!matchesMarket(group.models)) return [];
    const titleMatches = [group.title, group.beginner].some((value) => value?.toLowerCase().includes(term));
    const items = (group.items ?? []).filter((item) => matchesMarket(item.models) &&
      (titleMatches || `${item.label ?? ''} ${item.value}`.toLowerCase().includes(term)));
    return items.length ? [{ ...group, items }] : [];
  });
  const categoryGroups = categories.map((category) => ({
    ...category, groups: filtered.filter((group) => category.titles.includes(group.title)),
  }));
  const other = filtered.filter((group) => !categories.some(({ titles }) => titles.includes(group.title)));
  if (other.length) categoryGroups.push({ label: 'Other specifications', titles: [], groups: other });
  const discrepancies = (rear.data?.panels ?? []).filter((panel) => panel.ratingPlate?.uncertain);

  return (
    <SpecsPage title="Specifications" lede="Read the published figures, what they mean at the bench, and which versions they apply to."
      actions={<SourceChip src={state.data?.pageHeading?.src} />}>
      <AnchorTarget ready={Boolean(state.data)} />
      {overview.data?.product && (
        <Card tone="quiet" className={s.intro}>
          <div className={s.heading}>
            <div><span className="label">The unit</span><h2>DSP-A1 DSP/AV amplifier</h2></div>
            <SourceChip src={overview.data.product.src} />
          </div>
          <Explain beginner={overview.data.product.beginner} source={overview.data.product.beginnerSrc} />
        </Card>
      )}
      {groups.length ? (
        <>
          <Section title="Published ratings" aside={<span aria-live="polite">{filtered.reduce((sum, group) => sum + group.items.length, 0)} lines</span>}>
            <div className={s.filterbar} data-print="hide">
              <label>Market
                <select value={requestedMarket === 'R' || requestedMarket === 'T' ? 'RT' : market ? requestedMarket : 'all'}
                  onChange={(event) => setMarket(event.target.value)}>
                  <option value="all">All markets</option>
                  {marketOptions.map((item) => <option key={item.value} value={item.value}>{item.label}</option>)}
                </select>
              </label>
              <label>Find a specification
                <input type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Power, phono, noise…" />
              </label>
              <Button variant="secondary" onClick={() => downloadText('dsp-a1-specifications.csv', toCsv(['Specification', 'Condition', 'Value', 'Markets'],
                filtered.flatMap((group) => group.items.map((row) =>
                  [group.titleAsPrinted ?? group.title, row.label, row.value, (row.models ?? group.models)?.join('/') ?? 'All'])),
              ), 'text/csv')}>Export CSV</Button>
            </div>
            <nav aria-label="Specification groups" className={s.jump}>
              {categoryGroups.filter((group) => group.groups.length > 0).map((group) =>
                <a key={group.label} href={`#${slug(group.label)}`}>{group.label}</a>)}
            </nav>
            {!filtered.length && <EmptyState compact title="No specifications match these filters"
              actions={<Button onClick={() => { setQuery(''); }}>Clear search</Button>} />}
          </Section>
          {categoryGroups.filter((category) => category.groups.length > 0).map((category) => (
            <Section title={category.label} id={slug(category.label)} key={category.label}>
              {category.label === 'Mains and outlets' &&
                <Callout tone="warn" title="Check the unit before connecting power">
                  Check the mains voltage on the unit before plugging it in.
                  {' '}<SourceChip src={groups.find((group) => group.title === 'Power Supply')?.src} />
                </Callout>}
              <div className={s.stack}>
                {category.groups.map((group) => (
                  <SpecCard key={group.title} group={group} market={requestedMarket} />
                ))}
              </div>
              {category.label === 'Mains and outlets' && discrepancies.length > 0 && (
                <Callout tone="warn" title="Check source · rating plate and specification disagree">
                  The drawings for A, B, G and R/T appear to say <strong className="mono">4?0 WATTS</strong>.
                  The specification table prints <strong className="mono">500 W</strong>. The discrepancy remains unresolved.
                  <div className={s.actions}>
                    {discrepancies.map((panel) => <SourceChip key={panel.models.join('')} what={`${panel.models.join('/')} rating plate`}
                      src={{ pdfPage: panel.pdfPage, bbox: panel.ratingPlate?.bbox }}>{panel.models.join('/')} drawing</SourceChip>)}
                    <SourceChip src={groups.find((group) => group.title === 'Power Consumption')?.src} />
                    <Link to="/specs/rear">Rear panel maps</Link>
                  </div>
                </Callout>
              )}
              {category.label === 'Size and weight' && <Button to="/specs/set-menu#dimensions">Dimension drawings</Button>}
            </Section>
          ))}
          {!!state.data?.footnotes?.length && <div className={s.stack}>{state.data.footnotes.map((note) =>
            <FactText key={note.text} fact={note} />)}</div>}
        </>
      ) : <DataNotice state={state} file="specs" title="Specifications" />}
      <ManualIndex overview={overview} specs={state.data} />
    </SpecsPage>
  );
}

function SpecCard({ group, market }: { group: SpecGroup; market: string }) {
  const id = slug(group.title);
  const location = `/specs?market=${encodeURIComponent(market)}#${id}`;
  return (
    <Card as="article" className={s.specCard}>
      <div className={s.heading} id={id}>
        <h3>{group.title === 'Maxmum Power Per Channel' ? 'Maximum Power Per Channel' : group.title}</h3>
        <SourceChip src={group.src} what={group.title} />
      </div>
      <CheckMark fact={group} />
      {group.note && !group.sic && <p className={s.muted}>{group.note} <SourceChip src={group.src} /></p>}
      <Explain beginner={group.beginner} technician={group.technician}
        text={group.titleAsPrinted ?? (group.sic ? group.title : undefined)}
        source={group.beginnerSrc ? { ...group.beginnerSrc, src: group.src } : undefined} />
      {id === 'signal-to-noise-ratio' && <p className={s.caption}>
        A rating near 100 dB describes the gap between the reference signal and the measured noise.
        This manual lists separate minimums for the line and phono inputs, each under the stated test conditions.
        {' '}<SourceChip kind="derived" src={group.src} basis="Signal-to-noise ratio table and its IHF-A test heading." confidence="high" />
      </p>}
      <dl className={s.specRows}>
        {group.items?.map((line) => {
          const models = line.models ?? group.models;
          const min = group.title === 'Signal-to-Noise Ratio' ? Number(line.value.match(/More than (\d+)dB/i)?.[1]) : NaN;
          const label = line.label || group.title;
          return (
            <div key={`${line.label}-${line.value}`} className={s.specRow}>
              <dt>{line.label || 'Published value'} {models?.length ? <span className="label">· {models.join('/')}</span> : null}</dt>
              <dd className="mono">{line.value}{line.ownerManual && <span className={s.muted}> · owner’s manual: {line.ownerManual.value}{line.ownerManual.condition ? ` (${line.ownerManual.condition})` : ''} <SourceChip of={line.ownerManual} /></span>}</dd>
              <dd className={s.lineActions}>
                <SourceChip src={line.src} what={label} />
                <MeasurementButton record={{ node: `spec:${id}:${slug(label)}:${slug(line.value)}`, label,
                  expected: { text: line.value, unit: Number.isFinite(min) ? 'dB' : '', ...(Number.isFinite(min) ? { min } : {}) },
                  unit: Number.isFinite(min) ? 'dB' : '', src: line.src, url: location }} exclusiveMin={Number.isFinite(min)} />
                <CheckMark fact={line} />
              </dd>
            </div>
          );
        })}
      </dl>
      <PinButton label={group.title} target={location} />
    </Card>
  );
}

function ManualIndex({ overview, specs }: { overview: DataState<OverviewData>; specs?: SpecsData }) {
  const data = overview.data;
  return (
    <Section title="About the manual" id="manual">
      {data ? <>
        <details className={s.disclosure}>
          <summary>Cover and contents</summary>
          <div className={s.stack}>
            {data.product?.manualCode && <p>Manual code <strong className="mono">{data.product.manualCode}</strong>
              {' '}<SourceChip src={data.product.cover?.find((line) => line.what === 'manual code (boxed)')?.src} /></p>}
            {data.product?.printedNote && <p>Printed in Japan, February 1998. The small symbols on the print line are indistinct.
              {' '}<SourceChip src={data.product.cover?.find((line) => line.what === 'print line')?.src} /></p>}
            <ul className={s.contents}>
              {(data.contents ?? []).concat(data.contentsNotListed ?? []).map((entry) => (
                <li key={entry.title}>
                  {entry.pdfPages?.[0] ? <Link to={links.original(entry.pdfPages[0])}>{entry.title}</Link> : entry.title}
                  {entry.manualPages && <span className="mono">{entry.manualPages}</span>}
                  <SourceChip src={entry.src ?? (entry.pdfPages?.[0] ? { pdfPage: entry.pdfPages[0] } : data.contentsSrc)} />
                  <CheckMark fact={entry} />
                  {entry.note && !entry.discrepancy && <span>{entry.note} <SourceChip of={entry.noteSrc} /></span>}
                </li>
              ))}
            </ul>
          </div>
        </details>
        <details className={s.disclosure}>
          <summary>Market codes and finishes</summary>
          <div className={s.stack}>
            <div className={s.actions}>{data.markets?.map((m) => <span key={m.code} className={s.tag}>
              <b className="mono">{m.code}</b> {m.region} <SourceChip src={m.src} />
            </span>)}</div>
            {data.finishes?.map((finish) => <p key={finish.name}>{finish.name} · <span className="mono">{finish.size} · {finish.weight}</span>
              {' '}<SourceChip src={finish.src} /></p>)}
            {data.finishesNote && <p>{data.finishesNote} <SourceChip of={data.finishesNoteSrc} /></p>}
          </div>
        </details>
      </> : <DataNotice state={overview} file="overview" title="Cover and contents" />}
      {!!specs?.legal?.length && <details className={s.disclosure}>
        <summary>Dolby and DTS licence text</summary>
        <div className={s.stack}>{specs.legal.map((entry) => <FactText key={entry.about} fact={entry} />)}</div>
      </details>}
    </Section>
  );
}
