import { useId, useState, type ReactNode } from 'react';
import { Check, ChevronDown, RotateCcw, Printer } from 'lucide-react';
import { useSettings } from '../lib/settings.ts';
import { cx, usePrinting } from '../lib/utils.ts';
import { Button } from './Button.tsx';
import s from './Steps.module.css';

export interface StepDef {
  /** Stable id within the list (persisted; do not use array indexes if the list can change). */
  id: string;
  title: ReactNode;
  /** Details: instructions, figures, Explain blocks. */
  body?: ReactNode;
  /** Trailing element on the title row (e.g. a SourceChip). */
  aside?: ReactNode;
  /** Mark a step as a hazard (danger outline). */
  hazard?: boolean;
}

export interface StepsProps {
  /** Persistence key for check-off progress, e.g. "disassembly-3" (stored in settings.checks). */
  id: string;
  steps: StepDef[];
  /** Hide the check boxes (plain numbered list). */
  checkable?: boolean;
  /** Show the progress bar + reset/print toolbar. */
  toolbar?: boolean;
  /** Number to start counting from. */
  start?: number;
  /** Dense rows instead of a card per step; each step's body sits behind a "Details" toggle (all expanded in print). */
  compact?: boolean;
  /**
   * Collapse the whole list behind one header that shows the title and "n of m done" (long checklists inside a
   * page). `true` uses "Steps" as the title. Closed by default unless `defaultOpen`; always open in print.
   */
  collapsible?: boolean | { title: ReactNode; defaultOpen?: boolean };
  className?: string;
}

/** Numbered procedure with per-step check-off persisted locally. Prints cleanly (check boxes become squares). */
export function Steps({ id, steps, checkable = true, toolbar = true, start = 1, compact = false, collapsible, className }: StepsProps) {
  const checks = useSettings((st) => st.checks[id]);
  const toggle = useSettings((st) => st.toggleCheck);
  const reset = useSettings((st) => st.resetChecks);
  const done = steps.filter((st) => checks?.[st.id]).length;
  const printing = usePrinting();
  const group = collapsible ? (collapsible === true ? { title: 'Steps' as ReactNode, defaultOpen: false } : collapsible) : null;
  const [groupOpen, setGroupOpen] = useState(Boolean(group?.defaultOpen));
  const [openSteps, setOpenSteps] = useState<Record<string, boolean>>({});
  const listId = useId();
  const showList = !group || groupOpen || printing;
  return (
    <div className={cx(s.wrap, compact && s.compact, className)}>
      {group && (
        <button type="button" className={s.groupHead} aria-expanded={groupOpen} aria-controls={listId} onClick={() => setGroupOpen((o) => !o)}>
          <ChevronDown size={16} aria-hidden="true" className={cx(s.groupChev, !groupOpen && s.groupChevClosed)} />
          <span className={s.groupTitle}>{group.title}</span>
          <span className={s.count}>
            {checkable ? `${done} of ${steps.length} done` : `${steps.length} steps`}
          </span>
        </button>
      )}
      {showList && checkable && toolbar && (
        <div className={s.toolbar} data-print="hide">
          <div className={s.progress} aria-hidden="true">
            <span style={{ width: `${steps.length ? (done / steps.length) * 100 : 0}%` }} />
          </div>
          <span className={s.count} aria-live="polite">
            {done} of {steps.length} done
          </span>
          <Button size="sm" variant="ghost" icon={<RotateCcw />} onClick={() => reset(id)} disabled={done === 0}>
            Reset
          </Button>
          <Button size="sm" variant="ghost" icon={<Printer />} onClick={() => window.print()}>
            Print
          </Button>
        </div>
      )}
      {showList && (
      <ol id={listId} className={s.list} start={start}>
        {steps.map((st, i) => {
          const isDone = Boolean(checks?.[st.id]);
          const n = start + i;
          const bodyOpen = !compact || printing || Boolean(openSteps[st.id]);
          return (
            <li key={st.id} className={cx(s.step, isDone && s.done, st.hazard && s.hazard)}>
              <div className={s.head}>
                {checkable ? (
                  <button
                    type="button"
                    className={s.check}
                    role="checkbox"
                    aria-checked={isDone}
                    aria-label={`Step ${n}: mark as ${isDone ? 'not done' : 'done'}`}
                    onClick={() => toggle(id, st.id)}
                  >
                    {isDone ? <Check aria-hidden="true" /> : <span className={s.num}>{n}</span>}
                  </button>
                ) : (
                  <span className={s.check} aria-hidden="true"><span className={s.num}>{n}</span></span>
                )}
                <div className={s.title}>{st.title}</div>
                {st.aside && <div className={s.aside}>{st.aside}</div>}
                {compact && st.body && (
                  <button
                    type="button"
                    className={s.details}
                    aria-expanded={bodyOpen}
                    onClick={() => setOpenSteps((o) => ({ ...o, [st.id]: !o[st.id] }))}
                    data-print="hide"
                  >
                    <span className="visually-hidden">Step {n} </span>Details
                    <ChevronDown size={14} aria-hidden="true" className={cx(s.groupChev, !bodyOpen && s.groupChevClosed)} />
                  </button>
                )}
              </div>
              {st.body && bodyOpen && <div className={s.body}>{st.body}</div>}
            </li>
          );
        })}
      </ol>
      )}
    </div>
  );
}
