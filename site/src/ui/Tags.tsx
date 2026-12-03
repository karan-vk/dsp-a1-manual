import { Link } from 'react-router';
import { useMarket } from '../lib/settings.ts';
import { MARKETS } from '../lib/markets.ts';
import { cx } from '../lib/utils.ts';
import s from './Tags.module.css';

export interface BoardTagProps {
  /** Board name as printed, e.g. "MAIN (1)". */
  board: string;
  /** Link to the circuit-boards section (default true). */
  link?: boolean;
  className?: string;
}

/** Mono pill naming a printed circuit board. */
export function BoardTag({ board, link = true, className }: BoardTagProps) {
  const cls = cx(s.tag, s.board, className);
  if (!link) return <span className={cls}>{board}</span>;
  return (
    <Link to={`/boards?board=${encodeURIComponent(board)}`} className={cls} aria-label={`Board ${board}`}>
      {board}
    </Link>
  );
}

export interface MarketTagProps {
  /** Market codes this item applies to (empty / missing = all markets). */
  codes?: readonly string[] | null;
  /** Show "all" when there is no restriction (default false: render nothing). */
  showAll?: boolean;
  className?: string;
}

/** Market restriction pills; the user's own market ("My unit") is highlighted, others dimmed when a unit is chosen. */
export function MarketTag({ codes, showAll, className }: MarketTagProps) {
  const mine = useMarket();
  if (!codes || codes.length === 0) return showAll ? <span className={cx(s.tag, s.market, className)}>all</span> : null;
  const applies = !mine || codes.includes(mine);
  const names = codes.map((c) => MARKETS.find((m) => m.code === c)?.short ?? c).join(', ');
  return (
    <span className={cx(s.group, !applies && s.dim, className)} title={`Markets: ${names}${mine ? (applies ? ' (includes your unit)' : ' (not your unit)') : ''}`}>
      {codes.map((c) => (
        <span key={c} className={cx(s.tag, s.market, c === mine && s.mine)}>
          {c}
        </span>
      ))}
    </span>
  );
}
