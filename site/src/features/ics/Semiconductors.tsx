import { memo, useEffect, useState } from 'react';
import { Link, useLocation } from 'react-router';
import { Search } from 'lucide-react';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import { useProgressiveCount } from '../../lib/progressive.ts';
import { Callout, EmptyState, Explain, Page, PageHeader, Section, Skeleton, SourceChip } from '../../ui/index.ts';
import { defaultSides, PackageDrawing } from './Package.tsx';
import { cellMatches, researchFile, semiconductorsFile, type ChartCell, type ChartFile, type ResearchFile, useChips } from './data.ts';
import { PartResearch } from './PartResearch.tsx';
import s from './Ics.module.css';

export function Component() {
  const chart = useData<ChartFile>(semiconductorsFile);
  const research = useData<ResearchFile>(researchFile);
  const { chips } = useChips();
  const { hash } = useLocation();
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('');
  const groups = chart.data?.groups ?? [];
  const filtered = groups.filter((group) => !category || group.category === category).map((group) => ({
    ...group, cells: (group.cells ?? []).filter((cell) => [cell.package, ...(cell.types ?? [])].some((value) => value?.toLowerCase().includes(query.trim().toLowerCase()))),
  }));
  // 40+ outline cards: render in slices so the page opens without one long task. A #outline-… link includes its target at once.
  const flat = filtered.flatMap((group) => group.cells);
  const hashIdx = hash.startsWith('#outline-') ? flat.findIndex((cell) => `outline-${cell.id}` === hash.slice(1)) : -1;
  const shown = useProgressiveCount(flat.length, { initial: 6, step: 6, resetKey: `${category}|${query}`, ensure: hashIdx });
  let budget = shown;
  const sliced = filtered.map((group) => {
    const visible = group.cells.slice(0, Math.max(0, budget));
    budget -= group.cells.length;
    return { ...group, visible };
  });
  const totalTypes = new Set(groups.flatMap((group) => group.cells?.flatMap((cell) => cell.types ?? []) ?? [])).size;

  useEffect(() => {
    if (!chart.data || !hash.startsWith('#outline-')) return;
    document.getElementById(hash.slice(1))?.scrollIntoView({ block: 'start' });
  }, [chart.data, hash]);

  return (
    <Page width="wide">
      <PageHeader title="Semiconductor outlines" crumbs={[{ label: 'IC pinouts', to: '/ics' }, { label: 'Semiconductors' }]}
        lede="Identify the leads on the chips, transistors, and diodes in the amplifier."
        actions={<SourceChip of={chart.data?.title} />} />
      {chart.loading && <Skeleton label="Loading semiconductor outlines" lines={5} />}
      {!chart.loading && !groups.length && <EmptyState title="Semiconductor chart is unavailable" missing={[`data/${semiconductorsFile}.json`]} />}
      {!!groups.length && (
        <>
          <Callout tone="warn" title="Verify lead order before fitting or probing">
            Some drawings have unclear or possibly reversed leads. Check flagged parts against the board and the manufacturer’s datasheet. <SourceChip of={chart.data?.title} />
          </Callout>
          <div className={s.chartControls}>
            <label className={s.search}><Search size={17} aria-hidden="true" /><input type="search" aria-label="Search semiconductor types" placeholder="Search a type or package" value={query} onChange={(event) => setQuery(event.target.value)} /></label>
            <label className={s.filter}><span className="label">Category</span><select aria-label="Semiconductor category" value={category} onChange={(event) => setCategory(event.target.value)}>
              <option value="">All categories</option>
              {groups.map((group) => <option key={group.category}>{group.category}</option>)}
            </select></label>
            <span className={s.matches}>{totalTypes} types in the chart</span>
          </div>
          {!filtered.some((group) => group.cells.length) && <EmptyState compact title="No matching semiconductor outlines" />}
          {sliced.filter((group) => group.visible.length).map((group) => (
            <Section key={group.category} title={group.category} aside={<SourceChip src={group.headingSrc} />}>
              <div className={s.chartGrid}>
                {group.visible.map((cell) => (
                  <OutlineCard key={cell.id} cell={cell} allDoubts={chart.data?.doubts} parts={research.data?.parts} researchLoaded={Boolean(research.data)} chips={chips} />
                ))}
              </div>
            </Section>
          ))}
        </>
      )}
    </Page>
  );
}

type Doubt = NonNullable<ChartFile['doubts']>[number];

