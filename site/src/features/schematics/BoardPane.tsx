/* Split view: the circuit-board (foil) page next to the schematic, synced on the selected part. */
import { useEffect, useMemo, useRef } from 'react';
import { ArrowRight, ExternalLink, X } from 'lucide-react';
import { links } from '../../lib/links.ts';
import { manualLabel, useManifest, getPage } from '../../lib/pages.ts';
import { boardKey } from '../../lib/refs.ts';
import type { RefsFile } from '../../lib/types.ts';
import { Button, DeepZoom, type DeepZoomOverlay } from '../../ui/index.ts';
import type { SchComponent } from './model.ts';
import s from './Sheet.module.css';

export interface BoardPaneProps {
  comp: SchComponent | null;
  /** Board-scoped keys of every part on the sheet, to pick a default board page. */
  sheetKeys: string[];
  refs: RefsFile | null;
  height: string;
  onClose: () => void;
  /** Bump to scroll the pane into view (user asked for the board). */
  reveal?: number;
}

export function BoardPane({ comp, sheetKeys, refs, height, onClose, reveal = 0 }: BoardPaneProps) {
  const manifest = useManifest();
  // When the reader opens the board from the details panel (below the viewers on narrow screens), bring it into view.
  const paneRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = paneRef.current;
    if (!reveal || !el) return;
    const r = el.getBoundingClientRect();
    if (r.top < 0 || r.top > window.innerHeight - 120) {
      el.scrollIntoView({ block: 'start', behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    }
  }, [reveal]);
  const loc = comp && refs ? refs.refs[`${boardKey(comp.board)}:${comp.ref}`]?.pcb?.[0] : undefined;
  const fallback = useMemo(() => {
    if (!refs) return undefined;
    const count = new Map<number, number>();
    for (const k of sheetKeys) for (const p of refs.refs[k]?.pcb ?? []) count.set(p.pdfPage, (count.get(p.pdfPage) ?? 0) + 1);
    return [...count.entries()].sort((a, b) => b[1] - a[1])[0]?.[0];
  }, [refs, sheetKeys]);
  const page = loc?.pdfPage ?? fallback;
  const entry = page ? getPage(manifest, page) : undefined;
  const overlays: DeepZoomOverlay[] = loc && comp
    ? [{ id: 'sel', at: loc.at, bbox: loc.bbox, kind: loc.at ? 'pin' : 'highlight', tone: 'accent', label: `${comp.ref} · selected` }]
    : [];

  return (
    <div className={s.boardPane} ref={paneRef} style={{ scrollMarginTop: 'calc(var(--topbar-h) + 8px)' }}>
      <div className={s.paneBar}>
        <span className="label">Board view{entry ? ` · ${manualLabel(entry.manualPage, page)} · pdf ${page}` : ''}</span>
        <div className={s.paneActions}>
          {page && (
            <Button size="sm" variant="ghost" to={links.board(page, comp ? { ref: comp.ref, board: boardKey(comp.board) } : {})} iconRight={<ArrowRight />}>
              Open in Circuit boards
            </Button>
          )}
          <Button size="sm" variant="ghost" iconOnly icon={<X />} onClick={onClose}>Close board view</Button>
        </div>
      </div>
      {page ? (
        <>
          <DeepZoom
            page={page}
            overlays={overlays}
            activeId="sel"
            labels="always"
            focus={loc ? (loc.bbox ? { bbox: loc.bbox } : loc.at ? { at: loc.at, size: 700 } : null) : null}
            height={height}
            minimap={false}
            label={`Circuit board page ${entry?.manualPage ?? ''} (pdf ${page})${comp ? `, ${comp.ref} marked` : ''}`}
          />
          <p className={s.paneNote}>
            {comp
              ? loc
                ? <>Marked: <span className="mono">{boardKey(comp.board)} · {comp.ref}</span> on the foil-side drawing.</>
                : <>Where <span className="mono">{comp.ref}</span> sits on the board has not been located yet; showing the page most of this sheet's parts are on.</>
              : 'Select a part on the schematic to mark it on the board.'}
          </p>
        </>
      ) : (
        <p className={s.paneNote}>
          No circuit-board positions are known for this sheet's parts yet.{' '}
          <Button size="sm" variant="ghost" to="/boards" icon={<ExternalLink />}>Circuit boards</Button>
        </p>
      )}
    </div>
  );
}
