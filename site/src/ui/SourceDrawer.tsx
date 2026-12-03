import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router';
import { ChevronLeft, ChevronRight, BookOpen } from 'lucide-react';
import { links } from '../lib/links.ts';
import { getPage, manualLabel, useManifest, FIRST_PAGE, LAST_PAGE } from '../lib/pages.ts';
import { useSourceDrawer } from '../lib/provenance.ts';
import { useMediaQuery } from '../lib/utils.ts';
import { Button } from './Button.tsx';
import { DeepZoom } from './DeepZoom.tsx';
import { Drawer } from './Dialog.tsx';
import { ReportProblem } from './ReportProblem.tsx';
import s from './SourceDrawer.module.css';

/**
 * The global "show me the original" drawer. Mounted once by the app shell; open it with
 * `openSource({pdfPage, bbox})` from lib/provenance (SourceChip and Figure do this for you).
 */
export function SourceDrawer() {
  const { open, src, label, close } = useSourceDrawer();
  const manifest = useManifest();
  const navigate = useNavigate();
  const narrow = useMediaQuery('(max-width: 720px)');
  const [page, setPage] = useState<number | null>(null);
  useEffect(() => {
    if (open && src) setPage(src.pdfPage);
  }, [open, src]);
  const entry = page != null ? getPage(manifest, page) : undefined;
  const onOrigin = page === src?.pdfPage;
  const overlays = useMemo(
    () => (onOrigin && src?.bbox ? [{ id: 'src', bbox: src.bbox, kind: 'highlight' as const, label: 'source' }] : onOrigin && src?.at ? [{ id: 'src', at: src.at, kind: 'pin' as const, tone: 'accent' as const }] : []),
    [onOrigin, src],
  );
  const focus = onOrigin && src?.bbox ? { bbox: src.bbox } : onOrigin && src?.at ? { at: src.at, size: 700 } : null;
  const title = entry ? `Source · manual ${manualLabel(entry.manualPage, entry.pdfPage)}` : 'Source';
  const go = (d: number) => setPage((p) => (p == null ? p : Math.min(LAST_PAGE, Math.max(FIRST_PAGE, p + d))));

  return (
    <Drawer
      open={open}
      onClose={close}
      title={title}
      side={narrow ? 'bottom' : 'right'}
      width="min(920px, 64vw)"
      flush
      headerExtra={
        <>
          <Button size="sm" variant="ghost" iconOnly icon={<ChevronLeft />} onClick={() => go(-1)} disabled={page == null || page <= FIRST_PAGE}>Previous page</Button>
          <Button size="sm" variant="ghost" iconOnly icon={<ChevronRight />} onClick={() => go(1)} disabled={page == null || page >= LAST_PAGE}>Next page</Button>
        </>
      }
      footer={
        <div className={s.foot}>
          <div className={s.meta}>
            {label && <strong className={s.what}>{label}</strong>}
            <span className={s.page}>
              {entry ? `${entry.title} · pdf p.${entry.pdfPage}` : ''}
              {!onOrigin && src ? ` · source is on pdf p.${src.pdfPage}` : ''}
            </span>
            <ReportProblem label={label ?? entry?.title} pdfPage={page} />
          </div>
          <Button
            variant="secondary"
            icon={<BookOpen />}
            onClick={() => {
              close();
              if (page != null) navigate(links.original(page, onOrigin ? src?.bbox : undefined));
            }}
          >
            Open in Original manual
          </Button>
        </div>
      }
    >
      <div className={s.viewer}>
        {page != null && (
          <DeepZoom page={page} overlays={overlays} focus={focus} height="100%" minimap={!narrow} label={label ? `Source for ${label}` : undefined} />
        )}
      </div>
    </Drawer>
  );
}
