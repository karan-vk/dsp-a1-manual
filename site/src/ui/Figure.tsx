import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { Maximize2 } from 'lucide-react';
import { useManifest, getPage, tileBase } from '../lib/pages.ts';
import { openSource } from '../lib/provenance.ts';
import { useSettings } from '../lib/settings.ts';
import { cx } from '../lib/utils.ts';
import type { Bbox, Point } from '../lib/types.ts';
import { SourceChip } from './SourceChip.tsx';
import s from './Figure.module.css';

export interface FigureHotspot {
  id: string;
  bbox?: Bbox;
  at?: Point;
  label?: string;
  tone?: 'accent' | 'signal' | 'danger' | 'ok';
  onClick?: () => void;
  /** Always show `label` on the figure (not only as a tooltip). Overrides Figure `labels`. */
  showLabel?: boolean;
}

export interface FigureProps {
  /** PDF page number. */
  page: number;
  /** Region of the page in 300-dpi page pixels. Omit for the whole page. */
  bbox?: Bbox;
  /** Required alt text describing what the crop shows. */
  alt: string;
  caption?: ReactNode;
  hotspots?: FigureHotspot[];
  /** 'always' prints every hotspot label on the figure; default 'hover' (tooltip only). */
  labels?: 'always' | 'hover';
  /** Max rendered height in CSS px (default 520). */
  maxHeight?: number;
  /** Force original paper rendering (default: follows the user's viewer setting). */
  paper?: boolean;
  /** Hide the "open source" button and chip. */
  noSource?: boolean;
  className?: string;
}

/**
 * A crop of an original page rendered from the tile pyramid at the resolution the screen needs,
 * with theme-aware line-art treatment, caption, provenance chip and optional hotspots.
 *   <Figure page={10} bbox={[180, 1900, 2100, 1300]} alt="Idling current test points" caption="Test points" />
 */
