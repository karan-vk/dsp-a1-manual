/*
 * React side of the kit (main chunk, no three.js):
 * - <Viewer3D>: the stage box with the poster layer, the canvas host, keyboard turning and status badges.
 * - <HotspotLayer>: real DOM buttons or links at projected 3D positions, with label chips that avoid each
 *   other and a hover/focus info card.
 * - <OptIn3D>: the "Show the 3D model" button for reduced motion, saveData and low-end devices.
 */
import { useCallback, useEffect, useImperativeHandle, useRef, useState, type CSSProperties, type KeyboardEvent, type PointerEvent as RPointerEvent, type ReactNode, type Ref } from 'react';
import { Link } from 'react-router';
import { ArrowRight } from 'lucide-react';
import { cx } from '../utils.ts';
import { Button } from '../../ui/index.ts';
import type { HotspotItem, Projected } from './types.ts';
import type { Lazy3D } from './useLazy3D.ts';
import s from './Viewer3D.module.css';

/** Class for the canvas created by useLazy3D (pass as canvasClassName). */
export const CANVAS_CLASS = s.canvas ?? '';

export interface Viewer3DProps {
  state: Pick<Lazy3D<unknown>, 'mode' | 'hostRef'>;
  /** Painted one frame after mount and kept when 3D is not used. Fill the stage (position it yourself inside). */
  poster: ReactNode;
  /** Accessible name of the live model, e.g. "DSP-A1 rear panel model. Arrow keys turn it." */
  label: string;
  /** CSS height of the stage. */
  height?: string;
  /** Arrow keys turn the model (radians per press). */
  onNudge?: (yaw: number, pitch: number) => void;
  dragHint?: string | false;
  className?: string;
  stageRef?: Ref<HTMLDivElement>;
  /** Hotspot layer, cards, overlays. */
  children?: ReactNode;
}

/** True one frame after mount: paint the page text first, then the drawings, so they never delay LCP. */
export function useAfterPaint() {
  const [painted, setPainted] = useState(false);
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
  return painted;
}

export function Viewer3D({ state, poster, label, height, onNudge, dragHint = 'Drag to turn', className, stageRef, children }: Viewer3DProps) {
  const live = state.mode === '3d';
  const painted = useAfterPaint();
  const onKey = (e: KeyboardEvent) => {
    if (!live || !onNudge || e.target !== e.currentTarget) return;
    const step = 0.12;
    const map: Record<string, [number, number]> = { ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, step], ArrowDown: [0, -step] };
    const d = map[e.key];
    if (!d) return;
    e.preventDefault();
    onNudge(d[0], d[1]);
  };
  return (
    <div ref={stageRef} className={cx(s.stage, live && s.stageLive, className)} style={height ? ({ '--stage-h': height } as CSSProperties) : undefined}
      tabIndex={live ? 0 : undefined} role={live ? 'group' : undefined} aria-roledescription={live ? '3D model' : undefined}
      aria-label={live ? label : undefined} onKeyDown={onKey}>
      <div className={cx(s.poster, live && s.posterGone)} aria-hidden={live || undefined}>{painted && poster}</div>
      <div ref={state.hostRef} className={cx(s.canvasHost, live && s.canvasOn)} />
      {children}
      {state.mode === 'loading' && <span className={s.badge} aria-hidden="true">Loading 3D view</span>}
      {live && dragHint && <span className={s.badge} aria-hidden="true">{dragHint}</span>}
    </div>
  );
}

export function OptIn3D({ state, label = 'Show the 3D model' }: { state: Pick<Lazy3D<unknown>, 'canOptIn' | 'optIn'>; label?: string }) {
  if (!state.canOptIn) return null;
  return <Button size="sm" variant="ghost" onClick={state.optIn}>{label}</Button>;
}

/* ---------- hotspots ---------- */

export interface HotspotLayerHandle {
  /** Feed projected positions (call from the scene's projection callback). */
  update(list: Projected[]): void;
}

export interface HotspotLayerProps {
  items: HotspotItem[];
  /** 'live' places items at projected px; 'poster' at item.poster percentages of the layer box. */
  mode: 'live' | 'poster';
  /** Hovered or focused item: shows the info card. */
  active: string | null;
  onActive: (id: string | null) => void;
  /** Selected item (pressed style, aria-pressed on buttons). */
  selected?: string | null;
  /** Called when a button hotspot (an item without `to`) is clicked. */
  onSelect?: (item: HotspotItem) => void;
  /** Touch: the first tap explains, the second opens or selects. Default true. */
  tapExplainsFirst?: boolean;
  /** Info card on hover and focus. Default true. */
  card?: boolean;
  /** Text under the card, e.g. "Select to open". */
  cardHint?: (item: HotspotItem) => string | null;
  /** Smaller dots (dense panels). */
  small?: boolean;
  /**
   * When chip labels show: 'always', 'active' (only the hovered, focused or selected item's chip; the others are
   * dots, still labelled for screen readers and explained on tap), or 'auto' (default): 'active' on a narrow
   * stage (under 440 px: phones), 'always' otherwise.
   */
  chips?: 'always' | 'active' | 'auto';
  handle?: Ref<HotspotLayerHandle>;
  className?: string;
}

