import { Link } from 'react-router';
import { links } from '../../lib/links.ts';
import { boardKey, normRef } from '../../lib/refs.ts';
import { cx } from '../../lib/utils.ts';
import { Callout, Explain, Figure, SourceChip } from '../../ui/index.ts';
import { Check, HAZARD_TEXT, MeasureInput } from './bits.tsx';
import { parseRating } from './ComponentPanel.tsx';
import type { BoardsModel, Comp, IdlingRow } from './model.ts';
import { TrimmerProcedure } from './TrimmerProcedure.tsx';
import s from './Panels.module.css';

/** Family of the board an idling row adjusts on ("MAIN P.C.B." → MAIN, "P.C.B. VIDEO (5)" → VIDEO). */
const rowFamily = (r: IdlingRow) => boardKey((r.boardInInternalView ?? r.adjustBoard ?? '').replace(/\s*P\.?C\.?B\.?\s*$/i, ''));
export const idlingRefs = (r: IdlingRow) => [...(r.testRefsCorrected ?? r.testRefs ?? []), ...(r.adjust ? [r.adjust] : [])].map(normRef);

/** The set of "FAMILY:REF" keys that belong to the idling-current adjustment (trimmers and test resistors). */
export function idlingKeys(model: BoardsModel): Set<string> {
  const out = new Set<string>();
  for (const r of model.adj?.idlingCurrent?.rows ?? []) for (const ref of idlingRefs(r)) out.add(`${rowFamily(r)}:${ref}`);
  // anything the board drawings themselves mark as an idling adjustment
  for (const p of model.pages)
    for (const v of p.views)
      for (const a of v.adjustments ?? []) {
        if (!a?.ref) continue;
        out.add(`${boardKey(v.board)}:${normRef(a.ref)}`);
        for (const m of a.measureAcross ?? []) if (m?.ref) out.add(`${boardKey(v.board)}:${normRef(m.ref)}`);
      }
  return out;
}

