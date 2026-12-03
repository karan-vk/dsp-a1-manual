import { useCallback, useEffect, useMemo, useRef, useState, type KeyboardEvent, type ReactNode } from 'react';
import OpenSeadragon from 'openseadragon';
import { Expand, Minimize, Minus, Plus, RotateCw, ScanLine, Scan } from 'lucide-react';
import { useManifest, tileSource, getPage } from '../lib/pages.ts';
import { useSettings } from '../lib/settings.ts';
import { cx, useReducedMotion } from '../lib/utils.ts';
import type { Bbox, Point } from '../lib/types.ts';
import { Button } from './Button.tsx';
import { Tooltip } from './Tooltip.tsx';
import s from './DeepZoom.module.css';

export type OverlayTone = 'accent' | 'signal' | 'danger' | 'ok' | 'neutral';
export type OverlayKind = 'region' | 'point' | 'pin' | 'highlight';

export interface DeepZoomOverlay {
  id: string;
  /** Page-pixel box [x, y, w, h] (regions, highlights). */
  bbox?: Bbox;
  /** Page-pixel point [x, y] (points, pins). */
  at?: Point;
  label?: string;
  /** Longer accessible / hover text. */
  title?: string;
  tone?: OverlayTone;
  kind?: OverlayKind;
  /** Per-overlay label mode; overrides the viewer's `labels` prop (e.g. always-on for one layer, hover for the rest). */
  labels?: DeepZoomLabels;
}

/** Label modes. 'hover' = 'active' (shown for the active / hovered overlay), 'never' = 'none'. */
export type DeepZoomLabels = 'always' | 'active' | 'hover' | 'none' | 'never';
const showsLabel = (mode: DeepZoomLabels, active: boolean) =>
  mode === 'always' || ((mode === 'active' || mode === 'hover') && active);

/** Where to look: a box, a point (with an optional view size in page px) or a raw bbox. */
export type DeepZoomFocus = Bbox | { bbox: Bbox; pad?: number } | { at: Point; size?: number };

export interface DeepZoomProps {
  /** PDF page number (2..91); uses the generated pyramid. */
  page?: number;
  /** Any OpenSeadragon tile source instead of `page`. */
  source?: string | object;
  overlays?: DeepZoomOverlay[];
  /** Animate to this box / point. Changing it (or `focusKey`) re-focuses. */
  focus?: DeepZoomFocus | null;
  /** Bump to re-apply the same focus. */
  focusKey?: string | number;
  /** Overlay to emphasise (thicker, amber). */
  activeId?: string | null;
  onOverlayClick?: (o: DeepZoomOverlay) => void;
  onOverlayHover?: (o: DeepZoomOverlay | null) => void;
  /** 'auto' follows the app theme (line art inverted in dark); 'paper' shows the original. Uncontrolled default: the user's setting. */
  theme?: 'auto' | 'paper';
  onThemeChange?: (t: 'auto' | 'paper') => void;
  /** Show labels: always, only for the active/hovered overlay, or never. Each overlay can override it. */
  labels?: DeepZoomLabels;
  /**
   * Mirror the image left–right (e.g. a foil-side board drawing). Overlays, `focus` and `onViewportChange` stay in
   * unmirrored page pixels: the viewer mirrors them internally, labels stay readable and the minimap mirrors too.
   */
  flip?: boolean;
  /** Rotation in degrees (0 / 90 / 180 / 270), applied on open and whenever it changes (pages printed sideways). The user can still rotate with r. */
  rotation?: number;
  /**
   * Clickable overlays that still let a drag pan the image: overlays don't catch the pointer, a click (pointer up
   * without moving) is hit-tested against them instead, and hovering is tracked the same way. Keyboard access is unchanged.
   */
  panOverOverlays?: boolean;
  toolbar?: boolean;
  /** Extra toolbar controls (layer toggles etc.), rendered before the built-in buttons. */
  toolbarExtra?: ReactNode;
  minimap?: boolean;
  /** CSS height (default 70vh). Use '100%' inside a sized parent. */
  height?: string | number;
  /** Mouse-wheel zoom (disable for viewers embedded in long scrolling pages). */
  wheelZoom?: boolean;
  /** Accessible name. */
  label?: string;
  className?: string;
  /** Called with the visible page-pixel box after each move. */
  onViewportChange?: (visible: Bbox) => void;
  onReady?: (viewer: OpenSeadragon.Viewer) => void;
}

