import { useMemo, useState } from 'react';
import { useSearchParams } from 'react-router';
import { GitCommitHorizontal } from 'lucide-react';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import { boxAround } from '../../lib/provenance.ts';
import type { Bbox, RefsFile } from '../../lib/types.ts';
import { Badge, Button, EmptyState, Explain, Section, Skeleton, SourceChip } from '../../ui/index.ts';
import { cableList, connectorBoard, connectorSheet, endpointBox, endpointList, endpointSrc, type Cable, type Endpoint } from './connectors.ts';
import { Measurement } from './Measurement.tsx';
import { caution, family, nominal, sheetSrc, type Sheet } from './model.ts';
import { Check, ElectricalSafety, PinToCase, SplitButton, TracePage, useSheets } from './shared.tsx';
import styles from './Signal.module.css';

export function Component() {
  const { sheets, loading, missing } = useSheets();
  return <TracePage title="Board interconnect map" lede="See which boards plug into each other. Pick a connector to read the wire labels and find where the other end lands.">
    {loading ? <Skeleton height={220} label="Loading schematic connectors" /> : <BoardMap sheets={sheets} />}
    {missing.length > 0 && !loading && <EmptyState compact title="Some schematic sheets are still awaiting extraction"
      missing={missing.map((page) => `data/manual/schematic-p${page}.json`)} />}
  </TracePage>;
}

interface PcbFile {
  pages?: { pdfPage: number; views?: { board: string; bbox?: Bbox; connectorLabels?: { ref: string; bbox?: Bbox }[] }[] }[];
}

function BoardMap({ sheets }: { sheets: Sheet[] }) {
  const { data: refs } = useData<RefsFile>('refs');
  const { data: pcbA } = useData<PcbFile>('manual/pcb-a');
  const { data: pcbB } = useData<PcbFile>('manual/pcb-b');
  const pcb = [...(pcbA?.pages ?? []), ...(pcbB?.pages ?? [])];
  const [params, setParams] = useSearchParams();
  const [filter, setFilter] = useState('');
  const [board, setBoard] = useState('');
  const [showNetwork, setShowNetwork] = useState(false);
  const endpoints = useMemo(() => endpointList(sheets), [sheets]);
  const cables = useMemo(() => cableList(endpoints), [endpoints]);
  const boards = [...new Set(sheets.flatMap((sheet) => sheet.sheet.boards ?? []).map(connectorBoard)
    .concat(endpoints.flatMap((endpoint) => [endpoint.board, endpoint.destination])).filter((item): item is string => Boolean(item)))].sort();
  const visible = cables.filter(({ left, right }) => {
    if (board && ![left.board, right?.board, left.destination, right?.destination].includes(board)) return false;
    const parts = [left.connector.ref, left.board, left.mateRef, left.destination, left.connector.cable,
      right?.connector.ref, right?.board, ...(left.connector.pins ?? []).map((pin) => pin.signal),
      ...(right?.connector.pins ?? []).map((pin) => pin.signal)];
    return !filter.trim() || parts.some((value) => value?.toLowerCase().includes(filter.trim().toLowerCase()));
  });
  const active = cables.find(({ id, right }) => id === params.get('connector') || right?.id === params.get('connector')) ?? visible[0];
  const url = active ? `/interconnect?${new URLSearchParams({ connector: active.id })}` : '/interconnect';
  const selectCable = (id: string) => setParams((prev) => {
    const next = new URLSearchParams(prev);
    next.set('connector', id);
    return next;
  });
  const a = active?.left;
  const b = active?.right;
  const destPage = a && !b ? connectorSheet(sheets, a) : undefined;
  const dangerous = [a, b].some((end) => end && (end.destination === 'Power transformer' || end.connector.pins?.some((pin) =>
    /^(?:AC\d|[+−-]B[12]|F10)/.test(pin.signal ?? ''))));
  return (
    <div className={styles.mapGrid}>
      <Section title="Connections" description="Lines show cable connections. Dashed lines mark connections that need verification.">
        <div className={styles.toolbar}>
          <label><span className="label">Board</span><select value={board} onChange={(event) => setBoard(event.target.value)}>
            <option value="">All boards</option>
            {boards.map((item) => <option key={item}>{item}</option>)}
          </select></label>
          <label><span className="label">Connector or signal</span>
            <input type="search" value={filter} onChange={(event) => setFilter(event.target.value)} placeholder="e.g. CB8 or PRV" /></label>
          <Button type="button" pressed={showNetwork} onClick={() => setShowNetwork(!showNetwork)}>Network view</Button>
        </div>
        {visible.length && showNetwork
          ? <BoardNetwork boards={boards} cables={visible} selection={active?.id} board={board} selectBoard={setBoard} selectCable={selectCable} />
          : visible.length ? <ul className={styles.cables}>
          {visible.map(({ id, left, right, reason }) => (
            <li key={id}>
              <button type="button" aria-pressed={active?.id === id} className={styles.cable} data-uncertain={Boolean(reason)}
                onClick={() => selectCable(id)}>
                <span className={styles.boardNode}>{left.board ?? 'Board unspecified'}</span>
                <span className={styles.cableWire}><span className={styles.wireLabel}>{left.connector.ref}{(right?.connector.ref ?? left.mateRef) && <> · {right?.connector.ref ?? left.mateRef}</>}</span>
                  <GitCommitHorizontal aria-hidden="true" size={18} /></span>
                <span className={styles.boardNode}>{right?.board ?? left.destination ?? 'Destination unspecified'}</span>
              </button>
            </li>
          ))}
        </ul> : <EmptyState compact title={endpoints.length ? 'No connectors match this filter' : 'No connectors have been extracted yet'} />}
      </Section>
      {active && a && <Section title={`${a.connector.ref}${b ? ` ↔ ${b.connector.ref}` : ''}`} aside={a.connector.cable && <Badge mono>{a.connector.cable}</Badge>}>
        {dangerous && <ElectricalSafety power />}
        {active.reason && <Check reason={active.reason} />}
        <EndpointDetail endpoint={a} refs={refs} pcb={pcb} url={url} />
        {b ? <EndpointDetail endpoint={b} refs={refs} pcb={pcb} url={url} /> : <>
          <EmptyState compact title={a.destination ? `Mating connector at ${a.destination}` : 'Destination unspecified'}>
            A pin list for this end is unavailable.
          </EmptyState>
          {destPage && <Button to={links.schematic(destPage, { ref: a.mateRef, board: family(a.destination) })}>Open destination schematic</Button>}
        </>}
        <PinToCase itemKey={`connector:${active.id}`} label={`${a.board ?? ''} ${a.connector.ref}`} url={url} />
      </Section>}
    </div>
  );
}

