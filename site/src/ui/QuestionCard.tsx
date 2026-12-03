/*
 * Simple-question wizard card (spec §12, DESIGN.md §10 "Question card").
 *
 *   <QuestionCard
 *     id="display-lights" question="Does the display light up?" why="A dark display points at the power supply first."
 *     stage="no-tools" progress="Question 2"
 *     answers={[{ value: 'yes', label: 'Yes', hint: 'Any text at all' }, { value: 'no', label: 'No, it stays dark' }]}
 *     notSure={{ help: <p>Switch it on in a dim room and look straight at the window…</p> }}
 *     value={picked} onAnswer={(v) => w.answer('display-lights', v, { label, question, next })}
 *     trail={w.answers.map((a) => ({ question: a.question ?? a.node, answer: a.label ?? a.value }))}
 *     onEditTrail={(i) => w.backTo(i)}
 *   />
 *
 * One question in everyday words, 2–4 big answer buttons (≥ 56 px), always a "Not sure" path that explains how
 * to find out (or routes on with value 'unsure'), a one-line "why we ask", and the trail of answers so far.
 */
import { useEffect, useId, useRef, useState, type ReactNode } from 'react';
import { ArrowRight, CircleHelp, Pencil } from 'lucide-react';
import { cx } from '../lib/utils.ts';
import { Button } from './Button.tsx';
import s from './QuestionCard.module.css';

export interface QuestionAnswer {
  /** Stable answer id (stored in the journey trail). */
  value: string;
  label: ReactNode;
  /** 13 px line under the label. */
  hint?: ReactNode;
  /** Set the label in mono (display strings, key names). */
  mono?: boolean;
  disabled?: boolean;
}

export interface NotSureOption {
  label?: ReactNode;
  hint?: ReactNode;
  /** How to find out. When given, choosing "Not sure" opens this panel instead of answering at once. */
  help?: ReactNode;
  /** Value passed to onAnswer (default 'unsure'). */
  value?: string;
  /** Button in the help panel that answers anyway (default "Continue anyway, I still can't tell"). */
  continueLabel?: ReactNode;
}

export interface AnswerTrailItem {
  question: ReactNode;
  answer: ReactNode;
}

export type QuestionStage = 'no-tools' | 'multimeter' | 'advanced';
const STAGE_LABEL: Record<QuestionStage, string> = {
  'no-tools': 'No tools needed',
  multimeter: 'Multimeter check',
  advanced: 'Advanced check',
};

export interface QuestionCardProps {
  /** Stable question id; focus moves to the question when it changes. */
  id?: string;
  question: ReactNode;
  /** One line: why this is being asked. */
  why?: ReactNode;
  /** Tool level chip ('no-tools' | 'multimeter' | 'advanced') or any short text. */
  stage?: QuestionStage | string;
  /** e.g. "Question 3" or "Check 1 of about 2". */
  progress?: ReactNode;
  /** Extra content under the question: how to check, a figure, the display to look for. */
  children?: ReactNode;
  answers: QuestionAnswer[];
  /** The answer currently chosen (aria-pressed). */
  value?: string;
  onAnswer: (value: string) => void;
  /** The "Not sure / can't check" answer. Pass false only when the question cannot be unsure. */
  notSure?: NotSureOption | false;
  /** Answers so far (breadcrumb); tap one to change it. */
  trail?: AnswerTrailItem[];
  onEditTrail?: (index: number) => void;
  /** Lay the answers out in one column (default: two-up when there are 2 or 4 answers on wide screens). */
  columns?: 1 | 2;
  /** Back / skip controls etc. under the answers. */
  footer?: ReactNode;
  /** Move keyboard focus to the question when `id` changes (default true). */
  autoFocus?: boolean;
  className?: string;
}

