/*
 * 3D inside view for /specs/inside: the shared unit with the lid off, the boards as populated slabs where the
 * INTERNAL VIEW drawing (pdf p.8) puts them, and a hotspot on each numbered callout. Selecting a board here
 * or on the 2D drawing sets the same `board` URL field, so both views follow each other.
 */
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link } from 'react-router';
import { links } from '../../lib/links.ts';
import { CANVAS_CLASS, HotspotLayer, OptIn3D, Viewer3D, useLazy3D, type HotspotItem, type HotspotLayerHandle, type Projected } from '../../lib/three3d/index.ts';
import { CALLOUT_PART, INSIDE, insidePx } from '../../lib/three3d/unit/measurements.ts';
import { InsidePoster, PosterFrame, insidePosterPct } from '../../lib/three3d/unit/Posters.tsx';
import { Callout } from '../../ui/index.ts';
import type { InsideData } from './data.ts';
import { useField } from './Shared.tsx';
import s from './Specs3D.module.css';

type UnitView = import('../../lib/three3d/unit/index.ts').UnitView;

/** Boards at mains potential or holding the big supply charge. */
const DANGER = new Set([1, 7]);

interface Spot extends HotspotItem {
  x: number;
  z: number;
  h: number;
  part: string;
}

export function Inside3D({ data, names }: { data: InsideData; names: Record<number, string> }) {
  const [requested, select] = useField('board', '');
  const [active, setActive] = useState<string | null>(null);
  const layer = useRef<HotspotLayerHandle>(null);

  const spots = useMemo<Spot[]>(() => (data.callouts ?? []).flatMap((c) => {
    const part = INSIDE.find((p) => p.id === CALLOUT_PART[c.n]);
    if (!part || !c.target) return [];
    // the end of the callout's leader line on p.8, raised to the top of the part
    const [x, z] = insidePx(c.target[0], c.target[1]);
    const label = c.label.replace(/^P\.C\.B\.\s*/, '');
    return [{
      id: String(c.n), label: `${c.n}. ${label}`, short: `${c.n} ${label}`, what: names[c.n], chip: true,
      danger: DANGER.has(c.n), x, z, h: part.y1 + 3, part: part.id, poster: insidePosterPct(x, z),
    }];
  }), [data, names]);

  const onProject = useCallback((list: Projected[]) => layer.current?.update(list), []);
  const byPart = useMemo(() => Object.fromEntries(spots.map((sp) => [sp.part, sp.id])), [spots]);
  const byPartRef = useRef(byPart);
  byPartRef.current = byPart;
  const selectRef = useRef(select);
  selectRef.current = select;

  const mount = useCallback(async (canvas: HTMLCanvasElement, ctx: { reducedMotion: boolean; onLost: () => void }) => {
    const { createUnitView, POSES } = await import('../../lib/three3d/unit/index.ts');
    return createUnitView({
      canvas, reducedMotion: ctx.reducedMotion, onLost: ctx.onLost, onProject,
      finish: 'black', lid: 1, pose: POSES.insideTop, pitchMin: 0.35, yawRange: 0.9, margin: 0.98,
      onPickPart: (part) => {
        const id = byPartRef.current[part];
        if (id) selectRef.current(id);
      },
      onHoverPart: (part) => setActive(part ? byPartRef.current[part] ?? null : null),
    });
  }, [onProject]);
  const lazy = useLazy3D<UnitView>({ flag: 'inside3d', mount, canvasClassName: CANVAS_CLASS });
  const view = lazy.api;
  const is3d = lazy.mode === '3d';

  useEffect(() => view?.setAnchors(spots.map((sp) => ({ id: sp.id, inside: [sp.x, sp.z, sp.h] }))), [view, spots]);
  useEffect(() => {
    const parts = [requested, active].map((id) => spots.find((sp) => sp.id === id)?.part).filter((p): p is string => Boolean(p));
    view?.unit.highlight(parts.length ? [...new Set(parts)] : null);
  }, [view, spots, requested, active]);

  const layerProps = {
    items: spots as HotspotItem[], active, onActive: setActive, selected: requested || null,
    onSelect: (it: HotspotItem) => select(it.id), cardHint: () => 'Select to show it below',
  };

  return (
    <section className={s.block} aria-label="3D inside view">
      <Viewer3D state={lazy} className={s.stageInside} label="DSP-A1 with the cover off, from above. Arrow keys turn it."
        onNudge={(y, p) => view?.nudge(y, p)}
        poster={<PosterFrame aspect={435 / 473}>
          <InsidePoster />
          {!is3d && <HotspotLayer {...layerProps} mode="poster" />}
        </PosterFrame>}>
        {is3d && <HotspotLayer {...layerProps} mode="live" handle={layer} />}
      </Viewer3D>
      <div className={s.bar}>
        <p className={s.note}>Illustration, not to scale. Board positions from the internal view drawing; heights and parts on the boards are illustrative.
          <span className={s.phoneHint}> Tap a dot to see the board's name, tap again to select it.</span></p>
        <OptIn3D state={lazy} />
      </div>
      <Callout tone="danger" title="Mains voltage and stored charge">
        VIDEO (6) carries mains whenever the amplifier is plugged in, and MAIN (3) stores the power-amp supply charge after switch-off (red markers).
        {' '}<Link to={links.safety()}>Read the safety page</Link> before the cover comes off.
      </Callout>
    </section>
  );
}
