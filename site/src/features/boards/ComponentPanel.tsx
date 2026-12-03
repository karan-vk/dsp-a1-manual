import { useState } from 'react';
import { Link } from 'react-router';
import { ArrowRightLeft, Check as CheckIcon, Copy, FileText, Pin, ScanSearch, X } from 'lucide-react';
import type { Expected } from '../../lib/case.ts';
import { pin } from '../../lib/case.ts';
import { openInspector } from '../../lib/inspector.ts';
import { links } from '../../lib/links.ts';
import { REF_KIND_NAMES, boardKey, refKind } from '../../lib/refs.ts';
import { Button, Callout, Explain, Figure, MarketTag, SourceChip } from '../../ui/index.ts';
import { Check, HAZARD_TEXT, MeasureInput, Row, hazardFor, waveformsFor } from './bits.tsx';
import { boardId, normName, schematicFor, type BoardsModel, type BoardSummary, type Comp, type PcbAdjustment, type PcbConnection } from './model.ts';
import { TrimmerProcedure } from './TrimmerProcedure.tsx';
import s from './Panels.module.css';

/** "2.5mV~6mV (DC)" → { min: 2.5, max: 6, unit: 'mV' } */
export function parseRating(r: string | undefined): Expected | undefined {
  const m = r ? /([\d.]+)\s*mV\s*[~〜–-]\s*([\d.]+)\s*mV/i.exec(r) : null;
  return m ? { min: Number(m[1]), max: Number(m[2]), unit: 'mV' } : undefined;
}

