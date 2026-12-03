/*
 * The home-page DSP-A1: a static SVG poster first, then (when the device can afford it) an interactive
 * three.js model loaded after first paint, in its own chunk. Hotspots are real links and buttons laid
 * over the canvas, so they work with a keyboard and a screen reader.
 */
import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties, type KeyboardEvent, type PointerEvent as RPointerEvent } from 'react';
import { Link, useNavigate } from 'react-router';
import { ArrowRight, TriangleAlert } from 'lucide-react';
import { loadData } from '../../../lib/data.ts';
import { links } from '../../../lib/links.ts';
import { AC_OUTLETS } from '../../../lib/safety-facts.ts';
import { cx } from '../../../lib/utils.ts';
import { Button, Segmented, SourceChip } from '../../../ui/index.ts';
import { FALLBACK_PROGRAMS, FINISHES, HOTSPOTS, MM, flLine, type Finish, type Hotspot, type Projected, type View } from './model.ts';
import { Poster } from './Poster.tsx';
import type { HeroApi } from './scene.ts';
import s from './Hero3D.module.css';

type Mode = 'poster' | 'loading' | '3d';

interface DspPrograms {
  programs?: { group?: string; name?: string }[];
}

/** Why the poster stays, or null when 3D may load. Checked before any 3D code is fetched. */
function posterReason(): string | null {
  if (typeof window === 'undefined') return 'no window';
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return 'reduced-motion';
  const nav = navigator as Navigator & { connection?: { saveData?: boolean }; deviceMemory?: number };
  if (nav.connection?.saveData) return 'save-data';
  if ((nav.hardwareConcurrency && nav.hardwareConcurrency <= 2) || (nav.deviceMemory && nav.deviceMemory <= 2)) return 'low-end';
  return null;
}

const SOFTWARE = /swiftshader|llvmpipe|software/i;
const forced = () => /[?&]hero3d=force\b/.test(location.search);

/** Main-thread probe: WebGL 2 present and not a software rasteriser. Fallback only. */
function webglReasonSync(): string | null {
  try {
    const c = document.createElement('canvas');
    const gl = c.getContext('webgl2');
    if (!gl) return 'no-webgl';
    const info = gl.getExtension('WEBGL_debug_renderer_info');
    const name = info ? String(gl.getParameter(info.UNMASKED_RENDERER_WEBGL)) : '';
    gl.getExtension('WEBGL_lose_context')?.loseContext();
    return SOFTWARE.test(name) && !forced() ? 'software-webgl' : null;
  } catch {
    return 'no-webgl';
  }
}

/** The same check in a worker on an OffscreenCanvas: the first WebGL context can take hundreds of ms. */
const PROBE = `try{const c=new OffscreenCanvas(1,1);const gl=c.getContext('webgl2');let n='';if(gl){const i=gl.getExtension('WEBGL_debug_renderer_info');n=i?String(gl.getParameter(i.UNMASKED_RENDERER_WEBGL)):'';const l=gl.getExtension('WEBGL_lose_context');if(l)l.loseContext();}postMessage({ok:!!gl,name:n});}catch(e){postMessage({ok:null,name:''});}`;

function webglReason(): Promise<string | null> {
  if (typeof Worker === 'undefined' || typeof OffscreenCanvas === 'undefined') return Promise.resolve(webglReasonSync());
  return new Promise((resolve) => {
    let url = '';
    let w: Worker | null = null;
    const done = (r: string | null) => {
      w?.terminate();
      if (url) URL.revokeObjectURL(url);
      resolve(r);
    };
    try {
      url = URL.createObjectURL(new Blob([PROBE], { type: 'text/javascript' }));
      w = new Worker(url);
      w.onmessage = (e: MessageEvent<{ ok: boolean | null; name: string }>) => {
        // ok === null: no WebGL in workers here, so ask on the main thread
        if (e.data.ok === null) return done(webglReasonSync());
        if (!e.data.ok) return done('no-webgl');
        done(SOFTWARE.test(e.data.name) && !forced() ? 'software-webgl' : null);
      };
      w.onerror = () => done(webglReasonSync());
    } catch {
      done(webglReasonSync());
    }
  });
}

