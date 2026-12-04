/*
 * Pure Three.js 3D builder for the RAV160 (VZ338400) remote control transmitter.
 *
 * No renderer, no React, no DOM lifecycle: pass options, add `result.group` to any scene,
 * project `result.anchors` for DOM hotspots, and drive state through `result.handles`.
 * Use `buildRemote3DAsync` on the live page to slice texture drawing and geometry builds
 * so no task exceeds 50 ms on first paint.
 */
import {
  Box3,
  BoxGeometry,
  EdgesGeometry,
  Group,
  InstancedMesh,
  LineSegments,
  Mesh,
  Object3D,
  Texture,
  Vector3,
} from 'three';
import type { Bank, MacroSpeed, RemoteState, Sw1 } from '../model.ts';
import {
  EXPLODE_PARTS,
  KEY_SPECS,
  LAMP_SPECS,
  MEASUREMENTS,
  MM_TO_SCENE,
  SWITCHES_MM,
  type ExplodePartSpec,
  type KeySpec,
  type LampSpec,
  type RemotePartId,
} from './measurements.ts';
import {
  createRemoteMaterials,
  createRemoteMaterialsAsync,
  createTracker,
  KEY_COLORS,
  type DisposableTracker,
  type RemoteMaterials,
} from './materials.ts';
import { buildBody, type BodyBuildResult } from './body.ts';
import { buildHingeAndLid, type ExplodePartNode, type HingeLidBuildResult } from './hingeLid.ts';
import { buildControls, type ControlsBuildResult } from './controls.ts';

export {
  EXPLODE_PARTS,
  KEY_SPECS,
  LAMP_SPECS,
  MEASUREMENTS,
  type ExplodePartSpec,
  type KeySpec,
  type LampSpec,
  type RemotePartId,
};

const S = MM_TO_SCENE;

/** Maximum lid swing angle when fully open (book-style hinge around left pin Ref 6). */
const LID_OPEN_RAD = -Math.PI * 0.93;

export interface Remote3DOptions {
  /** Initial remote switch/lid state (defaults to lid open, SET MENU, bank A, macro OFF). */
  initialState?: Partial<RemoteState>;
  /** Show the two LR6 AA cells inside the rear battery bay (default true). */
  showBatteries?: boolean;
  /** Max texture anisotropy supported by the renderer (default 8). */
  maxAnisotropy?: number;
}

export type RemoteAnchorKind = 'key' | 'switch' | 'part' | 'indicator' | 'ir' | 'battery';

export interface RemoteAnchor {
  id: string;
  label: string;
  kind: RemoteAnchorKind;
  /** Local position in `group` space at rest (updated via `object.getWorldPosition` for moving parts). */
  position: Vector3;
  /** Outward surface normal in `group` space at rest. */
  normal: Vector3;
  /** Attached Three.js Object3D that moves automatically with lid swings, key travel, and explode. */
  object: Object3D;
  /** Key number matching `remote.json` and `model.ts` when `kind === 'key'`. */
  keyNo?: number;
  /** True when the key is covered while the lid (SW4) is closed. */
  underCover?: boolean;
  /** Manual exploded-view balloon ref ('1'..'7') when `kind === 'part'`. */
  partRef?: string;
}