const TONE_VAR: Record<OverlayTone, string> = {
  accent: 'var(--accent)',
  signal: 'var(--signal)',
  danger: 'var(--danger)',
  ok: 'var(--ok)',
  neutral: 'var(--text-2)',
};

function focusBox(f: DeepZoomFocus): Bbox {
  if (Array.isArray(f)) return f;
  if ('bbox' in f) {
    const p = f.pad ?? Math.max(f.bbox[2], f.bbox[3]) * 0.25 + 40;
    return [f.bbox[0] - p, f.bbox[1] - p, f.bbox[2] + 2 * p, f.bbox[3] + 2 * p];
  }
  const size = f.size ?? 900;
  return [f.at[0] - size / 2, f.at[1] - size / 2, size, size];
}

/**
 * Deep-zoom viewer for a manual page (OpenSeadragon) with an SVG overlay layer in page-pixel coordinates.
 * Pan: drag / arrow keys. Zoom: wheel / pinch / + −. Fit: 0. Rotate: r.
 */
export function DeepZoomViewer({
  page,
  source,
  overlays = [],
  focus,
  focusKey,
  activeId,
  onOverlayClick,
  onOverlayHover,
  theme,
  onThemeChange,
  labels = 'active',
  toolbar = true,
  toolbarExtra,
  minimap = true,
  height = '70vh',
  wheelZoom = true,
  label,
  className,
  onViewportChange,
  onReady,
  flip = false,
  rotation,
  panOverOverlays = false,
}: DeepZoomProps) {
  const manifest = useManifest();
  const reduced = useReducedMotion();
  const paperDefault = useSettings((st) => st.paper);
  const setPaperDefault = useSettings((st) => st.setPaper);
  const [innerTheme, setInnerTheme] = useState<'auto' | 'paper'>(paperDefault ? 'paper' : 'auto');
  const mode = theme ?? innerTheme;
  const setMode = (t: 'auto' | 'paper') => {
    if (theme === undefined) setInnerTheme(t);
    setPaperDefault(t === 'paper');
    onThemeChange?.(t);
  };

  const wrapRef = useRef<HTMLDivElement>(null);
  const hostRef = useRef<HTMLDivElement>(null);
  const svgRef = useRef<SVGSVGElement>(null);
  const gRef = useRef<SVGGElement>(null);
  const viewerRef = useRef<OpenSeadragon.Viewer | null>(null);
  const pendingFocus = useRef<Bbox | null>(null);
  const [status, setStatus] = useState<'loading' | 'ready' | 'error'>('loading');
  const [zoomPct, setZoomPct] = useState<number | null>(null);
  const [fullscreen, setFullscreen] = useState(false);
  const [hoverId, setHoverId] = useState<string | null>(null);
  const cbs = useRef({ onViewportChange, onReady });
  cbs.current = { onViewportChange, onReady };

  const pageEntry = page != null ? getPage(manifest, page) : undefined;
  const ts = useMemo(() => {
    if (source) return source;
    if (pageEntry) return tileSource(pageEntry, manifest);
    return null;
  }, [source, pageEntry, manifest]);
  const imgSize = pageEntry ? { w: pageEntry.width, h: pageEntry.height } : null;
  const [contentW, setContentW] = useState<number | null>(null);
  const flipRef = useRef({ flip, rotation });
  flipRef.current = { flip, rotation };
  /** Mirror a page-pixel box across the image's vertical centre line when flipped (self-inverse). */
  const mirrorBox = useCallback((b: Bbox, w: number): Bbox => (flipRef.current.flip ? [w - b[0] - b[2], b[1], b[2], b[3]] : b), []);

  // keep the SVG overlay glued to the image
  const sync = useCallback(() => {
    const v = viewerRef.current;
    const g = gRef.current;
    const svg = svgRef.current;
    if (!v || !g || !svg || v.world.getItemCount() === 0) return;
    const item = v.world.getItemAt(0);
    const o = item.imageToViewerElementCoordinates(new OpenSeadragon.Point(0, 0));
    const x = item.imageToViewerElementCoordinates(new OpenSeadragon.Point(1000, 0));
    const dx = (x.x - o.x) / 1000;
    const dy = (x.y - o.y) / 1000;
    const scale = Math.hypot(dx, dy);
    const angle = (Math.atan2(dy, dx) * 180) / Math.PI;
    g.setAttribute('transform', `translate(${o.x} ${o.y}) rotate(${angle}) scale(${scale})`);
    svg.style.setProperty('--inv', String(1 / scale));
    svg.style.setProperty('--unrot', `${-angle}deg`);
  }, []);

  const reportViewport = useCallback(() => {
    const v = viewerRef.current;
    if (!v || v.world.getItemCount() === 0) return;
    const item = v.world.getItemAt(0);
    setZoomPct(Math.round(item.viewportToImageZoom(v.viewport.getZoom(true)) * 100));
    const b = item.viewportToImageRectangle(v.viewport.getBounds(true));
    cbs.current.onViewportChange?.(mirrorBox([b.x, b.y, b.width, b.height], item.getContentSize().x));
  }, [mirrorBox]);

  const applyFocus = useCallback(
    (box: Bbox, immediately = false) => {
      const v = viewerRef.current;
      if (!v || v.world.getItemCount() === 0) {
        pendingFocus.current = box;
        return;
      }
      const item = v.world.getItemAt(0);
      const [x, y, w, h] = mirrorBox(box, item.getContentSize().x);
      const r = item.imageToViewportRectangle(x, y, w, h);
      v.viewport.fitBoundsWithConstraints(r, immediately || reduced);
    },
    [reduced, mirrorBox],
  );

  // create the viewer once
  useEffect(() => {
    const host = hostRef.current;
    if (!host) return;
    const v = OpenSeadragon({
      element: host,
      drawer: 'canvas',
      showNavigationControl: false,
      showNavigator: minimap,
      navigatorPosition: 'BOTTOM_RIGHT',
      navigatorSizeRatio: 0.16,
      navigatorAutoFade: false,
      navigatorBackground: 'transparent',
      navigatorBorderColor: 'transparent',
      navigatorDisplayRegionColor: '#FFB224',
      animationTime: reduced ? 0 : 0.6,
      springStiffness: 9,
      blendTime: 0.1,
      visibilityRatio: 0.5,
      minZoomImageRatio: 0.7,
      maxZoomPixelRatio: 3,
      constrainDuringPan: true,
      preserveImageSizeOnResize: true,
      gestureSettingsMouse: { clickToZoom: false, dblClickToZoom: true, scrollToZoom: wheelZoom },
      gestureSettingsTouch: { pinchRotate: false, flickEnabled: true },
      crossOriginPolicy: false,
      imageSmoothingEnabled: true,
    });
    viewerRef.current = v;
    // OSD focuses its canvas on every click/tap. A plain focus() scrolls a part-visible viewer into view on phones,
    // which moves the page under the finger between the tap and the click handlers. Focus without scrolling.
    const canvas = v.canvas as HTMLElement | undefined;
    if (canvas) {
      const focus = canvas.focus.bind(canvas);
      canvas.focus = (opts?: FocusOptions) => focus({ preventScroll: true, ...opts });
    }
    v.addHandler('update-viewport', sync);
    v.addHandler('animation-finish', reportViewport);
    v.addHandler('resize', () => {
      sync();
      reportViewport();
    });
    v.addHandler('open', () => {
      setStatus('ready');
      const item = v.world.getItemAt(0);
      if (item) {
        setContentW(item.getContentSize().x);
        (item as unknown as { setFlip?: (f: boolean) => void }).setFlip?.(flipRef.current.flip);
      }
      if (flipRef.current.rotation != null) v.viewport.setRotation(flipRef.current.rotation, true);
      if (pendingFocus.current) {
        applyFocus(pendingFocus.current, true);
        pendingFocus.current = null;
      } else {
        v.viewport.goHome(true);
      }
      sync();
      reportViewport();
      cbs.current.onReady?.(v);
    });
    v.addHandler('open-failed', () => setStatus('error'));
    return () => {
      v.destroy();
      viewerRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // (re)open when the page changes
  useEffect(() => {
    const v = viewerRef.current;
    if (!v || !ts) return;
    setStatus('loading');
    v.open(ts as unknown as Parameters<typeof v.open>[0]);
  }, [ts]);

  useEffect(() => {
    const v = viewerRef.current;
    if (v) (v as unknown as { gestureSettingsMouse: { scrollToZoom: boolean } }).gestureSettingsMouse.scrollToZoom = wheelZoom;
  }, [wheelZoom]);

  // flip changes: mirror the scan and keep looking at the same spot (now on the other side)
  const prevFlip = useRef(flip);
  useEffect(() => {
    if (prevFlip.current === flip) return;
    prevFlip.current = flip;
    const vv = viewerRef.current;
    const item = vv?.world.getItemAt(0);
    if (!vv || !item) return;
    const b = item.viewportToImageRectangle(vv.viewport.getBounds(true));
    (item as unknown as { setFlip?: (f: boolean) => void }).setFlip?.(flip);
    const W = item.getContentSize().x;
    vv.viewport.fitBounds(item.imageToViewportRectangle(W - b.x - b.width, b.y, b.width, b.height), true);
    sync();
    reportViewport();
  }, [flip, sync, reportViewport]);

  // rotation prop changes
  useEffect(() => {
    const vv = viewerRef.current;
    if (vv && rotation != null && vv.world.getItemCount() > 0) vv.viewport.setRotation(rotation, reduced);
  }, [rotation, reduced]);

  // focus changes
  const focusSig = focus ? JSON.stringify(focus) : '';
  useEffect(() => {
    if (!focus) return;
    applyFocus(focusBox(focus));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [focusSig, focusKey, applyFocus]);

  // fullscreen
  useEffect(() => {
    const on = () => setFullscreen(document.fullscreenElement === wrapRef.current);
    document.addEventListener('fullscreenchange', on);
    return () => document.removeEventListener('fullscreenchange', on);
  }, []);
  const canFullscreen = typeof document !== 'undefined' && Boolean(document.fullscreenEnabled);
  const toggleFullscreen = () => {
    if (document.fullscreenElement) void document.exitFullscreen();
    else void wrapRef.current?.requestFullscreen();
  };

  const v = () => viewerRef.current;
  const zoomBy = (f: number) => {
    const vv = v();
    if (!vv) return;
    vv.viewport.zoomBy(f);
    vv.viewport.applyConstraints();
  };
  const rotate = () => {
    const vv = v();
    if (vv) vv.viewport.setRotation((vv.viewport.getRotation() + 90) % 360);
  };
  const home = () => v()?.viewport.goHome();

  const hover = (o: DeepZoomOverlay | null) => {
    setHoverId(o?.id ?? null);
    onOverlayHover?.(o);
  };
  const focusable = Boolean(onOverlayClick) && overlays.length <= 80;
  const onOverlayKey = (e: KeyboardEvent, o: DeepZoomOverlay) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      onOverlayClick?.(o);
    }
  };

  // what is drawn: overlays in displayed coordinates (mirrored when flipped); index-aligned with `overlays`
  const flipW = flip ? (imgSize?.w ?? contentW) : null;
  const shown = useMemo(
    () =>
      flipW == null
        ? overlays
        : overlays.map((o) => ({
            ...o,
            bbox: o.bbox ? ([flipW - o.bbox[0] - o.bbox[2], o.bbox[1], o.bbox[2], o.bbox[3]] as Bbox) : undefined,
            at: o.at ? ([flipW - o.at[0], o.at[1]] as Point) : undefined,
          })),
    [overlays, flipW],
  );

  // panOverOverlays: hit-test clicks (OSD's quick click = no drag) and hovers instead of catching the pointer
  // Takes viewer-element coordinates (OSD event.position, or client coordinates minus the host's rect).
  const hitRef = useRef<(elX: number, elY: number) => DeepZoomOverlay | null>(() => null);
  hitRef.current = (elX, elY) => {
    const vv = viewerRef.current;
    const item = vv?.world.getItemAt(0);
    if (!vv || !item) return null;
    const p = item.viewerElementToImageCoordinates(new OpenSeadragon.Point(elX, elY));
    const zoom = item.viewportToImageZoom(vv.viewport.getZoom(true)) || 1;
    const slop = 16 / zoom; // 16 screen px around points and box edges
    let best: { i: number; area: number } | null = null;
    shown.forEach((o, i) => {
      if (o.kind === 'highlight') return;
      if (o.bbox && (o.kind === 'region' || !o.kind)) {
        const [x, y, w, h] = o.bbox;
        if (p.x >= x - slop / 2 && p.x <= x + w + slop / 2 && p.y >= y - slop / 2 && p.y <= y + h + slop / 2) {
          const area = w * h;
          if (!best || area <= best.area) best = { i, area };
        }
        return;
      }
      const at = o.at ?? (o.bbox ? [o.bbox[0] + o.bbox[2] / 2, o.bbox[1] + o.bbox[3] / 2] : undefined);
      if (!at) return;
      const cy = o.kind === 'pin' ? at[1] - 20 / zoom : at[1];
      if (Math.hypot(p.x - at[0], p.y - cy) <= slop) best = { i, area: 0 };
    });
    return best ? overlays[(best as { i: number }).i] ?? null : null;
  };
  const panMode = panOverOverlays && Boolean(onOverlayClick || onOverlayHover);
  const [panHover, setPanHover] = useState(false);
  const hoverRef = useRef(hover);
  hoverRef.current = hover;
  const clickRef = useRef(onOverlayClick);
  clickRef.current = onOverlayClick;
  useEffect(() => {
    const vv = viewerRef.current;
    const wrap = wrapRef.current;
    if (!panMode || !vv || !wrap) return;
    const onClick = (e: OpenSeadragon.CanvasClickEvent) => {
      if (!e.quick) return;
      // event.position was taken when the pointer went up, before OSD moved focus (which can scroll the page).
      const o = hitRef.current(e.position.x, e.position.y);
      if (o && clickRef.current) {
        e.preventDefaultAction = true; // no click-to-zoom on an overlay
        clickRef.current(o);
      }
    };
    let last: string | null = null;
    const onMove = (pe: globalThis.PointerEvent) => {
      if (pe.buttons) return; // dragging
      const r = hostRef.current?.getBoundingClientRect();
      if (!r) return;
      const o = hitRef.current(pe.clientX - r.left, pe.clientY - r.top);
      if ((o?.id ?? null) === last) return;
      last = o?.id ?? null;
      setPanHover(Boolean(o));
      hoverRef.current(o);
    };
    const onLeave = () => {
      if (last == null) return;
      last = null;
      setPanHover(false);
      hoverRef.current(null);
    };
    vv.addHandler('canvas-click', onClick);
    wrap.addEventListener('pointermove', onMove, { passive: true });
    wrap.addEventListener('pointerleave', onLeave);
    return () => {
      vv.removeHandler('canvas-click', onClick);
      wrap.removeEventListener('pointermove', onMove);
      wrap.removeEventListener('pointerleave', onLeave);
    };
  }, [panMode]);

  const highlights = shown.filter((o) => o.kind === 'highlight' && o.bbox);
  const lineart = mode === 'auto';

  return (
    <div
      ref={wrapRef}
      className={cx(s.wrap, lineart ? s.lineart : s.paper, fullscreen && s.fullscreen, panMode && panHover && onOverlayClick && s.panHit, className)}
      style={{ height: fullscreen ? '100vh' : height }}
      role="region"
      aria-label={label ?? (pageEntry ? `Original page ${pageEntry.manualPage ?? ''} (pdf ${pageEntry.pdfPage}): ${pageEntry.title}` : 'Zoomable image')}
      aria-roledescription="zoomable image viewer"
    >
      <div ref={hostRef} className={s.host} />
      <svg ref={svgRef} className={s.svg} aria-hidden={!focusable}>
        <g ref={gRef}>
          {imgSize && <rect x={0} y={0} width={imgSize.w} height={imgSize.h} className={s.pageFrame} />}
          {highlights.length > 0 && imgSize && (
            <path
              className={s.mask}
              fillRule="evenodd"
              d={`M-100000 -100000H${imgSize.w + 100000}V${imgSize.h + 100000}H-100000Z ${highlights
                .map((o) => {
                  const [x, y, w, h] = o.bbox!;
                  const p = 12;
                  return `M${x - p} ${y - p}h${w + 2 * p}v${h + 2 * p}h${-(w + 2 * p)}Z`;
                })
                .join(' ')}`}
            />
          )}
          {shown.map((o, i) => {
            const orig = overlays[i] ?? o;
            const tone = TONE_VAR[o.tone ?? (o.kind === 'highlight' ? 'accent' : 'signal')];
            const active = o.id === activeId || o.id === hoverId;
            const showLabel = o.label && showsLabel(o.labels ?? labels, active);
            const common = {
              className: cx(s.ov, active && s.active, onOverlayClick && !panMode && s.clickable),
              style: { '--tone': tone } as React.CSSProperties,
              onClick: onOverlayClick && !panMode ? () => onOverlayClick(orig) : undefined,
              onPointerEnter: panMode ? undefined : () => hover(orig),
              onPointerLeave: panMode ? undefined : () => hover(null),
              tabIndex: focusable ? 0 : undefined,
              role: focusable ? 'button' : undefined,
              'aria-label': focusable ? o.title ?? o.label ?? o.id : undefined,
              onKeyDown: focusable ? (e: KeyboardEvent) => onOverlayKey(e, orig) : undefined,
              onFocus: focusable ? () => hover(orig) : undefined,
              onBlur: focusable ? () => hover(null) : undefined,
            };
            if (o.bbox && (o.kind === 'region' || o.kind === 'highlight' || !o.kind)) {
              const [x, y, w, h] = o.bbox;
              const pad = o.kind === 'highlight' ? 12 : 0;
              return (
                <g key={o.id} {...common}>
                  {o.title && <title>{o.title}</title>}
                  <rect
                    x={x - pad}
                    y={y - pad}
                    width={w + 2 * pad}
                    height={h + 2 * pad}
                    rx={6}
                    className={o.kind === 'highlight' ? s.highlight : s.region}
                    vectorEffect="non-scaling-stroke"
                  />
                  {showLabel && (
                    <g style={{ transform: `translate(${x - pad}px, ${y - pad}px) scale(var(--inv)) rotate(var(--unrot))` }}>
                      <OverlayLabel text={o.label!} dy={-8} anchor="above" />
                    </g>
                  )}
                </g>
              );
            }
            const at: Point | undefined = o.at ?? (o.bbox ? [o.bbox[0] + o.bbox[2] / 2, o.bbox[1] + o.bbox[3] / 2] : undefined);
            if (!at) return null;
            return (
              <g key={o.id} {...common}>
                {o.title && <title>{o.title}</title>}
                <g style={{ transform: `translate(${at[0]}px, ${at[1]}px) scale(var(--inv)) rotate(var(--unrot))` }}>
                  {o.kind === 'pin' ? (
                    <>
                      <path d="M0 0 C-7 -10 -10 -14 -10 -20 A10 10 0 1 1 10 -20 C10 -14 7 -10 0 0Z" className={s.pin} />
                      <circle cx={0} cy={-20} r={3.5} className={s.pinDot} />
                    </>
                  ) : (
                    <>
                      <circle r={16} className={s.hit} />
                      <circle r={active ? 9 : 7} className={s.point} />
                    </>
                  )}
                  {showLabel && <OverlayLabel text={o.label!} dx={14} dy={o.kind === 'pin' ? -20 : 0} anchor="right" />}
                </g>
              </g>
            );
          })}
        </g>
      </svg>

      {status === 'loading' && <div className={s.loading} role="status">Loading page…</div>}
      {status === 'error' && (
        <div className={s.loading} role="alert">
          This page image is missing. Run <code>npm run pages</code>.
        </div>
      )}
      {!ts && manifest && page != null && (
        <div className={s.loading} role="alert">No pyramid for pdf page {page}.</div>
      )}

      {toolbar && (
        <div className={s.toolbar} data-print="hide">
          {toolbarExtra}
          <div className={s.group}>
            <Tooltip content="Zoom out (−)">
              <Button size="sm" variant="ghost" iconOnly icon={<Minus />} onClick={() => zoomBy(1 / 1.5)}>Zoom out</Button>
            </Tooltip>
            <span className={s.zoom} aria-live="off">{zoomPct != null ? `${zoomPct}%` : 'n/a'}</span>
            <Tooltip content="Zoom in (+)">
              <Button size="sm" variant="ghost" iconOnly icon={<Plus />} onClick={() => zoomBy(1.5)}>Zoom in</Button>
            </Tooltip>
          </div>
          <div className={s.group}>
            <Tooltip content="Fit page (0)">
              <Button size="sm" variant="ghost" iconOnly icon={<Scan />} onClick={home}>Fit page</Button>
            </Tooltip>
            <Tooltip content="Rotate 90° (r)">
              <Button size="sm" variant="ghost" iconOnly icon={<RotateCw />} onClick={rotate}>Rotate</Button>
            </Tooltip>
            <Tooltip content={lineart ? 'Show original paper' : 'Match app theme'}>
              <Button
                size="sm"
                variant="ghost"
                iconOnly
                pressed={!lineart}
                icon={<ScanLine />}
                onClick={() => setMode(lineart ? 'paper' : 'auto')}
              >
                {lineart ? 'Show original paper' : 'Match app theme'}
              </Button>
            </Tooltip>
            {canFullscreen && (
              <Tooltip content={fullscreen ? 'Exit full screen' : 'Full screen'}>
                <Button size="sm" variant="ghost" iconOnly icon={fullscreen ? <Minimize /> : <Expand />} onClick={toggleFullscreen}>
                  {fullscreen ? 'Exit full screen' : 'Full screen'}
                </Button>
              </Tooltip>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

function OverlayLabel({ text, dx = 0, dy = 0, anchor }: { text: string; dx?: number; dy?: number; anchor: 'right' | 'above' }) {
  const w = text.length * 7.4 + 12;
  const h = 20;
  const x = anchor === 'right' ? dx : dx;
  const y = anchor === 'right' ? dy - h / 2 : dy - h;
  return (
    <g className={s.labelG}>
      <rect x={x} y={y} width={w} height={h} rx={4} className={s.labelBg} />
      <text x={x + 6} y={y + 14} className={s.labelText}>{text}</text>
    </g>
  );
}