const idle = (cb: () => void) => {
  const ric = (window as Window & { requestIdleCallback?: (cb: () => void, o?: { timeout: number }) => number }).requestIdleCallback;
  return ric ? ric(cb, { timeout: 2500 }) : window.setTimeout(cb, 600);
};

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

const HOTSPOTS_BY_ID = new Map(HOTSPOTS.map((h) => [h.id, h]));

const VIEWS: { value: View; label: string }[] = [
  { value: 'front', label: 'Front' },
  { value: 'door', label: 'Open the door' },
  { value: 'inside', label: 'Look inside' },
  { value: 'rear', label: 'Rear' },
];

export function HeroUnit() {
  const navigate = useNavigate();
  const [mode, setMode] = useState<Mode>('poster');
  // the headline paints first; the drawing follows one frame later so it never delays LCP
  const [painted, setPainted] = useState(false);
  const [optIn, setOptIn] = useState(false);
  const [reason, setReason] = useState<string | null>(null);
  const [view, setView] = useState<View>('front');
  const [finish, setFinish] = useState<Finish>('gold');
  const [active, setActive] = useState<string | null>(null);
  const canvasHost = useRef<HTMLDivElement>(null);
  const stageRef = useRef<HTMLDivElement>(null);
  const cardRef = useRef<HTMLDivElement>(null);
  const apiRef = useRef<HeroApi | null>(null);
  const spotEls = useRef(new Map<string, HTMLElement>());
  const positions = useRef(new Map<string, Projected>());
  const activeRef = useRef<string | null>(null);
  const viewRef = useRef(view);
  viewRef.current = view;
  activeRef.current = active;

  const placeCard = useCallback(() => {
    const card = cardRef.current;
    const stage = stageRef.current;
    const id = activeRef.current;
    if (!card || !stage || !id) return;
    const el = spotEls.current.get(id);
    let x: number;
    let y: number;
    const p = positions.current.get(id);
    if (p) {
      x = p.x;
      y = p.y;
    } else if (el) {
      const r = el.getBoundingClientRect();
      const sr = stage.getBoundingClientRect();
      x = r.left + r.width / 2 - sr.left;
      y = r.top + r.height / 2 - sr.top;
    } else return;
    const w = card.offsetWidth;
    const h = card.offsetHeight;
    const W = stage.clientWidth;
    const below = y - h - 22 < 4;
    const left = Math.max(6, Math.min(W - w - 6, x - w / 2));
    const top = below ? y + 22 : y - h - 22;
    card.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`;
  }, []);

  /** Called by the scene after every rendered frame. Writes positions straight to the DOM. */
  const onProject = useCallback((list: Projected[]) => {
    const W = stageRef.current?.clientWidth ?? 0;
    // the dots of shown chips are obstacles for every label
    const placed: [number, number, number, number][] = list
      .filter((p) => p.shown && HOTSPOTS_BY_ID.get(p.id)?.inside)
      .map((p) => [p.x - 7, p.y - 7, p.x + 7, p.y + 7]);
    for (const p of list) {
      positions.current.set(p.id, p);
      const el = spotEls.current.get(p.id);
      if (!el) continue;
      el.style.transform = `translate(${p.x.toFixed(1)}px, ${p.y.toFixed(1)}px)`;
      const shown = p.shown ? '1' : '0';
      if (el.dataset.shown !== shown) el.dataset.shown = shown;
      // chips inside the case: put each label where it does not cover one already placed
      const label = p.shown ? el.querySelector<HTMLElement>('[data-chip]') : null;
      if (label) {
        const w = label.offsetWidth;
        const h = label.offsetHeight + 2;
        const tries: [number, number][] = [[9, -h / 2], [-9 - w, -h / 2], [9, -h * 1.5], [9, h / 2], [-9 - w, -h * 1.5], [-9 - w, h / 2], [9, -h * 2.5], [9, h * 1.5]];
        const free = (dx: number, dy: number) => {
          const x = p.x + dx;
          const y = p.y + dy;
          if (x < 2 || x + w > W - 2) return false;
          return placed.every(([a, b, c, d]) => x + w < a || x > c || y + h < b || y > d);
        };
        const [dx, dy] = tries.find(([a, b]) => free(a, b)) ?? tries[0]!;
        placed.push([p.x + dx, p.y + dy, p.x + dx + w, p.y + dy + h]);
        label.style.transform = `translate(${dx}px, ${dy}px)`;
      }
    }
    placeCard();
  }, [placeCard]);

  // decide, then load the 3D chunk after first paint and idle time
  useEffect(() => {
    const why = posterReason();
    if (why && !optIn) {
      setReason(why);
      return;
    }
    let cancelled = false;
    let api: HeroApi | null = null;
    let canvas: HTMLCanvasElement | null = null;
    const start = async () => {
      const glWhy = await webglReason();
      if (cancelled) return;
      if (glWhy) {
        setReason(glWhy);
        return;
      }
      setMode('loading');
      try {
        const [{ createHero }, programs] = await Promise.all([import('./scene.ts'), loadPrograms()]);
        if (cancelled || !canvasHost.current) return;
        // a fresh canvas each time: a disposed renderer leaves its canvas with a lost context
        canvas = document.createElement('canvas');
        canvas.className = s.canvas ?? "";
        canvasHost.current.replaceChildren(canvas);
        api = await createHero({
          canvas,
          reducedMotion: window.matchMedia('(prefers-reduced-motion: reduce)').matches,
          programs,
          finish,
          view: viewRef.current,
          onProject,
          onPick: (id) => {
            const h = HOTSPOTS.find((x) => x.id === id);
            if (h?.to) navigate(h.to);
          },
          onHover: (id) => setActive(id),
          onLost: () => {
            apiRef.current?.dispose();
            apiRef.current = null;
            canvasHost.current?.replaceChildren();
            setReason('context-lost');
            setMode('poster');
          },
        });
        if (cancelled) {
          api.dispose();
          return;
        }
        apiRef.current = api;
        setMode('3d');
      } catch (err) {
        console.warn('3D model unavailable, keeping the drawing.', err);
        if (!cancelled) {
          setReason('error');
          setMode('poster');
        }
      }
    };
    const handle = idle(() => {
      if (!cancelled) void start();
    });
    return () => {
      cancelled = true;
      const cic = (window as Window & { cancelIdleCallback?: (h: number) => void }).cancelIdleCallback;
      if (cic) cic(handle);
      else clearTimeout(handle);
      api?.dispose();
      canvas?.remove();
      apiRef.current = null;
    };
    // finish and view are passed once at creation; later changes go through the API
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [optIn, onProject, navigate]);

  useEffect(() => {
    let t = 0;
    const raf = requestAnimationFrame(() => {
      t = window.setTimeout(() => setPainted(true), 0);
    });
    return () => {
      cancelAnimationFrame(raf);
      clearTimeout(t);
    };
  }, []);

  useEffect(() => apiRef.current?.setView(view), [view, mode]);
  useEffect(() => apiRef.current?.setFinish(finish), [finish, mode]);
  useEffect(() => {
    apiRef.current?.setActive(active);
    requestAnimationFrame(placeCard);
  }, [active, placeCard]);

  const is3d = mode === '3d';
  const posterView: View = view === 'door' ? 'door' : 'front';
  const spots = useMemo(() => HOTSPOTS.filter((h) => (is3d ? true : Boolean(h.front))), [is3d]);
  const activeSpot = spots.find((h) => h.id === active) ?? null;

  const choose = (v: View) => {
    setActive(null);
    setView(v);
  };

  const act = (h: Hotspot) => {
    if (h.action === 'door') choose('door');
  };

  const onStageKey = (e: KeyboardEvent) => {
    if (!is3d || e.target !== e.currentTarget) return;
    const step = 0.12;
    const map: Record<string, [number, number]> = { ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, step], ArrowDown: [0, -step] };
    const d = map[e.key];
    if (!d) return;
    e.preventDefault();
    apiRef.current?.nudge(d[0], d[1]);
  };

  const width = FINISHES.find((f) => f.id === finish)!.width;

  return (
    <figure className={s.hero} aria-label="The DSP-A1, front panel. Select a control to read what it does.">
      <div
        ref={stageRef}
        className={cx(s.stage, is3d && s.stageLive, view === 'inside' && is3d && s.stageInside)}
        tabIndex={is3d ? 0 : undefined}
        role={is3d ? 'group' : undefined}
        aria-roledescription={is3d ? '3D model' : undefined}
        aria-label={is3d ? 'DSP-A1 model. Arrow keys turn it.' : undefined}
        onKeyDown={onStageKey}
      >
        <div className={cx(s.poster, is3d && s.posterGone)} aria-hidden={is3d || undefined}>
          {painted && <div className={s.posterFrame}>
            <Poster doorOpen={posterView === 'door'} line1="MOVIE THEATER 1" line2="DGTL Spectacle" />
            {!is3d && spots.filter((h) => h.views.includes(posterView)).map((h) => (
              <Spot key={h.id} h={h} active={active === h.id} poster
                style={{ left: `${(h.front![0] / MM.W) * 100}%`, top: `${(h.front![1] / MM.H) * 100}%` }}
                refFn={(el) => (el ? spotEls.current.set(h.id, el) : spotEls.current.delete(h.id))}
                onActivate={setActive} onAction={act} />
            ))}
          </div>}
        </div>
        <div ref={canvasHost} className={cx(s.canvasHost, is3d && s.canvasOn)} />
        {is3d && spots.map((h) => (
          <Spot key={h.id} h={h} active={active === h.id} chip={Boolean(h.inside)}
            refFn={(el) => (el ? spotEls.current.set(h.id, el) : spotEls.current.delete(h.id))}
            onActivate={setActive} onAction={act} />
        ))}
        <div ref={cardRef} className={cx(s.card, activeSpot && s.cardOn)} aria-hidden="true">
          {activeSpot && <>
            <strong className={s.cardTitle}>{activeSpot.label}</strong>
            <span className={s.cardText}>{activeSpot.what}</span>
            {activeSpot.to && <span className={s.cardHint}>Select to open <ArrowRight size={12} aria-hidden="true" /></span>}
          </>}
        </div>
        {mode === 'loading' && <span className={s.loading} aria-hidden="true">Loading 3D view</span>}
        {is3d && view !== 'inside' && <span className={s.dragHint} aria-hidden="true">Drag to turn</span>}
      </div>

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
        {!is3d && (reason === 'reduced-motion' || reason === 'save-data' || reason === 'low-end') && (
          <Button size="sm" variant="ghost" onClick={() => setOptIn(true)}>Show the 3D model</Button>
        )}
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
            <strong>Mains voltage and stored charge inside.</strong> Select a board to open its page. <Link to={links.safety()}>Read the safety page</Link> before the cover comes off.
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

interface SpotProps {
  h: Hotspot;
  active: boolean;
  poster?: boolean;
  chip?: boolean;
  style?: CSSProperties;
  refFn: (el: HTMLElement | null) => void;
  onActivate: (id: string | null) => void;
  onAction: (h: Hotspot) => void;
}

/** One hotspot: a link when it opens a page, a button when it acts on the model. */
function Spot({ h, active, poster, chip, style, refFn, onActivate, onAction }: SpotProps) {
  // touch: the first tap explains, the second opens. Remember the state at pointer-down, because
  // focus and compatibility mouse events arrive before the click.
  const tap = useRef({ touch: false, wasActive: false });
  const cls = cx(s.spot, poster && s.spotPoster, chip && s.spotChip, h.danger && s.spotDanger, active && s.spotActive);
  const body = <>
    <span className={s.spotDot} aria-hidden="true" />
    {chip && <span className={s.spotLabel} data-chip aria-hidden="true">{h.short ?? h.label}</span>}
    <span className="visually-hidden">{h.label}. {h.what}</span>
  </>;
  const common = {
    ref: refFn,
    className: cls,
    style,
    'data-shown': poster ? '1' : '0',
    onPointerEnter: (e: RPointerEvent) => e.pointerType === 'mouse' && onActivate(h.id),
    onPointerLeave: (e: RPointerEvent) => e.pointerType === 'mouse' && onActivate(null),
    onFocus: () => onActivate(h.id),
    onBlur: () => onActivate(null),
    onPointerDown: (e: RPointerEvent) => {
      tap.current = { touch: e.pointerType !== 'mouse', wasActive: active };
    },
  };
  if (h.to) {
    return (
      <Link {...common} to={h.to} onClick={(e) => {
        if (tap.current.touch && !tap.current.wasActive) {
          e.preventDefault();
          onActivate(h.id);
        }
        tap.current = { touch: false, wasActive: false };
      }}>{body}</Link>
    );
  }
  return <button type="button" {...common} onClick={() => onAction(h)}>{body}</button>;
}