function BoardNetwork({ boards, cables, selection, board, selectBoard, selectCable }: {
  boards: string[]; cables: Cable[]; selection?: string; board: string;
  selectBoard: (board: string) => void; selectCable: (id: string) => void;
}) {
  const columns = 4;
  const col = 194;
  const row = 104;
  const width = columns * col + 30;
  const height = Math.ceil(boards.length / columns) * row + 30;
  const positions = new Map(boards.map((name, index) => [name, {
    x: 15 + index % columns * col,
    y: 15 + Math.floor(index / columns) * row,
  }]));
  const connections = cables.flatMap((cable) => {
    const from = cable.left.board ? positions.get(cable.left.board) : undefined;
    const dest = cable.right?.board ?? cable.left.destination;
    const to = dest ? positions.get(dest) : undefined;
    return from && to ? [{ cable, from, to }] : [];
  });
  const activate = (event: React.KeyboardEvent<SVGGElement>, handler: () => void) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      handler();
    }
  };
  return <div className={`${styles.diagramCanvas} ${styles.network}`} tabIndex={0} aria-label="Scrollable board network">
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} aria-label="Boards joined by connectors">
      {connections.map(({ cable, from, to }, index) => {
        const y1 = from.y + 44;
        const y2 = to.y + 44;
        const x1 = from.x + 80;
        const x2 = to.x + 80;
        const bend = 25 + index % 5 * 8;
        const path = `M ${x1} ${y1} C ${x1 - bend} ${y1 + bend}, ${x2 + bend} ${y2 + bend}, ${x2} ${y2}`;
        const focused = cable.id === selection;
        const label = [cable.left.connector.ref, cable.right?.connector.ref, cable.reason].filter(Boolean).join(' · ');
        return <g key={cable.id} role="button" tabIndex={0} aria-label={label} aria-pressed={focused}
          className={styles.networkEdge} onClick={() => selectCable(cable.id)} onKeyDown={(event) => activate(event, () => selectCable(cable.id))}>
          <title>{label}</title>
          <path d={path} className={`${styles.wire} ${focused ? styles.active : ''}`} strokeDasharray={cable.reason ? '6 5' : undefined} />
          <path d={path} className={styles.edgeTarget} />
        </g>;
      })}
      {boards.map((name) => {
        const at = positions.get(name)!;
        return <g key={name} className={`${styles.blockNode} ${name === board ? styles.blockActive : ''}`}
          role="button" tabIndex={0} aria-label={`Filter by ${name}`} aria-pressed={name === board}
          onClick={() => selectBoard(name === board ? '' : name)} onKeyDown={(event) => activate(event, () => selectBoard(name === board ? '' : name))}>
          <rect x={at.x} y={at.y} width={164} height={44} rx={8} />
          <text x={at.x + 8} y={at.y + 26}>{name.length > 24 ? `${name.slice(0, 23)}…` : name}</text><title>{name}</title>
        </g>;
      })}
    </svg>
  </div>;
}