/** One outline card. Memoised so each progressive slice only renders the new cards. */
const OutlineCard = memo(function OutlineCard({ cell, allDoubts, parts, researchLoaded, chips }: {
  cell: ChartCell;
  allDoubts: Doubt[] | undefined;
  parts: NonNullable<ResearchFile['parts']> | undefined;
  researchLoaded: boolean;
  chips: ReturnType<typeof useChips>['chips'];
}) {
  const doubts = allDoubts?.filter((doubt) => doubt.cell.split(/,\s*/).includes(cell.id)) ?? [];
  const records = parts?.filter((part) => cellMatches(cell, part.type)) ?? [];
  const matchedChips = chips.filter((chip) => cellMatches(cell, chip.partNumber));
  return (
<article key={cell.id} id={`outline-${cell.id}`} className={s.chartCard}>
                    <div className={s.chartCardHead}>
                      <h3 className="mono">{cell.types?.[0] ?? 'Package outline'}</h3>
                      <SourceChip of={cell} what={cell.types?.join(', ')} />
                    </div>
                    {cell.types?.length > 1 && <p className={s.typeList}>{cell.types.slice(1).join(' · ')}</p>}
                    {cell.discrepancy ? (
                      <Callout tone="danger" title="The manual’s drawing disagrees with the maker’s data">
                        {cell.caution?.text ?? cell.discrepancy.text} The drawing below and the lead list follow the maker’s data sheet.
                        {' '}<SourceChip src={cell.src} what="Service manual chart" /> <SourceChip of={cell.discrepancy} />
                      </Callout>
                    ) : (cell.uncertain || cell.uncertainItem || cell.viewNote || cell.caution || doubts.some((doubt) => doubt.severity !== 'minor')) && (
                      <Callout tone="warn" title="Check this outline">
                        {cell.uncertainItem ?? doubts[0]?.item ?? 'The viewing angle or lead placement is uncertain.'}
                        {' '}<SourceChip src={cell.src} />
                      </Callout>
                    )}
                    <div className={s.outline}><ChartDrawing cell={cell} /></div>
                    <p className={s.caption}>{cell.package} {cell.packageProvenance && <SourceChip of={{ ...cell.packageProvenance, src: cell.src }} />}</p>
                    <details className={s.disclosure}>
                      <summary>Lead order and sources</summary>
                      <Explain plain={cell.plain} text={cell.pinout} source={{ ...cell.plainProvenance, src: cell.src }} reading={false} />
                      <ul className={s.leadOrder}>{cell.pins?.map((pin) => (
                        <li key={pin.n}><strong className="mono">{cell.numbersPrinted && pin.label !== String(pin.n) ? `${pin.n} · ` : ''}{pin.label}</strong> · {pin.position}</li>
                      ))}</ul>
                      {cell.pinsAsPrinted && <>
                        <p className={s.caption}>As drawn in the service manual (do not wire from this): <SourceChip src={cell.src} /></p>
                        <ul className={s.leadOrder}>{cell.pinsAsPrinted.map((pin) => (
                          <li key={pin.n}><strong className="mono">{pin.n} · {pin.label}</strong> · {pin.position}</li>
                        ))}</ul>
                        {cell.discrepancy && <p className={s.flag}>{cell.discrepancy.text} <SourceChip of={cell.discrepancy} /></p>}
                      </>}
                      {doubts.map((doubt) => <p key={doubt.item} className={s.flag}>{doubt.note} <SourceChip kind="derived" src={cell.src} basis="Extraction notes for this manual outline." /></p>)}
                      {[cell.caution, cell.viewNote, cell.standardOrder].map((fact) => fact && <p key={fact.text}>{fact.text} <SourceChip of={fact} /></p>)}
                      {!!matchedChips.length && <div className={s.actions}>{matchedChips.map((chip) => (
                        <Link className={s.circuitLink} key={chip.id} to={links.ic(chip.id)}>{chip.partNumber} pin table</Link>
                      ))}</div>}
                      {records.map((part) => <PartResearch key={part.type} part={part} />)}
                      {!records.length && <p className={s.caption}>{researchLoaded ? 'No datasheet or substitute record for these types yet.' : `Research unavailable · data/${researchFile}.json`}</p>}
                    </details>
                  </article>
  );
});

