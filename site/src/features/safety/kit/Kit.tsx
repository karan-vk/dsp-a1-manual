/*
 * Shared building blocks of the Procedures area (Safety first · Disassembly · Adjustments), modelled on
 * the Journey artboard: summary strip, safety callout, numbered steps with check-off, tips with source
 * chips, "I am stuck" branches and a "you will need" rail. Used by the three procedure features, which
 * are owned together (see NOTES.md, ## safety).
 */
import { useEffect, useRef, useState, type ReactNode } from 'react';
import { Link, useLocation } from 'react-router';
import { Check, ChevronDown, Printer, RotateCcw, TriangleAlert } from 'lucide-react';
import { links } from '../../../lib/links.ts';
import { useSettings } from '../../../lib/settings.ts';
import type { Confidence, Src, SrcKind } from '../../../lib/types.ts';
import { cx } from '../../../lib/utils.ts';
import { Button, Callout, SourceChip } from '../../../ui/index.ts';
import s from './Kit.module.css';

// ---------------------------------------------------------------- area navigation

const AREA = [
  { to: '/safety', label: 'Safety first', hint: 'Read before the cover comes off' },
  { to: '/disassembly', label: 'Disassembly', hint: 'Covers, panels and boards' },
  { to: '/adjustments', label: 'Adjustments', hint: 'Idling current, 7 channels' },
] as const;

/** The three procedure pages as one strip, current one highlighted. */
export function ProcNav() {
  const { pathname } = useLocation();
  return (
    <nav aria-label="Procedures" className={s.procNav} data-print="hide">
      {AREA.map((a, i) => {
        const cur = pathname === a.to;
        return (
          <Link key={a.to} to={a.to} className={cx(s.procItem, cur && s.procCur)} aria-current={cur ? 'page' : undefined}>
            <span className={s.procNum} aria-hidden="true">{i + 1}</span>
            <span className={s.procText}>
              <span className={s.procLabel}>{a.label}</span>
              <span className={s.procHint}>{a.hint}</span>
            </span>
          </Link>
        );
      })}
    </nav>
  );
}

// ---------------------------------------------------------------- summary strip

export interface SummaryItem {
  label: string;
  value: ReactNode;
  mono?: boolean;
  tone?: 'signal' | 'danger' | 'accent';
  chip?: ReactNode;
}

export function SummaryStrip({ items, label }: { items: SummaryItem[]; label: string }) {
  return (
    <dl className={s.summary} aria-label={label}>
      {items.map((it) => (
        <div key={it.label} className={s.sumCell}>
          <dt className="label">{it.label}</dt>
          <dd className={cx(s.sumVal, it.mono && 'mono', it.tone && s[`t_${it.tone}`])}>
            {it.value}
            {it.chip && <> {it.chip}</>}
          </dd>
        </div>
      ))}
    </dl>
  );
}

// ---------------------------------------------------------------- safety

/** The standard "unplug and discharge" danger callout that opens every procedure. */
export function SafetyFirst({ children, title = 'Unplug it, then make it safe.' }: { children?: ReactNode; title?: ReactNode }) {
  return (
    <Callout
      tone="danger"
      title={title}
      actions={
        <Button to={links.safety()} variant="secondary" size="sm">
          Safety guide
        </Button>
      }
    >
      {children ?? (
        <>
          The front button is only standby. Pull the mains plug before any screw comes out, then check the big
          power-supply capacitors with a meter before you touch a board.
        </>
      )}
    </Callout>
  );
}

// ---------------------------------------------------------------- tips + external video chips

export const VIDEO_URL = 'https://www.youtube.com/watch?v=i4gIRO4OwXs';
export const fmtT = (t: number) => `${Math.floor(t / 60)}:${String(Math.round(t % 60)).padStart(2, '0')}`;
export const videoAt = (t: number) => `${VIDEO_URL}&t=${Math.round(t)}s`;

/** Dotted external chip that deep-links the repair video at a timestamp. */
export function VideoChip({ t, quote }: { t: number; quote?: string }) {
  return (
    <SourceChip
      kind="external"
      url={videoAt(t)}
      sourceTitle={`Repair video “Servicing a Yamaha DSP-A1”, at ${fmtT(t)}`}
      quote={quote}
      basis="First-hand repair video by one owner (single source). The service manual does not say this."
      confidence="medium"
    >
      video {fmtT(t)} ↗
    </SourceChip>
  );
}

export interface TipDef {
  id: string;
  text: ReactNode;
  /** Video timestamp → external chip. */
  t?: number;
  kind?: SrcKind;
  basis?: string;
  confidence?: Confidence;
  src?: Src;
}

