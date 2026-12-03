import { useEffect, useMemo, useRef } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router';
import { ArrowRight, CheckCircle2, CircleHelp, RotateCcw } from 'lucide-react';
import { logMeasurement } from '../../lib/case.ts';
import { useData } from '../../lib/data.ts';
import { useJourney } from '../../lib/journey.ts';
import { links } from '../../lib/links.ts';
import type { Bbox, RefsFile } from '../../lib/types.ts';
import { Badge, Button, EmptyState, Explain, Figure, Ref, Skeleton, SourceChip } from '../../ui/index.ts';
import { BlockDiagram } from './BlockDiagram.tsx';
import { Measurement } from './Measurement.tsx';
import { blockHref, blockName, boardName, caution, derived, indexGraph, nominal, type Block, type BlockFile, type IcFile } from './model.ts';
import { describeProbe } from './probe.ts';
import { Check, ElectricalSafety, PinToCase, SplitButton, TracePage, useSheets } from './shared.tsx';
import { compatible, defaultSelection, groupStages, modes, narrowStages, presetSelection, stagesFromHome, trace, type Mode, type Route, type Selection } from './tracing.ts';
import styles from './Signal.module.css';

function terminalLabel(block: Block) {
  if (block.group === 'SPEAKER TERMINALS' || block.group === 'PHONES') return blockName(block).replace(/ \([+− ]+\)$/, '');
  return [blockName(block), block.group].filter(Boolean).join(' · ');
}

function widenCrop([x, y, w, h]: Bbox): Bbox {
  // Keep the selected component centred while including the nearby wiring.
  const width = Math.max(w, h * 1.7, 360);
  return [Math.max(0, Math.round(x - (width - w) / 2)), y, Math.round(width), h];
}

function configUrl(selection: Selection, path?: string | null, branch?: string | null, stage?: string | null) {
  const params = new URLSearchParams();
  if (path) params.set('path', path);
  if (branch) params.set('branch', branch);
  if (stage) params.set('stage', stage);
  if (!path) {
    params.set('source', selection.source);
    params.set('output', selection.output);
    params.set('mode', selection.mode);
  }
  return `${links.signalFlow()}?${params}`;
}

function urlWithStage(url: string, stage: string) {
  const [pathname, search] = url.split('?');
  const params = new URLSearchParams(search);
  params.set('stage', stage);
  return `${pathname}?${params}`;
}

export function Component() {
  const { data, loading } = useData<BlockFile>('manual/block-diagram');
  return (
    <TracePage title="Follow the sound from jack to speaker"
      lede="Pick what you’re playing and which output is silent. Follow the signal one stage at a time to see where it stops.">
      {loading ? <Skeleton height={160} label="Loading block diagram" />
        : data?.nodes?.length ? <Signal data={data} />
          : <EmptyState title="Signal paths are waiting for the block diagram" missing={['data/manual/block-diagram.json']} />}
    </TracePage>
  );
}

