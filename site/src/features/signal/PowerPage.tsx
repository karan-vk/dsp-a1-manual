import { useMemo } from 'react';
import { useSearchParams } from 'react-router';
import { ArrowRight, CheckCircle2 } from 'lucide-react';
import { useCase } from '../../lib/case.ts';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import { normSrc } from '../../lib/provenance.ts';
import { Badge, Button, EmptyState, Explain, Section, Skeleton, SourceChip } from '../../ui/index.ts';
import { connectorBoard, endpointList, endpointSrc } from './connectors.ts';
import { Measurement } from './Measurement.tsx';
import { blockName, caution, family, indexGraph, nominal, sheetSrc, type Block, type BlockFile, type Edge, type Graph, type SchematicRail, type Sheet } from './model.ts';
import { Check, ElectricalSafety, PinToCase, SplitButton, TracePage, useSheets } from './shared.tsx';
import styles from './Signal.module.css';

interface Rail {
  name: string;
  block?: Block;
  detail?: SchematicRail;
}

const powerBasis = 'The block diagram’s power connections and the schematic’s annotated supply paths.';
const manualAliases: Record<string, string[]> = {
  'rail-15': ['+15', '-15'],
  'rail-5': ['+5V', '-5V'],
  'rail-5d-pos': ['+5D1', '+5D2'],
  'rail-10': ['+10'],
  'rail-vp': ['VP'],
  'rail-b1': ['+B1', '-B1'],
  'rail-b2': ['+B2', '-B2'],
  'rail-fl': ['FL1', 'FL2'],
};

function readRails(data: BlockFile | undefined, sheets: Sheet[]) {
  const blocks = data?.ioTerminals?.filter((block) => block.group === 'POWER SUPPLY RAILS') ?? [];
  const annotated = sheets.flatMap((sheet) => sheet.rails ?? []);
  const rails: Rail[] = annotated.map((detail) => ({
    name: detail.name, detail, block: blocks.find((block) => manualAliases[block.id]?.includes(detail.name)),
  }));
  for (const block of blocks) {
    if (!rails.some((rail) => rail.block === block)) rails.push({ name: block.label, block });
  }
  return rails;
}

function powerBranch(graph: Graph, target?: Block) {
  const parts: { block: Block; from?: Edge }[] = [];
  const visited = new Set<string>();
  let block = target;
  while (block && !visited.has(block.id)) {
    const from = graph.incoming.get(block.id)?.find((edge) => edge.domain === 'power');
    parts.unshift({ block, from });
    visited.add(block.id);
    block = from ? graph.blocks.get(from.from) : undefined;
  }
  return parts;
}

function railMatches(text: string, rail: Rail) {
  const names = rail.detail || !rail.block ? [rail.name] : [rail.name, ...(manualAliases[rail.block.id] ?? [])];
  const tokens = text.replace(/−/g, '-').match(/[+\-±](?:[A-Z]\d*|\d+[A-Z]*\d*)|\b(?:VP|FL[12]?)\b/gi) ?? [];
  return names.some((name) => tokens.some((token) => token.toUpperCase() === name.toUpperCase()
    || /^[-+]15$/.test(name) && token.toUpperCase() === `${name}V` || name === 'VP' && token === '-VP'));
}

function readingValue(value?: string) {
  if (!value) return undefined;
  const number = nominal(value.replace(/^AC\s*/i, '').replace(/\s*V(?:\s*(?:AC|DC))?$/i, ''));
  if (number == null) return undefined;
  return { value: number, unit: /AC/i.test(value) ? 'V AC' : 'V' };
}

export function Component() {
  const { data, loading } = useData<BlockFile>('manual/block-diagram');
  const { sheets, loading: loadingSheets, missing } = useSheets();
  return <TracePage title="Follow power through the amplifier" lede="Start at the transformer, then pick a supply line to see what it feeds and where the manual marks a reading.">
    <ElectricalSafety power />
    {loading || loadingSheets ? <Skeleton height={170} label="Loading power paths" />
      : <PowerTree data={data} sheets={sheets} />}
    {missing.some((page) => page >= 60) && !loadingSheets && <EmptyState compact title="Power-supply schematic detail is incomplete"
      missing={missing.filter((page) => page >= 60).map((page) => `data/manual/schematic-p${page}.json`)} />}
  </TracePage>;
}

