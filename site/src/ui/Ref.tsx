import { useState, type ReactNode } from 'react';
import { Link } from 'react-router';
import { CircuitBoard, Cpu, Package, ScanSearch, Workflow } from 'lucide-react';
import { openInspector } from '../lib/inspector.ts';
import { links } from '../lib/links.ts';
import { boardKey, normRef, refKind, REF_KIND_NAMES, useDesignator } from '../lib/refs.ts';
import { cx } from '../lib/utils.ts';
import type { RefEntry } from '../lib/types.ts';
import { Popover } from './Popover.tsx';
import { MarketTag } from './Tags.tsx';
import s from './Ref.module.css';

export interface RefProps {
  /** Designator, e.g. "R333". Or pass it as children. */
  designator?: string;
  /** Board (printed name or key). Strongly recommended: designators repeat across boards. */
  board?: string | null;
  /** Show the board prefix ("MAIN · R333"). Default: when a board is given. */
  showBoard?: boolean;
  children?: ReactNode;
  className?: string;
}

/**
 * A reference designator that links to the part and shows a hover card (what it is, value, part number,
 * board) with "show on schematic / board / open in parts". Always board-scoped: `MAIN · R333`.
 *   <Ref designator="R333" board="MAIN (1)" />     <Ref board="FUNCTION">IC1</Ref>
 */
export function Ref({ designator, board, showBoard, children, className }: RefProps) {
  const raw = designator ?? (typeof children === 'string' ? children : '');
  const ref = normRef(raw);
  const key = boardKey(board);
  const [armed, setArmed] = useState(false);
  const { entry, candidates, loading } = useDesignator(ref, board, armed);
  const label = (
    <>
      {(showBoard ?? Boolean(key)) && key && <span className={s.board}>{key} · </span>}
      <span>{typeof children === 'string' || children == null ? ref : children}</span>
    </>
  );
  return (
    <Popover
      openOn="hover"
      placement="bottom-start"
      width={340}
      label={`${key ? `${key} ` : ''}${ref}`}
      onOpenChange={(o) => o && setArmed(true)}
      trigger={(p) => (
        <button
          {...p}
          ref={p.ref as React.Ref<HTMLButtonElement>}
          type="button"
          className={cx(s.ref, className)}
          onPointerEnter={(e) => {
            setArmed(true);
            p.onPointerEnter?.(e);
          }}
          onFocus={() => setArmed(true)}
        >
          {label}
        </button>
      )}
    >
      <RefCard ref_={ref} board={key} entry={entry} candidates={candidates} loading={loading} />
    </Popover>
  );
}

function RefCard({ ref_, board, entry, candidates, loading }: { ref_: string; board: string; entry?: RefEntry; candidates: RefEntry[]; loading: boolean }) {
  const kind = refKind(ref_);
  const kindName = REF_KIND_NAMES[kind] ?? 'Component';
  if (loading) return <div className={s.card}><span className="label">Loading…</span></div>;
  if (!entry && candidates.length > 1) {
    return (
      <div className={s.card}>
        <span className="label">{kindName}</span>
        <strong className={s.title}>{ref_} is on {candidates.length} boards</strong>
        <ul className={s.cands}>
          {candidates.map((c) => (
            <li key={c.board}>
              <Link to={links.part(c.board, c.ref)} className={s.action}>
                {c.board} · {c.ref}
                {c.parts?.[0]?.desc && <span className={s.dim}>: {c.parts[0].type} {c.parts[0].desc}</span>}
              </Link>
            </li>
          ))}
        </ul>
      </div>
    );
  }
  const part = entry?.parts?.[0];
  return (
    <div className={s.card}>
      <span className="label">{kindName}{board ? ` · ${board} board` : ''}</span>
      <strong className={s.title}>
        <span className="mono">{board ? `${board} · ` : ''}{ref_}</span>
      </strong>
      {entry?.role && <p className={s.role}>{entry.role}</p>}
      {part ? (
        <dl className={s.kv}>
          {part.type && (<><dt>Type</dt><dd className="mono">{part.type}</dd></>)}
          {part.desc && (<><dt>Value</dt><dd className="mono">{part.desc}</dd></>)}
          <dt>Part no.</dt>
          <dd className="mono">{part.partNo}</dd>
          {part.markets && part.markets.length > 0 && (<><dt>Markets</dt><dd><MarketTag codes={part.markets} /></dd></>)}
          {entry && entry.parts && entry.parts.length > 1 && (<><dt>Variants</dt><dd>{entry.parts.length} rows (market variants)</dd></>)}
        </dl>
      ) : (
        <p className={s.role}>{entry ? 'No parts-list row for this designator yet.' : 'Not in the designator index yet. The parts list is still being extracted.'}</p>
      )}
      <div className={s.actions}>
        <button type="button" className={s.action} onClick={() => openInspector(ref_, board)}>
          <ScanSearch aria-hidden="true" /> Inspect component
        </button>
        {entry?.sch?.[0] && (
          <Link className={s.action} to={links.schematic(entry.sch[0].pdfPage, { ref: ref_, board })}>
            <Workflow aria-hidden="true" /> Show on schematic
          </Link>
        )}
        {entry?.pcb?.[0] && (
          <Link className={s.action} to={links.board(entry.pcb[0].pdfPage, { ref: ref_, board })}>
            <CircuitBoard aria-hidden="true" /> Show on board
          </Link>
        )}
        {entry?.ic && (
          <Link className={s.action} to={links.ic(entry.ic)}>
            <Cpu aria-hidden="true" /> IC pinout
          </Link>
        )}
        <Link className={s.action} to={links.part(board || undefined, ref_)}>
          <Package aria-hidden="true" /> Open in parts
        </Link>
      </div>
    </div>
  );
}
