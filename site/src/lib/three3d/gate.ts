/*
 * Capability gate for 3D views. No three.js here: this runs in the main chunk before any 3D code is fetched.
 *
 * The poster (a static drawing) stays when any of these apply: reduced motion, saveData, low-end hardware
 * (2 cores or 2 GB or less), no WebGL 2, or a software rasteriser (SwiftShader, llvmpipe and similar).
 * For the first three the page may offer a "Show the 3D model" opt-in (see OPT_IN_REASONS).
 *
 * Test override: `?3d=force` (any view) or `?<flag>=force` (one view, e.g. `?hero3d=force`) skips the low-end
 * and software-renderer checks. Reduced motion and saveData are never overridden by the URL.
 */

export type GateReason =
  | 'no-window'
  | 'reduced-motion'
  | 'save-data'
  | 'low-end'
  | 'no-webgl'
  | 'software-webgl'
  | 'context-lost'
  | 'error';

/** Reasons for which the user may still choose to load the 3D view. */
export const OPT_IN_REASONS: ReadonlySet<GateReason> = new Set(['reduced-motion', 'save-data', 'low-end']);

/** True when the URL forces 3D for testing: `?3d=force` or `?<flag>=force`. */
export function isForced(flag?: string): boolean {
  if (typeof location === 'undefined') return false;
  const q = new URLSearchParams(location.search);
  return q.get('3d') === 'force' || (flag ? q.get(flag) === 'force' : false);
}

export function prefersReducedMotion(): boolean {
  return typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

/** The cheap synchronous checks. Returns why the poster should stay, or null. */
export function softGate(flag?: string): GateReason | null {
  if (typeof window === 'undefined') return 'no-window';
  if (prefersReducedMotion()) return 'reduced-motion';
  const nav = navigator as Navigator & { connection?: { saveData?: boolean }; deviceMemory?: number };
  if (nav.connection?.saveData) return 'save-data';
  if (!isForced(flag) && ((nav.hardwareConcurrency && nav.hardwareConcurrency <= 2) || (nav.deviceMemory && nav.deviceMemory <= 2))) return 'low-end';
  return null;
}

const SOFTWARE = /swiftshader|llvmpipe|software/i;

function webglSync(flag?: string): GateReason | null {
  try {
    const c = document.createElement('canvas');
    const gl = c.getContext('webgl2');
    if (!gl) return 'no-webgl';
    const info = gl.getExtension('WEBGL_debug_renderer_info');
    const name = info ? String(gl.getParameter(info.UNMASKED_RENDERER_WEBGL)) : '';
    gl.getExtension('WEBGL_lose_context')?.loseContext();
    return SOFTWARE.test(name) && !isForced(flag) ? 'software-webgl' : null;
  } catch {
    return 'no-webgl';
  }
}

/** The probe runs in a worker on an OffscreenCanvas: the first WebGL context can take hundreds of ms. */
const PROBE = `try{const c=new OffscreenCanvas(1,1);const gl=c.getContext('webgl2');let n='';if(gl){const i=gl.getExtension('WEBGL_debug_renderer_info');n=i?String(gl.getParameter(i.UNMASKED_RENDERER_WEBGL)):'';const l=gl.getExtension('WEBGL_lose_context');if(l)l.loseContext();}postMessage({ok:!!gl,name:n});}catch(e){postMessage({ok:null,name:''});}`;

let cached: Promise<GateReason | null> | null = null;

/** WebGL 2 present and not a software rasteriser. Cached per page load. */
export function webglGate(flag?: string): Promise<GateReason | null> {
  if (cached && !isForced(flag)) return cached;
  const run = (): Promise<GateReason | null> => {
    if (typeof Worker === 'undefined' || typeof OffscreenCanvas === 'undefined') return Promise.resolve(webglSync(flag));
    return new Promise((resolve) => {
      let url = '';
      let w: Worker | null = null;
      const done = (r: GateReason | null) => {
        w?.terminate();
        if (url) URL.revokeObjectURL(url);
        resolve(r);
      };
      try {
        url = URL.createObjectURL(new Blob([PROBE], { type: 'text/javascript' }));
        w = new Worker(url);
        w.onmessage = (e: MessageEvent<{ ok: boolean | null; name: string }>) => {
          // ok === null: no WebGL in workers here, so ask on the main thread
          if (e.data.ok === null) return done(webglSync(flag));
          if (!e.data.ok) return done('no-webgl');
          done(SOFTWARE.test(e.data.name) && !isForced(flag) ? 'software-webgl' : null);
        };
        w.onerror = () => done(webglSync(flag));
      } catch {
        done(webglSync(flag));
      }
    });
  };
  cached = run();
  return cached;
}

/** requestIdleCallback with a timeout, or a short timer. Returns a cancel function. */
export function whenIdle(cb: () => void, timeout = 2500): () => void {
  const w = window as Window & {
    requestIdleCallback?: (cb: () => void, o?: { timeout: number }) => number;
    cancelIdleCallback?: (h: number) => void;
  };
  if (w.requestIdleCallback) {
    const h = w.requestIdleCallback(cb, { timeout });
    return () => w.cancelIdleCallback?.(h);
  }
  const h = window.setTimeout(cb, 600);
  return () => clearTimeout(h);
}