function ChartDrawing({ cell }: { cell: ChartCell }) {
  const count = cell.pinCount ?? cell.pins?.length ?? 0;
  const pkg = cell.package ?? '';
  const pins = cell.pins ?? [];
  const label = `${cell.types?.[0] ?? 'Semiconductor'} · ${cell.pinout ?? pkg}`;
  if (/\bQFP\b/.test(pkg) && count) return <PackageDrawing label={label} sides={defaultSides(count, true)} />;
  const inlinePair = /\b(DIP|SOP)\b/.test(pkg) && cell.id !== 'di-04';
  const mark = cell.indexMark ?? '';
  const notched = mark.includes('half-round notch');
  const dotted = /dot|dimple/.test(mark);
  const beveled = mark.includes('bevel line');
  const sipBody: Record<string, string> = {
    'ic-06': 'M51 70L64 57H247V100H51Z',
    'ic-07': 'M51 57H247V100H51V87A8 8 0 0 0 51 71Z',
  };

  return (
    <svg className={s.chartSvg} viewBox="0 0 300 166" role="img" aria-label={label}>
      {inlinePair ? (
        <>
          <path className={s.packageBody} d={notched ? 'M51 55H249V111H51V93A10 10 0 0 0 51 73Z' : 'M51 55H249V111H51Z'} />
          {dotted && <circle className={s.indexMark} cx="67" cy="100" r="3" />}
          {beveled && <path className={s.packageBody} d="M51 104H249" />}
          {Array.from({ length: count }, (_, index) => {
            const half = count / 2;
            const upper = index >= half;
            const column = upper ? count - index - 1 : index;
            const pitch = 178 / half;
            const x = 61 + (column + 0.5) * pitch;
            const numbered = column === 0 || column === half - 1;
            return <g key={index}>
              <rect className={s.metal} x={x - pitch * .28} y={upper ? 41 : 111} width={pitch * .56} height="14" />
              {numbered && <text className={s.chartLead} x={x} y={upper ? 33 : 141}>{index + 1}</text>}
            </g>;
          })}
        </>
      ) : /SOT-23/.test(pkg) ? (
        <>
          <rect className={s.packageBody} x="94" y="55" width="112" height="53" rx="5" />
          {[{ x: 150, y: 38, labelY: 29 }, { x: 119, y: 108, labelY: 148 }, { x: 181, y: 108, labelY: 148 }].map(({ x, y, labelY }, i) => (
            <g key={x}>
              <rect className={s.metal} x={x - 5} y={y} width="10" height="17" />
              <text className={s.chartLead} x={x} y={labelY}>{cell.id === 'di-03' ? ['Cathode', 'Anode', 'NC drawn'][i] : pins[i]?.label}</text>
            </g>
          ))}
        </>
      ) : cell.id === 'di-01' || cell.id === 'di-02' ? (
        <>
          <rect className={s.metal} x="25" y="78" width="250" height="9" />
          <rect className={s.packageBody} x="91" y="61" width="118" height="43" rx={cell.id === 'di-01' ? 14 : 3} />
          <rect className={s.indexMark} x="183" y="64" width="8" height="37" />
          <text className={s.chartLead} x="55" y="121">Anode</text><text className={s.chartLead} x="243" y="121">Cathode</text>
        </>
      ) : cell.id === 'di-04' ? (
        <>
          <path className={s.metal} d="M79 85h7v32h-7z M136 99h7v30h-7z M221 86h7v31h-7z" />
          <path className={s.packageBody} d="M75 69L108 43H224L242 65V90L218 103H99L75 89Z M75 69L102 83H219L242 65" />
          <text className={s.chartLead} x="82" y="135">~</text><text className={s.chartLead} x="140" y="149">+</text><text className={s.chartLead} x="224" y="135">−</text>
        </>
      ) : cell.id === 'tr-01' || cell.id === 'tr-03' ? (
        <>
          <path className={s.packageBody} d="M157 42H189A38 38 0 0 1 189 118H157Z" />
          {pins.map((pin, i) => <g key={pin.n}><rect className={s.metal} x="80" y={60 + i * 18} width="77" height="5" /><text className={s.chartLead} x="61" y={67 + i * 18}>{pin.label}</text></g>)}
        </>
      ) : (
        <>
          {/mounting hole|TO-220|TO-3P/.test(pkg) ? <>
            <path className={s.packageBody} d="M100 101V48L109 39V24H191V39L200 48V101Z M100 54H200" />
            <circle className={s.packageBody} cx="150" cy="39" r="7" />
          </> : <path className={s.packageBody} d={count > 4 ? sipBody[cell.id] ?? 'M51 57H247V100H51Z' : 'M106 100V65L118 50H182L194 65V100Z'} />}
          {cell.id === 'ic-05' && <circle className={s.indexMark} cx="62" cy="87" r="3" />}
          {Array.from({ length: count }, (_, index) => {
            const x = count > 4 ? 62 + (176 * index) / (count - 1) : 117 + (66 * index) / Math.max(1, count - 1);
            // Leads are drawn left to right in the maker's physical order (front view, leads down); `pins` holds that order.
            const lookup = index + 1;
            const pin = pins.find((p) => p.n === lookup);
            const namesBelow = count > 4 ? (pin ? String(pin.n) : '') : (pin?.label ?? '');
            return <g key={index}>
              <rect className={s.metal} x={x - 2.5} y="100" width="5" height="24" rx="1" />
              {cell.numbersPrinted && count <= 4 && <text className={s.chartLead} x={x} y="92">{lookup}</text>}
              <text className={s.chartLead} x={x} y={index % 2 === 1 && count <= 4 ? 157 : 141}>{namesBelow}</text>
            </g>;
          })}
        </>
      )}
    </svg>
  );
}
