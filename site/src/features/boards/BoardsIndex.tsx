import { useEffect, useMemo, useState } from 'react';
import { Link, useLocation, useSearchParams } from 'react-router';
import { ArrowRight, Wrench } from 'lucide-react';
import { links } from '../../lib/links.ts';
import { getPage, manualLabel, midUrl, useManifest } from '../../lib/pages.ts';
import { boardKey, normRef } from '../../lib/refs.ts';
import { usePaperDefault } from '../../lib/settings.ts';
import { cx } from '../../lib/utils.ts';
import { Button, Callout, Card, EmptyState, Explain, Page, PageHeader, Section, Skeleton, SourceChip } from '../../ui/index.ts';
import { Check, HAZARD_TEXT, hazardFor } from './bits.tsx';
import { BoardLink } from './ComponentPanel.tsx';
import {
  FAMILY_ORDER, FAMILY_TITLE, PCB_PAGES, SCHEMATIC_BASIS, entrySource, entryVariants, entryWhere, microfarads, normName, useBoardsModel, useParts,
  type BoardSummary, type BoardsModel, type InternalViewFile,
} from './model.ts';
import s from './BoardsIndex.module.css';

export function Component() {
  const model = useBoardsModel();
  const { fam, missing: partsMissing } = useParts();
  const [params] = useSearchParams();
  const location = useLocation();
  const manifest = useManifest();
  const [hover, setHover] = useState<string | null>(null);
  const boardParam = params.get('board');
  const find = params.get('find');

  const selectedId = useMemo(() => {
    if (!boardParam) return null;
    const n = normName(boardParam);
    return (model.boards.find((b) => normName(b.name) === n) ?? model.boards.find((b) => b.family === boardKey(boardParam)))?.id ?? null;
  }, [boardParam, model.boards]);

  // scroll to ?board= or #anchor once the cards exist
  useEffect(() => {
    if (model.loading) return;
    const id = selectedId ?? decodeURIComponent(location.hash.replace(/^#/, ''));
    if (!id) return;
    const el = document.getElementById(id);
    if (el) requestAnimationFrame(() => el.scrollIntoView({ block: 'start' }));
  }, [model.loading, selectedId, location.hash]);

  const families = useMemo(() => {
    const m = new Map<string, BoardSummary[]>();
    for (const b of model.boards) {
      if (!m.has(b.family)) m.set(b.family, []);
      m.get(b.family)!.push(b);
    }
    return [...m.entries()].sort((a, b) => (FAMILY_ORDER.indexOf(a[0]) + 1 || 99) - (FAMILY_ORDER.indexOf(b[0]) + 1 || 99));
  }, [model.boards]);

  const mappedPages = new Set(model.pages.map((p) => p.pdfPage));
  const unmapped = PCB_PAGES.filter((p) => !mappedPages.has(p));
  const findHits = find && model.refs ? Object.values(model.refs.refs).filter((e) => e.ref === normRef(find)) : [];

  return (
    <Page width="wide">
      <PageHeader
        crumbs={[{ label: 'Reference' }, { label: 'Circuit boards' }]}
        title="Circuit boards"
        lede="Every board in the amplifier: what it does in plain words, where it sits, how to reach it and what it plugs into. Open a board to find any part on the real artwork, highlight parts by type, or map the electrolytic capacitors for a recap."
        actions={<SourceChip src={{ pdfPage: 42 }} what="the printed-circuit-board pages (pdf 42–53)" />}
      />

      {find && (
        <Callout tone="info" title={`Where is ${normRef(find)}?`}>
          {findHits.length === 0 && <>Nothing called {normRef(find)} is in the parts list or on the board drawings.</>}
          {findHits.map((e) => (
            <p key={`${e.board}:${e.ref}`}>
              <span className="mono">{e.board} · {e.ref}</span>{' '}
              {e.pcb?.[0] ? (
                <Link to={links.board(e.pcb[0].pdfPage, { ref: e.ref, board: e.board })}>is on pdf page {e.pcb[0].pdfPage}</Link>
              ) : (
                <>is in the parts list, but its position on the board has not been mapped yet. <Link to={links.part(e.board, e.ref)}>Open in parts</Link></>
              )}
            </p>
          ))}
        </Callout>
      )}

      <div className={s.top}>
        <Card pad="lg" className={s.mapCard}>
          <div className={s.mapHead}>
            <h2 className={s.h2}>Where each board sits</h2>
            {model.iv?.figure && <SourceChip src={{ pdfPage: model.iv.figure.pdfPage, bbox: model.iv.figure.bbox }} what="the INTERNAL VIEW drawing" />}
          </div>
          {model.loading ? <Skeleton height={360} label="Loading the chassis map" /> : <ChassisMap iv={model.iv} boards={model.boards} hover={hover} setHover={setHover} selectedId={selectedId} />}
          <p className={s.small}>Seen from above with the top cover off: rear panel at the top, front panel at the bottom. Numbers are the manual's INTERNAL VIEW callouts.</p>
        </Card>
        <div className={s.side}>
          {model.iv?.boardNaming?.text && (
            <Callout tone="info" title="The names don't say what a board does">
              {model.iv.boardNaming.text} <SourceChip kind={model.iv.boardNaming.kind ?? 'derived'} basis={model.iv.boardNaming.basis} confidence={model.iv.boardNaming.confidence} />
            </Callout>
          )}
          <Card pad="md" className={s.quick}>
            <h2 className={s.h3}>Bench shortcuts</h2>
            <ul className={s.quickList}>
              <li><Link to="/boards/48?layers=idle"><Wrench aria-hidden="true" size={15} /> Idling-current test points (MAIN, VIDEO) <ArrowRight aria-hidden="true" size={14} /></Link></li>
              <li><Link to="#recap"><Wrench aria-hidden="true" size={15} /> Electrolytic capacitors per board, for a recap <ArrowRight aria-hidden="true" size={14} /></Link></li>
              <li><Link to={links.disassembly()}><Wrench aria-hidden="true" size={15} /> Disassembly: getting to the boards <ArrowRight aria-hidden="true" size={14} /></Link></li>
            </ul>
            <p className={s.small}>Tip: press <kbd>⌘K</kbd> and type a part such as <span className="mono">MAIN R333</span> to jump straight to it on the board.</p>
          </Card>
        </div>
      </div>

      {model.loading && <Skeleton lines={8} label="Loading boards" />}
      {!model.loading && model.boards.length === 0 && (
        <EmptyState title="No board drawings have been mapped yet" missing={['data/manual/pcb-a.json', 'data/manual/pcb-b.json']} actions={<Button to={links.original(42)}>See the original board pages</Button>} />
      )}

      {families.map(([family, boards]) => {
        const fp = fam.get(family);
        return (
          <Section
            key={family}
            id={`family-${family.toLowerCase().replace(/\s+/g, '-')}`}
            title={FAMILY_TITLE[family] ?? `${family} boards`}
            aside={fp ? `${fp.total} parts in the ${family} parts list` : partsMissing ? 'parts list missing' : undefined}
          >
            <div className={s.grid}>
              {boards.map((b) => (
                <BoardCard key={b.name} b={b} model={model} selected={selectedId === b.id} hovered={hover === b.id} setHover={setHover} manifest={manifest} />
              ))}
            </div>
          </Section>
        );
      })}

      {!model.loading && (
        <Section id="recap" title="Recapping: electrolytic capacitors per board family" aside={partsMissing ? 'parts list missing' : undefined}>
          {partsMissing ? (
            <EmptyState compact title="The parts list is not available yet" missing={['data/derived/parts.json']} />
          ) : (
            <div className={s.recapGrid}>
              {FAMILY_ORDER.filter((f) => fam.get(f)?.electrolytics.length).map((f) => {
                const rows = fam.get(f)!.electrolytics.filter((r) => r.ref);
                const refs = new Set(rows.map((r) => r.ref));
                const big = [...rows].sort((a, b) => microfarads(b.value) - microfarads(a.value)).slice(0, 3);
                const page = model.boards.find((b) => b.family === f && b.pages.length)?.pages[0];
                return (
                  <Card key={f} pad="md" className={s.recapCard}>
                    <span className="label">{f}</span>
                    <span className={s.bigNum}>{refs.size}</span>
                    <span className={s.small}>electrolytic capacitors in the parts list</span>
                    {big.length > 0 && (
                      <span className={s.small}>
                        Largest: {big.map((r, i) => <span key={`${r.ref}-${i}`}>{i > 0 && ', '}<span className="mono">{r.ref} {r.value} {r.rating}</span></span>)}
                      </span>
                    )}
                    {page && <Button size="sm" variant="secondary" to={`/boards/${page}?layers=el`}>Open the capacitor map</Button>}
                  </Card>
                );
              })}
            </div>
          )}
        </Section>
      )}

      {!model.loading && unmapped.length > 0 && (
        <Section title="Board pages not mapped yet" description="These pages are still being read by the extraction. The scans are already zoomable; parts, connectors and the inspector appear as soon as the data lands.">
          <ul className={s.pageList}>
            {unmapped.map((pg) => {
              const e = getPage(manifest, pg);
              return (
                <li key={pg}>
                  <Link to={`/boards/${pg}`} className={s.pageLink}>
                    <span className="mono">{e ? manualLabel(e.manualPage, pg) : `pdf ${pg}`}</span>
                    <span className={s.dim}>pdf {pg}{e?.title ? ` · ${e.title}` : ''}</span>
                  </Link>
                </li>
              );
            })}
          </ul>
        </Section>
      )}
    </Page>
  );
}

function BoardCard({
  b,
  model,
  selected,
  hovered,
  setHover,
  manifest,
}: {
  b: BoardSummary;
  model: BoardsModel;
  selected: boolean;
  hovered: boolean;
  setHover: (id: string | null) => void;
  manifest: ReturnType<typeof useManifest>;
}) {
  const fn = b.entry?.function;
  const c = b.callout;
  const firstView = b.views[0];
  const page = b.pages[0];
  const hazard = hazardFor(b);
  const others = [...new Map(b.connections.filter((x) => x.otherBoard).map((x) => [x.otherBoard!, x])).values()];
  const coverage = model.dis?.coverage;
  const landmarks = b.views.flatMap((v) => v.view.landmarks ?? []).filter((l) => l.what && /^(IC|Q|RY|T|F|XL|V)\d/i.test(l.ref ?? ''));
  return (
    <article
      id={b.id}
      className={cx(s.card, selected && s.cardSelected, hovered && s.cardHover)}
      onPointerEnter={() => setHover(b.id)}
      onPointerLeave={() => setHover(null)}
      aria-labelledby={`${b.id}-title`}
    >
      {firstView?.view.bbox && page ? (
        <Link to={links.board(page, { board: b.name })} className={s.thumbLink} tabIndex={-1} aria-hidden="true">
          <ViewThumb page={firstView.pdfPage} bbox={firstView.view.bbox} manifest={manifest} />
        </Link>
      ) : (
        <div className={s.thumbEmpty}><span className="mono">drawing not mapped yet</span></div>
      )}
      <div className={s.cardBody}>
        <div className={s.cardHead}>
          <h3 id={`${b.id}-title`} className={s.cardTitle}>{b.name}</h3>
          {c && <span className={s.callNo} title={`INTERNAL VIEW callout ${c.n}`}>{c.n}</span>}
        </div>

        {fn?.beginner || fn?.technician ? (
          <Explain beginner={fn.beginner} technician={fn.technician} source={entrySource(b.entry)} reading={false} />
        ) : c?.beginner ? (
          <Explain beginner={c.beginner} technician={c.technician} source={c} reading={false} />
        ) : landmarks.length > 0 ? (
          <p className={s.small}>
            Main parts on it: {landmarks.slice(0, 3).map((l) => `${l.ref} (${l.what})`).join('; ')}.{' '}
            <SourceChip kind="derived" basis="Landmarks read from the board drawing; a plain-words summary of this board has not been written yet." />
          </p>
        ) : (
          <p className={s.quiet}>A plain-words description of this board has not been written yet.</p>
        )}

        {hazard && <p className={cx(s.hazard, hazard === 'mains' && s.hazardMains)}>{HAZARD_TEXT[hazard].title}: take care when the unit is plugged in.</p>}

        <dl className={s.dl}>
          <dt>In the unit</dt>
          <dd>
            {c?.where ? (
              <>{c.where} <SourceChip of={c} /></>
            ) : entryWhere(b.entry) ? (
              <>{entryWhere(b.entry)!.text} <SourceChip of={entryWhere(b.entry)!.src} /></>
            ) : (
              <span className={s.quiet}>Not shown on the INTERNAL VIEW.</span>
            )}
          </dd>
          {entryVariants(b.entry) && (
            <>
              <dt>Variants</dt>
              <dd>{entryVariants(b.entry)}</dd>
            </>
          )}
          <dt>Getting to it</dt>
          <dd>
            {b.access.procedures.length > 0 && (
              <span className={s.steps}>
                {b.access.procedures.map((p, i) => (
                  <span key={p.n}>
                    {i > 0 && <span aria-hidden="true"> → </span>}
                    <Link to={links.disassembly(p.n)}>{p.n}. {p.title.replace(/^Removal of\s*/i, '')}</Link>
                  </span>
                ))}
              </span>
            )}
            {!b.access.explicit && (
              <span className={s.small}>
                {' '}The manual prints no removal procedure for this board.{' '}
                {coverage && <SourceChip kind={coverage.kind ?? 'derived'} basis={coverage.text} confidence={coverage.confidence} />}
              </span>
            )}
          </dd>
          <dt>Connects to</dt>
          <dd>
            {others.length ? (
              <span className={s.conns}>
                {others.slice(0, 8).map((x) => (
                  <span key={x.otherBoard} className={s.conn}>
                    <span className={s.dir}>{x.direction === 'from' ? '←' : x.direction === 'to' ? '→' : '↔'}</span>
                    <BoardLink model={model} name={x.otherBoard!} />
                    {x.connectorRef && <span className={s.dim}>{x.connectorRef}</span>}
                  </span>
                ))}
                {others.length > 8 && <span className={s.dim}>+{others.length - 8} more</span>}
              </span>
            ) : (
              <span className={s.quiet}>No connectors recorded yet.</span>
            )}
          </dd>
          <dt>Parts</dt>
          <dd>
            <span className="mono">{b.located}</span> marked on the drawing{b.views.length > 1 ? `s (${b.views.length} drawings)` : ''}
            {b.views.some((v) => v.view.landmarks?.some((l) => l.uncertain)) && <> <Check reason="Some readings on this drawing are flagged uncertain by the extractor." /></>}
          </dd>
        </dl>
        <div className={s.cardActions}>
          {page ? (
            <Button size="sm" variant="primary" to={links.board(page, { board: b.name })} iconRight={<ArrowRight />}>
              Open board {b.pages.length > 1 ? `(pdf ${b.pages.join(', ')})` : `· pdf ${page}`}
            </Button>
          ) : (
            <span className={s.quiet}>Its drawing is on one of the pages not mapped yet.</span>
          )}
          {b.sheet && (
            <span className={s.inline}>
              <Button size="sm" variant="ghost" to={links.schematic(b.sheet.pdfPage, { board: b.family })}>Schematic {b.sheet.title}</Button>
              <SourceChip kind="derived" basis={SCHEMATIC_BASIS} confidence="high" />
            </span>
          )}
        </div>
      </div>
    </article>
  );
}

/** A crop of a board drawing from the mid-size page image (theme-aware line art). */
function ViewThumb({ page, bbox, manifest }: { page: number; bbox: [number, number, number, number]; manifest: ReturnType<typeof useManifest> }) {
  const paper = usePaperDefault();
  const e = getPage(manifest, page);
  if (!e) return <div className={s.thumbEmpty} />;
  const pad = 30;
  const vb = [bbox[0] - pad, bbox[1] - pad, bbox[2] + pad * 2, bbox[3] + pad * 2].join(' ');
  return (
    <svg className={cx(s.thumb, paper ? s.thumbPaper : s.thumbLine)} viewBox={vb} preserveAspectRatio="xMidYMid meet" role="img" aria-label="Board drawing">
      <image href={midUrl(page)} x={0} y={0} width={e.width} height={e.height} />
    </svg>
  );
}

/** Simple chassis map from the INTERNAL VIEW callouts: rear at the top, front at the bottom. */
function ChassisMap({
  iv,
  boards,
  hover,
  setHover,
  selectedId,
}: {
  iv?: InternalViewFile;
  boards: BoardSummary[];
  hover: string | null;
  setHover: (id: string | null) => void;
  selectedId: string | null;
}) {
  if (!iv?.figure || !iv.callouts?.length) return <EmptyState compact title="The INTERNAL VIEW has not been extracted yet" missing={['data/manual/internal-view.json']} />;
  const [fx, fy, fw, fh] = iv.figure.bbox;
  const m = 40;
  const byName = new Map(boards.map((b) => [normName(b.name), b]));
  const pts = iv.callouts.filter((c) => c.target);
  return (
    <div className={s.mapWrap}>
      <svg className={s.map} viewBox={`${fx - m} ${fy - m - 30} ${fw + m * 2} ${fh + m * 2 + 60}`} role="group" aria-label="Chassis map: where each board sits">
        <rect x={fx} y={fy} width={fw} height={fh} rx={14} className={s.chassis} />
        <text x={fx + fw / 2} y={fy - 14} className={s.edgeLabel} textAnchor="middle">REAR PANEL</text>
        <text x={fx + fw / 2} y={fy + fh + 38} className={s.edgeLabel} textAnchor="middle">FRONT PANEL</text>
        {(iv.unlabelled ?? []).map((u) => (
          <g key={u.name}>
            <rect x={u.bbox[0]} y={u.bbox[1]} width={u.bbox[2]} height={u.bbox[3]} rx={6} className={s.part} />
            <text x={u.bbox[0] + u.bbox[2] / 2} y={u.bbox[1] + u.bbox[3] / 2} className={s.partLabel} textAnchor="middle" dominantBaseline="middle">
              {u.name.replace(/\s*\(.*\)/, '').replace('Front panel and knobs', 'front panel')}
            </text>
          </g>
        ))}
        {pts.map((c) => {
          const b = byName.get(normName(c.label));
          const [x, y] = c.target!;
          const on = b && (b.id === hover || b.id === selectedId);
          const dot = (
            <g className={cx(s.dot, on && s.dotOn, !b && s.dotPlain)}>
              <circle cx={x} cy={y} r={30} className={s.hit} />
              <circle cx={x} cy={y} r={on ? 22 : 18} className={s.dotC} />
              <text x={x} y={y + 1} textAnchor="middle" dominantBaseline="middle" className={s.dotN}>{c.n}</text>
            </g>
          );
          return b ? (
            <a
              key={c.n}
              href={`#${b.id}`}
              aria-label={`${c.n}: ${b.name}${c.where ? `, ${c.where}` : ''}`}
              onPointerEnter={() => setHover(b.id)}
              onPointerLeave={() => setHover(null)}
              onFocus={() => setHover(b.id)}
              onBlur={() => setHover(null)}
              onClick={(e) => {
                e.preventDefault();
                document.getElementById(b.id)?.scrollIntoView({ block: 'start' });
                history.replaceState(null, '', `#${b.id}`);
              }}
            >
              <title>{`${c.n}: ${b.name}`}</title>
              {dot}
            </a>
          ) : (
            <g key={c.n} aria-label={`${c.n}: ${c.label}`} role="img">
              <title>{`${c.n}: ${c.label}`}</title>
              {dot}
            </g>
          );
        })}
      </svg>
      <ol className={s.mapKey}>
        {pts.map((c) => {
          const b = byName.get(normName(c.label));
          return (
            <li key={c.n} className={cx(b && (b.id === hover || b.id === selectedId) && s.keyOn)}>
              <span className={s.keyN}>{c.n}</span>
              {b ? (
                <a href={`#${b.id}`} onPointerEnter={() => setHover(b.id)} onPointerLeave={() => setHover(null)}>{b.name}</a>
              ) : (
                <span>{c.label.replace(/^P\.C\.B\.\s*/, '')}</span>
              )}
            </li>
          );
        })}
      </ol>
    </div>
  );
}
