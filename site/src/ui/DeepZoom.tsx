import { lazy, Suspense } from 'react';
import type { DeepZoomProps } from './DeepZoomViewer.tsx';
import s from './DeepZoom.module.css';

export type { DeepZoomProps, DeepZoomOverlay, DeepZoomFocus, DeepZoomLabels, OverlayTone, OverlayKind } from './DeepZoomViewer.tsx';

// OpenSeadragon (~200 KB) is only downloaded when a viewer is first rendered.
const Viewer = lazy(() => import('./DeepZoomViewer.tsx').then((m) => ({ default: m.DeepZoomViewer })));

/**
 * Deep-zoom page viewer (lazy wrapper). See DeepZoomViewer.tsx for the full prop documentation.
 *
 *   <DeepZoom page={61} overlays={[{ id: 'q382', bbox: [x, y, w, h], label: 'Q382C', tone: 'accent' }]} focus={[x, y, w, h]} />
 */
export function DeepZoom(props: DeepZoomProps) {
  const h = props.height ?? '70vh';
  return (
    <Suspense fallback={<div className={s.lazyFallback} style={{ height: h }} role="img" aria-label={props.label ?? 'Loading page viewer'} />}>
      <Viewer {...props} />
    </Suspense>
  );
}
