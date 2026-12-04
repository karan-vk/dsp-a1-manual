/* Shared builder return type and anchor structure (imports Three.js Vector3 & Group). */
import type { Group, Vector3 } from 'three';
import type { PartDimensionsMm } from '../types.ts';

/**
 * A 3D lead or visual-feature anchor in the returned Group's local coordinates.
 * Matches both site/src/lib/three3d/anchors.ts (Anchor) and types.ts (HotspotItem) so
 * callers can feed `anchors` directly into createProjector() and <HotspotLayer />.
 */
export interface PartAnchor {
  id: string;
  /** Local 3D position inside the returned Group (scene units, 1 unit = 10 mm). */
  pos: Vector3;
  /** Optional outward normal so back-facing anchors auto-hide when orbited behind the body. */
  normal?: Vector3;
  /** Short chip text, e.g. "B", "C", "E", "+", "-", "Pin 1", "K". */
  short: string;
  /** Accessible full label, e.g. "Collector (also the metal tab)". */
  label: string;
  /** One plain sentence explaining this lead or marking. */
  what: string;
  /** True for mains or live heatsink-connected collector tabs. */
  danger?: boolean;
}

export interface BuilderOutput {
  group: Group;
  anchors: PartAnchor[];
  dimensionsMm: PartDimensionsMm;
}
