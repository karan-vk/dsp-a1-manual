/*
 * Guided repair journey widgets (spec §12, DESIGN.md §10 "Repair journey").
 *
 *   <JourneySteps>
 *     <JourneyStep n={1} title="Unplug it and wait" status={j.status('unplug')} hazard={…}
 *       figures={[<Figure page={6} … />]} tips={[{ text: 'The volume knob pulls straight off.', video: { url, t: '1:50' } }]}
 *       source={<SourceChip src={{ pdfPage: 6 }} />}
 *       onDone={() => j.complete('unplug')} onStuck={() => j.stuck('unplug')} onToggle={(v) => j.setDone('unplug', v)}
 *       onOpen={() => j.setCurrent('unplug')} stuckHelp={<p>…</p>}>
 *       Pull the mains plug before any screw comes out…
 *     </JourneyStep>
 *   </JourneySteps>
 *
 * Done steps collapse to one line with a check; the current step is expanded with its figures, tips and the
 * two actions ("Done, next step" / "I am stuck"); later steps show their title and a one-line summary.
 */
import { useEffect, useId, useState, type ReactNode } from 'react';
import { Check, ChevronDown, ExternalLink, LifeBuoy, Play } from 'lucide-react';
import { cx, usePrinting } from '../lib/utils.ts';
import { Button } from './Button.tsx';
import { Callout } from './Callout.tsx';
import s from './JourneyStep.module.css';

/** Parse "1:50", "01:02:03", "110", "110s" or a number of seconds. */
export function parseTimestamp(t: number | string | undefined): number | undefined {
  if (t == null) return undefined;
  if (typeof t === 'number') return Number.isFinite(t) ? Math.max(0, Math.round(t)) : undefined;
  const v = t.trim().replace(/s$/, '');
  if (/^\d+$/.test(v)) return Number(v);
  const parts = v.split(':').map(Number);
  if (parts.some((n) => !Number.isFinite(n))) return undefined;
  return parts.reduce((a, n) => a * 60 + n, 0);
}

export function formatTimestamp(sec: number): string {
  const h = Math.floor(sec / 3600);
  const m = Math.floor((sec % 3600) / 60);
  const ss = String(sec % 60).padStart(2, '0');
  return h ? `${h}:${String(m).padStart(2, '0')}:${ss}` : `${m}:${ss}`;
}

/** The video URL with the start time applied (YouTube `t=`; other hosts a `#t=` media fragment). */
export function videoAt(url: string, t?: number | string): string {
  const sec = parseTimestamp(t);
  if (sec == null) return url;
  try {
    const u = new URL(url);
    if (/(^|\.)youtube\.com$|(^|\.)youtu\.be$/.test(u.hostname)) {
      u.searchParams.set('t', `${sec}s`);
      return u.toString();
    }
    if (/(^|\.)vimeo\.com$/.test(u.hostname)) {
      u.hash = `t=${sec}s`;
      return u.toString();
    }
    u.hash = `t=${sec}`;
    return u.toString();
  } catch {
    return url;
  }
}

export interface VideoChipProps {
  url: string;
  /** Start time: seconds or "m:ss". */
  t?: number | string;
  /** Leading word (default "video"). */
  label?: string;
  /** Accessible description, e.g. the video's title. */
  title?: string;
}

/** External chip that deep-links a video at a timestamp: `video 1:50 ↗`. Opens in a new tab. */
export function VideoChip({ url, t, label = 'video', title }: VideoChipProps) {
  const sec = parseTimestamp(t);
  const time = sec != null ? formatTimestamp(sec) : undefined;
  return (
    <a
      className={s.video}
      href={videoAt(url, t)}
      target="_blank"
      rel="noreferrer noopener"
      aria-label={`${title ?? 'Video'}${time ? ` at ${time}` : ''} (external, opens in a new tab)`}
    >
      <Play size={11} aria-hidden="true" />
      <span>{label}</span>
      {time && <span className={s.videoTime}>{time}</span>}
      <ExternalLink size={11} aria-hidden="true" />
    </a>
  );
}

export interface JourneyTip {
  id?: string;
  text: ReactNode;
  /** Deep link to a video timestamp (rendered as a VideoChip). */
  video?: VideoChipProps;
  /** Any trailing chip, e.g. <SourceChip of={tip} />. */
  source?: ReactNode;
}

export type JourneyStepStatus = 'todo' | 'current' | 'done';

