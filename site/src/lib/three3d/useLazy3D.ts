/*
 * Poster first, then 3D: decides whether a view may load its 3D chunk, waits for first paint and idle time,
 * probes WebGL in a worker, then calls `mount` with a fresh canvas. Falls back to the poster on any error or
 * a lost context. No three.js here: `mount` does the dynamic import, so three loads in the view's own chunk.
 */
import { useCallback, useEffect, useRef, useState, type RefObject } from 'react';
import { OPT_IN_REASONS, prefersReducedMotion, softGate, webglGate, whenIdle, type GateReason } from './gate.ts';

export type Mode3D = 'poster' | 'loading' | '3d';

export interface MountContext {
  reducedMotion: boolean;
  /** Call when the WebGL context is lost: the hook disposes the view and shows the poster. */
  onLost: () => void;
}

export interface Lazy3DOptions<Api extends { dispose(): void }> {
  /** Force flag for testing (`?<flag>=force`); `?3d=force` always works. */
  flag?: string;
  /** False keeps the poster (e.g. while the view's data loads). Default true. */
  enabled?: boolean;
  /** Build the 3D view on the canvas. Do the `import()` of your scene module inside. */
  mount: (canvas: HTMLCanvasElement, ctx: MountContext) => Promise<Api>;
  /** Class for the canvas element (width and height 100%). */
  canvasClassName?: string;
}

export interface Lazy3D<Api> {
  mode: Mode3D;
  /** Why the poster is showing, if it is. */
  reason: GateReason | null;
  /** The poster may offer "Show the 3D model". */
  canOptIn: boolean;
  optIn: () => void;
  /** Attach to the element that will hold the canvas. */
  hostRef: RefObject<HTMLDivElement | null>;
  /** The mounted view, once ready (state, so effects can depend on it). */
  api: Api | null;
}

export function useLazy3D<Api extends { dispose(): void }>(o: Lazy3DOptions<Api>): Lazy3D<Api> {
  const [mode, setMode] = useState<Mode3D>('poster');
  const [reason, setReason] = useState<GateReason | null>(null);
  const [optedIn, setOptedIn] = useState(false);
  const [api, setApi] = useState<Api | null>(null);
  const hostRef = useRef<HTMLDivElement | null>(null);
  const mountRef = useRef(o.mount);
  mountRef.current = o.mount;
  const enabled = o.enabled ?? true;
  const flag = o.flag;
  const canvasClass = o.canvasClassName ?? '';

  useEffect(() => {
    if (!enabled) return;
    const why = softGate(flag);
    if (why && !optedIn) {
      setReason(why);
      return;
    }
    let cancelled = false;
    let view: Api | null = null;
    let canvas: HTMLCanvasElement | null = null;
    const fail = (r: GateReason) => {
      view?.dispose();
      view = null;
      canvas?.remove();
      setApi(null);
      setReason(r);
      setMode('poster');
    };
    const start = async () => {
      const glWhy = await webglGate(flag);
      if (cancelled) return;
      if (glWhy) {
        setReason(glWhy);
        return;
      }
      setMode('loading');
      try {
        if (!hostRef.current) return;
        // a fresh canvas each time: a disposed renderer leaves its canvas with a lost context
        canvas = document.createElement('canvas');
        canvas.className = canvasClass;
        hostRef.current.replaceChildren(canvas);
        const v = await mountRef.current(canvas, {
          reducedMotion: prefersReducedMotion(),
          onLost: () => {
            if (!cancelled) fail('context-lost');
          },
        });
        if (cancelled) {
          v.dispose();
          return;
        }
        view = v;
        setApi(v);
        setReason(null);
        setMode('3d');
      } catch (err) {
        console.warn('3D view unavailable, keeping the drawing.', err);
        if (!cancelled) fail('error');
      }
    };
    const cancelIdle = whenIdle(() => {
      if (!cancelled) void start();
    });
    return () => {
      cancelled = true;
      cancelIdle();
      view?.dispose();
      canvas?.remove();
      setApi(null);
      setMode('poster');
    };
  }, [enabled, optedIn, flag, canvasClass]);

  const optIn = useCallback(() => setOptedIn(true), []);
  return { mode, reason, canOptIn: mode === 'poster' && reason !== null && OPT_IN_REASONS.has(reason), optIn, hostRef, api };
}
