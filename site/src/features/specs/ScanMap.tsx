import { useRef, useState, type ReactNode } from 'react';
import { Minus, Plus } from 'lucide-react';
import type OpenSeadragon from 'openseadragon';
import { Button, Card, DeepZoom, SourceChip } from '../../ui/index.ts';
import type { DeepZoomOverlay } from '../../ui/index.ts';
import type { Bbox, Point, SrcObject } from '../../lib/types.ts';
import { useMediaQuery } from '../../lib/utils.ts';
import { boxAround } from '../../lib/provenance.ts';
import s from './Specs.module.css';

export interface MapItem {
  id: string;
  label: string;
  at?: Point;
  bbox?: Bbox;
  focus?: Bbox;
}

export function ScanMap({ source, items, active, onSelect, children, label, tall = false, extra = [], controls }: {
  source: SrcObject;
  items: MapItem[];
  active?: string;
  onSelect: (id: string) => void;
  children: ReactNode;
  label: string;
  tall?: boolean;
  extra?: DeepZoomOverlay[];
  controls?: ReactNode;
}) {
  const compact = useMediaQuery('(max-width: 920px)');
  const inspector = useRef<HTMLDivElement>(null);
  const viewer = useRef<OpenSeadragon.Viewer>(null);
  const [zoom, setZoom] = useState<{ bbox: Bbox; count: number }>();
  const selected = items.find((item) => item.id === active);
  const selectionBox = selected?.focus ?? selected?.bbox ?? (selected?.at ? boxAround(selected.at, 310) : undefined);
  const whole = source.bbox;
  function nudgeZoom(factor: number) {
    const viewport = viewer.current?.viewport;
    viewport?.zoomBy(factor);
    viewport?.applyConstraints();
  }
  const overlays: DeepZoomOverlay[] = items.map((item) => ({
    id: item.id, at: item.at, bbox: item.bbox, label: item.label, title: item.label,
    kind: item.bbox ? 'region' : 'point', tone: item.id === active ? 'accent' : 'signal',
  }));

  return (
    <div className={s.mapGrid}>
      <div className={s.mapMain}>
        <DeepZoom page={source.pdfPage} height={tall ? 'clamp(390px, 64vh, 620px)' : 'clamp(176px, 46cqi, 460px)'}
          className={s.scan} toolbar={false} label={label} wheelZoom={false} onReady={(instance) => { viewer.current = instance; }}
          focus={zoom?.bbox ?? whole} focusKey={zoom?.count}
          overlays={[...overlays, ...extra]} labels="none" activeId={active}
          onOverlayClick={(overlay) => {
            onSelect(overlay.id);
            if (compact) inspector.current?.scrollIntoView({ block: 'nearest' });
          }} />
        <div className={s.mapToolbar}>
          <Button iconOnly icon={<Minus />} onClick={() => nudgeZoom(0.8)}>Zoom out</Button>
          <Button iconOnly icon={<Plus />} onClick={() => nudgeZoom(1.25)}>Zoom in</Button>
          {whole && <Button size="sm" onClick={() => setZoom({ bbox: whole, count: (zoom?.count ?? 0) + 1 })}>Fit drawing</Button>}
          <Button size="sm" disabled={!selectionBox}
            onClick={() => selectionBox && setZoom({ bbox: selectionBox, count: (zoom?.count ?? 0) + 1 })}>
            Zoom to selection
          </Button>
          <SourceChip src={source} />
        </div>
      </div>
      <aside ref={inspector} className={s.mapDetail}>
        <Card className={s.inspector}>
          {controls}
          <div aria-live="polite" className={s.selectionLabel}>
            {selected && <span className="label">Selected on drawing</span>}
          </div>
          {children}
        </Card>
      </aside>
    </div>
  );
}
