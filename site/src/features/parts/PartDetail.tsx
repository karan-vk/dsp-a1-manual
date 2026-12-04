import { useState } from 'react';
import { Link } from 'react-router';
import { Check, CircuitBoard, Info, Pin, ScanSearch, ShoppingCart, Workflow } from 'lucide-react';
import { addToBom, useBom } from '../../lib/bom.ts';
import { pin } from '../../lib/case.ts';
import { useData } from '../../lib/data.ts';
import { openInspector } from '../../lib/inspector.ts';
import { links } from '../../lib/links.ts';
import { MARKETS } from '../../lib/markets.ts';
import { boxAround, padBox } from '../../lib/provenance.ts';
import { normRef, refKey, useDesignator } from '../../lib/refs.ts';
import { factsForRef, resistorClass } from '../../lib/safety-facts.ts';
import type { Bbox } from '../../lib/types.ts';
import { PartPreview } from '../../lib/three3d/parts/PartPreview.tsx';
import type { PartInput } from '../../lib/three3d/parts/types.ts';
import { Badge, Button, Callout, Explain, Figure, MarketTag, SourceChip } from '../../ui/index.ts';
import {
  bomDesc, bomKeyFor, checkReasons, describe, friendlyType, hazardFor, norm, orderForm, valueNotes, type Catalogue, type CatRow,
} from './model.ts';
import { BuySummary } from './BuyPanel.tsx';
import { rowContext } from './modern.ts';
import { SemiPanel } from './SemiPanel.tsx';
import type { ChartFile, SemiResearchFile } from './semis.ts';
import s from './PartDetail.module.css';

export const marketNames = (codes: readonly string[]) => codes.map((c) => MARKETS.find((m) => m.code === c)?.short ?? c).join(', ');

/** Convert a parts-list CatRow into the PartInput expected by resolvePartPackage() / <PartPreview />. */
export function rowToPartInput(row: CatRow): PartInput {
  const value = row.value ?? row.decoded?.value ?? row.derived?.value;
  const rating = row.rating ?? row.decoded?.rating ?? row.derived?.rating;
  return {
    type: row.type ?? undefined,
    desc: row.desc ?? row.descPrinted ?? undefined,
    partNo: row.partNo,
    value: value ?? undefined,
    rating: rating ?? undefined,
    model: row.model ?? row.xref?.deviceType ?? undefined,
    ref: row.ref ?? undefined,
  };
}

/** Plain explanation of the type code, with the manual's own wording one tap away. */
export function TypeExplain({ row, cat }: { row: CatRow; cat: Catalogue }) {
  if (!row.type) return null;
  const info = cat.types[row.type];
  const beginner = info?.explain ?? `${friendlyType(row.type, info)}.`;
  const technician = info?.meaning ? `${row.type} = ${info.meaning}${info.inTable === false ? ' (code used in the list but missing from its abbreviation table)' : ''}.` : undefined;
  return (
    <div className={s.typeBox}>
      <div className={s.typeHead}>
        <span className="mono">{row.type}</span>
        {info?.src && <SourceChip src={info.src} what={`abbreviation ${row.type}`}>abbreviation table</SourceChip>}
      </div>
      <Explain beginner={beginner} technician={technician ?? beginner} reading={false}
        source={{ kind: info?.kind ?? 'general', confidence: info?.confidence, basis: 'Plain-language gloss of the type code; the code and its expansion are printed in the abbreviation table on manual p.74.' }} />
    </div>
  );
}

