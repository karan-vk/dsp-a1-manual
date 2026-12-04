/*
 * Interactive exploded view of the chassis (manual p.79-80, parts list p.81-84): the same unit model pulled apart
 * the way the EXPLODED VIEW lays it out, with the drawing's balloons as hotspots. Selecting a balloon shows its
 * parts-list rows and links to the parts page, where each row has its Buy panel.
 */
import { useCallback, useEffect, useMemo, useRef, useState, type ChangeEvent } from 'react';
import { Link } from 'react-router';
import { ShoppingCart } from 'lucide-react';
import { addToBom } from '../../lib/bom.ts';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import { appliesToMarket } from '../../lib/markets.ts';
import { useMarket } from '../../lib/settings.ts';
import { CANVAS_CLASS, HotspotLayer, OptIn3D, Viewer3D, useLazy3D, type HotspotItem, type HotspotLayerHandle, type Projected } from '../../lib/three3d/index.ts';
import { FINISHES, type Finish } from '../../lib/three3d/unit/measurements.ts';
import { PosterFrame } from '../../lib/three3d/unit/Posters.tsx';
import { BALLOONS, RIG_PART, SCREWS, balloonId, type RigPartId, type V3 } from '../../lib/three3d/unit/rig-data.ts';
import { Button, Callout, Segmented, SourceChip } from '../../ui/index.ts';
import { ExplodedPoster, explodedProjection } from './Posters3D.tsx';
import s from './Dis3D.module.css';

type DisView = import('./scene3d.ts').DisView;

interface MechRow {
  id: string;
  ref?: string;
  partNo?: string;
  desc?: string;
  remarks?: string;
  markets?: string;
  marketsParsed?: string[];
  finishCodes?: string[];
  src?: [number, number, number, number, number];
}
interface MechFile { rows?: MechRow[] }

const CODE: Record<Finish, string> = { black: 'BL', titanium: 'TI', gold: 'GD' };
const EXPLODED_SRC = { pdfPage: 79, manualPage: '92-93', bbox: [405, 306, 4040, 2984] as [number, number, number, number] };

const SHUT_HIDDEN = new Set<string>(['xfmr', 'fan', 'hsL', 'hsR', 'frameRU', 'frameLS', 'rear', 'bottom', 'feet']);

/** Becomes true once the element is within a screen of the viewport (load the 3D view only then). */
function useNear<T extends Element>() {
  const ref = useRef<T>(null);
  const [near, setNear] = useState(false);
  useEffect(() => {
    const el = ref.current;
    if (!el || near) return;
    const io = new IntersectionObserver((en) => en.some((e) => e.isIntersecting) && setNear(true), { rootMargin: '600px 0px' });
    io.observe(el);
    return () => io.disconnect();
  }, [near]);
  return [ref, near] as const;
}

/**
 * The section sits far down the page: its poster, balloons and parts rows are only rendered once it is near, so
 * they add nothing to the page's first render. A placeholder of the same height holds the place until then.
 */
export function Exploded3D(props: { finish: Finish; setFinish: (f: Finish) => void }) {
  const [hold, near] = useNear<HTMLDivElement>();
  if (!near) return <div ref={hold} className={s.hold} aria-busy="true" />;
  return <ExplodedView {...props} />;
}

