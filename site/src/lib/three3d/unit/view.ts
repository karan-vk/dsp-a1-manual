/*
 * A ready-made interactive view of the DSP-A1: stage + unit + limited orbit + hotspot projection +
 * door/lid tweens + picking of inside parts. The home hero, /specs/rear and /specs/inside all use this;
 * other pages can too. Lazy chunk only (imports three).
 */
import { Vector3 } from 'three';
import { createProjector, pickAt, type Anchor } from '../anchors.ts';
import { createOrbit, type OrbitPose } from '../orbit.ts';
import { createStage, yieldToMain, type Stage } from '../stage.ts';
import type { Projected } from '../types.ts';
import { buildUnit, type UnitHandles, type UnitOptions } from './build.ts';
import { DIM } from './measurements.ts';

/** Named camera poses that suit the unit (yaw 0 = straight at the front). */
export const POSES = {
  front: { yaw: -0.36, pitch: 0.17 },
  door: { yaw: -0.3, pitch: 0.15, ty: -0.06 },
  inside: { yaw: -0.18, pitch: 0.98, zoom: 0.94, ty: -0.1 },
  insideTop: { yaw: -0.08, pitch: 1.12, zoom: 0.86, ty: -0.14 },
  rear: { yaw: Math.PI - 0.34, pitch: 0.16 },
  rearFlat: { yaw: Math.PI - 0.1, pitch: 0.08, zoom: 0.9 },
} satisfies Record<string, OrbitPose>;

/** An anchor in unit coordinates; the view converts it to world space. */
export type UnitAnchor =
  | { id: string; front: [x: number, y: number, dz: number]; when?: () => boolean }
  | { id: string; rear: [u: number, v: number, dz?: number]; when?: () => boolean }
  | { id: string; inside: [x: number, z: number, h: number]; when?: () => boolean };

export interface UnitViewOptions extends UnitOptions {
  canvas: HTMLCanvasElement;
  reducedMotion: boolean;
  onLost: () => void;
  pose: OrbitPose;
  anchors?: UnitAnchor[];
  onProject?: (list: Projected[]) => void;
  /** A click on an inside part (id from INSIDE) while the lid is off. */
  onPickPart?: (partId: string) => void;
  /** Mouse over an inside part while the lid is off, or null. */
  onHoverPart?: (partId: string | null) => void;
  /** Turn range round the pose. */
  yawRange?: number;
  pitchMin?: number;
  pitchMax?: number;
  sway?: boolean;
  margin?: number;
  /** Vertical field of view in degrees (default 24; small values look nearly orthographic). */
  fov?: number;
}

export interface UnitView {
  stage: Stage;
  unit: UnitHandles;
  /** Tween the camera to a pose (resets the user's turn). */
  setPose(p: OrbitPose): void;
  /** Tween the door (0 closed, 1 open) and the lid (0 on, 1 off). */
  setDoor(t: number): void;
  setLid(t: number): void;
  setAnchors(a: UnitAnchor[]): void;
  nudge(yaw: number, pitch: number): void;
  /** renderer.info after the last frame: triangles and draw calls. */
  info(): { triangles: number; calls: number; geometries: number; textures: number };
  dispose(): void;
}

