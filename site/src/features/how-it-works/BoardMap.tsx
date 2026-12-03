import { useMemo, useRef, useState } from 'react';
import { Link, useSearchParams } from 'react-router';
import { links } from '../../lib/links.ts';
import { useData } from '../../lib/data.ts';
import { cx, useReducedMotion } from '../../lib/utils.ts';
import { boardKey } from '../../lib/refs.ts';
import { Callout, Figure, Ref, Section, SourceChip } from '../../ui/index.ts';
import type { FigureHotspot } from '../../ui/index.ts';
import type { HiwChapter, HiwKeyPart, InternalCallout, InternalViewLite } from './types.ts';
import s from './BoardMap.module.css';

const FAMILIES = ['FUNCTION', 'DSP', 'MAIN', 'VIDEO', 'TONE CON'];
const familyOf = (b: string) => b.replace(/\s*\(\d+\)\s*$/, '').trim();

/** "P.C.B. VIDEO (6)" → "VIDEO (6)" */
const calloutBoard = (label: string) => label.replace(/^P\.C\.B\.\s*/i, '').trim();

export function BoardMap({ chapter, allKeyParts }: { chapter: HiwChapter; allKeyParts: HiwKeyPart[] }) {
  const boards = chapter.boards ?? [];
  const iv = useData<InternalViewLite>('manual/internal-view');
  const [params, setParams] = useSearchParams();
  const [fam, setFam] = useState(() => { const f = params.get('family'); return f && FAMILIES.includes(f) ? f : 'all'; });
  const selName = params.get('board');
  const sel = boards.find((b) => b.board === selName) ?? null;

  const located = useMemo(() => {
    const m = new Map<string, InternalCallout>();
    for (const c of iv.data?.callouts ?? []) m.set(calloutBoard(c.label), c);
    return m;
  }, [iv.data]);

  const detailRef = useRef<HTMLDivElement>(null);
  const reduced = useReducedMotion();
  const select = (name: string | null, scroll = false) => {
    const next = new URLSearchParams(params);
    if (name) next.set('board', name);
    else next.delete('board');
    setParams(next, { replace: true, preventScrollReset: true });
    if (scroll && name) requestAnimationFrame(() => detailRef.current?.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'nearest' }));
  };

  const shown = fam === 'all' ? boards : boards.filter((b) => familyOf(b.board) === fam);
  const fig = iv.data?.figure;
  const hotspots: FigureHotspot[] = [];
  if (fig) {
    for (const [name, c] of located) {
      hotspots.push({ id: name, at: c.target, label: `${name}${c.where ? ` (${c.where})` : ''}`, tone: sel?.board === name ? 'accent' : 'signal', onClick: () => select(name) });
    }
  }
  const selCallout = sel ? located.get(sel.board) : undefined;
  const parts = sel ? allKeyParts.filter((k) => (k.pcbBoard ?? k.board) === sel.board) : [];

  return (
    <Section level={3} title="Board map" aside={`${boards.length} boards`} id="board-map-explorer" className={s.root}>
      <p className={s.lede}>
        Pick a board to see what it does, where it sits in the case and which schematic sheet shows it. Boards share assembly names even when their jobs differ, so go by the number in brackets.
      </p>
      <div className={s.filters} role="group" aria-label="Filter boards by assembly">
        {['all', ...FAMILIES].map((f) => (
          <button key={f} type="button" className={cx(s.chip, fam === f && s.chipOn)} aria-pressed={fam === f} onClick={() => setFam(f)}>
            {f === 'all' ? `All ${boards.length}` : f}
          </button>
        ))}
      </div>

      <div className={s.grid}>
        <div className={s.chassis}>
          <span className="label">Top view of the chassis (cover removed)</span>
          {fig ? (
            <Figure
              page={fig.pdfPage}
              bbox={fig.bbox}
              alt="Top view of the amplifier chassis with the cover removed; the highlighted dots mark the boards."
              hotspots={hotspots}
              maxHeight={560}
              caption="Rear panel at the top, front panel at the bottom. Dots mark boards the manual points out; select one."
            />
          ) : (
            <p className={s.note}>{iv.loading ? 'Loading the chassis drawing…' : 'The chassis drawing data (manual/internal-view) is not available.'}</p>
          )}
          <p className={s.note}>
            Boards without a dot, such as the front-panel boards and the small bridge boards, are named in the manual but not pointed out on this drawing.
          </p>
        </div>

        <div className={s.detail} ref={detailRef} aria-live="polite">
          {sel ? (
            <>
              <div className={s.detailHead}>
                <h4 className={s.detailName}>{sel.board}</h4>
                <SourceChip of={sel} />
              </div>
              <p className={s.role}>{sel.role}</p>
              {selCallout?.where && (
                <p className={s.where}><span className="label">Where it sits (no. {selCallout.n} on the drawing)</span><br />{selCallout.where}</p>
              )}
              {(sel.board === 'VIDEO (6)' || sel.board === 'VIDEO (7)') && (
                <Callout tone="danger" title="Mains voltage.">This board carries mains voltage whenever the plug is in. Do not touch it live.</Callout>
              )}
              {sel.src && (
                <Figure
                  page={sel.src.pdfPage}
                  bbox={sel.src.bbox}
                  alt={`Printed circuit board artwork of ${sel.board}`}
                  caption={`${sel.board} board artwork`}
                  maxHeight={280}
                />
              )}
              <div className={s.linkRow}>
                {sel.src && <Link className={s.cta} to={links.board(sel.src.pdfPage, { board: boardKey(sel.board), focus: sel.src.bbox })}>Board artwork</Link>}
                {sel.schematicPdfPage != null && <Link className={s.cta} to={links.schematic(sel.schematicPdfPage, { board: boardKey(sel.board) })}>See on schematic</Link>}
              </div>
              {parts.length > 0 ? (
                <div>
                  <span className="label">Key parts on this board</span>
                  <ul className={s.partList}>
                    {parts.map((k) => (
                      <li key={`${k.board}:${k.ref}`}>
                        <Ref designator={k.ref} board={k.board} showBoard />
                        <span className={s.partRole}>{k.role}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              ) : (
                <p className={s.note}>No key parts from the chapters above sit on this board. Open the board artwork or schematic for everything else.</p>
              )}
            </>
          ) : (
            <p className={s.note}>Select a board, or a dot on the chassis drawing, to see what it does and where it sits.</p>
          )}
        </div>
      </div>

      <ul className={s.tiles}>
        {shown.map((b) => {
          const on = sel?.board === b.board;
          const call = located.get(b.board);
          return (
            <li key={b.board}>
              <button type="button" className={cx(s.tile, on && s.tileOn)} aria-pressed={on} onClick={() => select(on ? null : b.board, true)}>
                <span className={s.tileName}>{b.board}</span>
                <span className={s.tileRole}>{b.role}</span>
                {call && <span className={s.tileDot} title="Number of this board on the chassis drawing">drawing no. {call.n}</span>}
              </button>
            </li>
          );
        })}
      </ul>
    </Section>
  );
}
