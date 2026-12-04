/*
 * 3D rear panel for /specs/rear: the shared unit turned round, with every connection, switch, label and outlet
 * from rear-panels.json as a DOM hotspot. Selecting one sets the same `jack` URL field as the 2D drawing below,
 * so both stay in sync. Poster first (an SVG drawn from the same measurements); 3D loads in its own chunk.
 */
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { slug } from '../../lib/links.ts';
import { AC_OUTLETS, SW701 } from '../../lib/safety-facts.ts';
import { CANVAS_CLASS, HotspotLayer, OptIn3D, Viewer3D, useLazy3D, type HotspotItem, type HotspotLayerHandle, type Projected } from '../../lib/three3d/index.ts';
import type { RearMarket } from '../../lib/three3d/unit/measurements.ts';
import { PosterFrame, RearPoster, rearPosterPct } from '../../lib/three3d/unit/Posters.tsx';
import { featurePoint, rearMapper } from '../../lib/three3d/unit/rear-map.ts';
import { Callout, SourceChip } from '../../ui/index.ts';
import type { PanelItem, RearData } from './data.ts';
import { useField } from './Shared.tsx';
import s from './Specs3D.module.css';

type UnitView = import('../../lib/three3d/unit/index.ts').UnitView;
type RearMark = import('../../lib/three3d/unit/index.ts').RearMark;

interface Spot extends HotspotItem {
  u: number;
  v: number;
  /** Size of the outline mark in mm. */
  w: number;
  h: number;
  dz: number;
}

const UNSWITCHED = /UNSWITCHED/;
const CORD = /power cord|^MAINS$/;
const IMPEDANCE = /^IMPEDANCE SELECTOR/;

/** How far a hotspot stands off the panel (mm): the binding posts stand proud, jacks a little. */
function standOff(f: PanelItem): number {
  if (/^spk-(main|center|front|rear)$/.test(f.id ?? '')) return 16;
  return f.jacks?.length ? 9 : 5;
}