function PowerTree({ data, sheets }: { data?: BlockFile; sheets: Sheet[] }) {
  const [params, setParams] = useSearchParams();
  const done = useCase()?.measurements ?? [];
  const graph = useMemo(() => indexGraph(data ?? {}), [data]);
  const rails = readRails(data, sheets);
  const active = rails.find((rail) => rail.name === params.get('rail')) ?? rails.find((rail) => rail.name === '+15' || rail.name === '±15') ?? rails[0];
  const mains = sheets.find((sheet) => sheet.mainsPath)?.mainsPath;
  const transformers = sheets.flatMap((sheet) => sheet.transformers ?? []);
  const diagControl = data?.controlLinks?.find((edge) => edge.pins?.some((pin) => pin.name === 'PRV'));
  const sense = sheets.flatMap((sheet) => sheet.powerDetect ?? []).filter((item) => item.signal?.startsWith('PRV'));
  if (!active) return <EmptyState title="Power paths are waiting for supply data" missing={['data/manual/block-diagram.json', 'data/manual/schematic-p60.json']} />;
  const url = `/power-tree?${new URLSearchParams({ rail: active.name })}`;
  const keys = new Set(done.map(({ node }) => node));
  const checked = rails.filter((rail) => keys.has(`rail:${rail.name}`)).length;
  return <>
    <div className={styles.traceGrid}>
      <Section title="Supply tree" description="The standby transformer powers the switch-on circuit. The main transformer feeds the amplifier after the mains relay closes.">
        <div className={styles.panel}>
          {[{ label: 'Standby branch', id: 'standby-transformer' }, { label: 'Switched branch', id: 'main-transformer' }].map(({ label, id }) => {
            const parts = powerBranch(graph, graph.blocks.get(id));
            if (!parts.length) return null;
            return <div key={id} className={styles.powerBranch}><h3>{label}</h3>
              <ol className={styles.powerPath}>{parts.map(({ block, from }) => <li key={block.id}>
                {from && <ArrowRight size={16} aria-hidden="true" />}<span>{blockName(block)}</span>
              </li>)}</ol>
              <SourceChip src={parts.at(-1)?.block.src} />
            </div>;
          })}
          {mains && <details className={styles.disclosure}><summary>Mains and standby wiring</summary>
            {[mains.standby, mains.main].map((branch, index) => <p key={index}>{branch?.join(' → ')}</p>)}
            <SourceChip of={mains} />
          </details>}
        </div>
        <div className={styles.panel}>
          <div className={styles.panelHead}><h3>Pick a supply rail</h3><span className={styles.mono}>{checked} of {rails.length} logged</span></div>
          <div className={styles.railGrid}>
            {rails.map((rail) => {
              const saved = keys.has(`rail:${rail.name}`);
              return <button key={rail.name} type="button" aria-pressed={rail.name === active.name}
                onClick={() => setParams((prior) => { const next = new URLSearchParams(prior); next.set('rail', rail.name); return next; })}>
                <strong>{rail.name}</strong>
                <span>{rail.detail?.printedVoltage ?? 'No printed reading indexed'}</span>
                {saved && <span><CheckCircle2 size={14} /> Logged</span>}
              </button>;
            })}
          </div>
        </div>
        {!!transformers.length && <div className={styles.panel}>
          <div className={styles.panelHead}><h3>Transformer secondaries</h3><SourceChip src={transformers[0]?.src} /></div>
          <ul className={styles.windings}>
            {transformers.flatMap((item) => (item.secondary ?? []).map((winding, index) => (
              <li key={`${item.ref}-${index}`}>
                <span className={styles.mono}>{winding.leads?.join(' / ') ?? item.ref}</span>
                <ArrowRight size={15} aria-hidden="true" /><span>{winding.destination}</span>
                {winding.printedVoltage && <strong className={styles.mono}>{winding.printedVoltage}</strong>}
                <SourceChip src={winding.voltageSrc ?? item.src} />
              </li>
            )))}
          </ul>
        </div>}
      </Section>
      <RailDetail key={active.name} rail={active} graph={graph} data={data} sheets={sheets} url={url} />
    </div>
    <Section title="What the CPU watches" description="The amplifier combines several supply checks into one signal called PRV. A PS PRT message points to the supply checks as a group.">
      <div className={styles.panel}>
        {sense.map((item) => {
          const reading = readingValue(item.printedVoltage);
          return <div key={item.signal} className={styles.detect}>
            <strong className={styles.mono}>{item.signal}</strong> {item.cpuPin && <span> · Main CPU pin {item.cpuPin}</span>}
            {item.path && <p>{Array.isArray(item.path) ? item.path.join(' → ') : item.path}</p>}
            {item.printedVoltage && <p>Printed reading <strong className={styles.mono}>{item.printedVoltage}</strong></p>}
            {item.note && <p>{item.note}</p>}
            <SourceChip of={item} /> {item.src && <SourceChip src={item.src} />}
            {reading && <Measurement node={`rail-monitor:${item.signal}`} label={item.signal ?? 'Supply monitor'}
              expected={reading.value} unit={reading.unit} url="/power-tree" src={item.src} />}
          </div>;
        })}
        <div className={styles.actions}>
          <SourceChip src={{ pdfPage: 11, manualPage: 9, bbox: [334, 2100, 1940, 520] }} />
          {diagControl && <SourceChip of={diagControl} />}
          <Button to={links.protection('PS PRT')}>PS PRT protection</Button>
          <Button to={links.diagMenu(9)}>DIAG supply monitor</Button>
        </div>
      </div>
    </Section>
  </>;
}