export interface Remote3DHandles {
  /** Open/close the front hinged lid: 0 = closed, 1 = fully swung open to the left. */
  setLidOpen(t: number): void;
  /** Toggle lid mesh visibility (useful for uncluttered straight-on key inspection). */
  setLidVisible(visible: boolean): void;
  /** Move SW 1: 'PARAMETER' (0) or 'SET MENU' (1). */
  setSw1(value: Sw1 | number): void;
  /** Move SW 2: 'A' (0), 'B' (0.5), or 'C' (1). */
  setSw2(value: Bank | number): void;
  /** Move SW 3: 'OFF' (0), 'QUICK' (0.5), or 'SLOW' (1). */
  setSw3(value: MacroSpeed | number): void;
  /** Apply a full `RemoteState` from `useRemote`. */
  setRemoteState(state: RemoteState): void;
  /** Depress an individual key by number (0 = rest, 1 = fully pressed). */
  setKeyPress(keyNo: number, depth01: number): void;
  /** Highlight the selected key (syncs with 2D key selection). */
  setSelectedKey(keyNo: number | null): void;
  /** Illuminate key lamps Z1..Z19 (lit = bright yellow-green, conditional = warm amber). */
  setLitLamps(lit: Iterable<string>, conditional?: Iterable<string>): void;
  /** Set TRANSMIT / LEARN indicator LED intensity (0..1). */
  setTransmitLed(intensity: number): void;
  /** Set top IR emitter diode flash intensity (0..1). */
  setIrFlash(intensity: number): void;
  /** Open/close the rear battery cover Ref 1: 0 = latched closed, 1 = slid off. */
  setBatteryCoverOpen(t: number): void;
  /** Show or hide the two LR6 AA cells inside the battery bay. */
  setBatteriesVisible(visible: boolean): void;
  /** Interpolate the PDF p.89 exploded view (0 = assembled, 1 = fully exploded). */
  setExplode(t: number): void;
  /** Highlight exploded part(s) matching manual balloon ref ('1'..'7'), or null to clear. */
  setHighlightedPart(ref: string | null): void;
}

export interface Remote3DPickables {
  all: Object3D[];
  keys: Object3D[];
  switches: Record<'sw1' | 'sw2' | 'sw3' | 'sw4', Object3D>;
  parts: Map<RemotePartId, Object3D>;
  lid: Object3D;
  batteryCover: Object3D;
  body: Object3D;
}

export interface Remote3DResult {
  group: Group;
  /** Sibling top-level assemblies for `stage.warm()`. */
  warmParts: Object3D[];
  /** Canvas textures owned by the model for `stage.warm()`. */
  textures: Texture[];
  anchors: Record<string, RemoteAnchor>;
  keyAnchors: Map<number, RemoteAnchor>;
  explodeParts: readonly ExplodePartSpec[];
  pickables: Remote3DPickables;
  handles: Remote3DHandles;
  getStats(): { triangles: number; meshes: number };
  dispose(): void;
}

const clamp01 = (v: number) => Math.max(0, Math.min(1, v));