export interface JourneyStepProps {
  /** Step number shown in the circle. */
  n: number;
  /** DOM id (anchor). Defaults to `step-<n>`. */
  id?: string;
  title: ReactNode;
  /** One line under the title when the step is not expanded (todo), e.g. what you will do. */
  summary?: ReactNode;
  /** Shown instead of the body once done (collapsed line), e.g. "You ran DIAG menu 6 and saw the flicker." */
  doneNote?: ReactNode;
  status?: JourneyStepStatus;
  /** Force expanded / collapsed (default: expanded only when current). */
  expanded?: boolean;
  /** Safety text: shown in a warn callout BEFORE the instructions. */
  hazard?: ReactNode;
  /** Instructions (reading body). */
  children?: ReactNode;
  /** Figures (e.g. <Figure>s), laid out two-up on wide screens. */
  figures?: ReactNode[];
  /** Practical tips the factory manual omits, each optionally with a video timestamp. */
  tips?: JourneyTip[];
  /** Trailing source chip(s) on the action row (e.g. <SourceChip src={{ pdfPage: 6 }} />). */
  source?: ReactNode;
  /** Extra actions on the action row. */
  actions?: ReactNode;
  /** "Done, next step". Shown on the current (expanded) step. */
  onDone?: () => void;
  /** "I am stuck". The step then shows `stuckHelp` (if given). */
  onStuck?: () => void;
  /** Toggle done from the number circle (done ⇄ not done). Omit to make the circle static. */
  onToggle?: (done: boolean) => void;
  /** Called when the reader opens a collapsed step (e.g. to make it the current step). */
  onOpen?: () => void;
  /** Help shown after "I am stuck": what usually goes wrong, a simpler route, who to ask. */
  stuckHelp?: ReactNode;
  doneLabel?: string;
  stuckLabel?: string;
  /** The last step: the primary action reads "Done, finish" by default. */
  last?: boolean;
  className?: string;
}

/** One step of a guided repair (render inside <JourneySteps>). */
export function JourneyStep({
  n, id, title, summary, doneNote, status = 'todo', expanded, hazard, children, figures, tips, source, actions,
  onDone, onStuck, onToggle, onOpen, stuckHelp, doneLabel, stuckLabel = 'I am stuck', last, className,
}: JourneyStepProps) {
  const [peek, setPeek] = useState(false);
  const [showStuck, setShowStuck] = useState(false);
  const bodyId = useId();
  const printing = usePrinting();
  useEffect(() => {
    if (status === 'current') setPeek(false);
    if (status !== 'current') setShowStuck(false);
  }, [status]);
  const open = printing || (expanded ?? (status === 'current' || peek));
  const done = status === 'done';
  const toggleOpen = () => {
    if (!open) onOpen?.();
    setPeek((p) => !p);
  };

  const circle = (
    <span className={s.circleInner}>{done ? <Check size={16} aria-hidden="true" /> : <span className={s.num}>{n}</span>}</span>
  );

  return (
    <li id={id ?? `step-${n}`} className={cx(s.step, s[status], open && s.open, className)} aria-current={status === 'current' ? 'step' : undefined}>
      {onToggle ? (
        <button
          type="button"
          className={s.circle}
          role="checkbox"
          aria-checked={done}
          aria-label={`Step ${n}: ${done ? 'done, mark as not done' : 'mark as done'}`}
          onClick={() => onToggle(!done)}
        >
          {circle}
        </button>
      ) : (
        <span className={s.circle} aria-hidden="true">{circle}</span>
      )}
      <div className={s.main}>
        <div className={s.head}>
          <h3 className={s.title}>
            <button type="button" className={s.titleBtn} aria-expanded={open} aria-controls={bodyId} onClick={toggleOpen}>
              <span className="visually-hidden">Step {n}{done ? ', done' : status === 'current' ? ', current step' : ''}: </span>
              {title}
            </button>
          </h3>
          {status !== 'current' && expanded == null && (
            <ChevronDown size={16} aria-hidden="true" className={cx(s.chev, open && s.chevOpen)} />
          )}
        </div>
        {!open && (done ? doneNote : summary) && <p className={s.summary}>{done ? doneNote : summary}</p>}
        <div id={bodyId} hidden={!open} className={s.body}>
          {open && (
            <>
              {hazard && <Callout tone="warn">{hazard}</Callout>}
              {children && <div className={s.text}>{children}</div>}
              {figures && figures.length > 0 && <div className={cx(s.figures, figures.length === 1 && s.figuresOne)}>{figures}</div>}
              {tips && tips.length > 0 && (
                <ul className={s.tips} aria-label="Tips">
                  {tips.map((t, i) => (
                    <li key={t.id ?? i} className={s.tip}>
                      <span className={s.tipMark} aria-hidden="true">›</span>
                      <span className={s.tipText}>{t.text}</span>
                      {(t.video || t.source) && (
                        <span className={s.tipChips}>
                          {t.video && <VideoChip {...t.video} />}
                          {t.source}
                        </span>
                      )}
                    </li>
                  ))}
                </ul>
              )}
              {(onDone || onStuck || source || actions) && (
                <div className={s.actions} data-print="hide">
                  {onDone && !done && (
                    <Button variant="primary" onClick={onDone}>
                      {doneLabel ?? (last ? 'Done, finish' : 'Done, next step')}
                    </Button>
                  )}
                  {onStuck && !done && (
                    <Button
                      variant="secondary"
                      icon={<LifeBuoy />}
                      aria-expanded={stuckHelp ? showStuck : undefined}
                      onClick={() => {
                        onStuck();
                        setShowStuck(true);
                      }}
                    >
                      {stuckLabel}
                    </Button>
                  )}
                  {actions}
                  {source && <span className={s.source}>{source}</span>}
                </div>
              )}
              {showStuck && stuckHelp && (
                <div className={s.stuck} role="region" aria-label="Help with this step">
                  {stuckHelp}
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </li>
  );
}

/** Ordered list wrapper for JourneyStep (draws the connecting rail). */
export function JourneySteps({ children, className, label = 'Steps' }: { children: ReactNode; className?: string; label?: string }) {
  return (
    <ol className={cx(s.list, className)} aria-label={label}>
      {children}
    </ol>
  );
}
