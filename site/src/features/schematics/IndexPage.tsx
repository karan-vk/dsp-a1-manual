import { useMemo, useState, type FormEvent } from 'react';
import { Link, useSearchParams } from 'react-router';
import { Search } from 'lucide-react';
import { links } from '../../lib/links.ts';
import { manualLabel, thumbUrl, useManifest } from '../../lib/pages.ts';
import { boardKey, findRefsSync, normRef } from '../../lib/refs.ts';
import { useLevel } from '../../lib/settings.ts';
import { Badge, Button, EmptyState, Page, PageHeader, Section, Skeleton, SourceChip } from '../../ui/index.ts';
import { HINT_BASIS, hintFor } from './catalog.ts';
import type { SheetSummary } from './model.ts';
import { targetSheet, useRefs, useSheetIndex } from './sheets.ts';
import s from './Index.module.css';

export function Component() {
  const manifest = useManifest();
  const index = useSheetIndex();
  const refs = useRefs();
  const level = useLevel();
  const [params, setParams] = useSearchParams();
  const [q, setQ] = useState(params.get('find') ?? '');
  const find = (params.get('find') ?? '').trim();

  const pages = useMemo(() => {
    const fromManifest = manifest?.pages.filter((p) => p.section === 'schematic').map((p) => p.pdfPage) ?? [];
    const fromData = index?.map((x) => x.pdfPage) ?? [];
    const all = [...new Set([...fromManifest, ...fromData])].sort((a, b) => a - b);
    return all.length ? all : [54, 55, 56, 57, 58, 59, 60, 61];
  }, [manifest, index]);
  const byPdf = useMemo(() => new Map((index ?? []).map((x) => [x.pdfPage, x])), [index]);
  const done = index?.length ?? 0;

  const hits = useMemo(() => {
    if (!find || !refs) return null;
    const n = normRef(find);
    return findRefsSync(refs, n).filter((h) => h.sch?.length);
  }, [find, refs]);

  const onFind = (e: FormEvent) => {
    e.preventDefault();
    const next = new URLSearchParams(params);
    if (q.trim()) next.set('find', q.trim());
    else next.delete('find');
    setParams(next, { replace: true });
  };

  return (
    <Page width="wide">
      <PageHeader
        crumbs={[{ label: 'Reference' }, { label: 'Schematics' }]}
        title="Schematics"
        lede="The eight fold-out circuit diagrams, rebuilt as live maps. Tap a part to see what it does, outline the blocks in plain words, follow a signal from board to board, and log your own voltage readings against the printed ones."
      />

      <form className={s.find} onSubmit={onFind} role="search">
        <label className={s.findBox}>
          <Search size={16} aria-hidden="true" />
          <span className="visually-hidden">Find a part on the schematics</span>
          <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Find a part, e.g. IC1 or Q908" className="mono" autoComplete="off" spellCheck={false} />
        </label>
        <Button type="submit" variant="secondary">Find</Button>
      </form>
      {find && (
        <div className={s.hits} aria-live="polite">
          {!refs ? (
            <Skeleton lines={2} />
          ) : hits && hits.length ? (
            <ul className={s.hitList}>
              {hits.flatMap((h) =>
                (h.sch ?? []).map((loc, i) => (
                  <li key={`${h.board}-${h.ref}-${i}`}>
                    <Link className={s.hit} to={links.schematic(loc.pdfPage, { ref: h.ref, board: h.board })}>
                      <span className="mono">{h.board} · {h.ref}</span>
                      <span className={s.hitMeta}>{h.role ?? h.parts?.[0]?.desc ?? ''}</span>
                      <span className={s.hitSheet}>sheet {byPdf.get(loc.pdfPage)?.short ?? hintFor(loc.pdfPage)?.name ?? `pdf ${loc.pdfPage}`}</span>
                    </Link>
                  </li>
                )),
              )}
            </ul>
          ) : (
            <EmptyState compact title={`${normRef(find)} is not located on a transcribed sheet yet`}>
              Four sheets are still being transcribed. Try the <Link to={links.original(undefined)}>original pages</Link> or the parts list.
              <div className={s.hitActions}>
                <Button size="sm" to={links.partsQuery(normRef(find))}>Search the parts list</Button>
              </div>
            </EmptyState>
          )}
        </div>
      )}

      <Section title="Sheets" aside={index ? `${done} of ${pages.length} transcribed` : undefined}>
        <ul className={s.grid}>
          {pages.map((pdf) => {
            const sum = byPdf.get(pdf);
            const entry = manifest?.pages.find((p) => p.pdfPage === pdf);
            const hint = hintFor(pdf);
            const text = sum ? (level === 'technician' ? sum.summary.technician ?? sum.summary.beginner : sum.summary.beginner ?? sum.summary.technician) : hint?.hint;
            return (
              <li key={pdf} className={s.card} data-missing={!sum || undefined}>
                <div className={s.thumb}>
                  <img src={thumbUrl(pdf)} alt="" loading="lazy" width={400} height={282} />
                </div>
                <div className={s.body}>
                  <div className={s.meta}>
                    <span className="mono">{entry ? manualLabel(entry.manualPage, pdf) : ''}</span>
                    <span className={s.pdf}>pdf {pdf}</span>
                    {index == null ? null : sum ? <Badge tone="ok">transcribed</Badge> : <Badge>being transcribed</Badge>}
                  </div>
                  <h3 className={s.title}>
                    <Link to={`/schematics/${pdf}`} className={s.stretch}>
                      {sum?.short ?? hint?.name ?? `Sheet ${pdf}`}
                    </Link>
                  </h3>
                  {sum && <span className={s.printed}>{sum.title}</span>}
                  {text && <p className={s.summary}>{text}</p>}
                  {sum ? (
                    <dl className={s.counts}>
                      <div><dt>blocks</dt><dd>{sum.counts.regions}</dd></div>
                      <div><dt>parts</dt><dd>{sum.counts.components}</dd></div>
                      <div><dt>voltages</dt><dd>{sum.counts.voltages}</dd></div>
                      <div><dt>signals</dt><dd>{sum.counts.nets}</dd></div>
                    </dl>
                  ) : (
                    <p className={s.pending}>
                      The scan is ready to view; the interactive layer appears when the transcription lands.{' '}
                      <SourceChip kind="derived" basis={HINT_BASIS} confidence="medium" className={s.above}>expected content</SourceChip>
                    </p>
                  )}
                </div>
              </li>
            );
          })}
        </ul>
      </Section>

      {index && index.length > 0 && <Interconnect index={index} />}
    </Page>
  );
}

