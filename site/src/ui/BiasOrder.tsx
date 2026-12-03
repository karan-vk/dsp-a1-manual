import { Link } from 'react-router';
import { OctagonAlert } from 'lucide-react';
import { BIAS_ORDER, BIAS_STEPS } from '../lib/safety-facts.ts';
import { links } from '../lib/links.ts';
import type { Src } from '../lib/types.ts';
import { Badge } from './Badge.tsx';
import { SourceChip } from './SourceChip.tsx';
import s from './BiasOrder.module.css';

/**
 * The manual's printed wait-then-adjust sentence, folded behind "As printed in the manual". It leaves out the checks
 * before and during switch-on, so it must never be the main instruction for the idling-current adjustment.
 */
export function PrintedInManual({ text, src, note }: { text: string; src?: Src; note?: string }) {
  return (
    <details className={s.printed}>
      <summary>As printed in the manual</summary>
      <blockquote className={s.quote}>
        <p>{text}</p>
        {src && <SourceChip src={src} />}
        <p className={s.small}>{note ?? 'The scanned wording is kept for reference.'} It leaves out the checks before and during switch-on, so follow the numbered steps.</p>
      </blockquote>
    </details>
  );
}

/**
 * The safe idling-current order (BIAS_ORDER) as numbered steps, with the stop step marked, and the manual's printed
 * sentence behind "As printed in the manual". Use it wherever the idling-current adjustment is shown.
 */
export function BiasOrder({
  printed,
  printedSrc,
  title = BIAS_ORDER.title,
  link = true,
  className,
}: {
  /** The sentence the manual prints (adjustments.json `precondition`). Shown only inside the disclosure. */
  printed?: string;
  printedSrc?: Src;
  title?: string;
  /** Link to the Adjustments page for the version with reasons. */
  link?: boolean;
  className?: string;
}) {
  return (
    <div className={[s.wrap, className].filter(Boolean).join(' ')}>
      <h3 className={s.title}>{title}</h3>
      <ol className={s.list} aria-label="Safe order, step by step">
        {BIAS_STEPS.map((st, i) => (
          <li key={st.id} className={st.stop ? s.stop : s.step}>
            <span className={s.num} aria-hidden="true">{i + 1}</span>
            <div className={s.text}>
              {st.stop && <><Badge tone="danger" solid icon={<OctagonAlert />}>Stop step</Badge>{' '}</>}
              {st.text}
            </div>
          </li>
        ))}
      </ol>
      <p className={s.small}>
        {BIAS_ORDER.src && <SourceChip src={BIAS_ORDER.src} what="Idling-current table" />}{' '}
        {link && <>Full version with the reasons: <Link to={links.adjustments()}>Adjustments</Link>.</>}
      </p>
      {printed && <PrintedInManual text={printed} src={printedSrc} />}
    </div>
  );
}
