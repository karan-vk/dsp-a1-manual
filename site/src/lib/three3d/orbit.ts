/*
 * Limited orbit for product views: the camera turns round a target within a yaw and pitch range, tweens
 * between named poses, keeps the object framed (fit to a set of points for the current aspect), has drag
 * inertia, and an optional gentle idle sway that never spins and stops after a while without input.
 *
 * Touch drags only turn (vertical swipes scroll the page: the canvas uses touch-action: pan-y).
 * A pointer press that does not move is reported as a tap (for picking).
 */
import { Vector2, Vector3 } from 'three';
import type { Stage } from './stage.ts';

export interface OrbitPose {
  /** 0 looks straight at +z (the front of the model); positive turns the camera to the model's right. */
  yaw: number;
  /** Up from the horizon, radians. */
  pitch: number;
  /** Distance factor on top of the fitted distance (1 = fit). */
  zoom?: number;
  /** Target offsets in scene units. */
  tx?: number;
  ty?: number;
  tz?: number;
}

export interface OrbitOptions {
  target: Vector3;
  pose: OrbitPose;
  /** Points that must stay in frame (e.g. the 8 corners of the model's box). Called on every fit. */
  fitPoints: () => Vector3[];
  /** How far the user may turn away from the pose: yaw ± yawRange, pitch within [pitchMin, pitchMax]. */
  yawRange?: number;
  pitchMin?: number;
  pitchMax?: number;
  /** Margin factor for the fit (smaller = tighter). Default 0.96. */
  margin?: number;
  /** Idle sway. Default true unless reduced motion. */
  sway?: boolean;
  /** ms after the last input until the sway fades out. Default 45 s. */
  swayFor?: number;
  /** A press without a drag. */
  onTap?: (e: PointerEvent) => void;
  /** Mouse moved without dragging (throttled to one per frame), or left the canvas (null). */
  onHover?: (e: PointerEvent | null) => void;
}

export interface Orbit {
  /** Tween to a pose; resets the user's turn unless keepUser. */
  setPose(p: OrbitPose, opts?: { keepUser?: boolean; instant?: boolean }): void;
  /** Turn by a step (keyboard). */
  nudge(yaw: number, pitch: number): void;
  /** Recompute the fitted distance (call after the model's size changes). */
  fit(): void;
  /** Current yaw including the user's turn and the sway. */
  yaw(): number;
  /** Turn the idle sway on or off (e.g. off while a part is selected). */
  setSway(on: boolean): void;
  dispose(): void;
}

const DEFAULTS = { yawRange: 0.85, pitchMin: -0.06, pitchMax: 1.15, margin: 0.96, swayFor: 45000 };

