import { lazy, Suspense, useMemo } from 'react';
import { Link } from 'react-router';
import { CircuitBoard, Package, Pin, Workflow, Cpu, ShoppingCart } from 'lucide-react';
import { addToBom } from '../../lib/bom.ts';
import { pin } from '../../lib/case.ts';
import { useInspector } from '../../lib/inspector.ts';
import { links } from '../../lib/links.ts';
import { REF_KIND_NAMES, refKey, refKind, useDesignator } from '../../lib/refs.ts';
import { boxAround, normSrc } from '../../lib/provenance.ts';
import { useMediaQuery } from '../../lib/utils.ts';
import { Button, Drawer, EmptyState, Figure, MarketTag, ReportProblem, Section, Skeleton, SourceChip } from '../../ui/index.ts';
import { inspectorSections } from '../registry.ts';
import s from './ComponentInspector.module.css';

const lazySections = inspectorSections.map((sec) => ({ ...sec, C: lazy(sec.lazy) }));

/** The shared component inspector drawer (open with `openInspector(ref, board)` from lib/inspector). */
export function ComponentInspector() {
  const { open, ref, board, close } = useInspector();
  const narrow = useMediaQuery('(max-width: 720px)');
  const { entry, candidates, loading } = useDesignator(ref, board || null, open);
  const kind = REF_KIND_NAMES[refKind(ref)] ?? 'Component';
  const title = `${board ? `${board} · ` : ''}${ref}`;
  const sch = entry?.sch?.[0];
  const pcb = entry?.pcb?.[0];
  const key = refKey(ref, board);
  const parts = useMemo(() => entry?.parts ?? [], [entry]);

  return (
    <Drawer open={open} onClose={close} title={<span className="mono">{title}</span>} side={narrow ? 'bottom' : 'right'} width="min(560px, 100vw)">
      {loading ? (
        <Skeleton lines={6} />
      ) : !board && candidates.length > 1 ? (
        <div className={s.stack}>
          <p className={s.lede}>{ref} exists on {candidates.length} boards. Pick one:</p>
          <div className={s.cands}>
            {candidates.map((c) => (
              <Button key={c.board} variant="secondary" onClick={() => useInspector.getState().show(c.ref, c.board)}>
                {c.board} · {c.ref}
              </Button>
            ))}
          </div>
        </div>
      ) : (
        <div className={s.stack}>
          <div className={s.head}>
            <span className="label">{kind}{board ? ` · ${board} board` : ''}</span>
            {entry?.role && <p className={s.lede}>{entry.role}</p>}
          </div>
          {!entry && (
            <EmptyState compact title="Not in the designator index yet" missing={['data/refs.json (parts lists + locator files)']}>
              The parts list and component locations are still being extracted. Search the original scan for “{ref}” meanwhile.
            </EmptyState>
          )}
          {parts.length > 0 && (
            <Section title="Parts list" level={3}>
              <ul className={s.rows}>
                {parts.map((p, i) => (
                  <li key={i} className={s.row}>
                    <div className={s.rowMain}>
                      <span className="mono">{p.type} {p.desc}</span>
                      <span className={s.pn}>{p.partNo}</span>
                    </div>
                    <div className={s.rowMeta}>
                      <MarketTag codes={p.markets} />
                      {p.safety && <span className={s.flag} title="Safety-critical part: replace only with the specified part">△ safety</span>}
                      {p.src && <SourceChip src={p.src} what={`${title} parts row`} />}
                    </div>
                  </li>
                ))}
              </ul>
            </Section>
          )}
          {(sch || pcb) && (
            <Section title="Where it is" level={3}>
              <div className={s.where}>
                {sch && (
                  <div className={s.whereItem}>
                    <Figure page={sch.pdfPage} bbox={sch.bbox ?? (sch.at ? boxAround(sch.at, 500) : undefined)} alt={`${title} on the schematic`} maxHeight={200}
                      hotspots={sch.at ? [{ id: 'x', at: sch.at, tone: 'accent', label: ref }] : undefined} noSource />
                    <Link to={links.schematic(sch.pdfPage, { ref, board })} className={s.link}><Workflow aria-hidden="true" /> Schematic</Link>
                  </div>
                )}
                {pcb && (
                  <div className={s.whereItem}>
                    <Figure page={pcb.pdfPage} bbox={pcb.bbox ?? (pcb.at ? boxAround(pcb.at, 500) : undefined)} alt={`${title} on the circuit board`} maxHeight={200}
                      hotspots={pcb.at ? [{ id: 'x', at: pcb.at, tone: 'accent', label: ref }] : undefined} noSource />
                    <Link to={links.board(pcb.pdfPage, { ref, board })} className={s.link}><CircuitBoard aria-hidden="true" /> Circuit board</Link>
                  </div>
                )}
              </div>
            </Section>
          )}
          {lazySections.map((sec) => (
            <Section key={sec.id} title={sec.title} level={3}>
              <Suspense fallback={<Skeleton lines={2} />}>
                <sec.C refKey={key} designator={ref} board={board} entry={entry} />
              </Suspense>
            </Section>
          ))}
          <div className={s.actions}>
            <Button to={links.part(board || undefined, ref)} icon={<Package />} onClick={close}>Open in parts</Button>
            {entry?.ic && <Button to={links.ic(entry.ic)} icon={<Cpu />} onClick={close}>IC pinout</Button>}
            <Button icon={<ShoppingCart />} onClick={() => addToBom({ key, ref, board, partNo: parts[0]?.partNo, desc: parts[0] ? `${parts[0].type ?? ''} ${parts[0].desc ?? ''}`.trim() : undefined, source: 'inspector' })}>
              Add to BOM
            </Button>
            <Button variant="ghost" icon={<Pin />} onClick={() => pin({ kind: 'part', key, label: title, url: links.part(board || undefined, ref) })}>Pin to case</Button>
            <ReportProblem label={`${board ? `${board}:` : ''}${ref}`} pdfPage={pcb?.pdfPage ?? sch?.pdfPage ?? normSrc(parts[0]?.src)?.pdfPage} />
          </div>
        </div>
      )}
    </Drawer>
  );
}