export function Rear3D({ features, market, data }: { features: PanelItem[]; market: RearMarket; data: RearData }) {
  const [requested, select] = useField('jack', '');
  const [active, setActive] = useState<string | null>(null);
  const layer = useRef<HotspotLayerHandle>(null);
  const [id] = requested.split(':');

  const spots = useMemo<Spot[]>(() => {
    const map = rearMapper(features, market === 'RT');
    const out: Spot[] = [];
    features.forEach((f, index) => {
      const fid = f.id ?? (slug(f.label) || `point-${index}`);
      const pt = featurePoint(f);
      if (!pt) return;
      const [u, v] = map.toMm(pt);
      const size = f.bbox ? [f.bbox[2] / map.pxPerMm, f.bbox[3] / map.pxPerMm] : [14, 14];
      out.push({
        id: fid, label: f.label, what: f.what ?? f.beginner, u, v, w: size[0]!, h: size[1]!, dz: standOff(f),
        danger: UNSWITCHED.test(f.label) || CORD.test(f.label), poster: rearPosterPct(u, v),
      });
      if (fid === id) for (const j of f.jacks ?? []) {
        const [ju, jv] = map.toMm(j.at);
        out.push({
          id: `${fid}:${slug(j.signal)}`, label: `${f.label}: ${j.signal}`, short: j.signal, chip: true, u: ju, v: jv, w: 12, h: 12,
          dz: standOff(f) + 2, poster: rearPosterPct(ju, jv),
        });
      }
    });
    return out;
  }, [features, market, id]);

  const marks = useMemo<RearMark[]>(() => {
    const list: RearMark[] = [];
    for (const sp of spots) {
      if (sp.danger && UNSWITCHED.test(sp.label)) list.push({ u: sp.u, v: sp.v, w: 17, h: 25, tone: 'danger' });
      if (market === 'C' && IMPEDANCE.test(sp.label)) list.push({ u: sp.u, v: sp.v, w: sp.w, h: sp.h, tone: 'accent' });
    }
    const cur = spots.find((sp) => sp.id === requested) ?? spots.find((sp) => sp.id === id);
    if (cur) list.push({ u: cur.u, v: cur.v, w: Math.max(10, cur.w), h: Math.max(10, cur.h), tone: 'signal' });
    return list;
  }, [spots, market, requested, id]);

  const onProject = useCallback((list: Projected[]) => layer.current?.update(list), []);
  const mount = useCallback(async (canvas: HTMLCanvasElement, ctx: { reducedMotion: boolean; onLost: () => void }) => {
    const { createUnitView, POSES } = await import('../../lib/three3d/unit/index.ts');
    return createUnitView({
      canvas, reducedMotion: ctx.reducedMotion, onLost: ctx.onLost, onProject,
      finish: 'black', market, inside: false,
      // a wide stage is height-bound and can sit closer; a narrow (phone) stage needs the whole width
      pose: { ...POSES.rearFlat, zoom: canvas.clientWidth / Math.max(1, canvas.clientHeight) < 2.2 ? 1.02 : 0.9 }, yawRange: 0.7, pitchMax: 0.7, margin: 0.98,
    });
    // the market goes through setMarket once mounted
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [onProject]);
  const lazy = useLazy3D<UnitView>({ flag: 'rear3d', mount, canvasClassName: CANVAS_CLASS });
  const view = lazy.api;
  const is3d = lazy.mode === '3d';

  useEffect(() => view?.unit.setMarket(market), [view, market]);
  useEffect(() => view?.setAnchors(spots.map((sp) => ({ id: sp.id, rear: [sp.u, sp.v, sp.dz] }))), [view, spots]);
  useEffect(() => view?.unit.markRear(marks), [view, marks]);

  const items: HotspotItem[] = spots;
  const live = UNSWITCHED.test(features.map((f) => f.label).join('\n'));
  const impSelected = IMPEDANCE.test(spots.find((sp) => sp.id === id)?.label ?? '');

  return (
    <section className={s.block} aria-label="3D rear panel">
      <Viewer3D state={lazy} className={s.stageRear} label={`DSP-A1 rear panel, ${market === 'RT' ? 'R/T' : market} version. Arrow keys turn it.`}
        onNudge={(y, p) => view?.nudge(y, p)}
        poster={<PosterFrame aspect={435 / 170}>
          <RearPoster market={market} />
          {!is3d && <HotspotLayer items={items} mode="poster" small active={active} onActive={setActive} selected={requested || null}
            onSelect={(it) => select(it.id)} cardHint={() => 'Select to show it below'} />}
        </PosterFrame>}>
        {is3d && <HotspotLayer items={items} mode="live" small handle={layer} active={active} onActive={setActive} selected={requested || null}
          onSelect={(it) => select(it.id)} cardHint={() => 'Select to show it below'} />}
      </Viewer3D>
      <div className={s.bar}>
        <p className={s.note}>
          Illustration, not to scale. Seen from behind.
          {market !== 'RT' && ' This market’s drawing shows only the right part of the panel; the left part follows the R/T drawing.'}
        </p>
        <OptIn3D state={lazy} />
      </div>
      {live && (
        <Callout tone="danger" title={AC_OUTLETS.title}>
          Marked in red on the model. It stays live in standby, so unplug the amplifier before you touch it. <SourceChip src={AC_OUTLETS.src} what="AC outlets" />
        </Callout>
      )}
      {market === 'C' && (
        <Callout tone="warn" title={SW701.title}>
          The IMPEDANCE SELECTOR is marked on the model. {SW701.text} <SourceChip src={SW701.src} what="SW701 on the DSP (6) sheet" />
        </Callout>
      )}
      {impSelected && market !== 'C' && data.impedanceSelectorWarning && (
        <Callout tone="warn" title="Switch off before moving the IMPEDANCE SELECTOR">
          {data.impedanceSelectorWarning.text} <SourceChip src={data.impedanceSelectorWarning.src} />
        </Callout>
      )}
    </section>
  );
}
