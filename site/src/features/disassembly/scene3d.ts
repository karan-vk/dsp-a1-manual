/*
 * The 3D disassembly views (lazy chunk): the shared DSP-A1 unit plus the disassembly rig, on the kit's stage,
 * limited orbit and hotspot projector. One module drives both the step-by-step walkthrough and the exploded view.
 */
import { Vector3 } from 'three';
import { createOrbit, createProjector, createStage, pickAt, yieldToMain, type Anchor, type OrbitPose } from '../../lib/three3d/three.ts';
import type { Projected } from '../../lib/three3d/types.ts';
import { buildUnit } from '../../lib/three3d/unit/build.ts';
import { DIM, type Finish } from '../../lib/three3d/unit/measurements.ts';
import { RIG_STEPS, type RigPartId } from '../../lib/three3d/unit/rig-data.ts';
import { createRig, type RigMode } from '../../lib/three3d/unit/rig.ts';

export interface DisViewOptions {
  canvas: HTMLCanvasElement;
  reducedMotion: boolean;
  onLost: () => void;
  mode: RigMode;
  finish: Finish;
  step?: number;
  explode?: number;
  onProject: (list: Projected[]) => void;
  /** Exploded view: a part was clicked. */
  onPickPart?: (part: RigPartId) => void;
  onHoverPart?: (part: RigPartId | null) => void;
}

export interface DisView {
  setStep(k: number, opts?: { replay?: boolean; instant?: boolean }): void;
  setExplode(t: number): void;
  setFinish(f: Finish): void;
  setShowAll(on: boolean): void;
  /** Anchor ids to project (hotspots). */
  setAnchors(ids: string[]): void;
  outline(part: RigPartId | null): void;
  nudge(yaw: number, pitch: number): void;
  info(): { triangles: number; calls: number; geometries: number; textures: number };
  dispose(): void;
}

const EXPLODED_POSE: OrbitPose = { yaw: 0.72, pitch: 0.46 };

export async function createDisassemblyView(o: DisViewOptions): Promise<DisView> {
  const stage = await createStage({
    canvas: o.canvas,
    fov: 20,
    reducedMotion: o.reducedMotion,
    onLost: o.onLost,
    shadow: { width: (DIM.W + 2 * DIM.CHEEK + 120) * 0.01, depth: (DIM.D + 120) * 0.01 },
  });
  const unit = await buildUnit(stage, { finish: o.finish, inside: true, lid: 0, door: 0 });
  stage.scene.add(unit.root);
  await yieldToMain();
  const rig = await createRig(stage, unit, { finish: o.finish, mode: o.mode });
  await yieldToMain();

  const target = new Vector3(0, (DIM.H / 2) * 0.01, 0);
  let pose: OrbitPose = o.mode === 'explode' ? EXPLODED_POSE : RIG_STEPS[o.step ?? 0]!.pose;
  let hover: RigPartId | null = null;
  const pick = (e: { clientX: number; clientY: number }) => pickAt(stage, e, rig.pickables(), 'rigPart') as RigPartId | null;
  const orbit = createOrbit(stage, {
    target,
    pose,
    fitPoints: () => rig.fitPoints(),
    yawRange: o.mode === 'explode' ? 1.1 : 0.9,
    pitchMin: o.mode === 'explode' ? -0.05 : -0.62,
    pitchMax: 1.2,
    margin: 0.94,
    sway: false,
    onTap: (e) => {
      if (o.mode !== 'explode' || !o.onPickPart) return;
      const id = pick(e);
      if (id) o.onPickPart(id);
    },
    onHover: (e) => {
      if (o.mode !== 'explode' || !o.onHoverPart) return;
      const id = e ? pick(e) : null;
      if (id !== hover) {
        hover = id;
        stage.canvas.style.cursor = id ? 'pointer' : '';
        o.onHoverPart(id);
      }
    },
  });

  /** Aim at the middle of what has to be in frame (parked or exploded parts shift it). */
  const reframe = (keepUser: boolean) => {
    const pts = rig.fitPoints();
    const lo = new Vector3(Infinity, Infinity, Infinity);
    const hi = new Vector3(-Infinity, -Infinity, -Infinity);
    for (const p of pts) {
      lo.min(p);
      hi.max(p);
    }
    const c = lo.add(hi).multiplyScalar(0.5).sub(target);
    const auto = pose.tx === undefined && pose.ty === undefined && pose.tz === undefined;
    orbit.setPose(auto ? { ...pose, tx: c.x, ty: c.y, tz: c.z } : pose, { keepUser });
  };

  if (o.mode === 'walk') rig.setStep(o.step ?? 0, { instant: true });
  else rig.setExplode(o.explode ?? 0);
  rig.update(0);
  reframe(false);

  const offFrame = stage.onFrame((_t, dt) => rig.update(dt));
  const projector = createProjector(stage, o.onProject, []);
  const anchorsFor = (ids: string[]): Anchor[] =>
    ids.flatMap((id) => {
      const a = rig.anchor(id);
      if (!a) return [];
      // the projector reads `normal` once per frame through this getter, so x-ray mode can drop it
      return [{ id, pos: a.pos, get normal() { return a.normal ?? undefined; }, visible: a.visible }];
    });

  await stage.warm(rig.warmParts(), unit.textures());
  stage.kick();
  // for the perf probe and screenshots
  (window as unknown as { __dis3d?: Record<string, unknown> }).__dis3d = { ...(window as unknown as { __dis3d?: Record<string, unknown> }).__dis3d, [o.mode]: { stage, unit, rig } };

  return {
    setStep(k, opts) {
      const instant = opts?.instant ?? false;
      rig.setStep(k, { replay: opts?.replay, instant });
      pose = RIG_STEPS[k]!.pose;
      rig.update(0);
      reframe(false);
    },
    setExplode(t) {
      rig.setExplode(t);
      reframe(true);
    },
    setFinish(f) {
      rig.setFinish(f);
      reframe(true);
    },
    setShowAll: (on) => rig.setShowAll(on),
    setAnchors: (ids) => projector.set(anchorsFor(ids)),
    outline: (p) => rig.outline(p),
    nudge: (y, p) => orbit.nudge(y, p),
    info() {
      const i = stage.renderer.info;
      return { triangles: i.render.triangles, calls: i.render.calls, geometries: i.memory.geometries, textures: i.memory.textures };
    },
    dispose() {
      offFrame();
      projector.dispose();
      orbit.dispose();
      stage.dispose();
    },
  };
}
