import { useState, type ReactNode } from 'react';
import { useLevel } from '../lib/settings.ts';
import type { Provenanced } from '../lib/types.ts';
import { cx } from '../lib/utils.ts';
import { SourceChip } from './SourceChip.tsx';
import s from './Explain.module.css';

export interface ExplainProps {
  /** Plain-language text for beginners. */
  beginner?: ReactNode;
  /** Concise exact text for technicians. */
  technician?: ReactNode;
  /** Verbatim manual wording (shown on request as "original wording"). */
  text?: ReactNode;
  /** Rewritten plain version of `text` (shown by default when present). */
  plain?: ReactNode;
  /** Provenance of the explanation (e.g. {kind:'derived', confidence:'high'}); renders a SourceChip. */
  source?: Provenanced;
  /** Reading size (16 px) instead of UI size (14 px). */
  reading?: boolean;
  /** Dense: UI size, the peek toggles sit inline after the text (for lists and table cells). Implies reading={false}. */
  compact?: boolean;
  className?: string;
}

/**
 * Reading-level aware text.
 *   <Explain beginner="…" technician="…" />  → shows the user's level, one tap to peek at the other.
 *   <Explain text={verbatim} plain={rewrite} /> → shows the rewrite, "original wording" reveals the manual's text.
 * Both pairs can be combined; a missing level falls back to the one that exists.
 */
export function Explain({ beginner, technician, text, plain, source, reading = true, compact = false, className }: ExplainProps) {
  const level = useLevel();
  const [peek, setPeek] = useState(false);
  const [orig, setOrig] = useState(false);
  const hasLevels = beginner != null || technician != null;
  const primary = hasLevels ? (level === 'beginner' ? beginner ?? technician : technician ?? beginner) : plain ?? text;
  const other = hasLevels && beginner != null && technician != null ? (level === 'beginner' ? technician : beginner) : null;
  const otherName = level === 'beginner' ? 'Technician' : 'Beginner';
  const showOrig = text != null && (plain != null || hasLevels);
  return (
    <div className={cx(s.explain, reading && !compact && s.reading, compact && s.compact, className)}>
      <div className={s.primary}>
        {primary}
        {source && <> <SourceChip of={source} /></>}
      </div>
      {(other || showOrig) && (
        <div className={s.toggles} data-print="hide">
          {other && (
            <button type="button" className={s.toggle} aria-expanded={peek} onClick={() => setPeek(!peek)}>
              {peek ? `Hide ${otherName.toLowerCase()} version` : `${otherName} version`}
            </button>
          )}
          {showOrig && (
            <button type="button" className={s.toggle} aria-expanded={orig} onClick={() => setOrig(!orig)}>
              {orig ? 'Hide original wording' : 'Original wording'}
            </button>
          )}
        </div>
      )}
      {peek && other && (
        <div className={s.peek}>
          <span className="label">{otherName}</span>
          <div>{other}</div>
        </div>
      )}
      {orig && showOrig && (
        <blockquote className={s.orig}>
          <span className="label">As printed in the manual</span>
          <div>{text}</div>
        </blockquote>
      )}
    </div>
  );
}