export function IdlingPanel({
  model,
  comps,
  pdfPage,
  onSelect,
  activeId,
  shareUrl,
}: {
  model: BoardsModel;
  comps: Comp[];
  pdfPage: number;
  onSelect: (c: Comp) => void;
  activeId?: string | null;
  shareUrl: string;
}) {
  const ic = model.adj?.idlingCurrent;
  const rows = ic?.rows ?? [];
  const fig = model.adj?.testPointFigure;
  const here = (fam: string, ref: string) => comps.find((c) => c.ref === ref && boardKey(c.board) === fam);
  const elsewhere = (fam: string, ref: string) => model.refs?.refs[`${fam}:${ref}`]?.pcb?.find((l) => l.pdfPage !== pdfPage);

  return (
    <section className={s.panel} aria-labelledby="idle-title">
      <h2 id="idle-title" className={s.h2}>Idling-current test points</h2>
      <Callout tone="warn" title={HAZARD_TEXT.rails.title}>
        {HAZARD_TEXT.rails.body} The unit is switched on for this adjustment, so connect the meter first, then power up.
      </Callout>
      {ic?.procedure && ic.procedure.length > 0 ? (
        <TrimmerProcedure
          procedure={{
            steps: ic.procedure.map((p) => p.plain),
            text: ic.precondition,
            textNote: 'Only the 10-minute wait is printed in the manual.',
            src: ic.preconditionSrc,
            audience: 'a qualified technician. The probes and trimmer are inside an energised amplifier with about ±48 V rails and large reservoirs',
          }}
          stopAt={ic.procedure.flatMap((p, i) => (p.id === 'stop' ? [i] : []))}
        />
      ) : (
        ic?.precondition && <Explain text={ic.precondition} source={ic.preconditionSrc ? { src: ic.preconditionSrc } : undefined} reading={false} />
      )}
      {!rows.length && <p className={s.quiet}>The idling-current table is not available yet.</p>}
      {rows.length > 0 && (
        <>
        <h3 className={s.h3}>Where to measure, channel by channel</h3>
        <ol className={s.idleList}>
          {rows.map((r) => {
            const fam = rowFamily(r);
            const tests = (r.testRefsCorrected ?? r.testRefs ?? []).map(normRef);
            const exp = r.ratingMin_mV != null && r.ratingMax_mV != null ? { min: r.ratingMin_mV, max: r.ratingMax_mV, unit: 'mV' } : parseRating(r.rating);
            return (
              <li key={r.item} className={s.idleRow}>
                <div className={s.idleHead}>
                  <strong>{r.item}</strong>
                  <span className={s.dim}>{r.boardInInternalView?.replace(/^P\.C\.B\.\s*/, '') ?? fam}</span>
                  {r.src && <SourceChip src={r.src} />}
                </div>
                <div className={s.idleRefs}>
                  <span className="label">Adjust</span>
                  {r.adjust && <RefChip fam={fam} refName={normRef(r.adjust)} comp={here(fam, normRef(r.adjust))} other={elsewhere(fam, normRef(r.adjust))} onSelect={onSelect} activeId={activeId} />}
                  <span className="label">Measure</span>
                  {tests.map((t, i) => (
                    <span key={t} className={s.inlineGroup}>
                      {i > 0 && <span className={s.dim}>or</span>}
                      <RefChip fam={fam} refName={t} comp={here(fam, t)} other={elsewhere(fam, t)} onSelect={onSelect} activeId={activeId} />
                    </span>
                  ))}
                  {r.testRefsPrinted && <Check label="misprint" reason={r.note ?? `The table prints ${r.testRefsPrinted.join(', ')}; the drawing, schematic and parts list give ${(r.testRefsCorrected ?? r.testRefs ?? []).join(', ')}.`} />}
                </div>
                <p className={s.small}>
                  {r.testPlain ?? r.testPoint} Target <strong className="mono">{r.rating}</strong> DC
                  {r.idleCurrent_mA?.min != null && (
                    <>
                      {' '}(≈ {r.idleCurrent_mA.min}–{r.idleCurrent_mA.max} mA through the transistors){' '}
                      <SourceChip kind={r.idleCurrent_mA.kind ?? 'derived'} basis={r.idleCurrent_mA.basis} confidence={r.idleCurrent_mA.confidence} />
                    </>
                  )}
                </p>
                {r.location && <p className={s.small}>Where: {r.location}</p>}
                {exp && tests[0] && <MeasureInput compact node={`${fam}:${tests[0]}`} label={`Idling ${r.item} across ${tests[0]}`} expected={exp} src={r.src} url={shareUrl} />}
              </li>
            );
          })}
        </ol>
        </>
      )}
      {fig && (
        <div className={s.block}>
          <h3 className={s.h3}>The manual's test-point drawing</h3>
          <Figure
            page={fig.pdfPage}
            bbox={fig.bbox}
            alt={fig.description ?? 'Test point drawing: the trimmers and emitter resistors between the two heat sinks'}
            maxHeight={360}
            hotspots={(fig.labels ?? []).filter((l) => l.symbolAt ?? l.at).map((l, i) => ({ id: `tp-${i}`, at: (l.symbolAt ?? l.at)!, label: l.text, tone: l.type === 'trimmer' ? 'accent' : 'signal' }))}
          />
        </div>
      )}
      <p className={s.small}>
        Full procedure, with the reasons behind each step: <Link to={links.adjustments()}>Adjustments</Link>.
      </p>
    </section>
  );
}

function RefChip({
  fam,
  refName,
  comp,
  other,
  onSelect,
  activeId,
}: {
  fam: string;
  refName: string;
  comp?: Comp;
  other?: { pdfPage: number };
  onSelect: (c: Comp) => void;
  activeId?: string | null;
}) {
  if (comp)
    return (
      <button type="button" className={cx(s.refBtn, comp.id === activeId && s.refBtnOn)} aria-pressed={comp.id === activeId} onClick={() => onSelect(comp)} title={`Show ${fam} · ${refName} on this drawing`}>
        {refName}
      </button>
    );
  if (other)
    return (
      <Link className={s.refLink} to={`${links.board(other.pdfPage, { ref: refName, board: fam })}&layers=idle`} title={`${fam} · ${refName} is on pdf page ${other.pdfPage}`}>
        {refName} <span className={s.dim}>p.{other.pdfPage}</span>
      </Link>
    );
  return (
    <span className={s.refPlain} title={`${fam} · ${refName}: not located on a board drawing yet; see the test-point drawing below`}>
      {refName}
    </span>
  );
}