function EndpointDetail({ endpoint, refs, pcb, url }: { endpoint: Endpoint; refs?: RefsFile; pcb: NonNullable<PcbFile['pages']>; url: string }) {
  const { connector, sheet, board } = endpoint;
  const key = family(board);
  const ref = connector.ref;
  const schematic = links.schematic(sheet.sheet.pdfPage, { ref, board: key, focus: endpointBox(endpoint) });
  const entry = refs?.refs[`${key}:${ref}`];
  const location = entry?.pcb?.find((loc) => connectorBoard(loc.board) === board)
    ?? (entry?.pcb?.length === 1 ? entry.pcb[0] : undefined);
  const pcbPage = pcb.find((page) => page.views?.some((view) => connectorBoard(view.board) === board));
  const outline = pcbPage?.views?.find((view) => connectorBoard(view.board) === board)?.bbox;
  const printedOrder = typeof connector.pinOrderNote === 'string' ? connector.pinOrderNote : connector.pinOrderNote?.text;
  return <div className={styles.panel}>
    <div className={styles.panelHead}><h3>{board ?? 'Board unspecified'} · {ref}</h3><SourceChip src={endpointSrc(endpoint)} /></div>
    <Explain beginner={connector.beginner} technician={connector.technician} text={connector.label} source={{ src: endpointSrc(endpoint) }} />
    {[printedOrder, connector.pinNote, connector.note].filter(Boolean).map((detail, index) => <p className={styles.muted} key={index}>{detail}</p>)}
    <div className={styles.actions}>
      <Button to={schematic}>Schematic</Button>
      {location ? <Button to={links.board(location.pdfPage, { ref, board: key, focus: location.bbox })}>PCB</Button>
        : pcbPage && <Button to={links.board(pcbPage.pdfPage, { board: key, focus: outline })}>PCB overview</Button>}
      <SplitButton to={schematic} />
    </div>
    {connector.pins?.length ? <div className={styles.tableScroll}>
      <table className={styles.pins}>
        <thead><tr><th scope="col">Pin</th><th scope="col">Signal</th><th scope="col">Details</th></tr></thead>
        <tbody>{connector.pins.map((pin, index) => {
          const label = pin.pin ?? (pin.row == null ? 'n/a' : `Row ${pin.row}`);
          const src = sheetSrc(sheet, { src: pin.src ?? (!pin.at ? connector.src : undefined), at: pin.at, bbox: pin.at ? boxAround(pin.at, 180) : connector.bbox });
          return <tr key={index}>
            <th scope="row">{label}</th><td>{pin.signal ?? pin.label ?? 'Unlabelled'}</td>
            <td>{pin.net ?? pin.meaning} {pin.voltage != null && <><span className={styles.mono}>{pin.voltage} V</span>
              <Measurement node={`connector:${endpoint.id}:${label}`} label={`${ref} pin ${label}`} expected={nominal(pin.voltage)} src={src} url={url} /></>}
              {pin.src && <SourceChip src={src} />} <Check reason={caution(pin)} /></td>
          </tr>;
        })}</tbody>
      </table>
    </div> : <EmptyState compact title="Pin names are unavailable for this connector" />}
  </div>;
}
