import { useEffect, useId, useMemo, useRef, useState } from 'react';
import { Link } from 'react-router';
import type { RefsFile } from '../../lib/types.ts';
import { Badge, Button, Section, SourceChip } from '../../ui/index.ts';
import { blockHref, blockName, caution, derived, type Block, type BlockFile, type Edge, type Graph } from './model.ts';
import type { Route } from './tracing.ts';
import styles from './Signal.module.css';

const COLUMN = 174;
const ROW = 82;
const CARD_W = 146;
const CARD_H = 56;
const PAD = 21;
const TITLE = 43;

interface Position { x: number; y: number; height: number; region: string }
interface Region { id: string; name: string; x: number; y: number; width: number; height: number }

function redraw(data: BlockFile, graph: Graph) {
  const grid = data.layoutRegions ?? [];
  const positions = new Map<string, Position>();
  const terminalPositions = new Map<string, { region: string; side: number; row: number }>();
  const buckets = new Map<string, number>();
  const regionFor = (node: Block) => node.layout?.region ?? 'other';
  const count = (region: string, side: number) => buckets.get(`${region}/${side}`) ?? 0;
  for (const terminal of data.ioTerminals ?? []) {
    const outgoing = graph.outgoing.get(terminal.id) ?? [];
    const incoming = graph.incoming.get(terminal.id) ?? [];
    const side = incoming.length && (terminal.direction !== 'in' || !outgoing.length) ? 1 : 0;
    const linked = (side ? [...incoming, ...outgoing] : [...outgoing, ...incoming])
      .map((edge) => graph.blocks.get(edge.from === terminal.id ? edge.to : edge.from))
      .find((node) => node?.layout);
    const region = linked ? regionFor(linked) : terminal.domain === 'power' ? 'power' : 'other';
    const row = count(region, side);
    buckets.set(`${region}/${side}`, row + 1);
    terminalPositions.set(terminal.id, { region, side, row });
  }

  const other = [...graph.blocks.values()].filter((node) => !node.layout && !terminalPositions.has(node.id));
  const regionsInput = buckets.has('other/0') || buckets.has('other/1') || other.length || !grid.length
    ? [...grid, { id: 'other', name: 'Other connections', place: { x: 0, y: Math.max(0, ...grid.map((r) => r.place.y)) + 1 }, cols: 3, rows: other.length }]
    : grid;

  const colWidths: number[] = [];
  const rowHeights: number[] = [];
  const boxes = regionsInput.map((region) => {
    const width = (region.cols + 2) * COLUMN + PAD;
    const height = Math.max(region.rows, count(region.id, 0), count(region.id, 1), 1) * ROW + TITLE + PAD;
    colWidths[region.place.x] = Math.max(colWidths[region.place.x] ?? 0, width);
    rowHeights[region.place.y] = Math.max(rowHeights[region.place.y] ?? 0, height);
    return { ...region, width, height };
  });
  const offset = (sizes: number[], index: number) => sizes.slice(0, index).reduce((sum, width) => sum + width + PAD, PAD);
  const regions: Region[] = boxes.map((region) => ({
    ...region, x: offset(colWidths, region.place.x), y: offset(rowHeights, region.place.y),
  }));
  const regionById = new Map(regions.map((region) => [region.id, region]));

  for (const node of graph.blocks.values()) {
    const terminal = terminalPositions.get(node.id);
    const region = regionById.get(terminal?.region ?? regionFor(node)) ?? regions[0];
    if (!region) continue;
    const col = terminal ? terminal.side === 0 ? 0 : (region.width - PAD) / COLUMN - 1 : (node.layout?.col ?? 0) + 1;
    const row = terminal?.row ?? node.layout?.row ?? other.indexOf(node);
    positions.set(node.id, {
      x: region.x + PAD + col * COLUMN,
      y: region.y + TITLE + Math.max(0, row) * ROW,
      height: node.layout?.rowSpan ? (node.layout.rowSpan - 1) * ROW + CARD_H : CARD_H,
      region: region.id,
    });
  }
  return { regions, positions, width: offset(colWidths, colWidths.length), height: offset(rowHeights, rowHeights.length) };
}

function edgePath(edge: Edge, from: Position, to: Position) {
  const forward = to.x >= from.x;
  const x1 = from.x + (forward ? CARD_W : 0);
  const x2 = to.x + (forward ? 0 : CARD_W);
  const y1 = Math.max(from.y + 24, Math.min(from.y + from.height - 18, to.y + 28));
  const y2 = Math.max(to.y + 24, Math.min(to.y + to.height - 18, from.y + 28));
  const dx = Math.max(22, Math.min(180, Math.abs(x2 - x1) * 0.45)) * (forward ? 1 : -1);
  if (edge.from === edge.to) return `M ${x1} ${y1} c -34 -44 175 -62 ${CARD_W} 0`;
  return `M ${x1} ${y1} C ${x1 + dx} ${y1}, ${x2 - dx} ${y2}, ${x2} ${y2}`;
}