/** Safety / new / not-in-assembly / check marks with their meaning. */
export function RowFlags({ row, cat }: { row: CatRow; cat: Catalogue }) {
  const legend = (field: string) => cat.legend.find((l) => l.field === field);
  const safety = legend('safety');
  const nw = legend('new');
  const na = legend('notInAssy');
  const checks = checkReasons(row);
  const hazard = hazardFor(row);
  const facts = factsForRef(row.bk || row.board, row.ref ?? undefined);
  const rclass = resistorClass(row.type);
  return (
    <>
      {facts.map((f) => (
        <Callout key={f.title} tone="warn" title={f.title}>
          {f.text} <SourceChip src={f.src} what={f.title} />
        </Callout>
      ))}
      {rclass && (
        <Callout tone="info" title={rclass.name}>
          {rclass.plain} <SourceChip src={rclass.src} what={rclass.name} />
        </Callout>
      )}
      {hazard && (
        <Callout tone="danger" title={hazard.title}>
          {hazard.text} <SourceChip kind={hazard.kind} basis={hazard.basis} confidence="high" />
        </Callout>
      )}
      {row.safety && (
        <Callout tone="warn" title="Safety-critical part (△ in the manual)">
          <p>
            Replace it only with the same type: the exact Yamaha part, or one whose specifications are identical. Never a
            “near enough” substitute. These parts are what stop a fault from becoming a fire or a shock hazard.
          </p>
          {safety && (
            <p className={s.quote}>
              Printed: “{safety.text.replace(/^■\s*WARNING\s*/, '')}” {safety.src && <SourceChip src={safety.src} what="safety mark legend" />}
            </p>
          )}
        </Callout>
      )}
      {(row.new || row.notInAssy) && (
        <ul className={s.marks}>
          {row.new && (
            <li>
              <Badge tone="accent" mono>★ new part</Badge>
              <span>{nw?.plain ?? 'Marked “*”: “New Parts” in the manual.'}</span>
              {nw && <SourceChip kind={nw.plainKind ?? 'derived'} basis={nw.basis} confidence={nw.confidence} />}
              {nw?.src && <SourceChip src={nw.src} what="New Parts footnote" />}
            </li>
          )}
          {row.notInAssy && (
            <li>
              <Badge tone="neutral" mono># not in board assembly</Badge>
              <span>{na?.plain ?? 'Not supplied with the replacement board assembly.'}</span>
              {na?.src && <SourceChip src={na.src} what="# note" />}
            </li>
          )}
        </ul>
      )}
      {checks.length > 0 && (
        <Callout tone="info" title="Check before ordering" icon={<Info />}>
          <ul className={s.checks}>
            {checks.map((c, i) => (
              <li key={i}>
                <strong>{c.label}.</strong> {c.text}{' '}
                {c.kind && c.kind !== 'manual' && <SourceChip kind={c.kind} basis={c.basis} confidence={c.confidence} />}
              </li>
            ))}
            {row.note && !checks.some((c) => c.text === row.note) && (
              <li><strong>Extractor's note.</strong> {row.note}</li>
            )}
          </ul>
        </Callout>
      )}
    </>
  );
}

/** "Where it is" thumbnails + links, through the shared designator index. */
export function WhereItIs({ refName, board }: { refName: string; board: string }) {
  const { entry, loading } = useDesignator(refName, board);
  if (loading) return null;
  const sch = entry?.sch?.[0];
  const pcb = entry?.pcb?.[0];
  const box = (l: { bbox?: Bbox; at?: [number, number] }) => (l.bbox ? padBox(l.bbox, 160) : l.at ? boxAround(l.at, 520) : undefined);
  if (!sch && !pcb) {
    return (
      <p className={s.muted}>
        Its position on the schematic and board drawings has not been located yet.{' '}
        <Link to={links.original(undefined, undefined, refName)} className={s.link}>Search the original scan</Link>
      </p>
    );
  }
  return (
    <div className={s.where}>
      {sch && (
        <div className={s.whereItem}>
          <Figure page={sch.pdfPage} bbox={box(sch)} alt={`${board} · ${refName} on the schematic`} maxHeight={150}
            hotspots={sch.at ? [{ id: 'x', at: sch.at, tone: 'accent', label: refName }] : sch.bbox ? [{ id: 'x', bbox: sch.bbox, tone: 'accent' }] : undefined} noSource />
          <Link className={s.link} to={links.schematic(sch.pdfPage, { ref: refName, board })}><Workflow aria-hidden="true" /> Show on schematic</Link>
        </div>
      )}
      {pcb && (
        <div className={s.whereItem}>
          <Figure page={pcb.pdfPage} bbox={box(pcb)} alt={`${board} · ${refName} on the circuit board`} maxHeight={150}
            hotspots={pcb.at ? [{ id: 'x', at: pcb.at, tone: 'accent', label: refName }] : pcb.bbox ? [{ id: 'x', bbox: pcb.bbox, tone: 'accent' }] : undefined} noSource />
          <Link className={s.link} to={links.board(pcb.pdfPage, { ref: refName, board })}><CircuitBoard aria-hidden="true" /> Show on board</Link>
        </div>
      )}
    </div>
  );
}

