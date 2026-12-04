/*
 * Lazy 3D view controller for the RAV160 remote control.
 * Built on lib/three3d/three.ts: createStage, createOrbit, createProjector, pickAt, and slicer.
 * Handles smooth state transitions (lid, SW1-SW3, battery cover, exploded view), key press
 * travel + TRANSMIT LED + IR flash animation, switch click/drag, and live hotspot projection.
 */
import { InstancedMesh, Raycaster, Vector3, type Object3D } from 'three';
import {
  createOrbit,
  createProjector,
  createStage,
  pickAt,
  pointerNdc,
  yieldToMain,
  type Anchor,
  type OrbitPose,
  type Stage,
} from '../../../lib/three3d/three.ts';
import { slicer } from '../../../lib/three3d/stage.ts';
import type { Projected } from '../../../lib/three3d/index.ts';
import type { Bank, MacroSpeed, RemoteState, Sw1 } from '../model.ts';
import {
  BODY_MM,
  EXPLODE_PARTS,
  KEY_SPECS,
  MM_TO_SCENE,
} from './measurements.ts';
import { buildRemote3DAsync, type Remote3DResult } from './index.ts';

const S = MM_TO_SCENE;

export type RemoteViewMode = 'front' | 'side' | 'battery' | 'explode' | 'ir';

export const REMOTE_POSES: Record<RemoteViewMode, OrbitPose> = {
  front: { yaw: -0.14, pitch: 0.05, zoom: 0.92 },
  side: { yaw: 1.32, pitch: 0.04, zoom: 0.86 },
  battery: { yaw: Math.PI - 0.32, pitch: 0.16, zoom: 0.84, ty: -0.3 },
  explode: { yaw: -0.52, pitch: 0.24, zoom: 0.82, tx: -0.18, ty: -0.02, tz: 0.34 },
  ir: { yaw: -0.18, pitch: 0.4, zoom: 0.84, ty: 0.56 },
};

export interface RemoteViewOptions {
  canvas: HTMLCanvasElement;
  reducedMotion: boolean;
  onLost: () => void;
  initialState: RemoteState;
  initialView: RemoteViewMode;
  onProject?: (list: Projected[]) => void;
  onPickKey?: (keyNo: number) => void;
  onSwitchChange?: (patch: Partial<RemoteState>) => void;
  onPickPart?: (ref: string) => void;
  onToggleBatteryCover?: () => void;
  onHover?: (anchorId: string | null) => void;
}

export interface RemoteView {
  stage: Stage;
  remote: Remote3DResult;
  setViewMode(mode: RemoteViewMode, opts?: { instant?: boolean }): void;
  setRemoteState(state: RemoteState): void;
  setSelectedKey(keyNo: number | null): void;
  setLitLamps(lit: Iterable<string>, conditional?: Iterable<string>): void;
  setBatteryCoverOpen(open: boolean): void;
  setBatteriesVisible(visible: boolean): void;
  setHighlightedPart(ref: string | null): void;
  triggerKeyPress(keyNo: number, sendsIr: boolean): void;
  triggerIrDemo(): void;
  nudge(yaw: number, pitch: number): void;
  info(): { triangles: number; calls: number; geometries: number; textures: number };
  dispose(): void;
}

const sw1ToT = (v: Sw1) => (v === 'PARAMETER' ? 0 : 1);
const sw2ToT = (v: Bank) => (v === 'A' ? 0 : v === 'B' ? 0.5 : 1);
const sw3ToT = (v: MacroSpeed) => (v === 'OFF' ? 0 : v === 'QUICK' ? 0.5 : 1);

const nextSw1 = (v: Sw1): Sw1 => (v === 'SET MENU' ? 'PARAMETER' : 'SET MENU');
const nextSw2 = (v: Bank): Bank => (v === 'A' ? 'B' : v === 'B' ? 'C' : 'A');
const nextSw3 = (v: MacroSpeed): MacroSpeed => (v === 'OFF' ? 'QUICK' : v === 'QUICK' ? 'SLOW' : 'OFF');

