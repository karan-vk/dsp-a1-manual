/*
 * Shared 3D kit, three.js side. Import lazily (dynamic import inside a useLazy3D mount callback) so three.js
 * stays out of the first paint. See README.md.
 */
export { createStage, disposeTree, slicer, yieldToMain, type Stage, type StageOptions, type FrameCallback } from './stage.ts';
export { createOrbit, pointerNdc, type Orbit, type OrbitOptions, type OrbitPose } from './orbit.ts';
export { createProjector, pickAt, type Anchor, type Projector } from './anchors.ts';
export { Batcher, bevelKey, cylZ, instanced, lathe, latheZ, mergeAll, phillips, rbox, roundedRect, xf } from './geometry.ts';
export * as tex from './textures.ts';