/** Breadcrumb of answers so far; each crumb is a button that goes back to that question. */
export function AnswerTrail({ items, onEdit, label = 'Your answers so far' }: { items: AnswerTrailItem[]; onEdit?: (index: number) => void; label?: string }) {
  if (!items.length) return null;
  return (
    <nav aria-label={label} className={s.trailNav}>
      <ol className={s.trail}>
        {items.map((it, i) => (
          <li key={i} className={s.crumb}>
            {onEdit ? (
              <button type="button" className={s.crumbBtn} onClick={() => onEdit(i)} title="Change this answer">
                <span className={s.crumbQ}>{it.question}</span>
                <span className={s.crumbA}>{it.answer}</span>
                <Pencil size={12} aria-hidden="true" className={s.crumbEdit} />
                <span className="visually-hidden">(change this answer)</span>
              </button>
            ) : (
              <span className={s.crumbBtn}>
                <span className={s.crumbQ}>{it.question}</span>
                <span className={s.crumbA}>{it.answer}</span>
              </span>
            )}
          </li>
        ))}
      </ol>
    </nav>
  );
}

export function QuestionCard({
  id, question, why, stage, progress, children, answers, value, onAnswer, notSure = {}, trail, onEditTrail, columns, footer,
  autoFocus = true, className,
}: QuestionCardProps) {
  const headingId = useId();
  const h = useRef<HTMLHeadingElement>(null);
  const [helpOpen, setHelpOpen] = useState(false);
  const prevId = useRef(id);
  useEffect(() => {
    // only when the question changes (not on mount, and StrictMode's re-run is a no-op)
    if (prevId.current === id) return;
    prevId.current = id;
    setHelpOpen(false);
    if (autoFocus) h.current?.focus({ preventScroll: false });
  }, [id, autoFocus]);

  const unsureValue = notSure ? (notSure.value ?? 'unsure') : 'unsure';
  const two = columns ? columns === 2 : answers.length % 2 === 0 && answers.length <= 4;
  const stageText = stage ? (STAGE_LABEL[stage as QuestionStage] ?? stage) : undefined;

  return (
    <section className={cx(s.card, className)} aria-labelledby={headingId}>
      {trail && trail.length > 0 && <AnswerTrail items={trail} onEdit={onEditTrail} />}
      {(progress || stageText) && (
        <div className={s.meta}>
          {progress && <span className={s.progress}>{progress}</span>}
          {stageText && <span className={cx(s.stage, stage && s[`stage-${stage}`])}>{stageText}</span>}
        </div>
      )}
      <h2 id={headingId} ref={h} tabIndex={-1} className={s.question}>
        {question}
      </h2>
      {why && (
        <p className={s.why}>
          <span className={s.whyLabel}>Why we ask</span> {why}
        </p>
      )}
      {children && <div className={s.details}>{children}</div>}
      <div className={cx(s.answers, two && s.two)} role="group" aria-labelledby={headingId}>
        {answers.map((a) => (
          <button
            key={a.value}
            type="button"
            className={cx(s.answer, value === a.value && s.selected)}
            aria-pressed={value === a.value}
            disabled={a.disabled}
            onClick={() => onAnswer(a.value)}
          >
            <span className={cx(s.answerLabel, a.mono && 'mono')}>{a.label}</span>
            {a.hint && <span className={s.answerHint}>{a.hint}</span>}
          </button>
        ))}
        {notSure && (
          <button
            type="button"
            className={cx(s.answer, s.unsure, (value === unsureValue || helpOpen) && s.selected)}
            aria-pressed={value === unsureValue}
            aria-expanded={notSure.help ? helpOpen : undefined}
            onClick={() => (notSure.help ? setHelpOpen((o) => !o) : onAnswer(unsureValue))}
          >
            <span className={s.answerLabel}>
              <CircleHelp size={16} aria-hidden="true" /> {notSure.label ?? "I'm not sure"}
            </span>
            <span className={s.answerHint}>{notSure.hint ?? (notSure.help ? 'Show me how to find out' : "We'll take a simpler route")}</span>
          </button>
        )}
      </div>
      {notSure && notSure.help && helpOpen && (
        <div className={s.help} role="region" aria-label="How to find out">
          {notSure.help}
          <div>
            <Button variant="secondary" iconRight={<ArrowRight />} onClick={() => onAnswer(unsureValue)}>
              {notSure.continueLabel ?? "Continue anyway, I still can't tell"}
            </Button>
          </div>
        </div>
      )}
      {footer && <div className={s.footer}>{footer}</div>}
    </section>
  );
}
