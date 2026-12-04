import { useState } from 'react';
import { padBox } from '../../lib/provenance.ts';
import { PartPreview } from '../../lib/three3d/parts/PartPreview.tsx';
import { Callout, EmptyState, Explain, Figure, SourceChip } from '../../ui/index.ts';
import type { CatRow } from './model.ts';
import { deviceType, findChartCell, findResearch, type ChartFile, type SemiResearchFile } from './semis.ts';
import { ReplacementCard } from './ReplacementCard.tsx';
import s from './PartDetail.module.css';

/** Datasheet facts, substitutes and the manual's pin chart for a semiconductor row. */
export function SemiPanel({ row, research, chart }: { row: CatRow; research?: SemiResearchFile; chart?: ChartFile }) {
  const [more, setMore] = useState(false);
  const dt = deviceType(row);
  if (!dt) return null;
  const r = findResearch(research, row);
  const c = findChartCell(chart, row);
  const first = r?.sources?.[0];
  const caution = c?.cell.caution;
  const cautionText = typeof caution === 'string' ? caution : caution?.text;
  const cautionUrl = typeof caution === 'object' ? caution.url : undefined;

  return (
    <>
      {c && (
        <div className={s.block}>
          <div className={s.srcHead}>
            <h3 className={s.h3}>Which leg is which</h3>
            <SourceChip src={{ pdfPage: 53, manualPage: '64', bbox: c.cell.bbox }} what={`pin chart cell for ${dt}`} />
          </div>
          {c.cell.discrepancy && (
            <Callout tone="danger" title="This drawing disagrees with the maker’s data sheet">
              {c.cell.discrepancy.text}{' '}
              <SourceChip kind={c.cell.discrepancy.kind ?? 'external'} url={c.cell.discrepancy.url} confidence={c.cell.discrepancy.confidence} />
            </Callout>
          )}
          <div className={s.pinCompare}>
            {c.cell.bbox && <Figure page={53} bbox={padBox(c.cell.bbox, 8)} alt={`Outline drawing of ${dt} from the manual's pin connection chart`} maxHeight={200} noSource />}
            <PartPreview
              input={{ type: row.type ?? undefined, model: dt, desc: row.desc ?? dt, partNo: row.partNo, ref: row.ref ?? undefined }}
              trigger="click"
              compact
              height="180px"
              title="3D pinout view"
            />
          </div>
          {c.cell.plain || c.cell.pinout ? (
            <Explain beginner={c.cell.plain ?? c.cell.pinout} technician={c.cell.pinout ?? c.cell.plain} text={c.cell.pinout} reading={false}
              source={c.cell.plainProvenance ? { kind: c.cell.plainProvenance.kind, confidence: c.cell.plainProvenance.confidence, basis: c.cell.plainProvenance.basis } : undefined} />
          ) : null}
          {c.cell.package && (
            <p className={s.muted}>
              Package: {c.cell.package}{' '}
              {c.cell.packageProvenance && <SourceChip kind={c.cell.packageProvenance.kind ?? 'derived'} basis={c.cell.packageProvenance.basis} confidence={c.cell.packageProvenance.confidence} />}
            </p>
          )}
          {(c.cell.uncertain || c.doubts.length > 0 || cautionText) && (
            <Callout tone="warn" title="Check this drawing">
              <ul className={s.checks}>
                {cautionText && <li>{cautionText}{cautionUrl && <> <SourceChip kind="external" url={cautionUrl} /></>}</li>}
                {c.doubts.map((d, i) => (
                  <li key={i}><strong>{d.item}</strong>{d.severity ? ` (${d.severity})` : ''}: {d.note}</li>
                ))}
                {c.cell.uncertain && !cautionText && c.doubts.length === 0 && <li>The extractor marked this cell as uncertain.</li>}
              </ul>
            </Callout>
          )}
        </div>
      )}

      <div className={s.block}>
        <div className={s.srcHead}>
          <h3 className={s.h3}>Datasheet and substitutes</h3>
          {first && <SourceChip kind="external" url={first.url} sourceTitle={first.title} quote={first.quote} confidence={r?.confidence} />}
        </div>
        {!r ? (
          <EmptyState compact title={`No datasheet notes for ${dt} yet`} missing={['data/research/semiconductors.json (still being completed)']}>
            Substitutes are researched part by part. Until this one is done, order by the Yamaha part number above.
          </EmptyState>
        ) : (
          <>
            {r.summary && <Explain beginner={r.summary.beginner} technician={r.summary.technician} reading={false} />}
            {row.safety && (
              <Callout tone="warn" title="Safety-marked position">
                Any substitute must match or exceed every rating below, in the same package and pin order. If in doubt, fit the
                original type.
              </Callout>
            )}
            {r.status && <p className={s.muted}><strong>Availability:</strong> {r.status}</p>}
            {r.replacements && r.replacements.length > 0 && (
              <ul className={s.subs}>
                {r.replacements.map((x, i) => (
                  <ReplacementCard key={i} x={x} original={r.type} />
                ))}
              </ul>
            )}
            {more ? (
              <>
                {r.ratings && (
                  <dl className={s.dl}>
                    {Object.entries(r.ratings).map(([k, v]) => (
                      <div key={k} className={s.dlRow}>
                        <dt className="mono">{k}</dt>
                        <dd className="mono">{v}</dd>
                      </div>
                    ))}
                  </dl>
                )}
                {r.package && <p className={s.muted}><strong>Package:</strong> {r.package}</p>}
                {r.pinout && <p className={s.muted}><strong>Pinout:</strong> {r.pinout}</p>}
                {r.benchTest && (
                  <p className={s.muted}>
                    <strong>Bench test:</strong> {r.benchTest} {r.benchTestKind && <SourceChip kind={r.benchTestKind} />}
                  </p>
                )}
                {r.counterfeitNote && <Callout tone="warn" title="Counterfeits">{r.counterfeitNote}</Callout>}
                {r.sources && r.sources.length > 0 && (
                  <ul className={s.srcList}>
                    {r.sources.map((x) => (
                      <li key={x.url}>
                        <a href={x.url} target="_blank" rel="noreferrer noopener" className={s.link}>{x.title ?? x.url}</a>
                        {x.type && <span className={s.hint}> · {x.type}</span>}
                      </li>
                    ))}
                  </ul>
                )}
                <button type="button" className={s.toggle} onClick={() => setMore(false)}>Show less</button>
              </>
            ) : (
              <button type="button" className={s.toggle} aria-expanded={false} onClick={() => setMore(true)}>Ratings, bench test and sources</button>
            )}
          </>
        )}
      </div>
    </>
  );
}
