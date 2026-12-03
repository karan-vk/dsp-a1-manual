import { Link } from 'react-router';
import { AlertTriangle } from 'lucide-react';
import { Popover, SourceChip } from '../../ui/index.ts';
import type { Confidence, Src } from '../../lib/types.ts';
import { cx } from '../../lib/utils.ts';
import { ACTION_FLAGS } from './model.ts';
import { useRemote } from './useRemote.tsx';
import s from './bits.module.css';

/** Small "check" marker for a place where the printed manual disagrees with itself. The printed value is kept. */
export function Flag({ id, className }: { id: string; className?: string }) {
  const { model } = useRemote();
  const d = model.discrepancies.get(id);
  if (!d) return null;
  return (
    <Popover
      label="Source discrepancy"
      width={340}
      trigger={(p) => (
        <button {...p} ref={p.ref as React.Ref<HTMLButtonElement>} type="button" className={cx(s.flag, className)} aria-label="Check: the manual is inconsistent here. Show why.">
          <AlertTriangle aria-hidden="true" /> check
        </button>
      )}
    >
      <div className={s.flagPanel}>
        <span className="label">Check: the printed manual disagrees with itself</span>
        <p>{d.text}</p>
        <p className={s.keep}>The site keeps the printed value and shows this marker next to it.</p>
        <SourceChip of={d} what="source discrepancy" />
      </div>
    </Popover>
  );
}

/** Sentence-level derived chip: our own reading, with the basis and the page it rests on. */
export function Derived({ page, basis, confidence = 'high', what }: { page: number | Src; basis: string; confidence?: Confidence; what?: string }) {
  const src = typeof page === 'number' ? { pdfPage: page } : page;
  return <SourceChip kind="derived" src={src} basis={basis} confidence={confidence} what={what} />;
}

/** The printed action letter (A, BS, CS …) as a mono tag. */
export function ActionTag({ code, active, className }: { code: string | undefined | null; active?: boolean; className?: string }) {
  const c = code ?? '-';
  const f = ACTION_FLAGS[c];
  return (
    <span className={cx(s.action, c === '-' && s.none, active && s.active, className)} title={f?.short}>
      {c}
    </span>
  );
}

/** A component of the remote's own circuit (R1, Q1, IC1 …). Not board-scoped: it links to the remote's circuit view. */
export function Part({ r, children }: { r: string; children?: React.ReactNode }) {
  const { href } = useRemote();
  return (
    <Link className={s.part} to={href({ tab: 'circuit', part: r })}>
      {children ?? r}
    </Link>
  );
}

/** A key of the remote as an inline link into the key explorer. */
export function KeyLink({ no, children }: { no: number; children?: React.ReactNode }) {
  const { href, model } = useRemote();
  const k = model.byNo.get(no);
  return (
    <Link className={s.keylink} to={href({ tab: 'keys', key: no })} title={k ? `Key ${no} · ${k.def.name}` : undefined}>
      {children ?? `key ${no}`}
    </Link>
  );
}

export function Lamp({ id, on }: { id: string; on?: boolean }) {
  return (
    <span className={cx(s.lamp, on && s.on)}>
      <span className={s.dot} aria-hidden="true" />
      {id}
    </span>
  );
}
