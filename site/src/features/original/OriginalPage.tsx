import { useEffect, useMemo, useRef, useState, type FormEvent } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router';
import { ChevronLeft, ChevronRight, ChevronUp, ChevronDown, Search, X } from 'lucide-react';
import { getPage, manualLabel, pdfPageForManual, thumbUrl, useManifest, FIRST_PAGE, LAST_PAGE } from '../../lib/pages.ts';
import { boxParam, parseBox } from '../../lib/provenance.ts';
import type { Bbox } from '../../lib/types.ts';
import { cx, isTypingTarget, useDebounced, useDocumentTitle } from '../../lib/utils.ts';
import { Button, DeepZoom, EmptyState, type DeepZoomOverlay, type DeepZoomFocus } from '../../ui/index.ts';
import { findOnPage, lineBox, loadOcrPage, type OcrPage } from './ocr.ts';
import s from './Original.module.css';

export function Component() {
  const { page: pageParam } = useParams();
  const n = Number(pageParam);
  const manifest = useManifest();
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const entry = getPage(manifest, n);
  const box = parseBox(params.get('box'));
  const lineParam = params.get('line');
  const [q, setQ] = useState(params.get('q') ?? '');
  const dq = useDebounced(q, 180);
  const [ocr, setOcr] = useState<OcrPage | null>(null);
  const [hitIdx, setHitIdx] = useState(0);
  const [focusKey, setFocusKey] = useState(0);
  const [jump, setJump] = useState('');
  const stripRef = useRef<HTMLDivElement>(null);

  useDocumentTitle(entry ? `Original ${manualLabel(entry.manualPage, n)}: ${entry.title}` : 'Original manual');

  useEffect(() => {
    let live = true;
    setOcr(null);
    loadOcrPage(n).then((d) => live && setOcr(d), () => live && setOcr(null));
    return () => {
      live = false;
    };
  }, [n]);

  // keep ?q in the URL
  useEffect(() => {
    const next = new URLSearchParams(params);
    if (dq.trim()) next.set('q', dq.trim());
    else next.delete('q');
    if (next.toString() !== params.toString()) setParams(next, { replace: true });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dq]);

  const hits = useMemo(() => (ocr && dq.trim().length >= 2 ? findOnPage(ocr, dq) : []), [ocr, dq]);
  const lineBoxFromParam: Bbox | undefined = useMemo(() => {
    if (lineParam == null || !ocr) return undefined;
    const l = ocr.lines[Number(lineParam)];
    return l ? lineBox(l, (params.get('q') ?? '').toLowerCase().split(/\s+/).filter(Boolean)) : undefined;
  }, [lineParam, ocr, params]);

  useEffect(() => {
    if (lineParam != null && hits.length) {
      const i = hits.findIndex((h) => h.line === Number(lineParam));
      if (i >= 0) setHitIdx(i);
    } else setHitIdx(0);
  }, [hits, lineParam]);

  const target = box ?? lineBoxFromParam;
  const overlays: DeepZoomOverlay[] = useMemo(() => {
    const o: DeepZoomOverlay[] = hits.map((h, i) => ({ id: `hit-${i}`, bbox: h.box, kind: 'region', tone: 'accent', title: h.text }));
    if (target) o.push({ id: 'target', bbox: target, kind: 'highlight', label: box ? 'linked region' : 'search hit' });
    return o;
  }, [hits, target, box]);

  const [focus, setFocus] = useState<DeepZoomFocus | null>(null);
  useEffect(() => {
    if (target) setFocus({ bbox: target });
    else setFocus(null);
  }, [target?.join(',')]); // eslint-disable-line react-hooks/exhaustive-deps

  const goHit = (d: number) => {
    if (!hits.length) return;
    const i = (hitIdx + d + hits.length) % hits.length;
    setHitIdx(i);
    setFocus({ bbox: hits[i]!.box });
    setFocusKey((k) => k + 1);
  };

  const go = (p: number) => {
    if (p < FIRST_PAGE || p > LAST_PAGE) return;
    const keep = dq.trim() ? `?q=${encodeURIComponent(dq.trim())}` : '';
    navigate(`/original/${p}${keep}`);
  };

  useEffect(() => {
    const k = (e: KeyboardEvent) => {
      if (isTypingTarget(e.target) || e.metaKey || e.ctrlKey || e.altKey || document.querySelector('dialog[open]')) return;
      if (e.key === '[') go(n - 1);
      else if (e.key === ']') go(n + 1);
    };
    window.addEventListener('keydown', k);
    return () => window.removeEventListener('keydown', k);
  });

  useEffect(() => {
    stripRef.current?.querySelector('[aria-current="page"]')?.scrollIntoView({ block: 'nearest', inline: 'center' });
  }, [n, manifest]);

  const onJump = (e: FormEvent) => {
    e.preventDefault();
    const v = jump.trim().toLowerCase();
    const pdf = /^pdf\s*(\d+)$/.exec(v);
    const t = pdf ? Number(pdf[1]) : pdfPageForManual(manifest, Number(v.replace(/^p\.?\s*/, '')));
    if (t) {
      setJump('');
      go(t);
    }
  };

  if (manifest && !entry) {
    return (
      <div className={s.pageWrap}>
        <EmptyState title={`There is no pdf page ${pageParam}`} actions={<Button to="/original">All pages</Button>}>
          The scan has pdf pages {FIRST_PAGE}–{LAST_PAGE} (page 1 is a third-party cover sheet and is left out).
        </EmptyState>
      </div>
    );
  }

  const section = manifest?.sections.find((sec) => n >= sec.from && n <= sec.to);
  const strip = manifest?.pages.filter((p) => section && p.pdfPage >= section.from && p.pdfPage <= section.to) ?? [];

  return (
    <div className={s.pageWrap}>
      <div className={s.bar}>
        <div className={s.titleBlock}>
          <nav aria-label="Breadcrumb" className={s.crumbs}>
            <Link to="/original">Original manual</Link>
            <span aria-hidden="true">/</span>
            <Link to={`/original#sec-${section?.id ?? ''}`}>{section?.title ?? '…'}</Link>
          </nav>
          <h1 className={s.h1}>
            <span className={s.mpBig}>{entry ? manualLabel(entry.manualPage, n) : '…'}</span>
            <span className={s.titleText}>{entry?.title ?? ''}</span>
            <span className={s.pdfSmall}>pdf p.{n}</span>
          </h1>
        </div>
        <div className={s.controls}>
          <div className={s.findBox}>
            <Search size={15} aria-hidden="true" />
            <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Find on this page" aria-label="Find text on this page"
              onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); goHit(e.shiftKey ? -1 : 1); } }} />
            {q && (
              <>
                <span className={s.hitCount} aria-live="polite">{hits.length ? `${hitIdx + 1}/${hits.length}` : ocr ? '0' : '…'}</span>
                <Button size="sm" variant="ghost" iconOnly icon={<ChevronUp />} onClick={() => goHit(-1)} disabled={!hits.length}>Previous match</Button>
                <Button size="sm" variant="ghost" iconOnly icon={<ChevronDown />} onClick={() => goHit(1)} disabled={!hits.length}>Next match</Button>
                <Button size="sm" variant="ghost" iconOnly icon={<X />} onClick={() => setQ('')}>Clear</Button>
              </>
            )}
          </div>
          <form onSubmit={onJump} className={s.jumpSmall}>
            <input value={jump} onChange={(e) => setJump(e.target.value)} placeholder="Page" aria-label="Go to printed page number (or pdf N)" />
          </form>
          <div className={s.pager}>
            <Button variant="secondary" iconOnly icon={<ChevronLeft />} onClick={() => go(n - 1)} disabled={n <= FIRST_PAGE} title="Previous page ([)">Previous page</Button>
            <Button variant="secondary" iconOnly icon={<ChevronRight />} onClick={() => go(n + 1)} disabled={n >= LAST_PAGE} title="Next page (])">Next page</Button>
          </div>
        </div>
      </div>

      <DeepZoom
        page={n}
        overlays={overlays}
        focus={focus}
        focusKey={focusKey}
        activeId={hits.length ? `hit-${hitIdx}` : undefined}
        onOverlayClick={(o) => {
          const i = Number(o.id.replace('hit-', ''));
          if (Number.isFinite(i)) setHitIdx(i);
        }}
        height="max(420px, calc(100dvh - var(--topbar-h) - 210px))"
        className={s.viewer}
        onViewportChange={undefined}
      />
      {box && (
        <p className={s.boxNote}>
          Highlighted region <span className="mono">[{boxParam(box)}]</span> in page pixels.{' '}
          <Link to={`/original/${n}`} className={s.linkish}>Clear</Link>
        </p>
      )}

      {strip.length > 1 && (
        <div className={s.strip} ref={stripRef} aria-label={`${section?.title} pages`} role="navigation">
          {strip.map((p) => (
            <Link key={p.pdfPage} to={`/original/${p.pdfPage}`} className={cx(s.stripItem, p.pdfPage === n && s.stripActive)} aria-current={p.pdfPage === n ? 'page' : undefined}>
              <span className={s.stripThumb}><img src={thumbUrl(p.pdfPage)} alt="" loading="lazy" /></span>
              <span className="mono">{manualLabel(p.manualPage, p.pdfPage)}</span>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
