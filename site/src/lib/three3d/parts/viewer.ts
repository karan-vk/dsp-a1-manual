/*
 * Lazy 3D viewer controller for <PartPreview />.
 * Dynamically imported inside useLazy3D's mount callback so three.js stays out of the main chunk.
 */
import { Box3, Group, Vector3 } from 'three';
import { createOrbit, createProjector, createStage, yieldToMain, type Anchor } from '../three.ts';
import type { HotspotItem, Projected } from '../types.ts';
import { buildPart, type BuiltPart } from './index.ts';
import type { PackageId, PartDimensionsMm, PartInput } from './types.ts';

export interface PartViewMeta {
  hotspots: HotspotItem[];
  dimensionsMm: PartDimensionsMm;
  triangles: number;
  drawCalls: number;
}

export interface PartViewOptions {
  canvas: HTMLCanvasElement;
  input: PartInput;
  showCoin: boolean;
  reducedMotion: boolean;
  onLost: () => void;
  onProject: (list: Projected[]) => void;
  onMeta?: (meta: PartViewMeta) => void;
}

export interface PartView {
  setShowCoin(show: boolean): void;
  nudge(yaw: number, pitch: number): void;
  projectNow(): void;
  info(): { triangles: number; drawCalls: number };
  dispose(): void;
}

const TOP_DOWN_PACKAGES = new Set<PackageId>([
  'ic-dip',
  'ic-sop',
  'ic-qfp',
  'semi-sot23',
  'resistor-chip',
  'cap-mlcc-chip',
  'diode-sod323',
  'diode-bridge-dip4',
]);

function boxCorners(group: Group, pad = 1.12): { corners: Vector3[]; center: Vector3; size: Vector3 } {
  const box = new Box3().setFromObject(group);
  const center = new Vector3();
  const size = new Vector3();
  box.getCenter(center);
  box.getSize(size);
  const hx = Math.max(size.x * 0.5, 0.08) * pad;
  const hy = Math.max(size.y * 0.5, 0.08) * pad;
  const hz = Math.max(size.z * 0.5, 0.08) * pad;
  const corners: Vector3[] = [];
  for (const sx of [-1, 1]) {
    for (const sy of [-1, 1]) {
      for (const sz of [-1, 1]) {
        corners.push(new Vector3(center.x + sx * hx, center.y + sy * hy, center.z + sz * hz));
      }
    }
  }
  return { corners, center, size };
}

function toHotspots(built: BuiltPart): HotspotItem[] {
  return built.anchors.map((a) => ({
    id: a.id,
    short: a.short,
    label: a.label,
    what: a.what,
    danger: a.danger,
    chip: true,
  }));
}

function toAnchors(built: BuiltPart): Anchor[] {
  return built.anchors.map((a) => ({
    id: a.id,
    pos: a.pos,
    normal: a.normal,
  }));
}

export async function createPartView(o: PartViewOptions): Promise<PartView> {
  let currentCoin = o.showCoin;
  let built = buildPart({ ...o.input, showCoin: currentCoin });
  if (!built) {
    throw new Error('Part package could not be built for 3D preview.');
  }

  let bounds = boxCorners(built.group);
  const footprint = Math.max(bounds.size.x, bounds.size.z, 0.4);
  const stage = await createStage({
    canvas: o.canvas,
    fov: 26,
    near: 0.02,
    far: 60,
    studio: true,
    envIntensity: 1.2,
    shadow: { width: footprint * 2.4, depth: footprint * 2.4, y: -0.002 },
    reducedMotion: o.reducedMotion,
    onLost: o.onLost,
    maxDpr: 2,
  });

  const holder = new Group();
  holder.name = 'part-holder';
  holder.add(built.group);
  stage.scene.add(holder);

  const isTopDown = TOP_DOWN_PACKAGES.has(built.packageId);
  const basePose = isTopDown
    ? { yaw: 0.24, pitch: 0.62, zoom: 1.15 }
    : { yaw: 0.28, pitch: 0.26, zoom: 1.12 };

  const target = bounds.center.clone();
  const orbit = createOrbit(stage, {
    target,
    pose: basePose,
    fitPoints: () => bounds.corners,
    yawRange: Math.PI,
    pitchMin: -0.35,
    pitchMax: 1.35,
    margin: 0.88,
    sway: !o.reducedMotion,
    swayFor: 30000,
  });

  const projector = createProjector(stage, o.onProject, toAnchors(built));

  const notifyMeta = () => {
    if (!built) return;
    o.onMeta?.({
      hotspots: toHotspots(built),
      dimensionsMm: built.dimensionsMm,
      triangles: built.stats.triangles,
      drawCalls: built.stats.drawCalls,
    });
  };
  notifyMeta();

  await yieldToMain();
  await stage.warm([holder]);
  stage.renderNow();
  stage.kick();

  let disposed = false;

  return {
    setShowCoin(next) {
      if (disposed || next === currentCoin) return;
      currentCoin = next;
      const nextBuilt = buildPart({ ...o.input, showCoin: next });
      if (!nextBuilt) return;
      if (built) {
        holder.remove(built.group);
        built.dispose();
      }
      built = nextBuilt;
      holder.add(built.group);
      bounds = boxCorners(built.group);
      target.copy(bounds.center);
      orbit.fit();
      projector.set(toAnchors(built));
      notifyMeta();
      stage.renderNow();
      stage.kick();
    },
    nudge(yaw, pitch) {
      orbit.nudge(yaw, pitch);
    },
    projectNow() {
      if (!disposed) projector.project();
    },
    info() {
      return {
        triangles: stage.renderer.info.render.triangles,
        drawCalls: stage.renderer.info.render.calls,
      };
    },
    dispose() {
      if (disposed) return;
      disposed = true;
      projector.dispose();
      orbit.dispose();
      if (built) {
        holder.remove(built.group);
        built.dispose();
        built = null;
      }
      stage.dispose();
    },
  };
}