const shorten = (value: string, max = 22) => value.length > max ? `${value.slice(0, max - 1)}…` : value;

export function BlockDiagram({ data, graph, route, refs }: { data: BlockFile; graph: Graph; route?: Route; refs?: RefsFile }) {
  const prefix = useId();
  const [zoom, setZoom] = useState(0.75);
  const [lane, setLane] = useState('');
  const [showSupport, setShowSupport] = useState(false);
  const [showList, setShowList] = useState(false);
  const canvas = useRef<HTMLDivElement>(null);
  const layout = useMemo(() => redraw(data, graph), [data, graph]);
  const activeNodes = new Set(route?.nodes.map((node) => node.id));
  const activeEdges = new Set(route?.edges);
  const lines: Edge[] = [
    ...(data.edges ?? []),
    ...(data.supplyLinks ?? []).filter((e) => !e.drawnOnBlockDiagram).map((e) => ({ ...e, domain: 'power', style: 'dashed' })),
    ...(data.controlLinks ?? []).filter((e) => !e.drawnOnBlockDiagram).map((e) => ({ ...e, domain: 'control', style: 'dashed' })),
  ];
  const uncertain = lines.filter((edge) => caution(edge));
  const visible = (node: Block) => !lane || node.lane === lane || activeNodes.has(node.id);
  const jump = (x: number, y: number, scale = zoom) => canvas.current?.scrollTo({ left: Math.max(0, (x - PAD) * scale), top: Math.max(0, (y - PAD) * scale) });
  const firstNodeId = route?.nodes[0]?.id;
  const startingRegion = layout.regions.find((region) => region.id === layout.positions.get(firstNodeId ?? '')?.region);
  useEffect(() => {
    // Keep the region heading and surrounding blocks in view at the start of a trace.
    canvas.current?.scrollTo({
      left: Math.max(0, (startingRegion?.x ?? 0) - PAD) * 0.75,
      top: Math.max(0, (startingRegion?.y ?? 0) - PAD) * 0.75,
    });
  }, [startingRegion]);
  const home = () => jump(startingRegion?.x ?? 0, startingRegion?.y ?? 0);

  return (
    <Section title="Block diagram" description="Scroll the canvas in either direction, or jump to a section. Select a block to open its schematic or IC data."
      actions={<div className={styles.actions}>{data.sheets?.map((sheet) => <SourceChip key={sheet.pdfPage} src={sheet.src ?? { pdfPage: sheet.pdfPage }} />)}</div>}>
      <div className={styles.diagramPanel}>
        <div className={styles.toolbar}>
          <label><span className="label">Jump to section</span><select value="" onChange={(event) => {
            const region = layout.regions.find((item) => item.id === event.target.value);
            if (region) jump(region.x, region.y);
          }}>
            <option value="" disabled>Choose section</option>
            {layout.regions.map((region) => <option key={region.id} value={region.id}>{region.name}</option>)}
          </select></label>
          <label><span className="label">Highlight lane</span><select value={lane} onChange={(event) => {
            const value = event.target.value;
            setLane(value);
            const first = (data.nodes ?? []).find((node) => node.lane === value);
            const at = first ? layout.positions.get(first.id) : undefined;
            if (at) jump(at.x, at.y);
          }}>
            <option value="">All lanes</option>
            {data.lanes?.map((entry) => <option key={entry.id} value={entry.id}>{entry.name}</option>)}
          </select></label>
          <label><span className="label">Zoom</span><select value={zoom} onChange={(event) => {
            const value = Number(event.target.value);
            const at = canvas.current;
            const left = (at?.scrollLeft ?? 0) / zoom;
            const top = (at?.scrollTop ?? 0) / zoom;
            setZoom(value);
            if (at) requestAnimationFrame(() => { at.scrollLeft = left * value; at.scrollTop = top * value; });
          }}>
            {[0.25, 0.5, 0.75, 1, 1.25].map((level) => <option key={level} value={level}>{level * 100}%</option>)}
          </select></label>
          {route && <Button type="button" onClick={home}>Start of trace</Button>}
          <Button type="button" pressed={showSupport} onClick={() => setShowSupport(!showSupport)}>Power and control</Button>
        </div>
        <div className={styles.diagramCanvas} ref={canvas} tabIndex={0} aria-label="Scrollable signal block diagram">
          <svg style={{ width: layout.width * zoom, height: layout.height * zoom }} viewBox={`0 0 ${layout.width} ${layout.height}`} aria-label="DSP-A1 block layout">
            <defs>
              {['normal', 'active', 'control', 'power'].map((kind) => <marker key={kind} id={`${prefix}-${kind}`}
                markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto-start-reverse">
                <path className={styles[kind]} d="M 0 0 L 6 3 L 0 6 z" />
              </marker>)}
            </defs>
            {layout.regions.map((region) => <g key={region.id}>
              <rect className={styles.region} x={region.x} y={region.y} width={region.width} height={region.height} rx="12" />
              <text className={styles.regionLabel} x={region.x + PAD} y={region.y + 27}>{region.name}</text>
            </g>)}
            {[...lines.filter((edge) => !activeEdges.has(edge)), ...lines.filter((edge) => activeEdges.has(edge))].map((edge, index) => {
              const from = layout.positions.get(edge.from);
              const to = layout.positions.get(edge.to);
              if (!from || !to) return null;
              const support = edge.domain === 'control' || edge.domain === 'power';
              if (support && !showSupport) return null;
              const kind = activeEdges.has(edge) ? 'active' : support ? edge.domain! : 'normal';
              const reason = caution(edge);
              return <path key={edge.id ?? index} className={`${styles.wire} ${styles[kind]}`}
                d={edgePath(edge, from, to)} strokeDasharray={reason || edge.style === 'dashed' ? '6 5' : undefined}
                markerEnd={edge.arrow !== 'none' ? `url(#${prefix}-${kind})` : undefined}
                markerStart={edge.arrow === 'both' ? `url(#${prefix}-${kind})` : undefined}>
                <title>{[edge.signal, reason].filter(Boolean).join(': ')}</title>
              </path>;
            })}
            {showSupport && data.controlStubs?.map((stub, index) => {
              const pos = layout.positions.get(stub.node);
              if (!pos) return null;
              const x = pos.x + CARD_W / 2;
              return <path key={index} d={`M ${x} ${pos.y - 19} v 18`} className={`${styles.wire} ${styles.control}`}
                strokeDasharray="4 4" markerEnd={`url(#${prefix}-control)`}><title>{stub.asDrawn}</title></path>;
            })}
            {[...graph.blocks.values()].map((block) => {
              const at = layout.positions.get(block.id);
              if (!at) return null;
              const active = activeNodes.has(block.id);
              const reason = caution(block);
              return <Link key={block.id} to={blockHref(block, refs)} aria-label={`Open ${blockName(block)}`}
                className={`${styles.blockNode} ${active ? styles.blockActive : ''} ${visible(block) ? '' : styles.faded}`}>
                <title>{[blockName(block), block.ic, block.board, reason].filter(Boolean).join(' · ')}</title>
                <rect x={at.x} y={at.y} width={CARD_W} height={at.height} rx="8" strokeDasharray={reason ? '5 4' : undefined} />
                <text x={at.x + 9} y={at.y + 23}>{shorten(blockName(block))}</text>
                <text className={styles.nodeMeta} x={at.x + 9} y={at.y + 43}>{shorten(block.ic || block.group || block.kind || '', 22)}</text>
              </Link>;
            })}
          </svg>
        </div>
        <div className={styles.legend}>
          <Badge tone="signal">Selected path</Badge>
          {showSupport && <span>Power in amber · control in gray dashes</span>}
          <span>Dashed check lines flag inferred or ambiguous wiring.</span>
          <SourceChip {...derived} basis="Redrawn from the block diagram’s regions, lanes, blocks and connections." />
        </div>
      </div>
      {!!uncertain.length && <details className={styles.disclosure}>
        <summary>Connections to verify ({uncertain.length})</summary>
        <ul className={styles.detailList}>{uncertain.map((edge, index) => <li key={edge.id ?? index}>
          <strong>{graph.blocks.get(edge.from)?.label} → {graph.blocks.get(edge.to)?.label}</strong>
          <p>{caution(edge)} {' '}<SourceChip of={edge} /></p>
        </li>)}</ul>
      </details>}
      <details className={styles.disclosure} onToggle={(event) => setShowList(event.currentTarget.open)}>
        <summary>Diagram as a list</summary>
        {showList && layout.regions.map((region) => <div key={region.id} className={styles.diagramList}>
          <h3>{region.name}</h3>
          <ul>{[...graph.blocks.values()].filter((block) => layout.positions.get(block.id)?.region === region.id).map((block) => (
            <li key={block.id}><Link to={blockHref(block, refs)}>{blockName(block)}</Link> <SourceChip src={block.src} /></li>
          ))}</ul>
        </div>)}
      </details>
    </Section>
  );
}