function Signal({ data }: { data: BlockFile }) {
  const [params, setParams] = useSearchParams();
  const navigate = useNavigate();
  const { data: refs } = useData<RefsFile>('refs');
  const graph = useMemo(() => indexGraph(data), [data]);
  const paths = data.paths ?? [];
  const presetId = params.get('path');
  const preset = paths.find((item) => item.id === presetId && presetSelection(item));
  const branchIndex = params.get('branch');
  const branch = branchIndex != null && /^\d+$/.test(branchIndex) ? preset?.branches?.[Number(branchIndex)] : undefined;
  const stageKey = params.get('stage');
  const homeStage = stagesFromHome.find((item) => item.id === stageKey);
  const homePath = homeStage && ['dir', 'decoders', 'sound-fields', 'dac'].includes(homeStage.id)
    ? paths.find((item) => item.id === 'digital-pcm-optical') : undefined;
  const mode = modes.find(([id]) => id === params.get('mode'))?.[0] ?? defaultSelection.mode;
  const homeSelection = homePath && !params.has('source') ? presetSelection(homePath) : undefined;
  const selection: Selection = (preset && presetSelection(preset, branch)) ?? homeSelection ?? {
    source: params.get('source') ?? defaultSelection.source,
    output: params.get('output') ?? defaultSelection.output,
    mode,
  };
  const route = trace(graph, paths, selection, preset, branch);
  const { source, output } = selection;
  const sourceBlock = graph.blocks.get(source);
  const inputs = (data.ioTerminals ?? []).filter((node) => node.direction === 'in' && node.domain !== 'control' && node.domain !== 'power');
  const outputs = (data.ioTerminals ?? []).filter((node) => node.direction === 'out' && node.domain !== 'control' && node.domain !== 'power');
  const modeChoices = modes.filter(([id]) => id === selection.mode || !sourceBlock || !inputs.includes(sourceBlock) || compatible(sourceBlock, id));
  const availableOutputs = outputs.filter((node) => node.id === output || trace(graph, paths, { ...selection, output: node.id, channel: undefined }));
  const url = configUrl(selection, preset?.id, branch ? branchIndex : null, stageKey);

  const setQuery = (nextUrl: string) => {
    const next = new URLSearchParams(nextUrl.split('?')[1]);
    const split = params.get('split');
    if (split) next.set('split', split);
    setParams(next);
  };
  const choose = (next: Selection, findOutput: boolean) => {
    const node = graph.blocks.get(next.source);
    if (node && !compatible(node, next.mode)) next.mode = modes.find(([id]) => compatible(node, id))?.[0] ?? next.mode;
    if (findOutput && !trace(graph, paths, next)) {
      const preferred = [graph.blocks.get(defaultSelection.output), ...outputs];
      const match = preferred.find((item) => item && trace(graph, paths, { ...next, output: item.id }));
      if (match) next.output = match.id;
    }
    setQuery(configUrl(next));
  };
  const setProgram = (nextMode: Mode) => choose({ source, output, mode: nextMode }, true);
  const sourceLabel = sourceBlock ? terminalLabel(sourceBlock) : 'Source';
  const outputBlock = graph.blocks.get(output);
  const outputLabel = outputBlock ? terminalLabel(outputBlock) : 'Output';

  return (
    <>
      <div className={styles.pickers}>
        <label><span className="label">Source</span>
          <select value={source} onChange={(event) => choose({ source: event.target.value, output, mode: selection.mode }, true)}>
            {!inputs.some((node) => node.id === source) && <option value={source}>{sourceLabel}</option>}
            {inputs.map((node) => <option key={node.id} value={node.id}>{terminalLabel(node)}</option>)}
          </select>
        </label>
        <label><span className="label">Silent output</span>
          <select value={output} onChange={(event) => choose({ source, output: event.target.value, mode: selection.mode }, false)}>
            {!availableOutputs.some((node) => node.id === output) && <option value={output}>{outputLabel}</option>}
            {availableOutputs.map((node) => <option key={node.id} value={node.id}>{terminalLabel(node)}</option>)}
          </select>
        </label>
        <label><span className="label">Sound program</span>
          <select value={selection.mode} onChange={(event) => setProgram(event.target.value as Mode)}>
            {modeChoices.map(([id, label]) => <option key={id} value={id}>{label}</option>)}
          </select>
        </label>
      </div>
      <div className={styles.presets}>
        <label><span className="label">Manual traces</span>
          <select value={preset?.id ?? ''} onChange={(event) => {
            if (event.target.value === 'power-on') navigate('/power-tree');
            else setQuery(links.signalFlow({ path: event.target.value }));
          }}>
            <option value="">Pick a manual trace</option>
            {paths.filter((item) => item.id === 'power-on' || presetSelection(item)).map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
          </select>
        </label>
        {!!preset?.branches?.length && <label><span className="label">Branch</span>
          <select value={branch ? branchIndex! : ''} onChange={(event) => setQuery(configUrl(selection, preset.id, event.target.value))}>
            <option value="">Main route</option>
            {preset.branches.map((nodeIds, index) => {
              const first = graph.blocks.get(nodeIds[0] ?? '');
              const last = graph.blocks.get(nodeIds.at(-1) ?? '');
              return <option key={index} value={index}>{first && blockName(first)} → {last && blockName(last)}</option>;
            })}
          </select>
        </label>}
        {presetId === 'power-on' && <Button to="/power-tree">Open the power-on trace</Button>}
      </div>
      {route?.nodes.length ? <ActiveTrace route={route} data={data} refs={refs} url={url}
        homeStage={homeStage} selectedId={stageKey} changeStage={(id) => setQuery(configUrl(selection, preset?.id, branch ? branchIndex : null, id))}
        traceName={`${sourceLabel} → ${outputLabel} · ${modes.find(([id]) => id === selection.mode)?.[1]}`} />
        : <EmptyState title="No signal path for these settings">
          This program does not reach the selected output in the block diagram. Try a manual trace or choose a different source.
        </EmptyState>}
      <BlockDiagram data={data} graph={graph} route={route} refs={refs} />
    </>
  );
}

const answers = [
  ['present', 'Signal present'],
  ['absent', 'No signal'],
  ['skip', 'Can’t measure'],
] as const;
type Answer = (typeof answers)[number][0];

function ActiveTrace({ route, data, refs, url, homeStage, selectedId, changeStage, traceName }: {
  route: Route; data: BlockFile; refs?: RefsFile; url: string; homeStage?: (typeof stagesFromHome)[number];
  selectedId: string | null; changeStage: (id: string) => void; traceName: string;
}) {
  const stages = groupStages(route);
  const pathKey = `signal:${traceName}:${route.nodes.map((node) => node.id).join('/')}`;
  const progress = useJourney(pathKey, { kind: 'tracer', title: traceName, url });
  const narrowed = narrowStages(stages, progress.answers);
  const jump = stages.find((stage) => stage.id === selectedId || stage.nodes.some((node) => node.id === homeStage?.node));
  const selected = jump ?? narrowed.next ?? stages[narrowed.start] ?? stages[0]!;
  const next = narrowed.next;
  const { sheets } = useSheets();
  const { data: icsA } = useData<IcFile>('manual/ics-a');
  const { data: icsB } = useData<IcFile>('manual/ics-b');
  const probe = describeProbe(selected, sheets, [icsA, icsB], refs);
  const nextProbe = next && describeProbe(next, sheets, [icsA, icsB], refs);
  const strip = useRef<HTMLOListElement>(null);
  const stripItem = useRef<HTMLLIElement>(null);
  useEffect(() => {
    const list = strip.current;
    const current = stripItem.current;
    if (!list || !current) return;
    list.scrollLeft = Math.max(0, current.offsetLeft - list.clientWidth / 2 + current.clientWidth / 2);
  }, [selected.id]);
  const schematic = probe.target.page ? links.schematic(probe.target.page, {
    board: probe.target.board, ref: probe.target.ref, focus: probe.target.bbox,
  }) : undefined;
  const first = route.nodes[0];
  const last = route.nodes.at(-1);
  const test = (answer: Answer, label: string) => {
    if (!next || !nextProbe) return;
    const question = `Signal at ${nextProbe.label}`;
    progress.answer(next.id, answer, { label, question });
    const result = narrowStages(stages, [...progress.answers, { node: next.id, value: answer }]);
    if (result.count <= 1) progress.finish(`Trace narrowed to ${result.count} remaining stages for ${traceName}.`);
    logMeasurement({ node: `trace:${nextProbe.block.id}:${next.edge?.id ?? route.channel ?? 'output'}`, label: question,
      value: null, valueText: label, unit: '', expected: { unit: '', text: nextProbe.expect },
      status: answer === 'present' ? 'ok' : answer === 'absent' ? 'low' : 'unknown',
      src: nextProbe.src, url: urlWithStage(url, next.id),
      note: traceName,
    });
  };

  return (
    <>
      <section className={styles.pathStrip} aria-label="Signal path stages">
        <div className={styles.stripHead}>
          <strong>{first && blockName(first)} <span aria-hidden="true">→</span> {last && blockName(last)}</strong>
          <span className={styles.mono} aria-live="polite">{narrowed.count} of {stages.length} stages still suspect</span>
        </div>
        <ol ref={strip} className={styles.stages}>
          {stages.map((stage, index) => {
            const nextStage = stage.id === next?.id;
            const cleared = index < narrowed.start;
            const status = nextStage ? 'Probe here next' : cleared ? 'Signal reached here'
              : index > narrowed.end ? 'Beyond the break' : narrowed.skipped.has(stage.id) ? 'Check skipped' : 'Suspect';
            const board = boardName(stage.nodes.at(-1)?.board);
            const lastNode = stage.nodes.at(-1);
            const ref = lastNode?.ic || lastNode?.refs?.[0];
            const displayRef = ref && ref.length > 25 ? ref.match(/[A-Z]+[0-9]+[A-Z]?/)?.[0] : ref;
            return <li key={stage.id} ref={stage.id === selected.id ? stripItem : undefined}>
              <button type="button" className={styles.stageButton} data-state={nextStage ? 'next' : cleared ? 'cleared' : undefined}
                aria-pressed={stage.id === selected.id} onClick={() => changeStage(stage.id)}>
                <span className="label">{board || (stage.nodes[0]?.group ? 'Connector' : 'Signal path')}</span>
                <strong>{stage.title}</strong>
                {displayRef && <span className={styles.mono}>{displayRef}</span>}
                <span className={styles.stageStatus}>{status}</span>
              </button>
              {index + 1 < stages.length && <ArrowRight size={15} className={styles.stageArrow} aria-hidden="true" />}
            </li>;
          })}
        </ol>
        <div className={styles.legend}>
          <SourceChip {...(route.curated?.explain ?? derived)} />
          {data.sheets?.map((sheet) => <SourceChip key={sheet.pdfPage} src={sheet.src ?? { pdfPage: sheet.pdfPage }} />)}
          <span>Swipe or scroll to see every stage.</span>
        </div>
      </section>
      <div className={styles.traceGrid}>
        <section aria-label="Half-split test" className={styles.probeCard}>
          {next && nextProbe ? <>
            <div className={styles.eyebrow}>Check {progress.answers.length + 1}</div>
            <h2>Does the signal reach {nextProbe.label}?</h2>
            <p>Keep the selected source playing and use the same program and output for every check.</p>
            <ElectricalSafety />
            <dl className={styles.facts}>
              <div><dt>Test point</dt><dd>{nextProbe.label} <SourceChip src={nextProbe.src} />
                {nextProbe.connector && <><br />Also at {nextProbe.connector.label} <SourceChip src={nextProbe.connector.src} /></>}
              </dd></div>
              <div><dt>Tool</dt><dd>{nextProbe.isOptical ? 'Compatible optical receiver' : 'Oscilloscope'}</dd></div>
              <div><dt>Expect</dt><dd>{nextProbe.expect} <SourceChip kind="general" basis="Expected signal type is based on the block diagram’s connection. The test uses a known working source." /></dd></div>
              {!nextProbe.isOptical && <div><dt>Probe reference</dt><dd>Use the reference identified on the schematic for this test point.</dd></div>}
            </dl>
            {nextProbe.pin == null && !nextProbe.block.direction && <p className={styles.muted}>The block diagram gives no output pin here. Confirm the test point on the schematic before measuring.</p>}
            {next.edge && <Check reason={caution(next.edge)} />}
            <div className={styles.answerRow}>
              {answers.map(([id, label]) => <Button key={id} className={id === 'present' ? styles.present : undefined}
                variant={id === 'absent' ? 'danger' : 'secondary'} size="lg" type="button" onClick={() => test(id, label)}>{label}</Button>)}
            </div>
            <p className={styles.why}>A middle check divides the remaining stages into two groups. If the signal is present here, look farther toward the output. If it’s missing, look here or earlier. Skipping leaves both groups open.</p>
          </> : <>
            <div className={styles.eyebrow}>Trace result</div>
            <h2>{narrowed.count === 1 ? `Focus on ${stages[narrowed.start]?.title.toLowerCase()}`
              : narrowed.count ? 'The remaining checks need a test point' : 'The signal reached the last test point'}</h2>
            <p>{narrowed.count === 1
              ? 'The break is between the last point with a signal and the first point where it was missing. Check the wiring, switch settings and parts in this section before replacing anything.'
              : narrowed.count
                ? 'The remaining checks were skipped or answered. Revisit a check if you can get a reading, or share the case file with a technician.'
                : 'Verify the connected speaker, cable or receiving equipment if the symptom is still present.'}</p>
          </>}
          <div className={styles.actions}>
            <PinToCase itemKey={pathKey} label={traceName} url={url} />
            {(progress.answers.length > 0) && <Button type="button" icon={<RotateCcw size={16} />} onClick={() => progress.reset()}>Restart checks</Button>}
          </div>
          {progress.answers.length > 0 && <ol className={styles.trail} aria-label="Earlier checks">
            {progress.answers.map((answer, index) => <li key={answer.node}>
              <Button type="button" variant="ghost" onClick={() => progress.backTo(index)}
                icon={answer.value === 'present' ? <CheckCircle2 size={16} /> : <CircleHelp size={16} />}
                title="Return to this check">{answer.question} · {answer.label}</Button>
            </li>)}
          </ol>}
        </section>
        <aside className={styles.context} aria-label="Selected stage details">
          <div className={styles.panel}>
            <div className={styles.panelHead}><h2>{selected.title}</h2><SourceChip src={probe.block.src} /></div>
            {probe.target.page && probe.target.bbox
              ? <Figure page={probe.target.page} bbox={widenCrop(probe.target.bbox)} alt={`Schematic showing ${probe.label}`} maxHeight={160} noSource />
              : probe.block.pdfPage && probe.block.bbox
                ? <Figure page={probe.block.pdfPage} bbox={widenCrop(probe.block.bbox)} alt={`Block diagram showing ${probe.label}`} maxHeight={160} noSource />
                : <div className={styles.figureEmpty}>No schematic crop has been indexed for this point.</div>}
            <div className={styles.actions}>
              {schematic && <><Button to={schematic}>Open schematic</Button><SplitButton to={schematic} /></>}
              {probe.target.ic && <Button to={links.ic(probe.target.ic, probe.pin)}>IC data{probe.pin ? ` · pin ${probe.pin}` : ''}</Button>}
            </div>
            {probe.connector && <p>Connector {probe.connector.label} <SourceChip src={probe.connector.src} /></p>}
            {probe.icPin?.function && <p>{probe.icPin.function} <SourceChip src={probe.icPin.src} /></p>}
            {probe.dc && <>
              <p>Printed DC reading <strong className={styles.mono}>{probe.dc.value} {probe.dc.unit ?? 'V'}</strong> <SourceChip src={probe.dc.src} /></p>
              <Check reason={caution(probe.dc)} />
              <Measurement key={probe.label} node={`signal-dc:${probe.target.board}:${probe.label}`} label={probe.label}
                src={probe.dc.src} url={url} expected={nominal(probe.dc.value)} unit={probe.dc.unit} />
            </>}
          </div>
          <div className={styles.panel}>
            <h2>In this stage</h2>
            <ul className={styles.detailList}>
              {selected.nodes.map((node) => <li key={node.id}>
                <div className={styles.panelHead}><Link to={blockHref(node, refs)}>{blockName(node)}</Link><SourceChip src={node.src} /></div>
                {selected.nodes.length === 1 && <Explain beginner={node.beginner} technician={node.technician} text={node.labelAsPrinted} source={node.explain} />}
                {!!node.refs?.length && node.board && <div className={styles.parts}>{node.refs.map((ref) => <Ref key={ref} board={boardName(node.board)} designator={ref} />)}</div>}
                <Check reason={caution(node)} />
              </li>)}
            </ul>
            {probe.chainText && <Explain technician={probe.chainText} beginner={probe.block.beginner} source={probe.chain} />}
            {selected.edge && <Check reason={caution(selected.edge)} />}
            {narrowed.next?.id !== selected.id && narrowed.next && <Button type="button" onClick={() => changeStage(narrowed.next!.id)}>Show next test point</Button>}
          </div>
          {route.curated && <details className={styles.disclosure}>
            <summary>About this manual trace</summary>
            <div className={styles.panel}>
              {route.curated.mode && <div><Badge tone="signal">{route.curated.mode}</Badge></div>}
              <Explain beginner={route.curated.beginner} technician={route.curated.technician} source={route.curated.explain} />
            </div>
          </details>}
        </aside>
      </div>
    </>
  );
}
