/*
 * The DSP-A1 unit, three.js side (lazy). Measurements without three live in './measurements.ts' and can be
 * imported from the main chunk (posters, DOM overlays).
 */
export { buildUnit, MM_SCALE, type UnitOptions, type UnitHandles, type UnitMaterials, type AssemblyId, type RearMark } from './build.ts';
export { createUnitView, POSES, type UnitView, type UnitViewOptions, type UnitAnchor } from './view.ts';
export type { FLState } from './textures.ts';
