/*
 * Step-by-step 3D disassembly on /disassembly: the manual's procedures on the shared unit model. Each step rings
 * its screws (count and place from Fig. 1 to 4), backs them out and takes the part off. Synced with the procedure
 * list below: "Show in 3D" on a procedure opens its step here, and each step links back to its procedure.
 */
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link } from 'react-router';
import { ChevronLeft, ChevronRight, RotateCcw } from 'lucide-react';
import { links } from '../../lib/links.ts';
import { CANVAS_CLASS, HotspotLayer, OptIn3D, Viewer3D, useLazy3D, type HotspotItem, type HotspotLayerHandle, type Projected } from '../../lib/three3d/index.ts';
import { DIM, FINISHES, PANEL_TOP, REAR_PX, Z_REAR, rearPx, type Finish } from '../../lib/three3d/unit/measurements.ts';
import { PosterFrame } from '../../lib/three3d/unit/Posters.tsx';
import { RIG_PART, RIG_STEPS, kindFor, screwsFor, type RigPartId } from '../../lib/three3d/unit/rig-data.ts';
import { Button, Callout, Segmented } from '../../ui/index.ts';
import type { DisassemblyFile } from '../safety/kit/types.ts';
import { WalkPoster, walkProjection } from './Posters3D.tsx';
import s from './Dis3D.module.css';

type DisView = import('./scene3d.ts').DisView;

export const STEP_TITLE: Record<string, string> = {
  safety: 'Unplug, wait, discharge',
  '1a': 'Take off the top cover',
  '2a': 'Take off the bottom cover',
  '3a': 'Pull off the two knobs',
  '3b': 'Take off the front panel',
  '4a': 'Take off the right upper frame',
  '5a': 'Take off the left side frame',
  '6a': 'Lift out the sub chassis',
};

/** What the step uncovers. */
const REVEALS: Record<string, string> = {
  '4a': 'DSP (1) and DSP (2) are now in reach (cyan).',
  '5a': 'MAIN (3), the power-amp supply board, is now in reach (cyan).',
  '6a': 'VIDEO (3), the low-voltage supply board, is now in reach (cyan).',
};

/** Index of the walkthrough step for a manual procedure. */
export const stepForProc = (n: number) => Math.max(0, RIG_STEPS.findIndex((st) => st.proc === n));