const KEY_UNDER_COVER = new Map(KEY_SPECS.map((k) => [k.no, k.underCover]));

export async function createRemoteView(o: RemoteViewOptions): Promise<RemoteView> {
  const tick = slicer(10);

  const stage = await createStage({
    canvas: o.canvas,
    fov: 24,
    near: 0.05,
    far: 40,
    reducedMotion: o.reducedMotion,
    onLost: o.onLost,
    envIntensity: 1.45,
    shadow: { width: 1.6, depth: 1.4, y: -(BODY_MM.height / 2 + 12) * S },
  });

  const remote = await buildRemote3DAsync(tick, {
    initialState: o.initialState,
    showBatteries: true,
    maxAnisotropy: Math.min(8, stage.renderer.capabilities.getMaxAnisotropy()),
  });

  // Slightly soften shadow opacity since the remote stands upright
  stage.setShadowOpacity(0.24, 0.45);
  stage.scene.add(remote.group);
  await yieldToMain();

  // Internal animated state
  let mode: RemoteViewMode = o.initialView;
  let state: RemoteState = { ...o.initialState };
  let batteryCoverOpen = mode === 'battery';

  const goal = {
    lid: mode === 'battery' ? 0 : state.cover === 'open' ? 1 : 0,
    sw1: sw1ToT(state.sw1),
    sw2: sw2ToT(state.sw2),
    sw3: sw3ToT(state.sw3),
    batteryCover: batteryCoverOpen ? 1 : 0,
    explode: mode === 'explode' ? 1 : 0,
  };
  const cur = { ...goal };

  remote.handles.setLidOpen(cur.lid);
  remote.handles.setSw1(cur.sw1);
  remote.handles.setSw2(cur.sw2);
  remote.handles.setSw3(cur.sw3);
  remote.handles.setBatteryCoverOpen(cur.batteryCover);
  remote.handles.setExplode(cur.explode);

  // Key press + transmit LED + IR flash animation state
  let pressKeyNo: number | null = null;
  let pressElapsed = 0;
  let pressSendsIr = false;
  let pressDuration = 0;
  let reducedTimer = 0;

  // Dynamic fit corners depending on view mode and lid state
  const fitPoints = (): Vector3[] => {
    const hw = (BODY_MM.width / 2) * S;
    const hh = (BODY_MM.height / 2 + 5) * S;
    const hd = (BODY_MM.closedDepth / 2 + 4) * S;

    if (mode === 'explode') {
      const xs = [-hw - 0.85, hw + 0.14];
      const ys = [-hh - 0.42, hh + 0.34];
      const zs = [-hd - 0.52, hd + 1.32];
      const pts: Vector3[] = [];
      for (const x of xs) for (const y of ys) for (const z of zs) pts.push(new Vector3(x, y, z));
      return pts;
    }

    if (mode === 'battery') {
      const xs = [-hw - 0.12, hw + 0.12];
      const ys = [-hh - 0.42, hh * 0.45];
      const zs = [-hd - 0.42, hd];
      const pts: Vector3[] = [];
      for (const x of xs) for (const y of ys) for (const z of zs) pts.push(new Vector3(x, y, z));
      return pts;
    }

    if (mode === 'ir') {
      const xs = [-hw - 0.25, hw + 0.25];
      const ys = [0.05, hh + 0.14];
      const zs = [-hd, hd + 0.18];
      const pts: Vector3[] = [];
      for (const x of xs) for (const y of ys) for (const z of zs) pts.push(new Vector3(x, y, z));
      return pts;
    }

    // When lid is open in front view, include part of the open lid to the left without shrinking keys too much
    const xMin = mode === 'front' && state.cover === 'open' ? -hw - 0.62 : -hw - 0.08;
    const xMax = hw + 0.12;
    const pts: Vector3[] = [];
    for (const x of [xMin, xMax]) for (const y of [-hh, hh]) for (const z of [-hd, hd]) pts.push(new Vector3(x, y, z));
    return pts;
  };

  const target = new Vector3(0, 0, 0);
  const ray = new Raycaster();

  // Unified hit resolver (uses pickAt from three.ts for parts/switches and instanceId for instanced keys)
  type PickResult =
    | { kind: 'key'; keyNo: number; anchorId: string }
    | { kind: 'switch'; sw: 'sw1' | 'sw2' | 'sw3' | 'sw4'; anchorId: string }
    | { kind: 'part'; partId: string; ref: string }
    | { kind: 'lid' }
    | { kind: 'battery-cover' };

  const explodePartList = [...remote.pickables.parts.values()];
  const switchList = [
    remote.pickables.switches.sw1,
    remote.pickables.switches.sw2,
    remote.pickables.switches.sw3,
    remote.pickables.switches.sw4,
  ];

  const pickScene = (e: { clientX: number; clientY: number }): PickResult | null => {
    if (mode === 'explode' && cur.explode > 0.3) {
      const partId = pickAt(stage, e, explodePartList, 'partId');
      if (!partId) return null;
      const spec = EXPLODE_PARTS.find((p) => p.id === partId);
      return spec ? { kind: 'part', partId: spec.id, ref: spec.ref } : null;
    }

    if (mode === 'battery') {
      const hit = pickAt(stage, e, [remote.pickables.batteryCover], 'pickId');
      return hit === 'part-1' ? { kind: 'battery-cover' } : null;
    }

    // Front / side / ir modes: intersect keys, switches, lid, and body together so occlusion works
    const candidates: Object3D[] = [
      ...remote.pickables.keys,
      ...switchList,
      remote.pickables.lid,
      remote.pickables.body,
    ];
    ray.setFromCamera(pointerNdc(stage, e), stage.camera);
    const hits = ray.intersectObjects(candidates, true);
    for (const hit of hits) {
      const obj = hit.object;
      if (!obj.visible) continue;

      // Instanced key hit
      if (obj instanceof InstancedMesh && obj.userData.kind === 'key-instanced' && hit.instanceId !== undefined) {
        const keyNo = (obj.userData.instanceKeyNos as number[])[hit.instanceId];
        if (keyNo !== undefined) {
          if (KEY_UNDER_COVER.get(keyNo) && cur.lid < 0.35) return { kind: 'lid' };
          return { kind: 'key', keyNo, anchorId: `key-${keyNo}` };
        }
      }

      // Walk ancestors for tagged switch, key, or lid
      let curObj: Object3D | null = obj;
      while (curObj) {
        const ud = curObj.userData;
        if (ud.kind === 'key' && typeof ud.keyNo === 'number') {
          if (KEY_UNDER_COVER.get(ud.keyNo) && cur.lid < 0.35) return { kind: 'lid' };
          return { kind: 'key', keyNo: ud.keyNo, anchorId: `key-${ud.keyNo}` };
        }
        if (ud.kind === 'switch' && ud.sw) {
          if (ud.sw === 'sw1' && cur.lid < 0.35) return { kind: 'lid' };
          return { kind: 'switch', sw: ud.sw, anchorId: ud.anchorId };
        }
        if (ud.partId === 'part-2') {
          return { kind: 'lid' };
        }
        curObj = curObj.parent;
      }

      // Hit solid body shell first: stop checking behind the remote
      return null;
    }
    return null;
  };

  let hoverId: string | null = null;

  const orbit = createOrbit(stage, {
    target,
    pose: REMOTE_POSES[mode],
    fitPoints,
    yawRange: Math.PI * 0.95,
    pitchMin: -0.65,
    pitchMax: 0.95,
    margin: 0.92,
    sway: !o.reducedMotion && mode === 'front',
    onTap: (e) => {
      const hit = pickScene(e);
      if (!hit) return;
      if (hit.kind === 'key') {
        o.onPickKey?.(hit.keyNo);
      } else if (hit.kind === 'part') {
        o.onPickPart?.(hit.ref);
      } else if (hit.kind === 'battery-cover') {
        o.onToggleBatteryCover?.();
      } else if (hit.kind === 'lid' || (hit.kind === 'switch' && hit.sw === 'sw4')) {
        o.onSwitchChange?.({ cover: state.cover === 'open' ? 'closed' : 'open' });
      } else if (hit.kind === 'switch') {
        if (hit.sw === 'sw1') o.onSwitchChange?.({ sw1: nextSw1(state.sw1) });
        else if (hit.sw === 'sw2') o.onSwitchChange?.({ sw2: nextSw2(state.sw2) });
        else if (hit.sw === 'sw3') o.onSwitchChange?.({ sw3: nextSw3(state.sw3) });
      }
    },
    onHover: (e) => {
      const hit = e ? pickScene(e) : null;
      const nextId =
        !hit
          ? null
          : hit.kind === 'key'
            ? hit.anchorId
            : hit.kind === 'switch'
              ? hit.anchorId
              : hit.kind === 'part'
                ? hit.partId
                : hit.kind === 'battery-cover'
                  ? 'part-1'
                  : null;
      stage.canvas.style.cursor = hit ? 'pointer' : '';
      if (nextId !== hoverId) {
        hoverId = nextId;
        o.onHover?.(nextId);
      }
    },
  });

  // =========================================================================
  // Direct pointer drag on SW 1, SW 2, SW 3 slide switches (capture phase before orbit)
  // =========================================================================
  const dragSwitches = [
    remote.pickables.switches.sw1,
    remote.pickables.switches.sw2,
    remote.pickables.switches.sw3,
  ];
  let swDrag: { sw: 'sw1' | 'sw2' | 'sw3'; pointerId: number; startY: number; startT: number; moved: boolean } | null = null;

  const onCanvasDownCapture = (e: PointerEvent) => {
    if (e.button !== 0 || mode === 'explode' || mode === 'battery') return;
    const hitId = pickAt(stage, e, dragSwitches, 'pickId');
    if (!hitId) return;
    if (hitId === 'sw-1' && cur.lid < 0.35) return;
    const sw = hitId === 'sw-1' ? 'sw1' : hitId === 'sw-2' ? 'sw2' : 'sw3';
    e.stopImmediatePropagation();
    stage.canvas.setPointerCapture(e.pointerId);
    swDrag = {
      sw,
      pointerId: e.pointerId,
      startY: e.clientY,
      startT: sw === 'sw1' ? cur.sw1 : sw === 'sw2' ? cur.sw2 : cur.sw3,
      moved: false,
    };
  };

  const onCanvasMoveCapture = (e: PointerEvent) => {
    if (!swDrag || e.pointerId !== swDrag.pointerId) return;
    e.stopImmediatePropagation();
    const dy = e.clientY - swDrag.startY;
    if (Math.abs(dy) > 5) swDrag.moved = true;
    const t = Math.max(0, Math.min(1, swDrag.startT + dy / 42));
    if (swDrag.sw === 'sw1') {
      cur.sw1 = goal.sw1 = t;
      remote.handles.setSw1(t);
    } else if (swDrag.sw === 'sw2') {
      cur.sw2 = goal.sw2 = t;
      remote.handles.setSw2(t);
    } else {
      cur.sw3 = goal.sw3 = t;
      remote.handles.setSw3(t);
    }
    stage.kick();
  };

  const finishSwitchDrag = (e: PointerEvent) => {
    if (!swDrag || e.pointerId !== swDrag.pointerId) return;
    e.stopImmediatePropagation();
    const d = swDrag;
    swDrag = null;
    if (!d.moved) {
      if (d.sw === 'sw1') o.onSwitchChange?.({ sw1: nextSw1(state.sw1) });
      else if (d.sw === 'sw2') o.onSwitchChange?.({ sw2: nextSw2(state.sw2) });
      else o.onSwitchChange?.({ sw3: nextSw3(state.sw3) });
    } else {
      if (d.sw === 'sw1') {
        const next: Sw1 = cur.sw1 < 0.5 ? 'PARAMETER' : 'SET MENU';
        goal.sw1 = sw1ToT(next);
        o.onSwitchChange?.({ sw1: next });
      } else if (d.sw === 'sw2') {
        const next: Bank = cur.sw2 < 0.25 ? 'A' : cur.sw2 > 0.75 ? 'C' : 'B';
        goal.sw2 = sw2ToT(next);
        o.onSwitchChange?.({ sw2: next });
      } else {
        const next: MacroSpeed = cur.sw3 < 0.25 ? 'OFF' : cur.sw3 > 0.75 ? 'SLOW' : 'QUICK';
        goal.sw3 = sw3ToT(next);
        o.onSwitchChange?.({ sw3: next });
      }
      stage.kick();
    }
  };

  stage.canvas.addEventListener('pointerdown', onCanvasDownCapture, { capture: true });
  stage.canvas.addEventListener('pointermove', onCanvasMoveCapture, { capture: true });
  stage.canvas.addEventListener('pointerup', finishSwitchDrag, { capture: true });
  stage.canvas.addEventListener('pointercancel', finishSwitchDrag, { capture: true });

  // =========================================================================
  // Frame loop: smooth mechanical tweens + key travel + TRANSMIT/IR flash
  // =========================================================================
  const reduced = o.reducedMotion;
  const stepVal = (v: number, to: number, dt: number, k: number) =>
    reduced ? to : Math.abs(to - v) < 0.002 ? to : v + (to - v) * (1 - Math.exp(-dt * k));

  const offFrame = stage.onFrame((_t, dt) => {
    let moving = false;

    const nextLid = stepVal(cur.lid, goal.lid, dt, 7.5);
    if (nextLid !== cur.lid) {
      cur.lid = nextLid;
      remote.handles.setLidOpen(cur.lid);
      moving = true;
    }

    const nextSw1T = stepVal(cur.sw1, goal.sw1, dt, 16);
    if (nextSw1T !== cur.sw1) {
      cur.sw1 = nextSw1T;
      remote.handles.setSw1(cur.sw1);
      moving = true;
    }

    const nextSw2T = stepVal(cur.sw2, goal.sw2, dt, 16);
    if (nextSw2T !== cur.sw2) {
      cur.sw2 = nextSw2T;
      remote.handles.setSw2(cur.sw2);
      moving = true;
    }

    const nextSw3T = stepVal(cur.sw3, goal.sw3, dt, 16);
    if (nextSw3T !== cur.sw3) {
      cur.sw3 = nextSw3T;
      remote.handles.setSw3(cur.sw3);
      moving = true;
    }

    const nextBat = stepVal(cur.batteryCover, goal.batteryCover, dt, 7);
    if (nextBat !== cur.batteryCover) {
      cur.batteryCover = nextBat;
      remote.handles.setBatteryCoverOpen(cur.batteryCover);
      moving = true;
    }

    const nextExp = stepVal(cur.explode, goal.explode, dt, 5.5);
    if (nextExp !== cur.explode) {
      cur.explode = nextExp;
      remote.handles.setExplode(cur.explode);
      moving = true;
    }

    // Active key press + TRANSMIT LED + IR emitter pulse
    if (pressDuration > 0 && !reduced) {
      pressElapsed += dt;
      if (pressKeyNo !== null) {
        const downEnd = 0.11;
        const upEnd = 0.28;
        let depth = 0;
        if (pressElapsed < downEnd) {
          const u = pressElapsed / downEnd;
          depth = 1 - (1 - u) * (1 - u);
        } else if (pressElapsed < upEnd) {
          const u = (pressElapsed - downEnd) / (upEnd - downEnd);
          depth = 1 - u * u;
        }
        remote.handles.setKeyPress(pressKeyNo, depth);
      }

      if (pressSendsIr) {
        const tIr = pressElapsed - 0.05;
        const irSpan = pressDuration - 0.08;
        if (tIr > 0 && tIr < irSpan) {
          const env = Math.sin((tIr / irSpan) * Math.PI);
          const pulse = 0.65 + 0.35 * Math.sin(tIr * 34);
          remote.handles.setTransmitLed(env);
          remote.handles.setIrFlash(env * pulse);
        } else {
          remote.handles.setTransmitLed(0);
          remote.handles.setIrFlash(0);
        }
      }

      if (pressElapsed >= pressDuration) {
        if (pressKeyNo !== null) remote.handles.setKeyPress(pressKeyNo, 0);
        remote.handles.setTransmitLed(0);
        remote.handles.setIrFlash(0);
        pressKeyNo = null;
        pressDuration = 0;
      } else {
        moving = true;
      }
    }

    return moving;
  });

  // =========================================================================
  // Live world-space anchor projection (sync moving object positions right before project)
  // =========================================================================
  interface TrackedAnchor {
    anchor: Anchor;
    object: Object3D;
  }

  const trackedAnchors: TrackedAnchor[] = [];
  const allAnchorDefs = Object.values(remote.anchors);

  for (const a of allAnchorDefs) {
    const pos = a.position.clone();
    const visible = () => {
      if (mode === 'explode') return a.kind === 'part' && cur.explode > 0.35;
      if (mode === 'battery') return a.id === 'part-1' || a.id === 'battery-bay';
      if (mode === 'side') return a.id === 'sw-2' || a.id === 'sw-3' || a.id === 'key-62' || a.id === 'ir-window';
      if (mode === 'ir') return a.id === 'ir-window' || a.id === 'transmit-led' || a.id === 'key-23' || a.id === 'key-21';
      // Front mode: show accessible front keys + SW1 (when open) + SW4 + transmit + IR
      if (a.kind === 'part' || a.kind === 'battery') return false;
      if (a.id === 'key-62' || a.id === 'sw-2' || a.id === 'sw-3') return false;
      if (a.id === 'sw-1') return cur.lid > 0.65;
      if (a.kind === 'key' && a.underCover) return cur.lid > 0.65;
      return true;
    };
    trackedAnchors.push({
      object: a.object,
      anchor: {
        id: a.id,
        pos,
        // Don't cull exploded/battery/IR chips aggressively by normal so labels stay visible while turning
        normal: a.kind === 'part' || a.kind === 'ir' ? undefined : a.normal.clone(),
        visible,
      },
    });
  }

  // Register position sync BEFORE createProjector so every rendered frame projects live coordinates
  const offSync = stage.onRender(() => {
    remote.group.updateMatrixWorld(true);
    for (const ta of trackedAnchors) {
      ta.object.getWorldPosition(ta.anchor.pos);
    }
  });

  const projector = o.onProject
    ? createProjector(
        stage,
        o.onProject,
        trackedAnchors.map((ta) => ta.anchor),
      )
    : null;

  await stage.warm(remote.warmParts, remote.textures);
  stage.kick();

  const applyPoseForMode = (instant = false) => {
    const base = REMOTE_POSES[mode];
    const pose: OrbitPose =
      mode === 'front' && state.cover === 'open'
        ? { ...base, tx: -0.26, zoom: 1.0 }
        : base;
    orbit.setSway(!reduced && mode === 'front');
    orbit.setPose(pose, { instant });
  };

  applyPoseForMode(true);

  const view: RemoteView = {
    stage,
    remote,

    setViewMode(nextMode, opts) {
      const changed = mode !== nextMode;
      mode = nextMode;
      goal.explode = mode === 'explode' ? 1 : 0;
      goal.lid = mode === 'battery' ? 0 : state.cover === 'open' ? 1 : 0;
      batteryCoverOpen = mode === 'battery';
      goal.batteryCover = batteryCoverOpen ? 1 : 0;
      if (changed || opts?.instant) {
        applyPoseForMode(Boolean(opts?.instant));
      } else {
        orbit.fit();
      }
      stage.kick();
    },

    setRemoteState(next) {
      const coverChanged = state.cover !== next.cover;
      state = { ...next };
      goal.lid = mode === 'battery' ? 0 : next.cover === 'open' ? 1 : 0;
      goal.sw1 = sw1ToT(next.sw1);
      goal.sw2 = sw2ToT(next.sw2);
      goal.sw3 = sw3ToT(next.sw3);
      if (coverChanged && mode === 'front') {
        applyPoseForMode(false);
      }
      stage.kick();
    },

    setSelectedKey(keyNo) {
      remote.handles.setSelectedKey(keyNo);
      stage.kick();
    },

    setLitLamps(lit, conditional = []) {
      remote.handles.setLitLamps(lit, conditional);
      stage.kick();
    },

    setBatteryCoverOpen(open) {
      batteryCoverOpen = open;
      goal.batteryCover = mode === 'battery' && open ? 1 : 0;
      stage.kick();
    },

    setBatteriesVisible(visible) {
      remote.handles.setBatteriesVisible(visible);
      stage.kick();
    },

    setHighlightedPart(ref) {
      remote.handles.setHighlightedPart(ref);
      stage.kick();
    },

    triggerKeyPress(keyNo, sendsIr) {
      if (pressKeyNo !== null && pressKeyNo !== keyNo) {
        remote.handles.setKeyPress(pressKeyNo, 0);
      }
      if (reduced) {
        clearTimeout(reducedTimer);
        remote.handles.setKeyPress(keyNo, 0.7);
        if (sendsIr) {
          remote.handles.setTransmitLed(0.95);
          remote.handles.setIrFlash(0.9);
        }
        stage.kick();
        reducedTimer = window.setTimeout(() => {
          remote.handles.setKeyPress(keyNo, 0);
          remote.handles.setTransmitLed(0);
          remote.handles.setIrFlash(0);
          stage.kick();
        }, 380);
        return;
      }
      pressKeyNo = keyNo;
      pressElapsed = 0;
      pressSendsIr = sendsIr;
      pressDuration = sendsIr ? 0.62 : 0.3;
      stage.kick();
    },

    triggerIrDemo() {
      if (reduced) {
        clearTimeout(reducedTimer);
        remote.handles.setTransmitLed(1);
        remote.handles.setIrFlash(1);
        stage.kick();
        reducedTimer = window.setTimeout(() => {
          remote.handles.setTransmitLed(0);
          remote.handles.setIrFlash(0);
          stage.kick();
        }, 900);
        return;
      }
      pressKeyNo = 23;
      pressElapsed = 0;
      pressSendsIr = true;
      pressDuration = 1.15;
      stage.kick();
    },

    nudge(yaw, pitch) {
      orbit.nudge(yaw, pitch);
    },

    info() {
      const i = stage.renderer.info;
      return {
        triangles: i.render.triangles,
        calls: i.render.calls,
        geometries: i.memory.geometries,
        textures: i.memory.textures,
      };
    },

    dispose() {
      clearTimeout(reducedTimer);
      stage.canvas.removeEventListener('pointerdown', onCanvasDownCapture, { capture: true });
      stage.canvas.removeEventListener('pointermove', onCanvasMoveCapture, { capture: true });
      stage.canvas.removeEventListener('pointerup', finishSwitchDrag, { capture: true });
      stage.canvas.removeEventListener('pointercancel', finishSwitchDrag, { capture: true });
      offFrame();
      offSync();
      projector?.dispose();
      orbit.dispose();
      remote.dispose();
      stage.dispose();
    },
  };

  return view;
}