export function ComponentPanel({
  comp,
  model,
  board,
  onSelectRef,
  onClose,
  shareUrl,
}: {
  comp: Comp;
  model: BoardsModel;
  board?: BoardSummary;
  onSelectRef: (ref: string, board?: string) => void;
  onClose: () => void;
  shareUrl: string;
}) {
  const fam = boardKey(comp.board);
  const entry = comp.ref ? model.refs?.refs[`${fam}:${comp.ref}`] : undefined;
  const parts = entry?.parts ?? [];
  const view = board?.views.find((v) => v.view.id === comp.viewId)?.view;
  const sheet = entry?.sch?.[0]?.pdfPage ?? schematicFor(comp.board)?.pdfPage;
  const hazard = hazardFor(board);
  const kindName = comp.ref ? REF_KIND_NAMES[refKind(comp.ref)] : undefined;
  const [copied, setCopied] = useState(false);
  const [pinned, setPinned] = useState(false);
  const absUrl = typeof window !== 'undefined' ? new URL(shareUrl, window.location.href).toString() : shareUrl;

  const sentence =
    comp.what ??
    entry?.role ??
    ([kindName, parts[0]?.desc ?? parts[0]?.value].filter(Boolean).join(', ') || undefined);

  const addToCase = () => {
    pin({
      kind: comp.ref ? 'part' : 'region',
      key: comp.ref ? `${fam}:${comp.ref}` : `${comp.pdfPage}:${comp.id}`,
      label: `${comp.board} · ${comp.label} (circuit board, pdf p.${comp.pdfPage})`,
      url: shareUrl,
    });
    setPinned(true);
  };
  const copy = () => {
    void navigator.clipboard?.writeText(absUrl).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 1600);
    });
  };

  return (
    <section className={s.panel} aria-labelledby="comp-title">
      <div className={s.panelHead}>
        <span className="label">
          {comp.board}
          {view?.side ? ` · ${view.side === 'foil' ? 'foil-side drawing' : `${view.side} side`}` : ''}
        </span>
        <Button size="sm" variant="ghost" iconOnly icon={<X />} onClick={onClose}>Close inspector</Button>
      </div>
      <h2 id="comp-title" className={s.bigRef}>{comp.label}</h2>
      {sentence ? (
        <p className={s.sentence}>
          {sentence}{' '}
          {comp.whatSrc ? <SourceChip of={comp.whatSrc} /> : comp.src ? <SourceChip src={comp.src} /> : null}
          {comp.landmark?.uncertain && <> <Check reason={comp.landmark.note ?? 'The extractor was not sure about this reading.'} /></>}
        </p>
      ) : (
        <p className={s.quiet}>No description of this part has been extracted yet.</p>
      )}

      {hazard && (comp.cat === 'transistor' || comp.measureFor || comp.adjustment || hazard === 'mains') && (
        <Callout tone={hazard === 'mains' ? 'danger' : 'warn'} title={HAZARD_TEXT[hazard].title}>{HAZARD_TEXT[hazard].body}</Callout>
      )}

      {parts.length > 0 && (
        <dl className={s.dl}>
          {parts.slice(0, 3).map((p, i) => (
            <div key={i} className={s.dlGroup}>
              <Row k="Part no.">
                <span className="mono">{p.partNo}</span> {p.src && <SourceChip src={p.src} what="parts list row" />}
              </Row>
              <Row k="Kind">{p.type ? <span className="mono">{p.type}</span> : null}</Row>
              <Row k="Value">{[p.desc ?? p.value, p.rating && !(p.desc ?? '').includes(p.rating) ? p.rating : null].filter(Boolean).join(' ') || null}</Row>
              <Row k="Markets">{p.markets?.length ? <MarketTag codes={p.markets} /> : null}</Row>
              <Row k="Safety">{p.safety ? 'Safety-critical part (△ in the parts list): replace only with the same part number.' : null}</Row>
            </div>
          ))}
          {parts.length > 3 && <p className={s.quiet}>{parts.length - 3} more market variants in the parts list.</p>}
        </dl>
      )}
      {comp.ref && parts.length === 0 && <p className={s.quiet}>Not found in the extracted parts list for {fam || comp.board}.</p>}

      {comp.landmark && (comp.landmark.channel || comp.landmark.role || comp.landmark.part) && (
        <dl className={s.dl}>
          <Row k="Channel">{comp.landmark.channel}</Row>
          <Row k="Role">{comp.landmark.role}</Row>
          <Row k="Marked">{comp.landmark.part ? <span className="mono">{comp.landmark.part}</span> : null}</Row>
        </dl>
      )}

      {comp.connection && (
        <div className={s.block}>
          <h3 className={s.h3}>Connection</h3>
          <p>
            <span className="mono">{comp.connection.label}</span>
            {comp.connection.otherBoard && <>: goes to <BoardLink model={model} name={comp.connection.otherBoard} /></>}{' '}
            {comp.connection.src && <SourceChip src={comp.connection.src} />}
          </p>
          {comp.connection.netMap && comp.connection.netMap.length > 0 ? (
            <NetMap c={comp.connection} />
          ) : (
            comp.connection.pins && comp.connection.pins.length > 0 && (
              <ol className={s.pins} aria-label="Pins in order">
                {comp.connection.pins.map((p, i) => (
                  <li key={i}><span className={s.pinNo}>{i + 1}</span><span className="mono">{p}</span></li>
                ))}
              </ol>
            )
          )}
          {comp.connection.pinsNote && <p className={s.small}>{comp.connection.pinsNote}</p>}
          {comp.connection.carries && (
            <p className={s.small}>
              Carries {comp.connection.carries}. {comp.connection.carriesSrc && <SourceChip of={comp.connection.carriesSrc} />}
            </p>
          )}
        </div>
      )}

      {comp.adjustment && <AdjustmentBlock adj={comp.adjustment} board={comp.board} onSelectRef={onSelectRef} shareUrl={shareUrl} />}

      {comp.measureFor && (
        <div className={s.block}>
          <h3 className={s.h3}>Idling-current test point</h3>
          <p>
            Measure the DC voltage {comp.measureFor.measureAcross?.find((m) => m.ref === comp.ref)?.how ?? 'across this resistor'}. Adjust with{' '}
            <button type="button" className={s.inlineLink} onClick={() => onSelectRef(comp.measureFor!.ref)}>{comp.measureFor.ref}</button> until it reads{' '}
            <strong className="mono">{comp.measureFor.rating ?? 'n/a'}</strong>, but only after the switch-on checks in that trimmer&rsquo;s steps (watch the meter from the moment you switch on; stop on 0 mV or a fast rise).
          </p>
          {comp.measureFor.measureAcross?.find((m) => m.ref === comp.ref)?.refAsPrintedInAdjustmentTable && (
            <p>
              <Check
                label="misprint"
                reason={`The adjustment table prints ${comp.measureFor.measureAcross.find((m) => m.ref === comp.ref)!.refAsPrintedInAdjustmentTable}; the board drawing, the test-point figure and the parts list say ${comp.ref}.`}
              />{' '}
              <span className={s.small}>The manual's table names this part {comp.measureFor.measureAcross.find((m) => m.ref === comp.ref)!.refAsPrintedInAdjustmentTable}.</span>
            </p>
          )}
          {parseRating(comp.measureFor.rating) && (
            <MeasureInput node={`${fam}:${comp.ref}`} label={`Idling ${comp.measureFor.channel ?? ''} across ${comp.ref}`} expected={parseRating(comp.measureFor.rating)!} src={comp.measureFor.procedure?.src ?? comp.measureFor.src} url={shareUrl} />
          )}
        </div>
      )}

      {comp.testPoint && (
        <div className={s.block}>
          <h3 className={s.h3}>Test point {comp.testPoint.label}</h3>
          {comp.testPoint.describes && <p>{comp.testPoint.describes}</p>}
          {comp.testPoint.where && <p className={s.small}>Where: {comp.testPoint.where}</p>}
          {comp.testPoint.note && <p className={s.small}><Check reason={comp.testPoint.note} /> {comp.testPoint.note}</p>}
          {waveformsFor(model.pages, comp.testPoint.label).map((w) => (
            <div key={`${w.pdfPage}-${w.id}`} className={s.wave}>
              {w.figureBbox && <Figure page={w.pdfPage} bbox={w.figureBbox} alt={`Oscilloscope trace ${w.id} (${w.where ?? ''})`} caption={w.settingsText ?? `${w.id} ${w.where ?? ''}`} maxHeight={180} />}
              {w.description && <p className={s.small}>{w.description} <SourceChip kind="derived" basis="Read from the printed oscilloscope figure." /></p>}
              {w.meaning && <Explain beginner={w.meaning.beginner} technician={w.meaning.technician} reading={false} />}
            </div>
          ))}
        </div>
      )}

      <div className={s.actions}>
        <Button size="sm" variant="primary" icon={pinned ? <CheckIcon /> : <Pin />} onClick={addToCase} aria-live="polite">
          {pinned ? 'Added to case file' : 'Add to case file'}
        </Button>
        {sheet && comp.ref && (
          <Button size="sm" variant="secondary" icon={<ArrowRightLeft />} to={links.schematic(sheet, { ref: comp.ref, board: fam })}>Show on schematic</Button>
        )}
        {comp.ref && <Button size="sm" variant="secondary" icon={<FileText />} to={links.part(fam, comp.ref)}>Open in parts</Button>}
        {comp.ref && (
          <Button size="sm" variant="ghost" icon={<ScanSearch />} onClick={() => openInspector(comp.ref!, comp.board)}>Full inspector</Button>
        )}
        <Button size="sm" variant="ghost" icon={copied ? <CheckIcon /> : <Copy />} onClick={copy}>{copied ? 'Link copied' : 'Copy link'}</Button>
      </div>
    </section>
  );
}