export function Walkthrough3D({ dis, step, setStep, finish, setFinish }: {
  dis: DisassemblyFile;
  step: number;
  setStep: (k: number) => void;
  finish: Finish;
  setFinish: (f: Finish) => void;
}) {
  const [showAll, setShowAll] = useState(false);
  const [active, setActive] = useState<string | null>(null);
  const [mark, setMark] = useState<string | null>(null);
  const layer = useRef<HotspotLayerHandle>(null);
  const st = RIG_STEPS[step]!;
  const proc = st.proc ? (dis.procedures ?? []).find((p) => p.n === st.proc) : undefined;
  const pstep = proc?.steps.find((x) => x.id === st.step);
  const holds = (m: string) => dis.screwIndex?.find((x) => x.mark === m)?.holds;
  const countOf = (m: string) => pstep?.screws?.find((x) => x.mark === m)?.count ?? screwsFor(finish).filter((x) => x.mark === m).length;
  const wood = finish !== 'black';

  // hotspots: one labelled spot per screw mark (on a screw the figure draws), every screw with "show all", the parts
  const items = useMemo<HotspotItem[]>(() => {
    const out: HotspotItem[] = [];
    const { proj } = walkProjection(step, finish);
    if (st.id === 'safety') {
      out.push({ id: 'cord', label: 'Power cord', short: 'Unplug here', what: 'Pull the plug out of the wall first. The standby button does not disconnect the mains.', danger: true, chip: true, poster: proj.pct(cordAt()) });
    }
    const screws = screwsFor(finish).filter((x) => st.marks.includes(x.mark));
    for (const m of st.marks) {
      const list = screws.filter((x) => x.mark === m);
      // label a screw the figure draws, preferring one that faces the camera
      const d = [Math.sin(st.pose.yaw) * Math.cos(st.pose.pitch), Math.sin(st.pose.pitch), Math.cos(st.pose.yaw) * Math.cos(st.pose.pitch)];
      const facing = (x: (typeof list)[number]) => x.nrm[0] * d[0]! + x.nrm[1] * d[1]! + x.nrm[2] * d[2]!;
      const score = (x: (typeof list)[number]) => (facing(x) > 0.15 ? 4 : 0) + Number(Boolean(x.drawn)) * 2 + facing(x);
      const rep = [...list].sort((a, b) => score(b) - score(a))[0];
      if (!rep) continue;
      const k = kindFor(m, finish);
      const size = k.size && k.match !== 'none' ? ` ${k.size} mm${k.match === 'guess' ? ' (our match)' : ''}.` : '';
      const where = m === '①' && wood ? ' Through the side panels.' : '';
      out.push({ id: `r:${rep.id}`, label: `Screws ${m}, ${countOf(m)} of them`, short: `${m} ×${countOf(m)}`, what: `${holds(m) ?? ''}.${where}${size}`.replace(/^\./, ''), chip: true, poster: proj.pct(rep.pos) });
      if (showAll) list.filter((x) => x !== rep).forEach((x, i) => out.push({ id: `s:${x.id}`, label: `Screw ${m}, ${i + 2} of ${list.length}`, what: holds(m), poster: proj.pct(x.pos) }));
    }
    for (const id of st.removes) {
      const def = RIG_PART[id];
      if (def.finishes && !def.finishes.includes(finish)) continue;
      if (id === 'feet' || id === 'cheekL') continue;
      const name = id === 'cheekR' ? 'Side panels' : def.name;
      out.push({ id: `p:${id}`, label: name, short: name, what: st.proc ? `Comes off in procedure ${st.proc}. Select to read it below.` : undefined, to: st.proc ? `#procedure-${st.proc}` : undefined, chip: true, poster: proj.pct(partLabelAt(id)) });
    }
    return out;
  }, [step, finish, showAll, st, wood]); // eslint-disable-line react-hooks/exhaustive-deps

  const onProject = useCallback((list: Projected[]) => layer.current?.update(list), []);
  const init = useRef({ step, finish });
  init.current = { step, finish };
  const mount = useCallback(async (canvas: HTMLCanvasElement, ctx: { reducedMotion: boolean; onLost: () => void }) => {
    const { createDisassemblyView } = await import('./scene3d.ts');
    return createDisassemblyView({ canvas, ...ctx, mode: 'walk', finish: init.current.finish, step: init.current.step, onProject });
  }, [onProject]);
  const lazy = useLazy3D<DisView>({ flag: 'dis3d', mount, canvasClassName: CANVAS_CLASS });
  const view = lazy.api;
  const live = lazy.mode === '3d';

  const shown = useRef(step);
  useEffect(() => {
    if (!view) return;
    view.setStep(step, { instant: shown.current === step });
    shown.current = step;
  }, [view, step]);
  useEffect(() => view?.setFinish(finish), [view, finish]);
  useEffect(() => view?.setShowAll(showAll), [view, showAll]);
  useEffect(() => view?.setAnchors(items.map((i) => i.id)), [view, items]);
  useEffect(() => setMark(null), [step]);

  const last = RIG_STEPS.length - 1;
  const screwTotal = st.marks.reduce((a, m) => a + countOf(m), 0);
  const removes = st.removes.filter((id) => !RIG_PART[id].finishes || RIG_PART[id].finishes!.includes(finish));
  const { proj } = walkProjection(step, finish);
  const layerProps = { items, active, onActive: setActive, selected: mark ? items.find((i) => i.short?.startsWith(mark))?.id ?? null : null, onSelect: (it: HotspotItem) => setMark(it.short?.split(' ')[0] ?? null) };

  return (
    <div className={s.block}>
      <Viewer3D state={lazy} className={s.stageWalk} label={`DSP-A1, step ${step + 1} of ${last + 1}: ${STEP_TITLE[st.id]}. Arrow keys turn it.`}
        onNudge={(y, p) => view?.nudge(y, p)}
        poster={<PosterFrame aspect={proj.aspect}>
          <WalkPoster k={step} finish={finish} />
          {!live && <HotspotLayer {...layerProps} mode="poster" />}
        </PosterFrame>}>
        {live && <HotspotLayer {...layerProps} mode="live" handle={layer} />}
      </Viewer3D>

      <div className={s.controls}>
        <div className={s.nav}>
          <Button size="sm" variant="secondary" icon={<ChevronLeft />} onClick={() => setStep(step - 1)} disabled={step === 0}>Back</Button>
          <span className={s.counter} aria-live="polite">
            <span className="mono">{step + 1}/{last + 1}</span> {STEP_TITLE[st.id]}
          </span>
          <Button size="sm" variant="primary" iconRight={<ChevronRight />} onClick={() => setStep(step + 1)} disabled={step === last}>Next</Button>
          <Button size="sm" variant="ghost" icon={<RotateCcw />} onClick={() => view?.setStep(step, { replay: true })} disabled={!live || step === 0}>Replay</Button>
        </div>
        <div className={s.options}>
          <Segmented label="Finish" size="sm" value={finish} onChange={setFinish} options={FINISHES.map((f) => ({ value: f.id, label: f.label }))} />
          <Button size="sm" variant="ghost" pressed={showAll} aria-pressed={showAll} onClick={() => setShowAll((v) => !v)} disabled={!st.marks.length}>
            Show all {screwTotal || ''} screws
          </Button>
        </div>
      </div>

      <ol className={s.stepper} aria-label="Walkthrough steps">
        {RIG_STEPS.map((x, i) => (
          <li key={x.id}>
            <button type="button" className={s.stepBtn} aria-current={i === step ? 'step' : undefined} onClick={() => setStep(i)}>
              <span className={s.stepN}>{x.proc ? `${x.proc}${x.step}` : '!'}</span>
              <span className={s.stepT}>{STEP_TITLE[x.id]}</span>
            </button>
          </li>
        ))}
      </ol>

      <div className={s.card} aria-live="polite">
        {st.id === 'safety' ? (
          <Callout tone="danger" title="Before step 1: unplug, wait, and check the capacitors."
            actions={<Button to={`${links.safety()}#discharge`} size="sm" variant="secondary">How to discharge</Button>}>
            Switch off and pull the mains plug out of the wall (the red mark on the back): the front button is only
            standby. Unplug every other cable, wait several minutes, and measure the big supply capacitors before
            your hands go inside. Lift the unit with a helper ({finish === 'black' ? '23' : '25'} kg).
          </Callout>
        ) : (
          <>
            <p className={s.text}>{pstep?.plain ?? pstep?.text}</p>
            {st.id === '1a' && <p className={s.small}>{wood
              ? 'Titanium and Gold with side panels: the eight ① screws (4 x 27 mm) pass through the side panels, so the panels come off with them, then the cover lifts.'
              : 'Black: no side panels; the eight ① screws go straight into the sides of the cover.'}</p>}
            {st.marks.length > 0 && (
              <ul className={s.chips} aria-label="Screws in this step">
                {st.marks.map((m) => {
                  const k = kindFor(m, finish);
                  return (
                    <li key={m} className={s.chip} data-on={mark === m || undefined}>
                      <span className="mono">{countOf(m)} ×</span> <span className={s.mark}>{m}</span>
                      <span className={s.holds}>{holds(m)}</span>
                      {k.match !== 'none' && k.size && <span className={s.size}>{k.size} mm{k.match === 'guess' ? '?' : ''}</span>}
                    </li>
                  );
                })}
              </ul>
            )}
            {REVEALS[st.id] && <p className={s.small}>{REVEALS[st.id]}</p>}
            <p className={s.small}>
              Comes off: {removes.filter((id) => id !== 'cheekL').map((id) => (id === 'cheekR' ? 'side panels' : RIG_PART[id].name)).join(', ')}.{' '}
              <a href={`#procedure-${st.proc}`}>Read procedure {st.proc}</a>
            </p>
          </>
        )}
      </div>

      <div className={s.bar}>
        <p className={s.note}>
          Illustration, not to scale. Screws drawn in the manual's figures are placed where they are drawn; the others
          counted in the text are spread along the same edges. Screw sizes are matched from the exploded view.
        </p>
        <OptIn3D state={lazy} />
      </div>
      <Callout tone="danger" title="Mains and stored charge inside">
        With the cover off you are next to mains wiring and the 27 000 µF supply capacitors. Unplugged is not the
        same as safe: <Link to={`${links.safety()}#discharge`}>discharge and measure first</Link>, and read the{' '}
        <Link to={links.safety()}>safety page</Link>.
      </Callout>
    </div>
  );
}

/** The power cord exit on the rear (p.3), in mm. */
function cordAt(): [number, number, number] {
  const [u, v] = rearPx(...REAR_PX.cord);
  return [DIM.W / 2 - u, PANEL_TOP - v, Z_REAR - 12];
}

/** Where a part's label sits (mm), for the poster; the live model uses the rig's own anchors. */
function partLabelAt(id: RigPartId): [number, number, number] {
  const b = RIG_PART[id].box;
  const park = RIG_PART[id].park?.at ?? [0, 0, 0];
  return [(b[0] + b[3]) / 2 + park[0], b[4] + park[1], (b[2] + b[5]) / 2 + park[2]];
}