function Interconnect({ index }: { index: SheetSummary[] }) {
  const manifest = useManifest();
  const refs = useRefs();
  const rows = useMemo(
    () =>
      index.flatMap((sh) =>
        sh.connectors
          .filter((c) => c.toBoard)
          .map((c) => ({ sh, c, to: targetSheet({ toBoard: c.toBoard, toRef: c.toRef, printedPage: c.printedPage, toPdf: c.toPdf }, manifest, refs, index) })),
      ),
    [index, manifest, refs],
  );
  if (!rows.length) return null;
  return (
    <Section
      title="How the boards connect"
      description="Every cable the transcribed sheets show. Follow one to see the same wires on the other board's sheet."
      aside={`${rows.length} connectors`}
    >
      <div className={s.tableBox}>
        <table className={s.table}>
          <thead>
            <tr>
              <th scope="col">From</th>
              <th scope="col">Connector</th>
              <th scope="col">Goes to</th>
              <th scope="col">Signals</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(({ sh, c, to }) => (
              <tr key={`${sh.pdfPage}-${c.ref}`}>
                <td>{c.board}</td>
                <td>
                  <Link className="mono" to={links.schematic(sh.pdfPage, { ref: c.ref, board: boardKey(c.board) })}>{c.ref}</Link>
                </td>
                <td>
                  {to && (to !== sh.pdfPage || c.toRef) ? (
                    <Link to={c.toRef ? links.schematic(to, { ref: c.toRef, board: boardKey(c.toBoard) }) : `/schematics/${to}`}>
                      {c.toBoard}{c.toRef ? <span className="mono"> · {c.toRef}</span> : null}
                    </Link>
                  ) : (
                    <span>{c.toBoard}</span>
                  )}
                </td>
                <td className={s.sigs}>{c.signals.filter(Boolean).join(' ')}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Section>
  );
}