export function AddToBomButton({ row, full }: { row: CatRow; full?: boolean }) {
  const key = bomKeyFor(row);
  const inList = useBom((st) => st.items.find((x) => x.key === key)?.qty ?? 0);
  return (
    <Button
      variant={inList ? 'secondary' : 'primary'}
      full={full}
      icon={inList ? <Check /> : <ShoppingCart />}
      onClick={() => addToBom({ key, partNo: row.partNo, ref: row.ref ?? undefined, board: row.bk, desc: bomDesc(row), source: 'parts' })}
    >
      {inList ? `In BOM (${inList}) · add one more` : 'Add to BOM'}
    </Button>
  );
}

interface PartDetailProps {
  row: CatRow;
  cat: Catalogue;
  onSelect?: (row: CatRow) => void;
  /** Hide the big ref heading (the drawer title already shows it). */
  compactHead?: boolean;
}

export function PartDetail({ row, cat, onSelect, compactHead }: PartDetailProps) {
  const research = useData<SemiResearchFile>(['transistor', 'diode', 'ic'].includes(row.cat) ? 'research/semiconductors' : null);
  const chart = useData<ChartFile>(['transistor', 'diode', 'ic'].includes(row.cat) ? 'manual/semiconductors' : null);
  const [showPrinted, setShowPrinted] = useState(false);
  const variants = row.ref ? (cat.byRef.get(`${row.bk}:${normRef(row.ref)}`) ?? []).filter((r) => r.id !== row.id) : [];
  const samePart = (cat.byPartNo.get(norm(row.partNo)) ?? []).filter((r) => r.id !== row.id && r.ref);
  const value = row.value ?? row.decoded?.value ?? row.derived?.value;
  const rating = row.rating ?? row.decoded?.rating ?? row.derived?.rating;
  const decodedInfo = row.decoded ?? row.derived;
  const notes = valueNotes(row);
  const printed = `${row.type ?? ''} ${row.descPrinted ?? row.desc ?? ''}${row.descPrinted ? '' : row.remarks ?? ''}`.trim();
  const title = row.ref ? `${row.bk} · ${row.ref}` : row.partNo;

  return (
    <div className={s.detail}>
      {!compactHead && (
        <div className={s.head}>
          <span className="label">{row.isAssembly ? 'Board assembly' : `${row.board} P.C.B.`}</span>
          <h2 className={s.ref}>{row.ref ?? row.partNo}</h2>
        </div>
      )}
      <p className={s.lede}>
        {describe(row, cat.types)} {row.src && <SourceChip src={row.src} what={`${title} parts row`} />}
      </p>
      {row.explain?.text && (
        <p className={s.sub}>
          {row.explain.text} <SourceChip kind={row.explain.kind ?? 'derived'} basis={row.explain.basis} confidence={row.explain.confidence} />
        </p>
      )}
      {row.note && checkReasons(row).length === 0 && (
        <p className={s.sub}>
          {row.note} {row.noteKind && row.noteKind !== 'manual' && <SourceChip kind={row.noteKind} confidence={row.noteConfidence} />}
        </p>
      )}

      <RowFlags row={row} cat={cat} />

      {!row.isAssembly && <TypeExplain row={row} cat={cat} />}
      {!row.isAssembly && <PartPreview input={rowToPartInput(row)} trigger="auto" />}

      <dl className={s.dl}>
        <dt>Yamaha part no.</dt>
        <dd>
          <span className={s.pn}>{row.partNo}</span>
          {row.partNo !== orderForm(row.partNo) && (
            <span className={s.hint}>
              printed with a dotted capital I; order as <span className="mono">{orderForm(row.partNo)}</span>
            </span>
          )}
        </dd>
        {row.type && (
          <>
            <dt>Type</dt>
            <dd>
              <span className="mono">{row.type}</span> <span className={s.hint}>{cat.types[row.type]?.meaning?.toLowerCase() ?? friendlyType(row.type)}</span>
            </dd>
          </>
        )}
        {value && (
          <>
            <dt>Value</dt>
            <dd className="mono">
              {value}
              {!row.value && decodedInfo && <> <SourceChip kind={decodedInfo.kind ?? 'general'} basis={decodedInfo.basis} confidence={decodedInfo.confidence}>decoded</SourceChip></>}
            </dd>
          </>
        )}
        {rating && (
          <>
            <dt>Rating</dt>
            <dd className="mono">
              {row.current && row.voltage ? `${row.current} ${row.voltage}` : rating}
              {row.manualErratum?.corrected
                ? <span className={s.hint}> (printed “{row.ratingPrinted ?? row.manualErratum.printed}”, a misprint) <SourceChip src={row.manualErratum.src} what="Market table on the MAIN schematic" /></span>
                : row.manualErratum?.probable && <span className={s.hint}> (probably {row.manualErratum.probable})</span>}
            </dd>
          </>
        )}
        {row.schematicMarking && (
          <>
            <dt>Schematic marking</dt>
            <dd>
              <span className="mono">{row.schematicMarking.text}{row.schematicMarking.code ? ` [${row.schematicMarking.code}]` : ''}</span>{' '}
              <SourceChip src={row.schematicMarking.src} what="Market table on the MAIN schematic" />
              {row.schematicMarking.meaning && <span className={s.hint}> {row.schematicMarking.meaning} <SourceChip kind={row.schematicMarking.meaningKind ?? 'general'} confidence={row.schematicMarking.meaningConfidence} /></span>}
            </dd>
          </>
        )}
        {row.fuseCharacteristics?.timeCharacteristic && (
          <>
            <dt>Fuse type</dt>
            <dd>
              {row.fuseCharacteristics.timeCharacteristic}{row.fuseCharacteristics.breakingCapacity ? `, breaking capacity ${row.fuseCharacteristics.breakingCapacity}` : ''}{' '}
              <SourceChip kind={row.fuseCharacteristics.kind ?? 'derived'} basis={row.fuseCharacteristics.basis} confidence={row.fuseCharacteristics.confidence} />
            </dd>
          </>
        )}
        {row.replacement && (
          <>
            <dt>Replacement</dt>
            <dd>{row.replacement.plain} <SourceChip kind={row.replacement.kind ?? 'derived'} basis={row.replacement.basis} confidence={row.replacement.confidence} /></dd>
          </>
        )}
        {decodedInfo?.tolerance && (
          <>
            <dt>Tolerance</dt>
            <dd className="mono">{decodedInfo.tolerance}</dd>
          </>
        )}
        {row.model && row.cat !== 'cap-el' && (
          <>
            <dt>Device</dt>
            <dd className="mono">{row.model}{row.rank ? ` · ranks ${row.rank}` : ''}</dd>
          </>
        )}
        {row.function && (
          <>
            <dt>Function</dt>
            <dd>{row.function}</dd>
          </>
        )}
        {!row.isAssembly && (
          <>
            <dt>Buy</dt>
            <dd><BuySummary partNos={[row.partNo]} context={rowContext(row)} /></dd>
          </>
        )}
        <dt>Markets</dt>
        <dd>
          {row.markets?.length ? (
            <>
              <MarketTag codes={row.markets} /> <span className={s.hint}>{marketNames(row.markets)} only</span>
            </>
          ) : (
            <span className={s.hint}>all markets</span>
          )}
        </dd>
        <dt>Printed</dt>
        <dd>
          <span className="mono">{printed}</span>
        </dd>
      </dl>

      {notes.length > 0 && (
        <div className={s.block}>
          <h3 className={s.h3}>
            What the numbers mean <SourceChip kind="general" confidence="high" basis="General electronics knowledge, not printed in the manual." />
          </h3>
          <dl className={s.notes}>
            {notes.map((n) => (
              <div key={n.term} className={s.noteRow}>
                <dt className="mono">{n.term}</dt>
                <dd>{n.text}</dd>
              </div>
            ))}
          </dl>
        </div>
      )}

      {variants.length > 0 && (
        <div className={s.block}>
          <h3 className={s.h3}>Other rows for {row.bk} · {row.ref}</h3>
          <p className={s.muted}>The manual lists this position more than once, usually one part per market.</p>
          <ul className={s.list}>
            {variants.map((v) => (
              <li key={v.id}>
                <button type="button" className={s.rowLink} onClick={() => onSelect?.(v)}>
                  <span className="mono">{v.partNo}</span> <span>{bomDesc(v)}</span>
                </button>
                {v.markets?.length ? <MarketTag codes={v.markets} /> : <span className={s.hint}>no market code</span>}
              </li>
            ))}
          </ul>
        </div>
      )}

      {samePart.length > 0 && (
        <div className={s.block}>
          <h3 className={s.h3}>Same part number elsewhere ({samePart.length})</h3>
          <p className={s.refs}>
            {samePart.slice(0, 60).map((v, i) => (
              <span key={v.id}>
                <button type="button" className={s.refBtn} onClick={() => onSelect?.(v)}>{v.bk} · {v.ref}</button>
                {i < Math.min(samePart.length, 60) - 1 ? ' ' : ''}
              </span>
            ))}
            {samePart.length > 60 && <span className={s.hint}> and {samePart.length - 60} more</span>}
          </p>
        </div>
      )}

      {(research.data || chart.data) && <SemiPanel row={row} research={research.data} chart={chart.data} />}

      {row.ref && !row.isAssembly && (
        <div className={s.block}>
          <h3 className={s.h3}>Where it is</h3>
          <WhereItIs refName={row.ref} board={row.bk} />
        </div>
      )}

      <div className={s.block}>
        <div className={s.srcHead}>
          <h3 className={s.h3}>Source</h3>
          {row.src && <SourceChip src={row.src} what={`${title} parts row`} />}
        </div>
        {row.src && row.src.length === 5 && (
          showPrinted ? (
            <Figure page={row.src[0]} bbox={padBox([row.src[1], row.src[2], row.src[3], row.src[4]], 24)} alt={`The printed parts-list row for ${title}`} maxHeight={110} />
          ) : (
            <Button size="sm" variant="ghost" icon={<ScanSearch />} onClick={() => setShowPrinted(true)}>Show the printed row here</Button>
          )
        )}
      </div>

      <div className={s.actions} data-print="hide">
        <AddToBomButton row={row} />
        {row.ref && !row.isAssembly && (
          <Button variant="secondary" icon={<CircuitBoard />} onClick={() => openInspector(row.ref!, row.bk)}>Inspector</Button>
        )}
        <Button variant="ghost" icon={<Pin />} onClick={() => pin({ kind: 'part', key: row.ref ? refKey(row.ref, row.bk) : row.partNo, label: `${title} ${row.partNo}`, url: row.ref ? links.part(row.bk, row.ref) : links.partsQuery(row.partNo) })}>
          Pin to case
        </Button>
      </div>
    </div>
  );
}
