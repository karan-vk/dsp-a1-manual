import { OctagonAlert } from 'lucide-react';
import { Badge, Callout, SourceChip } from '../../ui/index.ts';
import type { Replacement } from './semis.ts';
import s from './ReplacementCard.module.css';

/** One candidate replacement: who makes it, package, lead order, headline limits, and (when numbers differ) the terminal crosswalk. */
export function ReplacementCard({ x, original }: { x: Replacement; original?: string }) {
  const first = x.sources?.[0];
  const hasFacts = x.maker || x.package || x.leadMap || x.limits;
  const cross = x.pinCrosswalk ?? [];
  const differs = cross.some((c) => c.original !== c.candidate);
  const cap = x.capacitance;
  return (
    <li className={s.card}>
      <div className={s.head}>
        <span className="mono">{x.type}</span>
        {x.distinctDevice && (
          <Badge tone="warn" title="Not the same die or the same data sheet as the original: check it against the circuit">
            Different device
          </Badge>
        )}
        {first && <SourceChip kind="external" url={first.url} sourceTitle={first.title} quote={first.quote} />}
      </div>
      {x.relation && <span className={s.hint}>{x.relation}</span>}

      {differs && (
        <Callout tone="danger" icon={<OctagonAlert />} title="The terminal numbers are not the same.">
          {original ?? 'The original'} and {x.type} number the same three terminals differently. Match by function, never by number. Table below.
        </Callout>
      )}

      {cross.length > 0 && (
        <div className={s.box} tabIndex={0} role="region" aria-label={`Terminal numbers, ${original ?? 'original'} against ${x.type}`}>
          <table className={s.table}>
            <caption className="visually-hidden">Same function, different terminal number</caption>
            <thead>
              <tr>
                <th scope="col">Function</th>
                <th scope="col">{original ?? 'Original'}</th>
                <th scope="col">{x.type}</th>
              </tr>
            </thead>
            <tbody>
              {cross.map((c) => (
                <tr key={c.function} className={c.original !== c.candidate ? s.diff : undefined}>
                  <th scope="row">{c.function}</th>
                  <td className="mono">{c.original}</td>
                  <td className="mono">
                    <strong>{c.candidate}</strong>
                    {c.original !== c.candidate && <span className={s.flag}> differs</span>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {x.pinCrosswalkNote && (
        <p className={s.note}>
          {x.pinCrosswalkNote}{' '}
          {x.pinCrosswalkSource && <SourceChip kind="external" url={x.pinCrosswalkSource.url} sourceTitle={x.pinCrosswalkSource.title} />}
        </p>
      )}
      {x.pinout && <p className={s.note}><strong>Candidate pinout:</strong> {x.pinout}</p>}

      {hasFacts && (
        <dl className={s.facts}>
          {x.maker && <><dt>Maker</dt><dd>{x.maker}</dd></>}
          {x.package && <><dt>Package</dt><dd className="mono">{x.package}</dd></>}
          {x.leadMap && <><dt>Leads</dt><dd className="mono">{x.leadMap}</dd></>}
          {x.limits && <><dt>Limits</dt><dd className="mono">{x.limits}</dd></>}
        </dl>
      )}

      {cap && (
        <div className={s.cap}>
          <strong>Capacitance, reading of the data sheet</strong>
          {cap.reading && (
            <p className={s.note}>
              {cap.reading.replace(/^./, (c) => c.toUpperCase())}
              {cap.confidence && <> (confidence: {cap.confidence})</>}.
            </p>
          )}
          {cap.printedRows && cap.printedRows.length > 0 && (
            <ul className={s.capRows}>
              {cap.printedRows.map((r, i) => (
                <li key={i} className="mono">{[r.symbol, r.typ, r.conditions && `(${r.conditions})`].filter(Boolean).join(' ')}</li>
              ))}
            </ul>
          )}
          {cap.featuresLine && <p className={s.note}>Features line: <span className="mono">{cap.featuresLine}</span></p>}
          {cap.sourceRevision && <p className={s.note}>{cap.sourceRevision}</p>}
        </div>
      )}

      {x.caveats && <p className={s.note}>{x.caveats}</p>}
    </li>
  );
}