function ExplodedView({ finish, setFinish }: { finish: Finish; setFinish: (f: Finish) => void }) {
  const mech = useData<MechFile>('manual/mechanical');
  const market = useMarket();
  const [t, setT] = useState(1);
  const [active, setActive] = useState<string | null>(null);
  const [selected, setSelected] = useState<string | null>(null);
  const layer = useRef<HotspotLayerHandle>(null);
  const [wrap, near] = useNear<HTMLDivElement>();

  const rowsFor = useCallback((ref: string) => (mech.data?.rows ?? []).filter((r) => r.ref === ref), [mech.data]);
  const fits = useCallback((r: MechRow) => (!r.finishCodes?.length || r.finishCodes.includes(CODE[finish])) && appliesToMarket(r.marketsParsed, market), [finish, market]);

  const { proj } = useMemo(() => explodedProjection(finish), [finish]);
  const items = useMemo<HotspotItem[]>(() => BALLOONS.flatMap((b, i) => {
    if (b.finishes && !b.finishes.includes(finish)) return [];
    const rows = rowsFor(b.ref);
    const mine = rows.find(fits) ?? rows[0];
    const name = mine?.desc ?? (b.part === 'screw' ? 'Screw' : RIG_PART[b.part].name);
    let rest: V3;
    let off: V3;
    if (typeof b.at === 'string') {
      const sc = SCREWS.find((x) => x.id === b.at)!;
      const ex = RIG_PART[sc.part].explode;
      rest = sc.pos;
      off = [ex[0] + sc.nrm[0] * 30, ex[1] + sc.nrm[1] * 30, ex[2] + sc.nrm[2] * 30];
    } else {
      rest = b.at;
      const part = b.part as RigPartId;
      off = RIG_PART[part].explode;
      if (part === 'door') off = [off[0] + RIG_PART.subChassis.explode[0], off[1] + RIG_PART.subChassis.explode[1], off[2] + RIG_PART.subChassis.explode[2]];
    }
    return [{
      id: balloonId(b, i), label: `${b.ref} ${name}`, short: b.ref, chip: true,
      what: mine?.partNo ? `Part no. ${mine.partNo}${rows.length > 1 ? ` (${rows.length} versions)` : ''}` : undefined,
      poster: proj.pct([rest[0] + off[0], rest[1] + off[1], rest[2] + off[2]]),
    }];
  }), [finish, rowsFor, fits, proj]);

  const partOf = useCallback((id: string | null) => {
    if (!id) return null;
    const i = Number(/^b(\d+)-/.exec(id)?.[1] ?? -1);
    const b = BALLOONS[i];
    if (!b) return null;
    return b.part === 'screw' ? SCREWS.find((x) => x.id === b.at)?.part ?? null : b.part;
  }, []);

  // while (nearly) assembled, balloons on parts hidden inside or underneath the case would float over the cover
  const hiddenWhenShut = useCallback((id: string) => {
    const part = partOf(id);
    return part !== null && SHUT_HIDDEN.has(part);
  }, [partOf]);
  const shut = t < 0.3;
  const layerItems = useMemo(() => (shut ? items.filter((it) => !hiddenWhenShut(it.id)) : items), [shut, items, hiddenWhenShut]);
  const pick = (id: string) => {
    setSelected((cur) => (cur === id ? null : id));
    if (shut && hiddenWhenShut(id)) setT(1);
  };

  const onProject = useCallback((list: Projected[]) => layer.current?.update(list), []);
  const itemsRef = useRef(items);
  itemsRef.current = items;
  const init = useRef({ finish, t });
  init.current = { finish, t };
  const mount = useCallback(async (canvas: HTMLCanvasElement, ctx: { reducedMotion: boolean; onLost: () => void }) => {
    const { createDisassemblyView } = await import('./scene3d.ts');
    return createDisassemblyView({
      canvas, ...ctx, mode: 'explode', finish: init.current.finish, explode: init.current.t, onProject,
      onPickPart: (part) => {
        const hit = itemsRef.current.find((it) => partOf(it.id) === part);
        if (hit) setSelected(hit.id);
      },
      onHoverPart: (part) => setActive(part ? itemsRef.current.find((it) => partOf(it.id) === part)?.id ?? null : null),
    });
  }, [onProject, partOf]);
  const lazy = useLazy3D<DisView>({ flag: 'exploded3d', enabled: near, mount, canvasClassName: CANVAS_CLASS });
  const view = lazy.api;
  const live = lazy.mode === '3d';

  useEffect(() => view?.setFinish(finish), [view, finish]);
  useEffect(() => view?.setExplode(t), [view, t]);
  useEffect(() => view?.setAnchors(layerItems.map((i) => i.id)), [view, layerItems]);
  useEffect(() => view?.outline((partOf(selected) ?? partOf(active)) as RigPartId | null), [view, selected, active, partOf]);

  const sel = selected ? BALLOONS[Number(/^b(\d+)-/.exec(selected)?.[1] ?? -1)] : undefined;
  const selRows = sel ? rowsFor(sel.ref) : [];
  const layerProps = {
    items: layerItems, active, onActive: setActive, selected,
    onSelect: (it: HotspotItem) => pick(it.id),
    cardHint: () => 'Select for the part number', small: true,
  };

  return (
    <div className={s.block} ref={wrap}>
      <Viewer3D state={lazy} className={s.stageExploded} label="DSP-A1 chassis pulled apart like the manual's exploded view. Arrow keys turn it."
        onNudge={(y, p) => view?.nudge(y, p)}
        poster={<PosterFrame aspect={proj.aspect}>
          <ExplodedPoster finish={finish} />
          {!live && <HotspotLayer {...layerProps} mode="poster" />}
        </PosterFrame>}>
        {live && <HotspotLayer {...layerProps} mode="live" handle={layer} />}
      </Viewer3D>

      <div className={s.controls}>
        <label className={s.slider}>
          <span className={s.sliderEnd}>Assembled</span>
          <input type="range" min={0} max={100} step={1} value={Math.round(t * 100)} disabled={!live}
            aria-label="Explode the chassis" aria-valuetext={`${Math.round(t * 100)} % exploded`}
            onChange={(e: ChangeEvent<HTMLInputElement>) => setT(Number(e.target.value) / 100)} />
          <span className={s.sliderEnd}>Exploded</span>
        </label>
        <div className={s.options}>
          <Segmented label="Finish" size="sm" value={finish} onChange={setFinish} options={FINISHES.map((f) => ({ value: f.id, label: f.label }))} />
        </div>
      </div>

      <div className={s.card} aria-live="polite">
        {!sel ? (
          <p className={s.small}>Select a numbered balloon (or click a part) to see its row in the mechanical parts list.</p>
        ) : (
          <>
            <p className={s.selHead}><span className={s.balloon}>{sel.ref}</span> {selRows.find(fits)?.desc ?? selRows[0]?.desc ?? 'Not in the parts list'}</p>
            {selRows.length > 0 && (
              <ul className={s.rows}>
                {selRows.map((r) => (
                  <li key={r.id} className={s.row} data-dim={!fits(r) || undefined}>
                    <span className="mono">{r.partNo || '(no number)'}</span>
                    <span className={s.rowDesc}>{r.desc}{r.remarks ? ` · ${r.remarks}` : ''}{r.markets ? ` · ${r.markets}` : ''}</span>
                    {fits(r) && <span className={s.yours}>your unit</span>}
                    <span className={s.rowActs}>
                      {r.partNo && <Link to={`/parts?tab=mechanical&q=${encodeURIComponent(r.partNo)}`}>Parts list and Buy</Link>}
                      {r.partNo && (
                        <Button size="sm" variant="ghost" icon={<ShoppingCart />}
                          onClick={() => addToBom({ key: r.partNo!, partNo: r.partNo, ref: `mech ${r.ref}`, desc: r.desc, source: 'disassembly:exploded' })}>
                          Add to BOM
                        </Button>
                      )}
                      {r.src && <SourceChip src={{ pdfPage: r.src[0], bbox: [r.src[1], r.src[2], r.src[3], r.src[4]] }} what={`mechanical parts row ${r.ref}`} />}
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </>
        )}
      </div>

      <div className={s.balloons} role="group" aria-label="Balloons in this view">
        {items.map((it) => (
          <button key={it.id} type="button" className={s.balloonBtn} aria-pressed={selected === it.id} onClick={() => pick(it.id)}>
            <span className={s.balloon}>{it.short}</span>
            <span>{it.label.replace(/^\S+\s/, '')}</span>
          </button>
        ))}
      </div>

      <div className={s.bar}>
        <p className={s.note}>
          Illustration, not to scale. Laid out like the EXPLODED VIEW <SourceChip src={EXPLODED_SRC} what="Exploded view" />; part numbers from the
          mechanical parts list. Rows that do not match your finish{market ? ' or market' : ''} are dimmed.
        </p>
        <OptIn3D state={lazy} />
      </div>
      <Callout tone="danger" title="This is the inside of a mains-powered amplifier">
        Never open it plugged in, and discharge the supply capacitors first. <Link to={links.safety()}>Safety page</Link>.
      </Callout>
    </div>
  );
}