/** The foil lettering as printed, beside the electrical net each position matches (derived, not traced). */
function NetMap({ c }: { c: PcbConnection }) {
  const rows = c.netMap ?? [];
  return (
    <div className={s.netMap}>
      <p className={s.small}>
        <strong>{c.pinsKind ? cap(c.pinsKind) : 'Foil lettering'}</strong> is shown as printed on the board. The electrical net each position most
        likely carries is beside it. {c.netMapSrc && <SourceChip of={c.netMapSrc} what="Net match" />}
      </p>
      <div className={s.netBox} tabIndex={0} role="region" aria-label={`${c.label}: foil lettering and electrical nets`}>
        <table className={s.netTable}>
          <caption className="visually-hidden">Foil lettering as printed, matched by position to the electrical net</caption>
          <thead>
            <tr>
              <th scope="col">#</th>
              <th scope="col">Foil says</th>
              <th scope="col">Electrical net</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => {
              const unnamed = /^\(no name/.test(r.foilText);
              const differs = !unnamed && norm(r.foilText) !== norm(r.net.split(' ')[0] ?? '');
              return (
                <tr key={r.foilOrder} className={differs || unnamed ? s.netDiff : undefined}>
                  <td className="mono">{r.foilOrder}</td>
                  <td className="mono">{r.foilText}</td>
                  <td>
                    <span className="mono">{r.net}</span>
                    {differs && <span className={s.netFlag}> Foil text differs</span>}
                    {unnamed && <span className={s.netFlag}> No name printed</span>}
                    {r.role && <span className={s.netRole}>{r.role}</span>}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      {c.endNumberingNote && (
        <Callout tone="warn" title="Match the two ends by signal name, not by contact number.">
          {c.endNumberingNote}
        </Callout>
      )}
    </div>
  );
}
const norm = (t: string) => t.replace(/[−–-]/g, '-').replace(/\s+/g, '').toLowerCase();
const cap = (t: string) => t.replace(/^./, (ch) => ch.toUpperCase());

function AdjustmentBlock({ adj, board, onSelectRef, shareUrl }: { adj: PcbAdjustment; board: string; onSelectRef: (ref: string) => void; shareUrl: string }) {
  const exp = parseRating(adj.rating);
  const fam = boardKey(board);
  return (
    <div className={s.block}>
      <h3 className={s.h3}>{adj.label ?? 'Adjustment'}</h3>
      <dl className={s.dl}>
        <Row k="Channel">{adj.channel}</Row>
        <Row k="Rating">{adj.rating ? <span className="mono">{adj.rating}</span> : null}</Row>
        <Row k="Part">{adj.part ? <span className="mono">{adj.part}</span> : null}</Row>
      </dl>
      {adj.procedure && <TrimmerProcedure procedure={adj.procedure} />}
      {(adj.measureAcross ?? []).map((m) => (
        <div key={m.ref} className={s.measureRow}>
          <button type="button" className={s.refBtn} onClick={() => onSelectRef(m.ref)}>{m.ref}</button>
          <span className={s.small}>{m.how}</span>
          {exp && <MeasureInput compact node={`${fam}:${m.ref}`} label={`Idling ${adj.channel ?? ''} across ${m.ref}`} expected={exp} src={adj.procedure?.src ?? adj.src} url={shareUrl} />}
        </div>
      ))}
      {adj.note && <p className={s.small}><Check reason={adj.note} /> {adj.note}</p>}
    </div>
  );
}

export function BoardLink({ model, name }: { model: BoardsModel; name: string }) {
  const n = normName(name);
  const b = model.boards.find((x) => normName(x.name) === n) ?? model.boards.find((x) => normName(x.name).startsWith(`${n} `) || x.family === boardKey(name));
  if (!b) return <span className="mono">{name}</span>;
  const page = b.pages[0];
  return (
    <Link className={s.boardLink} to={page ? links.board(page, { board: b.name }) : `/boards#${boardId(b.name)}`}>
      {name}
    </Link>
  );
}