function RailDetail({ rail, graph, data, sheets, url }: { rail: Rail; graph: Graph; data?: BlockFile; sheets: Sheet[]; url: string }) {
  const { detail, block } = rail;
  const parts = powerBranch(graph, block);
  const src = normSrc(detail?.src ?? block?.src);
  const schematic = src && detail ? links.schematic(src.pdfPage, { focus: src.bbox }) : undefined;
  const reading = readingValue(detail?.printedVoltage);
  const endpoints = endpointList(sheets).flatMap((end) => {
    const matches = end.connector.pins?.filter((pin) => pin.signal && railMatches(pin.signal, rail)) ?? [];
    const pins = matches.map((pin) => pin.pin).filter((pin) => pin != null);
    return matches.length ? [{ end, pins }] : [];
  });
  const regions = sheets.flatMap((sheet) => (sheet.regions ?? [])
    .filter((region) => region.supplies?.some((supply) => railMatches(supply, rail)))
    .map((region) => ({ sheet, region })));
  const hasAmpAssignments = regions.some(({ region }) => region.id.includes('power-amp') || region.id.startsWith('front-effect-amp'));
  const connections = (data?.supplyLinks ?? []).filter((edge) => block && edge.from === block.id && !(hasAmpAssignments && edge.confidence === 'low'));
  return <Section title={`${rail.name} supply`} aside={detail?.printedVoltage && <Badge tone="signal" mono>{detail.printedVoltage}</Badge>}>
    <div className={styles.panel}>
      {parts.length > 0 && <ol className={styles.powerPath}>{parts.map(({ block: item, from }) => (
        <li key={item.id}>{from && <ArrowRight size={16} aria-hidden="true" />}<span>{item === block ? rail.name : blockName(item)}</span></li>
      ))}</ol>}
      {detail ? <>
        <dl className={styles.facts}>
          {detail.winding && <div><dt>Secondary winding</dt><dd>{detail.winding}</dd></div>}
          {detail.rectifier && <div><dt>Rectifier</dt><dd>{detail.rectifier}</dd></div>}
          {detail.regulator && <div><dt>Regulator</dt><dd>{detail.regulator}</dd></div>}
          {detail.path && <div><dt>Wiring</dt><dd>{detail.path}</dd></div>}
          {detail.sense && <div><dt>Supply monitoring</dt><dd>{detail.sense}</dd></div>}
        </dl>
        {detail.note && <p>{detail.note}</p>}
        <Check reason={caution(detail)} />
        <div className={styles.actions}><SourceChip of={detail} /><SourceChip src={detail.src} /></div>
      </> : <>
        {parts.at(-2)?.block && <Explain beginner={parts.at(-2)?.block.beginner} technician={parts.at(-2)?.block.technician} source={parts.at(-2)?.block.explain} />}
        <div className={styles.actions}>
          <SourceChip kind="derived" basis={powerBasis} />
          <SourceChip src={block?.src} />
        </div>
      </>}
    </div>
    <div className={styles.panel}>
      <h3>Where to measure</h3>
      {detail?.printedVoltage ? <>
        <p><strong className={styles.mono}>{detail.printedVoltage}</strong> {detail.voltageLocation ?? (detail.regulator ? `at the ${detail.regulator} supply output` : 'at the point annotated on the schematic')}. <SourceChip src={detail.src} /></p>
        {schematic && <div className={styles.actions}><Button to={schematic}>Open test point</Button><SplitButton to={schematic} /></div>}
        <Measurement node={`rail:${rail.name}`} label={`${rail.name} supply`} expected={reading?.value} unit={reading?.unit}
          src={detail.src} url={url} />
      </> : <EmptyState compact title="No printed reading is indexed for this rail">
        Use the rail’s original diagram and the connector locations below to identify it.
      </EmptyState>}
      <PinToCase itemKey={`rail:${rail.name}`} label={`${rail.name} supply`} url={url} />
    </div>
    <div className={styles.panel}>
      <h3>What loses power</h3>
      {detail?.downstream && <p>{detail.downstream} <SourceChip of={detail} /></p>}
      {detail?.destinations?.map((destination, index) => (
        <div className={styles.feed} key={index}>
          <span>{connectorBoard(destination.board)} · <strong className={styles.mono}>{destination.ref}</strong>
            {destination.pins?.length ? ` · pins ${destination.pins.join(', ')}` : ''}</span>
          {destination.pdfPage && <Button variant="ghost" to={links.schematic(destination.pdfPage, { ref: destination.ref, board: family(destination.board) })}>Schematic</Button>}
          <SourceChip src={destination.src ?? detail.src} />
        </div>
      ))}
      {connections.map((edge) => {
        const target = graph.blocks.get(edge.to);
        return target && <div className={styles.feed} data-dashed={Boolean(caution(edge))} key={edge.to}>
          <span>{blockName(target)}</span><SourceChip of={edge} /><Check reason={caution(edge)} />
        </div>;
      })}
      {regions.length > 0 && <details className={styles.disclosure} open={!detail?.destinations?.length}>
        <summary>Circuit blocks on this rail ({regions.length})</summary>
        <ul className={styles.detailList}>{regions.map(({ sheet, region }) => (
          <li key={`${sheet.sheet.pdfPage}-${region.id}`}>
            <Button variant="ghost" to={links.schematic(sheet.sheet.pdfPage, { focus: region.bbox, board: family(region.board) })}>{region.name}</Button>
            <SourceChip src={sheetSrc(sheet, region)} /> <Check reason={caution(region)} />
          </li>
        ))}</ul>
      </details>}
      {endpoints.length > 0 && <details className={styles.disclosure}>
        <summary>Connectors carrying this rail ({endpoints.length})</summary>
        <ul className={styles.detailList}>{endpoints.map(({ end, pins }) => (
          <li key={end.id}>
            <Button variant="ghost" to={`/interconnect?${new URLSearchParams({ connector: end.id })}`}>
              {end.board} · {end.connector.ref}
              {pins.length > 0 && <> · {pins.length === 1 ? 'pin' : 'pins'} {pins.join(', ')}</>}
            </Button>
            <SourceChip src={endpointSrc(end)} />
          </li>
        ))}</ul>
      </details>}
      {!regions.length && !endpoints.length && !connections.length && !detail?.destinations?.length && <EmptyState compact title="No downstream blocks have been confirmed for this rail" />}
    </div>
  </Section>;
}