export async function createUnitView(o: UnitViewOptions): Promise<UnitView> {
  const stage = await createStage({
    canvas: o.canvas,
    fov: o.fov,
    near: o.fov && o.fov < 10 ? 2 : undefined,
    far: o.fov && o.fov < 10 ? 400 : undefined,
    reducedMotion: o.reducedMotion,
    onLost: o.onLost,
    shadow: { width: (DIM.W + 2 * DIM.CHEEK + 90) * 0.01, depth: (DIM.D + 90) * 0.01 },
  });
  // no frame until the shaders are warm: an early frame would compile everything in one long task
  const release = stage.hold();
  const goal = { door: o.door ?? 0, lid: o.lid ?? 0 };
  // a view that starts with the lid off needs the inside now, whatever `inside` says
  const unit = await buildUnit(stage, o.inside === 'lazy' && (o.lid ?? 0) > 0 ? { ...o, inside: true } : o);
  stage.scene.add(unit.root);
  await yieldToMain();

  const target = new Vector3(0, (DIM.H / 2) * 0.01, 0);
  const orbit = createOrbit(stage, {
    target,
    pose: o.pose,
    fitPoints: () => unit.corners(),
    yawRange: o.yawRange,
    pitchMin: o.pitchMin,
    pitchMax: o.pitchMax,
    sway: o.sway,
    margin: o.margin,
    onTap: (e) => {
      if (!o.onPickPart || unit.state.lid < 0.85) return;
      const id = pickAt(stage, e, unit.pickables, 'part');
      if (id) o.onPickPart(id);
    },
    onHover: (e) => {
      if (!o.onHoverPart) return;
      const id = e && unit.state.lid > 0.85 ? pickAt(stage, e, unit.pickables, 'part') : null;
      if (id !== hover) {
        hover = id;
        stage.canvas.style.cursor = id ? 'pointer' : '';
        o.onHoverPart(id);
      }
    },
  });
  let hover: string | null = null;

  // door and lid tweens
  const reduced = o.reducedMotion;
  let lidWanted = goal.lid;
  const offFrame = stage.onFrame((_t, dt) => {
    let moving = false;
    const step = (cur: number, to: number) => (reduced ? to : Math.abs(to - cur) < 0.002 ? to : cur + (to - cur) * (1 - Math.exp(-dt * 6)));
    const d = step(unit.state.door, goal.door);
    if (d !== unit.state.door) {
      unit.setDoor(d);
      moving = true;
    }
    const l = step(unit.state.lid, goal.lid);
    if (l !== unit.state.lid) {
      unit.setLid(l);
      moving = true;
    }
    return moving;
  });

  // finish changes the width (side panels): refit
  const setFinish = unit.setFinish;
  unit.setFinish = (f) => {
    setFinish(f);
    orbit.fit();
  };

  const toAnchor = (a: UnitAnchor): Anchor => {
    if ('front' in a) return { id: a.id, pos: unit.front(...a.front), normal: new Vector3(0, 0, 1), visible: a.when };
    if ('rear' in a) return { id: a.id, pos: unit.rear(a.rear[0], a.rear[1], a.rear[2] ?? 4), normal: new Vector3(0, 0, -1), visible: a.when };
    return { id: a.id, pos: unit.inside(...a.inside), normal: new Vector3(0, 1, 0), visible: a.when };
  };
  const projector = o.onProject ? createProjector(stage, o.onProject, (o.anchors ?? []).map(toAnchor)) : null;

  const A = unit.assemblies;
  await stage.warm([A.front, A.rear, ...A.inside.children, A.frames, A.lid, A.cheeks, A.chassis, A.feet], unit.textures());
  release();
  stage.kick();

  // a lazily built inside is built and warmed on the first request to lift the lid, then the lid goes
  let insideReady = A.inside.children.length > 0 || o.inside === false;
  let insideJob: Promise<void> | null = null;
  const ensureInside = () => (insideJob ??= (async () => {
    await unit.ensureInside();
    await stage.warm([...A.inside.children, A.frames]);
    insideReady = true;
  })());

  return {
    stage,
    unit,
    setPose: (p) => orbit.setPose(p),
    setDoor(t) {
      goal.door = t;
      stage.kick();
    },
    setLid(t) {
      lidWanted = t;
      if (t > 0 && !insideReady) {
        void ensureInside().then(() => {
          goal.lid = lidWanted;
          stage.kick();
        });
        return;
      }
      goal.lid = t;
      stage.kick();
    },
    setAnchors: (a) => projector?.set(a.map(toAnchor)),
    nudge: (y, p) => orbit.nudge(y, p),
    info() {
      const i = stage.renderer.info;
      return { triangles: i.render.triangles, calls: i.render.calls, geometries: i.memory.geometries, textures: i.memory.textures };
    },
    dispose() {
      offFrame();
      projector?.dispose();
      orbit.dispose();
      stage.dispose();
    },
  };
}