/** Below this stage width, chips: 'auto' shows only the active and selected chip. */
const COMPACT_W = 440;

export function HotspotLayer({ items, mode, active, onActive, selected, onSelect, tapExplainsFirst = true, card = true, cardHint, small, chips: chipMode = 'auto', handle, className }: HotspotLayerProps) {
  const layerRef = useRef<HTMLDivElement>(null);
  const cardRef = useRef<HTMLDivElement>(null);
  const els = useRef(new Map<string, HTMLElement>());
  const positions = useRef(new Map<string, Projected>());
  const activeRef = useRef(active);
  activeRef.current = active;
  const itemsRef = useRef(items);
  itemsRef.current = items;
  // chip sizes are measured once per item: reading offsetWidth every frame forced a layout per chip
  const sizes = useRef(new Map<string, [number, number]>());
  useEffect(() => sizes.current.clear(), [items]);
  const layerW = useRef(0);
  const [narrow, setNarrow] = useState(false);
  const compact = chipMode === 'active' || (chipMode === 'auto' && narrow);
  const compactRef = useRef(compact);
  compactRef.current = compact;
  const selectedRef = useRef(selected);
  selectedRef.current = selected;
  useEffect(() => {
    const el = layerRef.current;
    if (!el) return;
    const ro = new ResizeObserver(() => {
      layerW.current = el.clientWidth;
      setNarrow(el.clientWidth > 0 && el.clientWidth < COMPACT_W);
      placePosterRef.current();
    });
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const placeCard = useCallback(() => {
    const c = cardRef.current;
    const layer = layerRef.current;
    const id = activeRef.current;
    if (!c || !layer || !id) return;
    const p = positions.current.get(id);
    const el = els.current.get(id);
    let x: number;
    let y: number;
    if (mode === 'live' && p) {
      x = p.x;
      y = p.y;
    } else if (el) {
      const r = el.getBoundingClientRect();
      const lr = layer.getBoundingClientRect();
      x = r.left + r.width / 2 - lr.left;
      y = r.top + r.height / 2 - lr.top;
    } else return;
    const w = c.offsetWidth;
    const h = c.offsetHeight;
    const W = layer.clientWidth;
    const below = y - h - 22 < 4;
    const left = Math.max(6, Math.min(W - w - 6, x - w / 2));
    const top = below ? y + 22 : y - h - 22;
    c.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`;
  }, [mode]);

  /** Writes positions (live mode only) and places chip labels so they avoid each other and the dots. */
  const place = useCallback((list: Projected[], move: boolean) => {
    const W = layerW.current || (layerW.current = layerRef.current?.clientWidth ?? 0);
    // in compact mode only the active and selected items show their chip
    const chips = new Set(itemsRef.current
      .filter((i) => i.chip && (!compactRef.current || i.id === activeRef.current || i.id === selectedRef.current))
      .map((i) => i.id));
    // the dots of shown chips are obstacles for every label
    const placed: [number, number, number, number][] = list
      .filter((p) => p.shown && chips.has(p.id))
      .map((p) => [p.x - 7, p.y - 7, p.x + 7, p.y + 7]);
    for (const p of list) {
      positions.current.set(p.id, p);
      const el = els.current.get(p.id);
      if (!el) continue;
      if (move) {
        el.style.transform = `translate(${p.x.toFixed(1)}px, ${p.y.toFixed(1)}px)`;
        const shown = p.shown ? '1' : '0';
        if (el.dataset.shown !== shown) el.dataset.shown = shown;
      }
      const label = p.shown && chips.has(p.id) ? el.querySelector<HTMLElement>('[data-chip]') : null;
      if (label) {
        let size = sizes.current.get(p.id);
        if (!size || !size[0]) {
          size = [label.offsetWidth, label.offsetHeight + 2];
          sizes.current.set(p.id, size);
        }
        const [w, h] = size;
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
  useImperativeHandle(handle, () => ({ update: (list) => place(list, true) }), [place]);

  // poster mode: the items sit at their percentages; place the chip labels from where they ended up
  const placePoster = useCallback(() => {
    if (mode !== 'poster') return;
    const list: Projected[] = [];
    for (const [id, el] of els.current) list.push({ id, x: el.offsetLeft + el.offsetWidth / 2, y: el.offsetTop + el.offsetHeight / 2, shown: true });
    place(list, false);
  }, [mode, place]);
  const placePosterRef = useRef(placePoster);
  placePosterRef.current = placePoster;
  useEffect(() => {
    const r = requestAnimationFrame(placePoster);
    return () => cancelAnimationFrame(r);
  }, [placePoster, items, compact, active, selected]);
  // live mode: re-place the chips when which ones show changes (compact mode), from the last positions
  useEffect(() => {
    if (mode !== 'live' || !compact) return;
    const r = requestAnimationFrame(() => place([...positions.current.values()], false));
    return () => cancelAnimationFrame(r);
  }, [mode, compact, active, selected, place]);

  // keep the card next to the active item when it changes
  const activeItem = items.find((i) => i.id === active) ?? null;
  const setCard = useCallback((el: HTMLDivElement | null) => {
    cardRef.current = el;
    if (el) requestAnimationFrame(placeCard);
  }, [placeCard]);
  useEffect(() => {
    const r = requestAnimationFrame(placeCard);
    return () => cancelAnimationFrame(r);
  }, [active, placeCard]);

  const hint = activeItem ? (cardHint ? cardHint(activeItem) : activeItem.to ? 'Select to open' : null) : null;

  return (
    <div ref={layerRef} className={cx(s.layer, compact && s.layerCompact, className)}>
      {items.map((h) => (
        <Hotspot key={h.id} h={h} live={mode === 'live'} active={active === h.id} selected={selected === h.id} small={small}
          tapExplainsFirst={tapExplainsFirst}
          refFn={(el) => (el ? els.current.set(h.id, el) : els.current.delete(h.id))}
          onActive={onActive} onSelect={onSelect} />
      ))}
      {card && (
        <div ref={setCard} className={cx(s.card, activeItem && s.cardOn)} aria-hidden="true">
          {activeItem && <>
            <strong className={s.cardTitle}>{activeItem.label}</strong>
            {activeItem.what && <span className={s.cardText}>{activeItem.what}</span>}
            {hint && <span className={s.cardHint}>{hint} <ArrowRight size={12} aria-hidden="true" /></span>}
          </>}
        </div>
      )}
    </div>
  );
}

interface HotspotProps {
  h: HotspotItem;
  live: boolean;
  active: boolean;
  selected: boolean;
  small?: boolean;
  tapExplainsFirst: boolean;
  refFn: (el: HTMLElement | null) => void;
  onActive: (id: string | null) => void;
  onSelect?: (item: HotspotItem) => void;
}

/** One hotspot: a link when it opens a page, a button when it acts on the model or selects. */
function Hotspot({ h, live, active, selected, small, tapExplainsFirst, refFn, onActive, onSelect }: HotspotProps) {
  // touch: the first tap explains, the second acts. Remember the state at pointer-down, because focus and
  // compatibility mouse events arrive before the click.
  const tap = useRef({ touch: false, wasActive: false });
  const cls = cx(s.spot, h.chip && s.spotChip, small && s.spotSmall, h.danger && s.spotDanger, active && s.spotActive, selected && s.spotSelected);
  const body = <>
    <span className={s.dot} aria-hidden="true" />
    {h.chip && <span className={s.chip} data-chip aria-hidden="true">{h.short ?? h.label}</span>}
    <span className="visually-hidden">{h.label}{h.what ? `. ${h.what}` : ''}</span>
  </>;
  const style: CSSProperties | undefined = !live && h.poster ? { left: `${h.poster.left}%`, top: `${h.poster.top}%` } : undefined;
  const firstTap = () => tapExplainsFirst && tap.current.touch && !tap.current.wasActive;
  const common = {
    ref: refFn,
    className: cls,
    style,
    'data-shown': live ? '0' : '1',
    onPointerEnter: (e: RPointerEvent) => e.pointerType === 'mouse' && onActive(h.id),
    onPointerLeave: (e: RPointerEvent) => e.pointerType === 'mouse' && onActive(null),
    onFocus: () => onActive(h.id),
    onBlur: () => onActive(null),
    onPointerDown: (e: RPointerEvent) => {
      tap.current = { touch: e.pointerType !== 'mouse', wasActive: active };
    },
  };
  if (h.to) {
    return (
      <Link {...common} to={h.to} onClick={(e) => {
        if (firstTap()) {
          e.preventDefault();
          onActive(h.id);
        }
        tap.current = { touch: false, wasActive: false };
      }}>{body}</Link>
    );
  }
  return (
    <button type="button" {...common} aria-pressed={onSelect && selected !== undefined ? selected : undefined}
      onClick={() => {
        if (firstTap()) onActive(h.id);
        else onSelect?.(h);
        tap.current = { touch: false, wasActive: false };
      }}>{body}</button>
  );
}
