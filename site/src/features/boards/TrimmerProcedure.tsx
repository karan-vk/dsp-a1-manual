import { Link } from 'react-router';
import { OctagonAlert } from 'lucide-react';
import { links } from '../../lib/links.ts';
import { Badge, Callout, Explain, SourceChip } from '../../ui/index.ts';
import type { PcbProcedure } from './model.ts';
import s from './TrimmerProcedure.module.css';

/** A step that tells the reader to stop: the safety-critical one of the idling-current procedure. */
const isStop = (step: string) => /^\s*stop\b/i.test(step);

/**
 * The bias-trimmer procedure of a board drawing: the corrected, safe order as numbered steps (the stop step is
 * marked), with the scanned wording kept behind "As printed in the manual". The old sentence ("wait 10 minutes,
 * then adjust") is never the primary text.
 */
export function TrimmerProcedure({ procedure, stopAt }: { procedure: PcbProcedure; /** 0-based indexes of stop steps when the wording does not start with "Stop". */ stopAt?: number[] }) {
  const steps = (procedure.steps ?? []).filter((st) => typeof st === 'string' && st.trim());
  if (!steps.length) {
    // Older data without steps: keep the previous behaviour.
    return <Explain plain={procedure.plain} text={procedure.text} source={procedure.src ? { src: procedure.src } : undefined} reading={false} />;
  }
  return (
    <div className={s.wrap}>
      {procedure.audience && (
        <Callout tone="warn" title="Who this is for.">
          {cap(procedure.audience)}.
        </Callout>
      )}
      <ol className={s.list} aria-label="Safe order, step by step">
        {steps.map((st, i) => {
          const stop = isStop(st) || Boolean(stopAt?.includes(i));
          return (
            <li key={i} className={stop ? s.stop : s.step}>
              <span className={s.num} aria-hidden="true">{i + 1}</span>
              <div className={s.text}>
                {stop && (
                  <Badge tone="danger" solid icon={<OctagonAlert />}>
                    Stop step
                  </Badge>
                )}{' '}
                {st}
              </div>
            </li>
          );
        })}
      </ol>
      <p className={s.small}>
        Same order for every channel. Full version with the reasons: <Link to={links.adjustments()}>Adjustments</Link>.
      </p>
      {procedure.text && (
        <details className={s.printed}>
          <summary>As printed in the manual</summary>
          <blockquote className={s.quote}>
            <p>{procedure.text}</p>
            {procedure.src && <SourceChip src={procedure.src} />}
            <p className={s.small}>
              {procedure.textNote ?? 'The scanned wording is kept for reference.'} It leaves out the checks before and during switch-on, so follow the numbered steps above.
            </p>
          </blockquote>
        </details>
      )}
    </div>
  );
}

const cap = (t: string) => t.replace(/^./, (c) => c.toUpperCase()).replace(/\.$/, '');
