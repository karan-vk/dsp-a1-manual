/*
 * Shared 3D kit, main-chunk side: no three.js here, safe to import from any page.
 * The three.js side lives in './three.ts' (import it lazily, inside the mount callback of useLazy3D).
 * See README.md.
 */
export { isForced, prefersReducedMotion, softGate, webglGate, whenIdle, OPT_IN_REASONS, type GateReason } from './gate.ts';
export { useLazy3D, type Lazy3D, type Mode3D, type MountContext } from './useLazy3D.ts';
export { Viewer3D, OptIn3D, useAfterPaint, HotspotLayer, CANVAS_CLASS, type Viewer3DProps, type HotspotLayerProps, type HotspotLayerHandle } from './Viewer3D.tsx';
export type { HotspotItem, Projected } from './types.ts';