export function createOrbit(stage: Stage, o: OrbitOptions): Orbit {
  const { camera, canvas } = stage;
  const reduced = stage.reducedMotion;
  const yawRange = o.yawRange ?? DEFAULTS.yawRange;
  const pitchMin = o.pitchMin ?? DEFAULTS.pitchMin;
  const pitchMax = o.pitchMax ?? DEFAULTS.pitchMax;
  const margin = o.margin ?? DEFAULTS.margin;
  const swayFor = o.swayFor ?? DEFAULTS.swayFor;
  let swayOn = o.sway ?? !reduced;

  const norm = (p: OrbitPose) => ({ yaw: p.yaw, pitch: p.pitch, zoom: p.zoom ?? 1, tx: p.tx ?? 0, ty: p.ty ?? 0, tz: p.tz ?? 0 });
  let goal = norm(o.pose);
  const cam = { ...goal };
  const user = { yaw: 0, pitch: 0 };
  const vel = { yaw: 0, pitch: 0 };
  let fitDist = 10;
  let dragging = false;
  let lastInput = performance.now();
  let yawNow = cam.yaw;
  let swayTimer = 0;

  const fit = () => {
    const pts = o.fitPoints();
    const dir = new Vector3(Math.sin(goal.yaw) * Math.cos(goal.pitch), Math.sin(goal.pitch), Math.cos(goal.yaw) * Math.cos(goal.pitch));
    const right = new Vector3(0, 1, 0).cross(dir).normalize();
    const up = dir.clone().cross(right).normalize();
    const tv = Math.tan(((camera.fov / 2) * Math.PI) / 180) * margin;
    const th = tv * camera.aspect;
    const tgt = o.target.clone().add(new Vector3(goal.tx, goal.ty, goal.tz));
    let dist = 0;
    const v = new Vector3();
    for (const q of pts) {
      v.copy(q).sub(tgt);
      const xc = v.dot(right);
      const yc = v.dot(up);
      const zc = v.dot(dir);
      dist = Math.max(dist, zc + Math.abs(xc) / th, zc + Math.abs(yc) / tv);
    }
    fitDist = dist;
  };

  const clampUser = () => {
    user.yaw = Math.max(-yawRange, Math.min(yawRange, user.yaw));
    user.pitch = Math.max(pitchMin - goal.pitch, Math.min(pitchMax - goal.pitch, user.pitch));
  };
  const approach = (cur: number, to: number, dt: number, k: number) => (reduced ? to : cur + (to - cur) * (1 - Math.exp(-dt * k)));
  const tgt = new Vector3();

  const offFrame = stage.onFrame((t, dt) => {
    let moving = false;
    for (const k of ['yaw', 'pitch', 'zoom', 'tx', 'ty', 'tz'] as const) {
      const before = cam[k];
      cam[k] = approach(cam[k], goal[k], dt, 5);
      if (Math.abs(cam[k] - goal[k]) < 0.0005) cam[k] = goal[k];
      if (cam[k] !== before) moving = true;
    }
    if (!dragging && (Math.abs(vel.yaw) > 0.0001 || Math.abs(vel.pitch) > 0.0001)) {
      user.yaw += vel.yaw;
      user.pitch += vel.pitch;
      vel.yaw *= Math.pow(0.0015, dt);
      vel.pitch *= Math.pow(0.0015, dt);
      clampUser();
      moving = true;
    }
    let swayYaw = 0;
    let swayPitch = 0;
    let swaying = false;
    if (swayOn && !reduced) {
      const idle = t - lastInput;
      const amp = Math.min(1, Math.max(0, (idle - 2500) / 2000)) * Math.min(1, Math.max(0, (swayFor - idle) / 4000));
      if (amp > 0) {
        const s = t / 1000;
        swayYaw = Math.sin(s * 0.42) * 0.07 * amp;
        swayPitch = Math.sin(s * 0.31 + 1) * 0.018 * amp;
        swaying = true;
      } else if (idle < 2500 && !swayTimer) {
        // wake the loop when the sway is due, without drawing frames meanwhile
        swayTimer = window.setTimeout(() => {
          swayTimer = 0;
          stage.kick();
        }, 2600 - idle);
      }
    }
    yawNow = cam.yaw + user.yaw + swayYaw;
    const pitch = Math.min(pitchMax, Math.max(pitchMin, cam.pitch + user.pitch + swayPitch));
    const dist = fitDist * cam.zoom;
    tgt.copy(o.target).add(new Vector3(cam.tx, cam.ty, cam.tz));
    camera.position.set(
      tgt.x + Math.sin(yawNow) * Math.cos(pitch) * dist,
      tgt.y + Math.sin(pitch) * dist,
      tgt.z + Math.cos(yawNow) * Math.cos(pitch) * dist,
    );
    camera.lookAt(tgt);
    return moving || dragging ? true : swaying ? 'slow' : undefined;
  });
  const offResize = stage.onResize(() => fit());

  // ---------- input ----------
  let downX = 0;
  let downY = 0;
  let moved = 0;
  let pointerId = -1;
  let lastX = 0;
  let lastY = 0;
  let hoverQueued = false;
  let hoverEvent: PointerEvent | null = null;

  const onDown = (e: PointerEvent) => {
    if (e.button !== 0) return;
    pointerId = e.pointerId;
    dragging = true;
    downX = lastX = e.clientX;
    downY = lastY = e.clientY;
    moved = 0;
    vel.yaw = vel.pitch = 0;
    lastInput = performance.now();
    canvas.setPointerCapture(e.pointerId);
    stage.kick();
  };
  const onMove = (e: PointerEvent) => {
    if (dragging && e.pointerId === pointerId) {
      const dx = e.clientX - lastX;
      const dy = e.clientY - lastY;
      lastX = e.clientX;
      lastY = e.clientY;
      moved = Math.max(moved, Math.hypot(e.clientX - downX, e.clientY - downY));
      vel.yaw = -dx * 0.0065;
      vel.pitch = e.pointerType === 'touch' ? 0 : dy * 0.0045;
      user.yaw += vel.yaw;
      user.pitch += vel.pitch;
      clampUser();
      lastInput = performance.now();
      stage.kick();
      return;
    }
    if (e.pointerType !== 'mouse' || !o.onHover) return;
    hoverEvent = e;
    if (hoverQueued) return;
    hoverQueued = true;
    requestAnimationFrame(() => {
      hoverQueued = false;
      if (hoverEvent) o.onHover?.(hoverEvent);
    });
  };
  const onUp = (e: PointerEvent) => {
    if (e.pointerId !== pointerId) return;
    dragging = false;
    pointerId = -1;
    if (moved < 6) {
      vel.yaw = vel.pitch = 0;
      o.onTap?.(e);
    }
    lastInput = performance.now();
    stage.kick();
  };
  const onCancel = () => {
    dragging = false;
    pointerId = -1;
    stage.kick();
  };
  const onLeave = () => {
    hoverEvent = null;
    o.onHover?.(null);
  };
  canvas.addEventListener('pointerdown', onDown);
  canvas.addEventListener('pointermove', onMove);
  canvas.addEventListener('pointerup', onUp);
  canvas.addEventListener('pointercancel', onCancel);
  canvas.addEventListener('pointerleave', onLeave);
  fit();

  return {
    setPose(p, opts = {}) {
      goal = norm(p);
      if (!opts.keepUser) {
        user.yaw = user.pitch = 0;
        vel.yaw = vel.pitch = 0;
      }
      clampUser();
      if (opts.instant) Object.assign(cam, goal);
      lastInput = performance.now();
      fit();
      stage.kick();
    },
    nudge(yaw, pitch) {
      user.yaw += yaw;
      user.pitch += pitch;
      clampUser();
      lastInput = performance.now();
      stage.kick();
    },
    fit() {
      fit();
      stage.kick();
    },
    yaw: () => yawNow,
    setSway(on) {
      swayOn = on && !reduced;
      lastInput = performance.now();
      stage.kick();
    },
    dispose() {
      clearTimeout(swayTimer);
      offFrame();
      offResize();
      canvas.removeEventListener('pointerdown', onDown);
      canvas.removeEventListener('pointermove', onMove);
      canvas.removeEventListener('pointerup', onUp);
      canvas.removeEventListener('pointercancel', onCancel);
      canvas.removeEventListener('pointerleave', onLeave);
    },
  };
}

/** Normalised device coordinates for a pointer event over the stage canvas. */
export function pointerNdc(stage: Stage, e: { clientX: number; clientY: number }, out = new Vector2()) {
  const r = stage.canvas.getBoundingClientRect();
  return out.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
}
