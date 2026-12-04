/*
 * The home-page DSP-A1: a static SVG poster first, then (when the device can afford it) the shared 3D unit
 * (lib/three3d/unit) loaded after first paint, in its own chunk. Hotspots are real links and buttons laid over
 * the canvas, so they work with a keyboard and a screen reader.
 */
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router';
import { TriangleAlert } from 'lucide-react';
import { loadData } from '../../../lib/data.ts';
import { links } from '../../../lib/links.ts';
import { AC_OUTLETS } from '../../../lib/safety-facts.ts';
import { CANVAS_CLASS, HotspotLayer, OptIn3D, Viewer3D, useLazy3D, type HotspotItem, type HotspotLayerHandle, type Projected } from '../../../lib/three3d/index.ts';
import { INSIDE } from '../../../lib/three3d/unit/measurements.ts';
import { Button, Segmented, SourceChip } from '../../../ui/index.ts';
import { FALLBACK_PROGRAMS, FINISHES, HOTSPOTS, MM, flLine, type Finish, type Hotspot, type View } from './model.ts';
import { Poster, posterBox } from './Poster.tsx';
import s from './Hero3D.module.css';

interface DspPrograms {
  programs?: { group?: string; name?: string }[];
}

async function loadPrograms(): Promise<[string, string][]> {
  try {
    const d = await loadData<DspPrograms>('manual/dsp-programs');
    const list = (d.programs ?? [])
      .filter((p) => p.group && p.name)
      .map((p) => [flLine(p.group!), flLine(p.name!)] as [string, string]);
    if (!list.length) return FALLBACK_PROGRAMS;
    // start where the manual's drawing does: MOVIE THEATER 1, Spectacle
    const i = Math.max(0, list.findIndex(([, b]) => /Spectacle/.test(b)));
    return [...list.slice(i), ...list.slice(0, i)];
  } catch {
    return FALLBACK_PROGRAMS;
  }
}

/** Inside hotspot id to the unit's part id. */
const PART_OF: Record<string, string> = {
  'b-transformer': 'xfmr', 'b-heatsink-l': 'hs-l', 'b-heatsink-r': 'hs-r',
  ...Object.fromEntries(INSIDE.map((p) => [`b-${p.id}`, p.id])),
};
const SPOT_OF = Object.fromEntries(Object.entries(PART_OF).map(([k, v]) => [v, k]));

/** Inside anchors sit on top of the part as measured (pdf p.8), so they follow the model. */
function insideAnchor(h: Hotspot): [number, number, number] {
  const p = INSIDE.find((q) => q.id === PART_OF[h.id]);
  if (!p) return h.inside!;
  if (h.id === 'b-main1') return h.inside!; // the open area right of VIDEO (5)
  return [(p.x0 + p.x1) / 2, (p.z0 + p.z1) / 2, p.y1 + 2];
}

const VIEWS: { value: View; label: string }[] = [
  { value: 'front', label: 'Front' },
  { value: 'door', label: 'Open the door' },
  { value: 'inside', label: 'Look inside' },
  { value: 'rear', label: 'Rear' },
];

type HeroView = import('../../../lib/three3d/unit/index.ts').UnitView;