export function TipList({ tips, label = 'Tips the manual leaves out' }: { tips: TipDef[]; label?: string }) {
  if (!tips.length) return null;
  return (
    <div className={s.tips}>
      <span className="label">{label}</span>
      <ul className={s.tipList}>
        {tips.map((tp) => (
          <li key={tp.id}>
            <span aria-hidden="true" className={s.tipMark}>›</span>
            <span>
              {tp.text}{' '}
              {tp.t != null ? (
                <VideoChip t={tp.t} />
              ) : tp.kind || tp.src ? (
                <SourceChip kind={tp.kind} src={tp.src} basis={tp.basis} confidence={tp.confidence} />
              ) : null}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}

// ---------------------------------------------------------------- guided steps

export interface StuckDef {
  id: string;
  title: ReactNode;
  body: ReactNode;
}

export interface GuideStep {
  id: string;
  title: ReactNode;
  /** One line shown while the step is collapsed. */
  summary?: ReactNode;
  /** Danger/warn callout shown first, before the action. */
  hazard?: ReactNode;
  body?: ReactNode;
  tips?: TipDef[];
  stuck?: StuckDef[];
  /** Source chip(s) at the end of the action row. */
  source?: ReactNode;
  /** id attribute on the list item (deep-link target, e.g. "procedure-3"). */
  anchor?: string;
}

/**
 * Journey-style numbered procedure: the current step is expanded with "Done, next step" and
 * "I am stuck"; done steps collapse with a tick; check-off is persisted in settings.checks[id].
 * Every body stays in the DOM (hidden on screen when collapsed) so the whole procedure prints.
 */
export function GuideSteps({ id, steps, label, openId }: { id: string; steps: GuideStep[]; label: string; /** Force a step open (e.g. from the URL hash). */ openId?: string | null }) {
  const checks = useSettings((st) => st.checks[id]);
  const toggle = useSettings((st) => st.toggleCheck);
  const reset = useSettings((st) => st.resetChecks);
  const firstOpen = steps.find((st) => !checks?.[st.id])?.id ?? null;
  const [open, setOpen] = useState<string | null>(openId ?? firstOpen);
  useEffect(() => {
    if (openId) setOpen(openId);
  }, [openId]);
  const [stuck, setStuck] = useState<string | null>(null);
  const refs = useRef<Record<string, HTMLLIElement | null>>({});
  const done = steps.filter((st) => checks?.[st.id]).length;

  const advance = (i: number) => {
    const cur = steps[i]!;
    toggle(id, cur.id, true);
    const next = steps.slice(i + 1).find((st) => !checks?.[st.id]) ?? steps.slice(0, i).find((st) => !checks?.[st.id]);
    setOpen(next?.id ?? null);
    setStuck(null);
    if (next) requestAnimationFrame(() => refs.current[next.id]?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }));
  };

  return (
    <div className={s.guide}>
      <div className={s.guideBar} data-print="hide">
        <div className={s.progress} aria-hidden="true">
          <span style={{ width: `${steps.length ? (done / steps.length) * 100 : 0}%` }} />
        </div>
        <span className={s.count} aria-live="polite">
          {done} of {steps.length} done
        </span>
        <Button size="sm" variant="ghost" icon={<RotateCcw />} onClick={() => { reset(id); setOpen(steps[0]?.id ?? null); }} disabled={done === 0}>
          Reset
        </Button>
        <Button size="sm" variant="ghost" icon={<Printer />} onClick={() => window.print()}>
          Print
        </Button>
      </div>
      <ol className={s.steps} aria-label={label}>
        {steps.map((st, i) => {
          const isDone = Boolean(checks?.[st.id]);
          const isOpen = open === st.id;
          const n = i + 1;
          const bodyId = `${id}-${st.id}-body`;
          return (
            <li
              key={st.id}
              id={st.anchor}
              ref={(el) => { refs.current[st.id] = el; }}
              className={cx(s.step, isOpen && s.stepOpen, isDone && s.stepDone)}
            >
              <button
                type="button"
                className={s.badge}
                role="checkbox"
                aria-checked={isDone}
                aria-label={`Step ${n}: mark as ${isDone ? 'not done' : 'done'}`}
                onClick={() => toggle(id, st.id)}
              >
                {isDone ? <Check aria-hidden="true" /> : <span>{n}</span>}
              </button>
              <div className={s.stepMain}>
                <button type="button" className={s.stepHead} aria-expanded={isOpen} aria-controls={bodyId} onClick={() => setOpen(isOpen ? null : st.id)}>
                  <span className={s.stepTitle}>{st.title}</span>
                  {isDone && <span className={s.doneTag}>done</span>}
                  <ChevronDown aria-hidden="true" className={s.chev} />
                </button>
                {!isOpen && st.summary && <p className={s.stepSummary}>{st.summary}</p>}
                <div id={bodyId} className={cx(s.stepBody, !isOpen && s.collapsed)}>
                  {st.hazard}
                  {st.body}
                  {st.tips && <TipList tips={st.tips} />}
                  {stuck === st.id && st.stuck && st.stuck.length > 0 && (
                    <div className={s.stuck}>
                      <span className="label">If you are stuck</span>
                      {st.stuck.map((b) => (
                        <div key={b.id} className={s.stuckItem}>
                          <strong>{b.title}</strong>
                          <div>{b.body}</div>
                        </div>
                      ))}
                    </div>
                  )}
                  <div className={s.stepActions} data-print="hide">
                    {isDone ? (
                      <Button variant="secondary" onClick={() => toggle(id, st.id, false)}>
                        Mark not done
                      </Button>
                    ) : (
                      <Button variant="primary" size="lg" onClick={() => advance(i)}>
                        Done, next step
                      </Button>
                    )}
                    {st.stuck && st.stuck.length > 0 && (
                      <Button variant="secondary" size="lg" pressed={stuck === st.id} onClick={() => setStuck(stuck === st.id ? null : st.id)}>
                        I am stuck
                      </Button>
                    )}
                    {st.source && <span className={s.stepSource}>{st.source}</span>}
                  </div>
                </div>
              </div>
            </li>
          );
        })}
      </ol>
      {done === steps.length && steps.length > 0 && (
        <p className={s.allDone} role="status">
          <Check aria-hidden="true" /> All {steps.length} steps done.
        </p>
      )}
    </div>
  );
}

// ---------------------------------------------------------------- rail

export function RailCard({ title, children, id }: { title: ReactNode; children: ReactNode; id?: string }) {
  return (
    <section className={s.railCard} aria-labelledby={id ? `${id}-h` : undefined}>
      <h2 id={id ? `${id}-h` : undefined} className={s.railTitle}>{title}</h2>
      {children}
    </section>
  );
}

export interface NeedItem {
  id: string;
  label: ReactNode;
  chip?: ReactNode;
}

/** "You will need" checklist, persisted like the steps. */
export function NeedList({ id, items }: { id: string; items: NeedItem[] }) {
  const checks = useSettings((st) => st.checks[id]);
  const toggle = useSettings((st) => st.toggleCheck);
  return (
    <ul className={s.need}>
      {items.map((it) => {
        const on = Boolean(checks?.[it.id]);
        const cid = `${id}-${it.id}`;
        return (
          <li key={it.id}>
            <input id={cid} type="checkbox" checked={on} onChange={() => toggle(id, it.id)} className={s.needBox} />
            <label htmlFor={cid} className={cx(s.needLabel, on && s.needOn)}>
              {it.label}
              {it.chip && <> {it.chip}</>}
            </label>
          </li>
        );
      })}
    </ul>
  );
}

/** Two-column page body: main column + sticky rail (stacks under 1000 px). */
export function Split({ main, rail }: { main: ReactNode; rail: ReactNode }) {
  return (
    <div className={s.split}>
      <div className={s.main}>{main}</div>
      <aside className={s.rail}>{rail}</aside>
    </div>
  );
}

/** Small "check" marker for uncertain / misprinted data, with the reason on hover/focus and in text for print. */
export function CheckMark({ reason, children = 'check' }: { reason: string; children?: ReactNode }) {
  return (
    <span className={s.checkMark} title={reason} tabIndex={0} aria-label={`Check: ${reason}`}>
      <TriangleAlert aria-hidden="true" />
      {children}
    </span>
  );
}

/** Jump links ("On this page"). */
export function OnThisPage({ items }: { items: { id: string; label: string }[] }) {
  const [hash, setHash] = useState('');
  useEffect(() => {
    const f = () => setHash(window.location.hash.slice(1));
    f();
    window.addEventListener('hashchange', f);
    return () => window.removeEventListener('hashchange', f);
  }, []);
  return (
    <ul className={s.toc}>
      {items.map((it) => (
        <li key={it.id}>
          <a href={`#${it.id}`} className={cx(s.tocLink, hash === it.id && s.tocCur)}>
            {it.label}
          </a>
        </li>
      ))}
    </ul>
  );
}

/** Scroll to the element named by location.hash once data has rendered. */
export function useHashScroll(ready: boolean) {
  const { hash } = useLocation();
  const done = useRef('');
  useEffect(() => {
    if (!ready || !hash || done.current === hash) return;
    const el = document.getElementById(decodeURIComponent(hash.slice(1)));
    if (el) {
      done.current = hash;
      requestAnimationFrame(() => el.scrollIntoView({ block: 'start' }));
    }
  }, [ready, hash]);
}