export function Figure({ page, bbox, alt, caption, hotspots, labels = 'hover', maxHeight = 520, paper, noSource, className }: FigureProps) {
  const manifest = useManifest();
  const entry = getPage(manifest, page);
  const paperSetting = useSettings((st) => st.paper);
  const isPaper = paper ?? paperSetting;
  const boxRef = useRef<HTMLDivElement>(null);
  const [cw, setCw] = useState(0);

  useEffect(() => {
    const el = boxRef.current;
    if (!el) return;
    const ro = new ResizeObserver(([e]) => setCw(Math.floor(e!.contentRect.width)));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const crop: Bbox | null = entry ? bbox ?? [0, 0, entry.width, entry.height] : null;

  const layout = useMemo(() => {
    if (!entry || !crop || cw === 0) return null;
    const [bx, by, bw, bh] = crop;
    const scale = Math.min(cw / bw, maxHeight / bh);
    const dw = Math.round(bw * scale);
    const dh = Math.round(bh * scale);
    const dpr = Math.min(window.devicePixelRatio || 1, 3);
    const maxLevel = Math.ceil(Math.log2(Math.max(entry.width, entry.height)));
    const need = Math.min(1, scale * dpr);
    // smallest pyramid level whose scale >= need
    let level = maxLevel;
    while (level > 0 && 2 ** (level - 1 - maxLevel) >= need) level--;
    const ls = 2 ** (level - maxLevel);
    const lw = Math.ceil(entry.width * ls);
    const lh = Math.ceil(entry.height * ls);
    const T = manifest?.tileSize ?? 512;
    const O = manifest?.overlap ?? 1;
    const x0 = bx * ls, y0 = by * ls, x1 = (bx + bw) * ls, y1 = (by + bh) * ls;
    const tiles: { key: string; url: string; left: number; top: number; w: number; h: number }[] = [];
    const cols = Math.ceil(lw / T), rows = Math.ceil(lh / T);
    for (let r = Math.max(0, Math.floor(y0 / T)); r <= Math.min(rows - 1, Math.floor((y1 - 0.01) / T)); r++) {
      for (let c = Math.max(0, Math.floor(x0 / T)); c <= Math.min(cols - 1, Math.floor((x1 - 0.01) / T)); c++) {
        const sx = c * T - (c > 0 ? O : 0);
        const sy = r * T - (r > 0 ? O : 0);
        const ex = Math.min(lw, (c + 1) * T + (c < cols - 1 ? O : 0));
        const ey = Math.min(lh, (r + 1) * T + (r < rows - 1 ? O : 0));
        tiles.push({ key: `${level}-${c}-${r}`, url: `${tileBase(page)}${level}/${c}_${r}.${manifest?.format ?? 'webp'}`, left: sx - x0, top: sy - y0, w: ex - sx, h: ey - sy });
      }
    }
    return { dw, dh, k: scale / ls, tiles, scale };
  }, [entry, crop?.join(','), cw, maxHeight, manifest, page]); // eslint-disable-line react-hooks/exhaustive-deps

  const open = () => crop && openSource({ pdfPage: page, bbox: bbox ?? undefined, manualPage: entry?.manualPage ?? undefined });

  return (
    <figure className={cx(s.figure, className)}>
      <div ref={boxRef} className={s.measure}>
        <div
          className={cx(s.frame, isPaper ? s.paper : s.lineart)}
          style={layout ? { width: layout.dw, height: layout.dh } : { height: Math.min(maxHeight, 240) }}
          role="img"
          aria-label={alt}
        >
          {layout && <TileCanvas layout={layout} />}
          {layout && crop && hotspots && hotspots.length > 0 && (
            <svg className={s.hot} viewBox={`${crop[0]} ${crop[1]} ${crop[2]} ${crop[3]}`} preserveAspectRatio="none">
              {hotspots.map((h) => {
                const tone = `var(--${h.tone ?? 'signal'})`;
                const r = 9 / layout.scale;
                const content = h.bbox ? (
                  <rect x={h.bbox[0]} y={h.bbox[1]} width={h.bbox[2]} height={h.bbox[3]} rx={4 / layout.scale} style={{ stroke: tone, fill: tone }} className={s.hRect} vectorEffect="non-scaling-stroke" />
                ) : h.at ? (
                  <circle cx={h.at[0]} cy={h.at[1]} r={r} style={{ stroke: tone, fill: tone }} className={s.hDot} vectorEffect="non-scaling-stroke" />
                ) : null;
                return h.onClick ? (
                  <a
                    key={h.id}
                    href="#"
                    role="button"
                    aria-label={h.label ?? h.id}
                    onClick={(e) => {
                      e.preventDefault();
                      h.onClick!();
                    }}
                    className={s.hLink}
                  >
                    <title>{h.label}</title>
                    {content}
                  </a>
                ) : (
                  <g key={h.id}>
                    <title>{h.label}</title>
                    {content}
                  </g>
                );
              })}
            </svg>
          )}
          {layout && crop && hotspots?.some((h) => h.label && (h.showLabel ?? labels === 'always')) && (
            <div className={s.hLabels} aria-hidden="true">
              {hotspots
                .filter((h) => h.label && (h.showLabel ?? labels === 'always') && (h.bbox || h.at))
                .map((h) => {
                  const x = h.bbox ? h.bbox[0] : h.at![0] + 12 / layout.scale;
                  const y = h.bbox ? h.bbox[1] : h.at![1];
                  return (
                    <span
                      key={h.id}
                      className={s.hLabel}
                      data-tone={h.tone ?? 'signal'}
                      data-anchor={h.bbox ? 'box' : 'dot'}
                      style={{ left: `${((x - crop[0]) / crop[2]) * 100}%`, top: `${((y - crop[1]) / crop[3]) * 100}%` }}
                    >
                      {h.label}
                    </span>
                  );
                })}
            </div>
          )}
          {!noSource && entry && (
            <button type="button" className={s.expand} onClick={open} aria-label="Open the original page at this spot" data-print="hide">
              <Maximize2 aria-hidden="true" />
            </button>
          )}
          {!entry && manifest && <span className={s.missing}>pdf page {page} not available</span>}
        </div>
      </div>
      {(caption || !noSource) && (
        <figcaption className={s.caption}>
          {caption && <span className={s.captionText}>{caption}</span>}
          {!noSource && <SourceChip src={{ pdfPage: page, bbox }} />}
        </figcaption>
      )}
    </figure>
  );
}

interface Layout {
  dw: number;
  dh: number;
  k: number;
  tiles: { key: string; url: string; left: number; top: number; w: number; h: number }[];
}

/**
 * Composes the pyramid tiles of the crop on one canvas. (A stack of <img> tiles under a CSS filter rendered
 * some tiles unfiltered in Chrome; a single canvas element filters reliably.)
 */
function TileCanvas({ layout }: { layout: Layout }) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const c = ref.current;
    if (!c) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 3);
    c.width = Math.round(layout.dw * dpr);
    c.height = Math.round(layout.dh * dpr);
    const ctx = c.getContext('2d');
    if (!ctx) return;
    ctx.imageSmoothingQuality = 'high';
    let live = true;
    const f = layout.k * dpr;
    // draw once, after every tile has loaded (incremental draws left the filtered result stale in Chrome)
    Promise.all(
      layout.tiles.map(
        (t) =>
          new Promise<HTMLImageElement | null>((ok) => {
            const img = new Image();
            img.onload = () => ok(img);
            img.onerror = () => ok(null);
            img.src = t.url;
          }),
      ),
    ).then((imgs) => {
      if (!live) return;
      imgs.forEach((img, i) => {
        const t = layout.tiles[i]!;
        if (img) ctx.drawImage(img, t.left * f, t.top * f, t.w * f, t.h * f);
      });
    });
    return () => {
      live = false;
    };
  }, [layout]);
  return <canvas ref={ref} className={s.art} style={{ width: layout.dw, height: layout.dh }} aria-hidden="true" />;
}