function assembleRemote(
  tracker: DisposableTracker,
  mats: RemoteMaterials,
  body: BodyBuildResult,
  hingeLid: HingeLidBuildResult,
  controls: ControlsBuildResult,
  options: Remote3DOptions,
): Remote3DResult {
  const group = new Group();
  group.name = 'rav160-remote';

  group.add(body.bodyGroup);
  group.add(hingeLid.hingeRoot);
  group.add(controls.controlsGroup);

  // Assemble unified map of all 8 exploded-view parts (Ref 1..7, with Ref 5 top & bottom)
  const explodeNodes = new Map<RemotePartId, ExplodePartNode>(hingeLid.parts);
  explodeNodes.set('part-1', {
    id: 'part-1',
    group: body.batteryCover,
    restPos: body.batteryCoverRestPos.clone(),
    anchor: body.part1Anchor,
  });

  // Update world matrices once at rest so local anchor positions and part bounding boxes are exact
  group.updateMatrixWorld(true);

  // Add subtle outline highlight boxes for each exploded part (hidden unless selected)
  const partOutlines = new Map<RemotePartId, LineSegments>();
  const tmpBox = new Box3();
  const tmpSize = new Vector3();
  const tmpCenter = new Vector3();
  for (const spec of EXPLODE_PARTS) {
    const node = explodeNodes.get(spec.id);
    if (!node) continue;
    tmpBox.setFromObject(node.group);
    if (tmpBox.isEmpty()) continue;
    tmpBox.getSize(tmpSize);
    tmpBox.getCenter(tmpCenter);
    node.group.worldToLocal(tmpCenter);
    const pad = 2.0 * S;
    const boxGeo = new BoxGeometry(tmpSize.x + pad, tmpSize.y + pad, tmpSize.z + pad);
    const edges = tracker.track(new EdgesGeometry(boxGeo));
    boxGeo.dispose();
    const lines = new LineSegments(edges, mats.partHighlightLine);
    lines.position.copy(tmpCenter);
    lines.visible = false;
    lines.raycast = () => {};
    node.group.add(lines);
    partOutlines.set(spec.id, lines);
  }

  const toGroupLocal = (obj: Object3D): Vector3 => {
    const v = new Vector3();
    obj.getWorldPosition(v);
    return group.worldToLocal(v);
  };

  // =========================================================================
  // Anchors registry (all 62 keys, 4 switches, 8 exploded parts, IR, transmit, battery)
  // =========================================================================
  const anchors: Record<string, RemoteAnchor> = {};
  const keyAnchors = new Map<number, RemoteAnchor>();

  for (const [keyNo, rt] of controls.keys) {
    const normal = rt.spec.shape === 'side-pill' ? new Vector3(1, 0, 0) : new Vector3(0, 0, 1);
    const anchor: RemoteAnchor = {
      id: rt.spec.id,
      label: rt.spec.name,
      kind: 'key',
      position: toGroupLocal(rt.anchor),
      normal,
      object: rt.anchor,
      keyNo,
      underCover: rt.spec.underCover,
    };
    anchors[anchor.id] = anchor;
    keyAnchors.set(keyNo, anchor);
  }

  const switchLabels: Record<'sw-1' | 'sw-2' | 'sw-3' | 'sw-4', [string, Vector3]> = {
    'sw-1': ['SW 1 (PARAMETER / SET MENU)', new Vector3(0, 0, 1)],
    'sw-2': ['SW 2 (Bank A / B / C)', new Vector3(1, 0, 0)],
    'sw-3': ['SW 3 (MACRO OFF / QUICK / SLOW)', new Vector3(1, 0, 0)],
    'sw-4': ['SW 4 (Cover open/close switch)', new Vector3(0, 0, 1)],
  };
  for (const id of ['sw-1', 'sw-2', 'sw-3', 'sw-4'] as const) {
    const [label, normal] = switchLabels[id];
    const obj = controls.switches.anchors[id];
    anchors[id] = {
      id,
      label,
      kind: 'switch',
      position: toGroupLocal(obj),
      normal,
      object: obj,
    };
  }

  anchors['transmit-led'] = {
    id: 'transmit-led',
    label: 'TRANSMIT / LEARN indicator',
    kind: 'indicator',
    position: toGroupLocal(controls.transmitAnchor),
    normal: new Vector3(0, 0, 1),
    object: controls.transmitAnchor,
  };

  anchors['ir-window'] = {
    id: 'ir-window',
    label: 'Infrared transmit / receive window',
    kind: 'ir',
    position: toGroupLocal(body.irAnchor),
    normal: new Vector3(0, 1, 0),
    object: body.irAnchor,
  };

  anchors['battery-bay'] = {
    id: 'battery-bay',
    label: 'Battery compartment (2 x LR6 AA)',
    kind: 'battery',
    position: toGroupLocal(body.batteryBayAnchor),
    normal: new Vector3(0, 0, -1),
    object: body.batteryBayAnchor,
  };

  for (const spec of EXPLODE_PARTS) {
    const node = explodeNodes.get(spec.id);
    if (!node) continue;
    const normal = spec.id === 'part-1' ? new Vector3(0, 0, -1) : new Vector3(0, 0, 1);
    anchors[spec.id] = {
      id: spec.id,
      label: `Ref ${spec.ref}: ${spec.desc} (${spec.partNo})`,
      kind: 'part',
      position: toGroupLocal(node.anchor),
      normal,
      object: node.anchor,
      partRef: spec.ref,
    };
  }

  // =========================================================================
  // Pickables for raycasting
  // =========================================================================
  const pickableParts = new Map<RemotePartId, Object3D>();
  for (const [id, node] of explodeNodes) pickableParts.set(id, node.group);

  const pickables: Remote3DPickables = {
    all: [
      ...controls.keyPickables,
      controls.switches.pickables.sw1,
      controls.switches.pickables.sw2,
      controls.switches.pickables.sw3,
      controls.switches.pickables.sw4,
      ...pickableParts.values(),
    ],
    keys: controls.keyPickables,
    switches: controls.switches.pickables,
    parts: pickableParts,
    lid: hingeLid.lidGroup,
    batteryCover: body.batteryCover,
    body: body.bodyGroup,
  };

  // =========================================================================
  // Internal interactive state & visual updaters
  // =========================================================================
  let lidOpenT = 0;
  let batteryOpenT = 0;
  let explodeT = 0;
  let selectedKey: number | null = null;
  let litLampSet = new Set<string>();
  let condLampSet = new Set<string>();

  const updateKeyHighlights = () => {
    for (const [no, rt] of controls.keys) {
      const isSelected = no === selectedKey;
      const keyLamps = rt.spec.lamps ?? [];
      const isLit = keyLamps.some((id) => litLampSet.has(id));
      const isCond = !isLit && keyLamps.some((id) => condLampSet.has(id));

      if (isSelected) {
        rt.setEmissive(KEY_COLORS.selectedEmissive, 0.72);
      } else if (isLit) {
        rt.setEmissive(KEY_COLORS.lampLit, 0.48);
      } else if (isCond) {
        rt.setEmissive(KEY_COLORS.lampCond, 0.28);
      } else {
        rt.setEmissive(null, 0);
      }
    }
  };

  const applyPose = () => {
    const effectiveLidT = lidOpenT * (1 - explodeT);
    hingeLid.lidPivot.rotation.y = effectiveLidT * LID_OPEN_RAD;

    const sw4Open = Math.max(effectiveLidT, explodeT);
    const sw4Travel = (SWITCHES_MM.sw4.proudOpen - SWITCHES_MM.sw4.proudClosed) * S;
    controls.switches.sw4Pin.position.z =
      controls.switches.sw4BasePos.z + (sw4Open - 0.5) * sw4Travel;

    for (const spec of EXPLODE_PARTS) {
      const node = explodeNodes.get(spec.id);
      if (!node) continue;
      const [dx, dy, dz] = spec.explodeOffsetMm;

      if (spec.id === 'part-1') {
        const slideY = -batteryOpenT * 32 * S;
        const liftZ = -batteryOpenT * 30 * S;
        node.group.position.set(
          node.restPos.x + dx * explodeT * S,
          node.restPos.y + dy * explodeT * S + slideY * (1 - explodeT * 0.5),
          node.restPos.z + dz * explodeT * S + liftZ * (1 - explodeT * 0.5),
        );
        node.group.rotation.x = batteryOpenT * 0.22 * (1 - explodeT);
      } else {
        node.group.position.set(
          node.restPos.x + dx * explodeT * S,
          node.restPos.y + dy * explodeT * S,
          node.restPos.z + dz * explodeT * S,
        );
      }
    }

    const screwNode = explodeNodes.get('part-7');
    if (screwNode) {
      screwNode.group.visible = explodeT > 0.02;
    }
  };

  const handles: Remote3DHandles = {
    setLidOpen(t: number) {
      lidOpenT = clamp01(t);
      applyPose();
    },

    setLidVisible(visible: boolean) {
      hingeLid.lidGroup.visible = visible;
    },

    setSw1(value: Sw1 | number) {
      const t = typeof value === 'number' ? clamp01(value) : value === 'PARAMETER' ? 0 : 1;
      const halfTravel = (SWITCHES_MM.sw1.travelY / 2) * S;
      controls.switches.sw1Knob.position.y = controls.switches.sw1BasePos.y + (0.5 - t) * 2 * halfTravel;
    },

    setSw2(value: Bank | number) {
      const t = typeof value === 'number' ? clamp01(value) : value === 'A' ? 0 : value === 'B' ? 0.5 : 1;
      const halfTravel = (SWITCHES_MM.sw2.travelY / 2) * S;
      controls.switches.sw2Knob.position.y = controls.switches.sw2BasePos.y + (0.5 - t) * 2 * halfTravel;
      const activeBank: Bank = t < 0.25 ? 'A' : t > 0.75 ? 'C' : 'B';
      controls.lampCtrl.setSw2Bank(activeBank);
    },

    setSw3(value: MacroSpeed | number) {
      const t = typeof value === 'number' ? clamp01(value) : value === 'OFF' ? 0 : value === 'QUICK' ? 0.5 : 1;
      const halfTravel = (SWITCHES_MM.sw3.travelY / 2) * S;
      controls.switches.sw3Knob.position.y = controls.switches.sw3BasePos.y + (0.5 - t) * 2 * halfTravel;
    },

    setRemoteState(state: RemoteState) {
      handles.setLidOpen(state.cover === 'open' ? 1 : 0);
      handles.setSw1(state.sw1);
      handles.setSw2(state.sw2);
      handles.setSw3(state.sw3);
    },

    setKeyPress(keyNo: number, depth01: number) {
      const rt = controls.keys.get(keyNo);
      if (!rt) return;
      rt.setPress(clamp01(depth01));
    },

    setSelectedKey(keyNo: number | null) {
      selectedKey = keyNo;
      updateKeyHighlights();
    },

    setLitLamps(lit: Iterable<string>, conditional: Iterable<string> = []) {
      litLampSet = new Set(lit);
      condLampSet = new Set(conditional);
      controls.lampCtrl.setLamps(litLampSet, condLampSet);
      updateKeyHighlights();
    },

    setTransmitLed(intensity: number) {
      const v = clamp01(intensity);
      mats.transmitLed.emissiveIntensity = v * 2.4;
      mats.transmitLed.color.copy(KEY_COLORS.transmitOff).lerp(KEY_COLORS.transmitOn, v);
    },

    setIrFlash(intensity: number) {
      const v = clamp01(intensity);
      mats.irEmitter.emissiveIntensity = v * 4.2;
      mats.irHalo.opacity = v * 0.72;
      body.irHaloMesh.visible = v > 0.01;
      const sc = 0.7 + v * 0.65;
      body.irHaloMesh.scale.setScalar(sc);
    },

    setBatteryCoverOpen(t: number) {
      batteryOpenT = clamp01(t);
      applyPose();
    },

    setBatteriesVisible(visible: boolean) {
      body.batteriesGroup.visible = visible;
    },

    setExplode(t: number) {
      explodeT = clamp01(t);
      applyPose();
    },

    setHighlightedPart(ref: string | null) {
      for (const spec of EXPLODE_PARTS) {
        const line = partOutlines.get(spec.id);
        if (line) line.visible = ref !== null && spec.ref === ref;
      }
    },
  };

  const init: RemoteState = {
    cover: options.initialState?.cover ?? 'open',
    sw1: options.initialState?.sw1 ?? 'SET MENU',
    sw2: options.initialState?.sw2 ?? 'A',
    sw3: options.initialState?.sw3 ?? 'OFF',
  };
  handles.setRemoteState(init);

  const getStats = () => {
    let triangles = 0;
    let meshes = 0;
    group.traverse((obj) => {
      if (obj instanceof InstancedMesh) {
        meshes += 1;
        const geo = obj.geometry;
        const per = geo.index ? geo.index.count / 3 : geo.attributes.position ? geo.attributes.position.count / 3 : 0;
        triangles += per * obj.count;
      } else if (obj instanceof Mesh) {
        meshes += 1;
        const geo = obj.geometry;
        if (geo.index) triangles += geo.index.count / 3;
        else if (geo.attributes.position) triangles += geo.attributes.position.count / 3;
      }
    });
    return { triangles: Math.round(triangles), meshes };
  };

  return {
    group,
    warmParts: [body.bodyGroup, hingeLid.hingeRoot, controls.controlsGroup],
    textures: mats.textures,
    anchors,
    keyAnchors,
    explodeParts: EXPLODE_PARTS,
    pickables,
    handles,
    getStats,
    dispose: () => tracker.disposeAll(),
  };
}

export function buildRemote3D(options: Remote3DOptions = {}): Remote3DResult {
  const tracker = createTracker();
  const mats = createRemoteMaterials(tracker, options.maxAnisotropy ?? 8);
  const body = buildBody(tracker, mats, options.showBatteries ?? true);
  const hingeLid = buildHingeAndLid(tracker, mats);
  const controls = buildControls(tracker, mats);
  return assembleRemote(tracker, mats, body, hingeLid, controls, options);
}

/** Time-sliced async builder that yields between canvas textures and assembly groups. */
export async function buildRemote3DAsync(
  tick: () => Promise<void>,
  options: Remote3DOptions = {},
): Promise<Remote3DResult> {
  const tracker = createTracker();
  const mats = await createRemoteMaterialsAsync(tracker, tick, options.maxAnisotropy ?? 8);
  await tick();
  const body = buildBody(tracker, mats, options.showBatteries ?? true);
  await tick();
  const hingeLid = buildHingeAndLid(tracker, mats);
  await tick();
  const controls = buildControls(tracker, mats);
  await tick();
  return assembleRemote(tracker, mats, body, hingeLid, controls, options);
}