export function HeroUnit() {
  const navigate = useNavigate();
  const [view, setView] = useState<View>('front');
  const [finish, setFinish] = useState<Finish>('gold');
  const [active, setActive] = useState<string | null>(null);
  const layer = useRef<HotspotLayerHandle>(null);
  const viewRef = useRef(view);
  viewRef.current = view;
  const finishRef = useRef(finish);
  finishRef.current = finish;

  const onProject = useCallback((list: Projected[]) => layer.current?.update(list), []);

  const mount = useCallback(async (canvas: HTMLCanvasElement, ctx: { reducedMotion: boolean; onLost: () => void }) => {
    const [{ createUnitView, POSES }, programs] = await Promise.all([import('../../../lib/three3d/unit/index.ts'), loadPrograms()]);
    const v0 = viewRef.current;
    const v = await createUnitView({
      canvas,
      reducedMotion: ctx.reducedMotion,
      onLost: ctx.onLost,
      finish: finishRef.current,
      market: 'RT',
      // the boards are built the first time someone looks inside
      inside: 'lazy',
      pose: POSES[v0],
      door: v0 === 'door' ? 1 : 0,
      lid: v0 === 'inside' ? 1 : 0,
      onProject,
      onPickPart: (id) => {
        const h = HOTSPOTS.find((x) => x.id === SPOT_OF[id]);
        if (h?.to) navigate(h.to);
      },
      onHoverPart: (id) => setActive(id ? SPOT_OF[id] ?? null : null),
    });
    const st = v.unit.state;
    v.setAnchors(HOTSPOTS.map((h) => {
      const when = () => {
        if (!h.views.includes(viewRef.current)) return false;
        if (h.inside) return st.lid > 0.85;
        if (h.views.length === 1 && h.views[0] === 'door') return st.door > 0.8;
        if (h.id === 'door') return st.door < 0.1;
        return true;
      };
      if (h.front) return { id: h.id, front: h.front, when };
      if (h.inside) return { id: h.id, inside: insideAnchor(h), when };
      return { id: h.id, rear: [h.rear![0], h.rear![1], 4], when };
    }));
    // slowly cycle the sound program on the display (never with reduced motion)
    let i = 0;
    const timer = ctx.reducedMotion || programs.length < 2 ? 0 : window.setInterval(() => {
      if (!v.stage.running()) return;
      i = (i + 1) % programs.length;
      const [a, b] = programs[i]!;
      v.unit.setDisplay({ line1: a, line2: b, decoder: /DGTL|DOLBY|DTS/.test(a + b) ? 'DIGITAL' : i % 3 === 0 ? 'PRO LOGIC' : 'DSP' });
    }, 3600);
    return {
      view: v,
      dispose() {
        clearInterval(timer);
        v.dispose();
      },
    } satisfies { view: HeroView; dispose(): void };
  }, [onProject, navigate]);

  const lazy = useLazy3D({ flag: 'hero3d', mount, canvasClassName: CANVAS_CLASS });
  const api = lazy.api?.view ?? null;
  const is3d = lazy.mode === '3d';

  useEffect(() => {
    if (!api) return;
    void import('../../../lib/three3d/unit/index.ts').then(({ POSES }) => api.setPose(POSES[view]));
    api.setDoor(view === 'door' ? 1 : 0);
    api.setLid(view === 'inside' ? 1 : 0);
  }, [api, view]);
  useEffect(() => api?.unit.setFinish(finish), [api, finish]);
  useEffect(() => {
    const part = active ? PART_OF[active] : undefined;
    api?.unit.highlight(part ? [part] : null);
  }, [api, active]);

  const posterView: View = view === 'door' ? 'door' : 'front';
  const cheeks = finish !== 'black';
  const items = useMemo<HotspotItem[]>(() => {
    const box = posterBox(cheeks);
    return HOTSPOTS
      .filter((h) => (is3d ? true : Boolean(h.front) && h.views.includes(posterView)))
      .map((h) => ({
        id: h.id, label: h.label, short: h.short, what: h.what, to: h.to, danger: h.danger, chip: Boolean(h.inside),
        poster: h.front ? { left: ((box.x0 + h.front[0]) / box.w) * 100, top: (h.front[1] / MM.H) * 100 } : undefined,
      }));
  }, [is3d, posterView, cheeks]);

  const choose = (v: View) => {
    setActive(null);
    setView(v);
  };
  const onSelect = (item: HotspotItem) => {
    if (HOTSPOTS.find((h) => h.id === item.id)?.action === 'door') choose('door');
  };

  const width = FINISHES.find((f) => f.id === finish)!.width;

  return (
    <figure className={s.hero} aria-label="The DSP-A1, front panel. Select a control to read what it does.">
      <Viewer3D state={lazy} className={s.stage} label="DSP-A1 model. Arrow keys turn it."
        onNudge={(y, p) => api?.nudge(y, p)} dragHint={view === 'inside' ? false : 'Drag to turn'}
        poster={(
          <div className={s.poster}>
            <div className={cheeks ? `${s.posterFrame} ${s.posterWide}` : s.posterFrame}>
              <Poster doorOpen={posterView === 'door'} line1="MOVIE THEATER 1" line2="DGTL Spectacle" cheeks={cheeks} />
              {!is3d && <HotspotLayer items={items} mode="poster" active={active} onActive={setActive} onSelect={onSelect} />}
            </div>
          </div>
        )}>
        {is3d && <HotspotLayer items={items} mode="live" handle={layer} active={active} onActive={setActive} onSelect={onSelect} />}
      </Viewer3D>

      <div className={s.toolbar} data-print="hide">
        {is3d ? (
          <Segmented<View> options={VIEWS} value={view} onChange={choose} label="View" size="sm" wrap />
        ) : (
          <div className={s.toolbarGroup}>
            <Segmented<View> options={VIEWS.slice(0, 2)} value={posterView} onChange={choose} label="View" size="sm" />
            <Button size="sm" variant="ghost" to="/specs/inside">Look inside</Button>
            <Button size="sm" variant="ghost" to="/specs/rear">Rear panel</Button>
          </div>
        )}
        {is3d && (
          <Segmented<Finish> options={FINISHES.map((f) => ({ value: f.id, label: f.label }))} value={finish} onChange={setFinish}
            label="Finish" size="sm" />
        )}
        <OptIn3D state={lazy} />
      </div>

      {is3d && view === 'rear' && (
        <p className={s.hint}>
          <TriangleAlert size={16} aria-hidden="true" className={s.hintIcon} />
          <span><strong>{AC_OUTLETS.title}.</strong> It stays live in standby, so unplug the amplifier before you touch it. <SourceChip src={AC_OUTLETS.src} what="AC outlets" /></span>
        </p>
      )}
      {is3d && view === 'inside' && (
        <p className={s.hint}>
          <TriangleAlert size={16} aria-hidden="true" className={s.hintIcon} />
          <span>
            <strong>Mains voltage and stored charge inside.</strong> Select a board to open its page.<span className={s.phoneHint}> On a phone, tap a dot to see its name first.</span> <Link to={links.safety()}>Read the safety page</Link> before the cover comes off.
          </span>
        </p>
      )}

      <figcaption className={s.caption}>
        <span>Illustration, not to scale.</span>
        <span className="mono">{width} × {MM.H} × {MM.D} mm · {FINISHES.find((f) => f.id === finish)!.label}{finish !== 'black' && ', wood side panels'}</span>
        {!is3d && <span>Front panel after the manual's cover drawing.</span>}
      </figcaption>
    </figure>
  );
}
