import { Link } from 'react-router';
import type { InspectorSectionProps } from '../../app/types.ts';
import { links } from '../../lib/links.ts';
import { boardKey } from '../../lib/refs.ts';
import { pageComps, useBoardsModel } from './model.ts';
import s from './Panels.module.css';

/** Inspector section: where this designator sits on the circuit-board drawings, with what the drawing says about it. */
export default function InspectorSection({ designator, board, entry }: InspectorSectionProps) {
  const model = useBoardsModel();
  const fam = boardKey(board || entry?.board);
  const locs = entry?.pcb ?? [];
  const famBoards = model.boards.filter((b) => b.family === fam);

  if (!locs.length) {
    return (
      <div className={s.small}>
        <p className={s.quiet}>{designator} has not been located on a board drawing yet.</p>
        {famBoards.length > 0 && (
          <p>
            {fam} board pages:{' '}
            {[...new Set(famBoards.flatMap((b) => b.pages))].sort((a, b) => a - b).map((pg, i) => (
              <span key={pg}>
                {i > 0 && ' · '}
                <Link to={links.board(pg, { board: fam })}>pdf p.{pg}</Link>
              </span>
            ))}
          </p>
        )}
      </div>
    );
  }
  return (
    <ul className={s.idleList}>
      {locs.map((l, i) => {
        const pg = model.pages.find((x) => x.pdfPage === l.pdfPage);
        const c = model.loading ? undefined : pageComps(pg, model.refs).find((x) => x.ref === designator && boardKey(x.board) === fam);
        return (
          <li key={i} className={s.idleRow}>
            <div className={s.idleHead}>
              <strong className="mono">{l.board ?? entry?.boardName ?? fam}</strong>
              <span className={s.dim}>pdf p.{l.pdfPage}</span>
            </div>
            {c?.what && <p className={s.small}>{c.what}</p>}
            {c?.measureFor?.rating && (
              <p className={s.small}>
                Idling-current test point: <span className="mono">{c.measureFor.rating}</span> (adjust {c.measureFor.ref})
              </p>
            )}
            <div className={s.actionsRow}>
              <Link className={s.refLink} to={links.board(l.pdfPage, { ref: designator, board: fam })}>Show on the board</Link>
              {c?.cat === 'electrolytic' && <Link className={s.refLink} to={`${links.board(l.pdfPage, { ref: designator, board: fam })}&layers=el`}>Electrolytic map</Link>}
              {c?.measureFor && <Link className={s.refLink} to={`${links.board(l.pdfPage, { ref: designator, board: fam })}&layers=idle`}>Idling test points</Link>}
            </div>
          </li>
        );
      })}
    </ul>
  );
}
