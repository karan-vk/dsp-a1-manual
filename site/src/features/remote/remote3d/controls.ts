/*
 * All 62 RAV160 keys, 4 circular ring bezels, 19 key lamps (Z1..Z19),
 * TRANSMIT/LEARN indicator lens, and 4 mechanical switches (SW1..SW4).
 *
 * Performance architecture:
 * - Static dark bezels/collars merged into 1 mesh via Batcher.
 * - Repeated keys (56 of 62) grouped into 7 InstancedMeshes with per-instance press travel,
 *   base color, and `aEmissive` highlight/backlight attribute; 6 unique keys stay regular Meshes.
 * - All ~45 key-cap legend decals merged into 1 single BufferGeometry whose per-key vertex range
 *   translates in lockstep when a key is pressed.
 * - All 19 open-deck lamps, 11 closed-lid slits, and 3 SW2 bank pips use 3 InstancedMeshes.
 */
import {
  BoxGeometry,
  BufferAttribute,
  BufferGeometry,
  CircleGeometry,
  Color,
  CylinderGeometry,
  Euler,
  Group,
  InstancedBufferAttribute,
  InstancedMesh,
  Matrix4,
  Mesh,
  Object3D,
  Quaternion,
  Vector3,
} from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { Batcher, mergeAll, xf } from '../../../lib/three3d/three.ts';
import {
  BODY_MM,
  KEY_SPECS,
  LAMP_SPECS,
  LID_CHANNEL_MM,
  MM_TO_SCENE,
  RINGS_MM,
  SWITCHES_MM,
  TRANSMIT_LED_MM,
  pxToMm,
  type KeySpec,
} from './measurements.ts';
import { KEY_COLORS, type DisposableTracker, type RemoteMaterials } from './materials.ts';
import {
  makeFourWayRingBezelGeos,
  makeKeyLegendPlane,
  makePowerKeyGeo,
  makeRectKeyGeo,
  makeRingWedgeGeo,
  makeVolumeArcGeo,
  makeVolumeRingBezelGeos,
} from './shapes.ts';

const S = MM_TO_SCENE;

export interface KeyRuntime {
  spec: KeySpec;
  /** Anchor object at the surface center of the key for DOM hotspots. */
  anchor: Object3D;
  /** Resting anchor position in controlsGroup space. */
  anchorRestPos: Vector3;
  /** Unit press direction in local space (-Z for face keys, -X for side key 62). */
  pressDir: Vector3;
  /** Press travel distance in scene units. */
  travel: number;
  /** Update key depression depth (0..1). */
  setPress(depth01: number): void;
  /** Update emissive highlight / lamp glow color and intensity. */
  setEmissive(color: Color | null, intensity: number): void;
}

export interface LampController {
  setLamps(lit: ReadonlySet<string>, cond: ReadonlySet<string>): void;
  setSw2Bank(bank: 'A' | 'B' | 'C'): void;
}

export interface ControlsBuildResult {
  controlsGroup: Group;
  keys: Map<number, KeyRuntime>;
  /** All key pickable objects (7 InstancedMeshes with `userData.instanceKeyNos` + 6 single Meshes). */
  keyPickables: Object3D[];
  lampCtrl: LampController;
  switches: {
    sw1Knob: Object3D;
    sw1BasePos: Vector3;
    sw2Knob: Object3D;
    sw2BasePos: Vector3;
    sw3Knob: Object3D;
    sw3BasePos: Vector3;
    sw4Pin: Object3D;
    sw4BasePos: Vector3;
    pickables: Record<'sw1' | 'sw2' | 'sw3' | 'sw4', Object3D>;
    anchors: Record<'sw-1' | 'sw-2' | 'sw-3' | 'sw-4', Object3D>;
  };
  transmitAnchor: Object3D;
}

function keyMatVariant(spec: KeySpec): 'standard' | 'source' | 'power' | 'volume' | 'mute' | 'side' {
  if (spec.group === 'source') return 'source';
  if (spec.group === 'power') return 'power';
  if (spec.shape === 'vol-arc') return 'volume';
  if (spec.shape === 'mute-circle') return 'mute';
  if (spec.shape === 'side-pill') return 'side';
  return 'standard';
}

interface InstEntry {
  spec: KeySpec;
  restPos: Vector3;
  rotZ: number;
  scale: Vector3;
  pressDir: Vector3;
  travel: number;
  baseColor: Color;
}

interface LegendSlot {
  startVert: number;
  count: number;
  restCoords: Float32Array;
  pressDir: Vector3;
  travel: number;
}

const WEDGE_ROT: Record<'right' | 'top' | 'left' | 'bottom', number> = {
  right: 0,
  top: Math.PI / 2,
  left: Math.PI,
  bottom: -Math.PI / 2,
};

export function buildControls(tracker: DisposableTracker, mats: RemoteMaterials): ControlsBuildResult {
  const controlsGroup = new Group();
  controlsGroup.name = 'rav160-controls';

  const zDeck = BODY_MM.zFront;

  // =========================================================================
  // 1. Static dark bezels, pinhole collars, TX bezel, and SW2 front boxes -> 1 merged mesh
  // =========================================================================
  const darkBatch = new Batcher();

  for (const r of [RINGS_MM.tape, RINGS_MM.disc, RINGS_MM.opCtrl]) {
    const bezelH = r.underCover ? 1.45 : 3.15;
    const geos = makeFourWayRingBezelGeos(r.bezelOuterR, r.bezelInnerR, r.pillW, r.pillH, bezelH);
    for (const g of geos) {
      darkBatch.own(g);
      darkBatch.add(g, mats.absDark, { x: r.cx * S, y: r.cy * S, z: zDeck * S });
    }
  }
  for (const g of makeVolumeRingBezelGeos()) {
    darkBatch.own(g);
    darkBatch.add(g, mats.absDark, { x: RINGS_MM.volume.cx * S, y: RINGS_MM.volume.cy * S, z: zDeck * S });
  }

  // Pinhole collars (keys 59, 60, 64)
  const pinholeRingGeo = darkBatch.own(new CylinderGeometry(2.15 * S, 2.3 * S, 0.55 * S, 12));
  pinholeRingGeo.rotateX(Math.PI / 2);
  for (const spec of KEY_SPECS) {
    if (spec.shape === 'pinhole') {
      darkBatch.add(pinholeRingGeo, mats.absDark, { x: spec.x * S, y: spec.y * S, z: (zDeck + 0.25) * S });
    }
  }

  // TRANSMIT LED dark bezel
  const txBezelGeo = darkBatch.own(
    new RoundedBoxGeometry((TRANSMIT_LED_MM.w + 1.0) * S, (TRANSMIT_LED_MM.h + 1.0) * S, (TRANSMIT_LED_MM.proud - 0.2) * S, 1, 0.35 * S),
  );
  darkBatch.add(txBezelGeo, mats.absDark, {
    x: TRANSMIT_LED_MM.cx * S,
    y: TRANSMIT_LED_MM.cy * S,
    z: (zDeck + (TRANSMIT_LED_MM.proud - 0.2) / 2) * S,
  });

  // SW 2 front A/B/C indicator bezels
  const bankBoxGeo = darkBatch.own(new RoundedBoxGeometry(5.2 * S, 4.4 * S, 0.7 * S, 1, 0.3 * S));
  for (const bank of ['A', 'B', 'C'] as const) {
    darkBatch.add(bankBoxGeo, mats.absDark, {
      x: SWITCHES_MM.sw2.frontMarkerX * S,
      y: SWITCHES_MM.sw2.frontMarkerYs[bank] * S,
      z: (zDeck + 0.35) * S,
    });
  }

  for (const m of darkBatch.build(controlsGroup, 'controls-static-bezels')) {
    tracker.track(m.geometry);
  }

  // =========================================================================
  // 2. All 62 keys: 56 in 7 InstancedMeshes + 6 unique Meshes + 1 merged legend mesh
  // =========================================================================
  const keys = new Map<number, KeyRuntime>();
  const keyPickables: Object3D[] = [];

  const NUM_W = pxToMm(48);
  const NUM_H = pxToMm(27);
  const SQ_W = pxToMm(37);
  const SQ_H = pxToMm(30);

  const buckets: Record<
    'rectTall' | 'numLow' | 'sqLow' | 'pinhole' | 'lowWedge' | 'tallWedge' | 'volArc',
    InstEntry[]
  > = {
    rectTall: [],
    numLow: [],
    sqLow: [],
    pinhole: [],
    lowWedge: [],
    tallWedge: [],
    volArc: [],
  };

  // Collect legend quads to merge into 1 geometry
  const legendGeos: BufferGeometry[] = [];
  const legendMeta: { keyNo: number; pressDir: Vector3; travel: number }[] = [];
  const legendSlots = new Map<number, LegendSlot>();

  const registerLegend = (
    spec: KeySpec,
    wx: number,
    wy: number,
    wz: number,
    wMm: number,
    hMm: number,
    pressDir: Vector3,
    travel: number,
    isSide = false,
  ) => {
    const uv = mats.keyLegendUvs.get(spec.no);
    if (!uv) return;
    const g = makeKeyLegendPlane(wMm, hMm, uv);
    if (isSide) {
      g.rotateZ(Math.PI / 2);
      g.rotateY(Math.PI / 2);
    }
    g.translate(wx, wy, wz);
    legendGeos.push(g);
    legendMeta.push({ keyNo: spec.no, pressDir: pressDir.clone(), travel });
  };

  const singleSpecs: KeySpec[] = [];

  for (const spec of KEY_SPECS) {
    const baseColor = KEY_COLORS[keyMatVariant(spec)];
    const pressDir = new Vector3(0, 0, -1);
    let travel = 0.85 * S;

    if (spec.shape === 'rect-tall') {
      buckets.rectTall.push({
        spec,
        restPos: new Vector3(spec.x * S, spec.y * S, zDeck * S),
        rotZ: 0,
        scale: new Vector3(1, 1, 1),
        pressDir,
        travel,
        baseColor,
      });
      registerLegend(spec, spec.x * S, spec.y * S, (zDeck + spec.proud + 0.06) * S, spec.w * 0.86, spec.h * 0.82, pressDir, travel);
    } else if (spec.shape === 'rect-low' || spec.shape === 'square-low') {
      const isNum = Math.abs(spec.w - NUM_W) < 0.15 && Math.abs(spec.h - NUM_H) < 0.15;
      if (isNum) {
        buckets.numLow.push({
          spec,
          restPos: new Vector3(spec.x * S, spec.y * S, zDeck * S),
          rotZ: 0,
          scale: new Vector3(1, 1, 1),
          pressDir,
          travel,
          baseColor,
        });
      } else {
        buckets.sqLow.push({
          spec,
          restPos: new Vector3(spec.x * S, spec.y * S, zDeck * S),
          rotZ: 0,
          scale: new Vector3(spec.w / SQ_W, spec.h / SQ_H, 1),
          pressDir,
          travel,
          baseColor,
        });
      }
      registerLegend(spec, spec.x * S, spec.y * S, (zDeck + spec.proud + 0.06) * S, spec.w * 0.86, spec.h * 0.82, pressDir, travel);
    } else if (spec.shape === 'pinhole') {
      travel = 0.35 * S;
      buckets.pinhole.push({
        spec,
        restPos: new Vector3(spec.x * S, spec.y * S, (zDeck + 0.28) * S),
        rotZ: 0,
        scale: new Vector3(1, 1, 1),
        pressDir,
        travel,
        baseColor,
      });
    } else if (spec.shape === 'ring-wedge' && spec.ringId && spec.wedgeDir) {
      const ring = RINGS_MM[spec.ringId];
      const bucket = spec.ringId === 'opCtrl' ? buckets.tallWedge : buckets.lowWedge;
      bucket.push({
        spec,
        restPos: new Vector3(ring.cx * S, ring.cy * S, zDeck * S),
        rotZ: WEDGE_ROT[spec.wedgeDir],
        scale: new Vector3(1, 1, 1),
        pressDir,
        travel,
        baseColor,
      });
      const rMid = (ring.wedgeInnerR + ring.wedgeOuterR) * 0.52;
      const lx = spec.wedgeDir === 'right' ? rMid : spec.wedgeDir === 'left' ? -rMid : 0;
      const ly = spec.wedgeDir === 'top' ? rMid : spec.wedgeDir === 'bottom' ? -rMid : 0;
      registerLegend(spec, (ring.cx + lx) * S, (ring.cy + ly) * S, (zDeck + spec.proud + 0.06) * S, 6.2, 5.4, pressDir, travel);
    } else if (spec.shape === 'vol-arc' && (spec.variant === 'left' || spec.variant === 'right')) {
      const vol = RINGS_MM.volume;
      buckets.volArc.push({
        spec,
        restPos: new Vector3(vol.cx * S, vol.cy * S, zDeck * S),
        rotZ: spec.variant === 'right' ? 0 : Math.PI,
        scale: new Vector3(1, 1, 1),
        pressDir,
        travel,
        baseColor,
      });
      const rMid = (vol.arcInnerR + vol.arcOuterR) * 0.5;
      const lx = spec.variant === 'right' ? rMid : -rMid;
      registerLegend(spec, (vol.cx + lx) * S, vol.cy * S, (zDeck + spec.proud + 0.58) * S, 5.2, 6.2, pressDir, travel);
    } else {
      singleSpecs.push(spec);
    }
  }

  // Also register legends for single unique keys before merging
  for (const spec of singleSpecs) {
    if (spec.shape === 'mute-circle') {
      registerLegend(spec, spec.x * S, spec.y * S, (zDeck + spec.proud + 0.06) * S, spec.w * 0.86, spec.h * 0.86, new Vector3(0, 0, -1), 0.85 * S);
    } else if (spec.shape === 'side-pill') {
      const baseX = (BODY_MM.width / 2 - 0.4) * S;
      const baseZ = (BODY_MM.zParting - 1.3) * S;
      registerLegend(
        spec,
        baseX + (spec.proud + 0.56) * S,
        spec.y * S,
        baseZ,
        spec.h * 0.78,
        spec.w * 0.74,
        new Vector3(-1, 0, 0),
        0.75 * S,
        true,
      );
    }
  }

  // Merge all key legends into 1 single BufferGeometry (1 draw call)
  let legendPosAttr: BufferAttribute | null = null;
  if (legendGeos.length > 0) {
    let vertCursor = 0;
    for (let i = 0; i < legendGeos.length; i++) {
      const g = legendGeos[i]!;
      const p = g.getAttribute('position') as BufferAttribute;
      const meta = legendMeta[i]!;
      legendSlots.set(meta.keyNo, {
        startVert: vertCursor,
        count: p.count,
        restCoords: new Float32Array(p.array),
        pressDir: meta.pressDir,
        travel: meta.travel,
      });
      vertCursor += p.count;
    }
    const mergedLegends = mergeAll(legendGeos);
    for (const g of legendGeos) g.dispose();
    if (mergedLegends) {
      tracker.track(mergedLegends);
      legendPosAttr = mergedLegends.getAttribute('position') as BufferAttribute;
      const legendMesh = new Mesh(mergedLegends, mats.keyLegend);
      legendMesh.name = 'key-legends-merged';
      controlsGroup.add(legendMesh);
    }
  }

  const updateLegendPress = (keyNo: number, depth01: number) => {
    const slot = legendSlots.get(keyNo);
    if (!slot || !legendPosAttr) return;
    const d = depth01 * slot.travel;
    const dx = slot.pressDir.x * d;
    const dy = slot.pressDir.y * d;
    const dz = slot.pressDir.z * d;
    for (let j = 0; j < slot.count; j++) {
      const vi = slot.startVert + j;
      legendPosAttr.setXYZ(vi, slot.restCoords[j * 3]! + dx, slot.restCoords[j * 3 + 1]! + dy, slot.restCoords[j * 3 + 2]! + dz);
    }
    legendPosAttr.needsUpdate = true;
  };

  // Compute touch-surface anchor rest position for any key
  const makeKeyAnchor = (spec: KeySpec): { anchor: Object3D; restPos: Vector3 } => {
    const anchor = new Object3D();
    anchor.name = `anchor-${spec.id}`;
    const pos = new Vector3();
    if (spec.shape === 'side-pill') {
      pos.set((BODY_MM.width / 2 - 0.4 + spec.proud + 0.6) * S, spec.y * S, (BODY_MM.zParting - 1.3) * S);
    } else if (spec.shape === 'ring-wedge' && spec.ringId && spec.wedgeDir) {
      const ring = RINGS_MM[spec.ringId];
      const rMid = (ring.wedgeInnerR + ring.wedgeOuterR) * 0.52;
      const ox = spec.wedgeDir === 'right' ? rMid : spec.wedgeDir === 'left' ? -rMid : 0;
      const oy = spec.wedgeDir === 'top' ? rMid : spec.wedgeDir === 'bottom' ? -rMid : 0;
      pos.set((ring.cx + ox) * S, (ring.cy + oy) * S, (zDeck + spec.proud + 0.16) * S);
    } else if (spec.shape === 'vol-arc' && (spec.variant === 'left' || spec.variant === 'right')) {
      const vol = RINGS_MM.volume;
      const rMid = (vol.arcInnerR + vol.arcOuterR) * 0.5;
      const ox = spec.variant === 'right' ? rMid : -rMid;
      pos.set((vol.cx + ox) * S, vol.cy * S, (zDeck + spec.proud + 0.68) * S);
    } else if (spec.shape === 'pinhole') {
      pos.set(spec.x * S, spec.y * S, (zDeck + 0.72) * S);
    } else {
      pos.set(spec.x * S, spec.y * S, (zDeck + spec.proud + 0.16) * S);
    }
    anchor.position.copy(pos);
    controlsGroup.add(anchor);
    return { anchor, restPos: pos };
  };

  // Helper to build one InstancedMesh bucket with per-instance `aEmissive`
  const tmpMat = new Matrix4();
  const tmpPos = new Vector3();
  const tmpQuat = new Quaternion();
  const tmpEuler = new Euler();

  const buildInstancedBucket = (name: string, baseGeo: BufferGeometry, entries: InstEntry[]) => {
    if (entries.length === 0) return;
    // Clone geometry so each InstancedMesh owns its own `aEmissive` attribute cleanly
    const geo = tracker.track(baseGeo.clone());
    const emArr = new Float32Array(entries.length * 3);
    const emAttr = new InstancedBufferAttribute(emArr, 3);
    geo.setAttribute('aEmissive', emAttr);

    const inst = new InstancedMesh(geo, mats.instancedKeyRubber, entries.length);
    inst.name = name;
    inst.userData = {
      kind: 'key-instanced',
      instanceKeyNos: entries.map((e) => e.spec.no),
    };

    entries.forEach((entry, idx) => {
      tmpEuler.set(0, 0, entry.rotZ);
      tmpQuat.setFromEuler(tmpEuler);
      tmpMat.compose(entry.restPos, tmpQuat, entry.scale);
      inst.setMatrixAt(idx, tmpMat);
      inst.setColorAt(idx, entry.baseColor);

      const { anchor, restPos: anchorRestPos } = makeKeyAnchor(entry.spec);

      keys.set(entry.spec.no, {
        spec: entry.spec,
        anchor,
        anchorRestPos,
        pressDir: entry.pressDir,
        travel: entry.travel,
        setPress(depth01: number) {
          const d = depth01 * entry.travel;
          tmpPos.copy(entry.restPos).addScaledVector(entry.pressDir, d);
          tmpEuler.set(0, 0, entry.rotZ);
          tmpQuat.setFromEuler(tmpEuler);
          tmpMat.compose(tmpPos, tmpQuat, entry.scale);
          inst.setMatrixAt(idx, tmpMat);
          inst.instanceMatrix.needsUpdate = true;
          anchor.position.copy(anchorRestPos).addScaledVector(entry.pressDir, d);
          updateLegendPress(entry.spec.no, depth01);
        },
        setEmissive(color: Color | null, intensity: number) {
          if (color && intensity > 0) {
            emArr[idx * 3] = color.r * intensity;
            emArr[idx * 3 + 1] = color.g * intensity;
            emArr[idx * 3 + 2] = color.b * intensity;
          } else {
            emArr[idx * 3] = 0;
            emArr[idx * 3 + 1] = 0;
            emArr[idx * 3 + 2] = 0;
          }
          emAttr.needsUpdate = true;
        },
      });
    });

    inst.instanceMatrix.needsUpdate = true;
    if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
    inst.computeBoundingSphere();
    controlsGroup.add(inst);
    keyPickables.push(inst);
  };

  // Instantiate the 7 buckets
  const rectTallGeo = makeRectKeyGeo(tracker, pxToMm(91), pxToMm(26), 0.75, 3.65);
  buildInstancedBucket('keys-source', rectTallGeo, buckets.rectTall);

  const numLowGeo = makeRectKeyGeo(tracker, NUM_W, NUM_H, 0.65, 1.65);
  buildInstancedBucket('keys-num-low', numLowGeo, buckets.numLow);

  const sqLowGeo = makeRectKeyGeo(tracker, SQ_W, SQ_H, 0.7, 1.65);
  buildInstancedBucket('keys-sq-low', sqLowGeo, buckets.sqLow);

  const pinholeCapGeo = tracker.track(new CylinderGeometry(1.15 * S, 1.35 * S, 0.6 * S, 12));
  pinholeCapGeo.rotateX(Math.PI / 2);
  buildInstancedBucket('keys-pinhole', pinholeCapGeo, buckets.pinhole);

  const lowWedgeGeo = makeRingWedgeGeo(tracker, RINGS_MM.tape.wedgeInnerR, RINGS_MM.tape.wedgeOuterR, 'right', RINGS_MM.tape.proud);
  buildInstancedBucket('keys-ring-low', lowWedgeGeo, buckets.lowWedge);

  const tallWedgeGeo = makeRingWedgeGeo(tracker, RINGS_MM.opCtrl.wedgeInnerR, RINGS_MM.opCtrl.wedgeOuterR, 'right', RINGS_MM.opCtrl.proud);
  buildInstancedBucket('keys-ring-opctrl', tallWedgeGeo, buckets.tallWedge);

  const volArcGeo = makeVolumeArcGeo(tracker, RINGS_MM.volume.arcInnerR, RINGS_MM.volume.arcOuterR, 'right', RINGS_MM.volume.proud);
  buildInstancedBucket('keys-vol-arc', volArcGeo, buckets.volArc);

  // Build the 6 unique single keys (13, 14, 15, 16, 23, 62)
  const muteGeo = tracker.track(
    new CylinderGeometry(
      (RINGS_MM.volume.muteR - 0.55) * S,
      (RINGS_MM.volume.muteR - 0.15) * S,
      RINGS_MM.volume.muteProud * S,
      20,
    ),
  );
  muteGeo.rotateX(Math.PI / 2);

  for (const spec of singleSpecs) {
    const keyMat = mats.createKeyRubber(keyMatVariant(spec));
    const pressDir = spec.shape === 'side-pill' ? new Vector3(-1, 0, 0) : new Vector3(0, 0, -1);
    const travel = spec.shape === 'side-pill' ? 0.75 * S : 0.85 * S;
    const restPos = new Vector3();

    let mesh: Mesh;
    if (spec.shape === 'mute-circle') {
      restPos.set(spec.x * S, spec.y * S, (zDeck + spec.proud / 2) * S);
      mesh = new Mesh(muteGeo, keyMat);
    } else if (spec.shape === 'side-pill') {
      restPos.set((BODY_MM.width / 2 - 0.4 + (spec.proud - 0.2) / 2) * S, spec.y * S, (BODY_MM.zParting - 1.3) * S);
      const pillGeo = tracker.track(new RoundedBoxGeometry((spec.proud + 1.2) * S, spec.h * S, spec.w * S, 2, 1.0 * S));
      mesh = new Mesh(pillGeo, keyMat);
    } else {
      restPos.set(spec.x * S, spec.y * S, zDeck * S);
      mesh = new Mesh(makePowerKeyGeo(tracker, spec), keyMat);
    }

    mesh.name = spec.id;
    mesh.position.copy(restPos);
    mesh.userData = { kind: 'key', keyNo: spec.no, pickId: spec.id };
    controlsGroup.add(mesh);
    keyPickables.push(mesh);

    const { anchor, restPos: anchorRestPos } = makeKeyAnchor(spec);

    keys.set(spec.no, {
      spec,
      anchor,
      anchorRestPos,
      pressDir,
      travel,
      setPress(depth01: number) {
        const d = depth01 * travel;
        mesh.position.copy(restPos).addScaledVector(pressDir, d);
        anchor.position.copy(anchorRestPos).addScaledVector(pressDir, d);
        updateLegendPress(spec.no, depth01);
      },
      setEmissive(color: Color | null, intensity: number) {
        if (color && intensity > 0) {
          keyMat.emissive.copy(color);
          keyMat.emissiveIntensity = intensity;
        } else {
          keyMat.emissive.setHex(0x000000);
          keyMat.emissiveIntensity = 0;
        }
      },
    });
  }

  // =========================================================================
  // 3. Key Lamps (Z1..Z19), 11 Closed-Lid Slits, and 3 SW2 Bank Pips (3 InstancedMeshes)
  // =========================================================================
  const lampDotGeo = tracker.track(new CircleGeometry(1.45 * S, 12));
  const lampDotInst = new InstancedMesh(lampDotGeo, mats.lampDotMat, LAMP_SPECS.length);
  lampDotInst.name = 'lamps-dots';
  const zeroMat = new Matrix4().makeScale(0, 0, 0);
  const dotMatrices: Matrix4[] = [];
  LAMP_SPECS.forEach((lSpec, i) => {
    const m = xf(lSpec.x * S, lSpec.y * S, (zDeck + 0.09) * S);
    dotMatrices.push(m);
    lampDotInst.setMatrixAt(i, zeroMat);
    lampDotInst.setColorAt(i, KEY_COLORS.lampOff);
  });
  lampDotInst.instanceMatrix.needsUpdate = true;
  if (lampDotInst.instanceColor) lampDotInst.instanceColor.needsUpdate = true;
  controlsGroup.add(lampDotInst);

  const slitSpecs = LAMP_SPECS.filter((l) => l.hasLidSlit);
  const lampSlitGeo = tracker.track(new BoxGeometry((LID_CHANNEL_MM.slitW - 0.1) * S, (LID_CHANNEL_MM.slitH - 0.3) * S, 2.85 * S));
  const lampSlitInst = new InstancedMesh(lampSlitGeo, mats.lampSlitMat, slitSpecs.length);
  lampSlitInst.name = 'lamps-slits';
  slitSpecs.forEach((lSpec, i) => {
    const kNo = Number(lSpec.id.slice(1));
    const kSpec = KEY_SPECS.find((k) => k.no === kNo);
    const y = (kSpec?.y ?? lSpec.y) * S;
    lampSlitInst.setMatrixAt(i, xf(LID_CHANNEL_MM.slitX * S, y, (zDeck + 1.45) * S));
    lampSlitInst.setColorAt(i, KEY_COLORS.lampOff);
  });
  lampSlitInst.instanceMatrix.needsUpdate = true;
  if (lampSlitInst.instanceColor) lampSlitInst.instanceColor.needsUpdate = true;
  controlsGroup.add(lampSlitInst);

  const bankOrder = ['A', 'B', 'C'] as const;
  const bankPipGeo = tracker.track(new BoxGeometry(3.8 * S, 2.4 * S, 0.3 * S));
  const bankPipInst = new InstancedMesh(bankPipGeo, mats.bankPipMat, 3);
  bankPipInst.name = 'sw2-bank-pips';
  bankOrder.forEach((bank, i) => {
    bankPipInst.setMatrixAt(
      i,
      xf(SWITCHES_MM.sw2.frontMarkerX * S, SWITCHES_MM.sw2.frontMarkerYs[bank] * S, (zDeck + 0.72) * S),
    );
    bankPipInst.setColorAt(i, KEY_COLORS.lampOff);
  });
  bankPipInst.instanceMatrix.needsUpdate = true;
  if (bankPipInst.instanceColor) bankPipInst.instanceColor.needsUpdate = true;
  controlsGroup.add(bankPipInst);

  const lampCtrl: LampController = {
    setLamps(lit, cond) {
      LAMP_SPECS.forEach((lSpec, i) => {
        const isLit = lit.has(lSpec.id);
        const isCond = !isLit && cond.has(lSpec.id);
        if (isLit) {
          lampDotInst.setMatrixAt(i, dotMatrices[i]!);
          lampDotInst.setColorAt(i, KEY_COLORS.lampLit);
        } else if (isCond) {
          lampDotInst.setMatrixAt(i, dotMatrices[i]!);
          lampDotInst.setColorAt(i, KEY_COLORS.lampCond);
        } else {
          lampDotInst.setMatrixAt(i, zeroMat);
        }
      });
      lampDotInst.instanceMatrix.needsUpdate = true;
      if (lampDotInst.instanceColor) lampDotInst.instanceColor.needsUpdate = true;

      slitSpecs.forEach((lSpec, i) => {
        const isLit = lit.has(lSpec.id);
        const isCond = !isLit && cond.has(lSpec.id);
        lampSlitInst.setColorAt(i, isLit ? KEY_COLORS.lampLit : isCond ? KEY_COLORS.lampCond : KEY_COLORS.lampOff);
      });
      if (lampSlitInst.instanceColor) lampSlitInst.instanceColor.needsUpdate = true;
    },
    setSw2Bank(bank) {
      bankOrder.forEach((b, i) => {
        bankPipInst.setColorAt(i, b === bank ? KEY_COLORS.lampLit : KEY_COLORS.lampOff);
      });
      if (bankPipInst.instanceColor) bankPipInst.instanceColor.needsUpdate = true;
    },
  };

  // =========================================================================
  // 4. TRANSMIT / LEARN Indicator LED lens (D3, top right)
  // =========================================================================
  const txLensGeo = tracker.track(
    new RoundedBoxGeometry(TRANSMIT_LED_MM.w * S, TRANSMIT_LED_MM.h * S, TRANSMIT_LED_MM.proud * S, 1, 0.4 * S),
  );
  const txLens = new Mesh(txLensGeo, mats.transmitLed);
  txLens.position.set(TRANSMIT_LED_MM.cx * S, TRANSMIT_LED_MM.cy * S, (zDeck + TRANSMIT_LED_MM.proud / 2 + 0.08) * S);
  controlsGroup.add(txLens);

  const transmitAnchor = new Object3D();
  transmitAnchor.position.set(TRANSMIT_LED_MM.cx * S, TRANSMIT_LED_MM.cy * S, (zDeck + TRANSMIT_LED_MM.proud + 0.3) * S);
  controlsGroup.add(transmitAnchor);

  // =========================================================================
  // 5. Four Mechanical Switches (SW 1, SW 2, SW 3, SW 4) - knobs batched per material
  // =========================================================================

  // --- SW 1: PARAMETER (top) / SET MENU (bottom) ---
  const sw1Spec = SWITCHES_MM.sw1;
  const sw1Group = new Group();
  sw1Group.name = 'sw-1';
  sw1Group.userData = { kind: 'switch', sw: 'sw1', pickId: 'sw-1', anchorId: 'sw-1' };
  sw1Group.position.set(sw1Spec.cx * S, sw1Spec.cy * S, zDeck * S);
  controlsGroup.add(sw1Group);

  const sw1Well = new Mesh(
    tracker.track(new RoundedBoxGeometry(sw1Spec.slotW * S, sw1Spec.slotH * S, 0.7 * S, 1, 0.35 * S)),
    mats.absDark,
  );
  sw1Well.position.z = 0.2 * S;
  sw1Well.userData = sw1Group.userData;
  sw1Group.add(sw1Well);

  const sw1Knob = new Group();
  const sw1BasePos = new Vector3(0, 0, 1.0 * S);
  sw1Knob.position.copy(sw1BasePos);
  const sw1Batch = new Batcher();
  sw1Batch.add(
    sw1Batch.own(new RoundedBoxGeometry(sw1Spec.knobW * S, sw1Spec.knobH * S, 1.55 * S, 1, 0.35 * S)),
    mats.sliderKnob,
  );
  const sw1RibGeo = sw1Batch.own(new BoxGeometry((sw1Spec.knobW - 0.8) * S, 0.45 * S, 0.35 * S));
  for (const dy of [-0.9, 0, 0.9]) sw1Batch.add(sw1RibGeo, mats.absDark, { y: dy * S, z: 0.85 * S });
  for (const m of sw1Batch.build(sw1Knob, 'sw1-knob')) {
    m.userData = sw1Group.userData;
    tracker.track(m.geometry);
  }
  sw1Group.add(sw1Knob);

  const sw1Anchor = new Object3D();
  sw1Anchor.position.set(0, 0, 2.0 * S);
  sw1Group.add(sw1Anchor);

  // --- SW 2: Bank A / B / C (right-side 3-position slide switch) ---
  const sw2Spec = SWITCHES_MM.sw2;
  const sw2Group = new Group();
  sw2Group.name = 'sw-2';
  sw2Group.userData = { kind: 'switch', sw: 'sw2', pickId: 'sw-2', anchorId: 'sw-2' };
  sw2Group.position.set(sw2Spec.x * S, sw2Spec.cy * S, sw2Spec.z * S);
  controlsGroup.add(sw2Group);

  const sw2Slot = new Mesh(
    tracker.track(new RoundedBoxGeometry(1.1 * S, sw2Spec.slotH * S, sw2Spec.slotD * S, 1, 0.35 * S)),
    mats.absDark,
  );
  sw2Slot.position.x = 0.1 * S;
  sw2Slot.userData = sw2Group.userData;
  sw2Group.add(sw2Slot);

  const sw2Knob = new Group();
  const sw2BasePos = new Vector3(sw2Spec.protrusion * 0.55 * S, 0, 0);
  sw2Knob.position.copy(sw2BasePos);
  const sw2Batch = new Batcher();
  sw2Batch.add(
    sw2Batch.own(new RoundedBoxGeometry((sw2Spec.protrusion + 0.9) * S, sw2Spec.knobH * S, sw2Spec.knobD * S, 1, 0.4 * S)),
    mats.sliderKnob,
  );
  const sw2RidgeGeo = sw2Batch.own(new BoxGeometry(0.55 * S, 0.65 * S, (sw2Spec.knobD - 0.4) * S));
  for (const dy of [-3.0, 0, 3.0]) {
    sw2Batch.add(sw2RidgeGeo, mats.absDark, { x: sw2Spec.protrusion * 0.65 * S, y: dy * S });
  }
  for (const m of sw2Batch.build(sw2Knob, 'sw2-knob')) {
    m.userData = sw2Group.userData;
    tracker.track(m.geometry);
  }
  sw2Group.add(sw2Knob);

  const sw2Anchor = new Object3D();
  sw2Anchor.position.set((sw2Spec.protrusion + 1.4) * S, 0, 0);
  sw2Group.add(sw2Anchor);

  // --- SW 3: MACRO OFF / QUICK / SLOW (right-side 3-position recessed slide switch) ---
  const sw3Spec = SWITCHES_MM.sw3;
  const sw3Group = new Group();
  sw3Group.name = 'sw-3';
  sw3Group.userData = { kind: 'switch', sw: 'sw3', pickId: 'sw-3', anchorId: 'sw-3' };
  sw3Group.position.set(sw3Spec.x * S, sw3Spec.cy * S, sw3Spec.z * S);
  controlsGroup.add(sw3Group);

  const sw3Slot = new Mesh(
    tracker.track(new RoundedBoxGeometry(1.1 * S, sw3Spec.slotH * S, sw3Spec.slotD * S, 1, 0.35 * S)),
    mats.absDark,
  );
  sw3Slot.position.x = 0.1 * S;
  sw3Slot.userData = sw3Group.userData;
  sw3Group.add(sw3Slot);

  const sw3Knob = new Group();
  const sw3BasePos = new Vector3(sw3Spec.protrusion * 0.5 * S, 0, 0);
  sw3Knob.position.copy(sw3BasePos);
  const sw3Body = new Mesh(
    tracker.track(new RoundedBoxGeometry((sw3Spec.protrusion + 0.8) * S, sw3Spec.knobH * S, sw3Spec.knobD * S, 1, 0.35 * S)),
    mats.sliderKnob,
  );
  sw3Body.userData = sw3Group.userData;
  sw3Knob.add(sw3Body);
  sw3Group.add(sw3Knob);

  const sw3Anchor = new Object3D();
  sw3Anchor.position.set((sw3Spec.protrusion + 1.2) * S, 0, 0);
  sw3Group.add(sw3Anchor);

  // --- SW 4: Cover open/close plunger microswitch at bottom-left bezel notch ---
  const sw4Spec = SWITCHES_MM.sw4;
  const sw4Group = new Group();
  sw4Group.name = 'sw-4';
  sw4Group.userData = { kind: 'switch', sw: 'sw4', pickId: 'sw-4', anchorId: 'sw-4' };
  sw4Group.position.set(sw4Spec.cx * S, sw4Spec.cy * S, zDeck * S);
  controlsGroup.add(sw4Group);

  const sw4Collar = new Mesh(
    tracker.track(new CylinderGeometry(1.7 * S, 1.8 * S, 0.7 * S, 12)).rotateX(Math.PI / 2),
    mats.absDark,
  );
  sw4Collar.position.z = 0.3 * S;
  sw4Collar.userData = sw4Group.userData;
  sw4Group.add(sw4Collar);

  const sw4Pin = new Mesh(
    tracker.track(new CylinderGeometry(sw4Spec.pinRadius * S, sw4Spec.pinRadius * S, 2.5 * S, 12)).rotateX(Math.PI / 2),
    mats.sliderKnob,
  );
  const sw4BasePos = new Vector3(0, 0, 0.85 * S);
  sw4Pin.position.copy(sw4BasePos);
  sw4Pin.userData = sw4Group.userData;
  sw4Group.add(sw4Pin);

  const sw4Anchor = new Object3D();
  sw4Anchor.position.set(0, 0, 2.4 * S);
  sw4Group.add(sw4Anchor);

  return {
    controlsGroup,
    keys,
    keyPickables,
    lampCtrl,
    switches: {
      sw1Knob,
      sw1BasePos,
      sw2Knob,
      sw2BasePos,
      sw3Knob,
      sw3BasePos,
      sw4Pin,
      sw4BasePos,
      pickables: {
        sw1: sw1Group,
        sw2: sw2Group,
        sw3: sw3Group,
        sw4: sw4Group,
      },
      anchors: {
        'sw-1': sw1Anchor,
        'sw-2': sw2Anchor,
        'sw-3': sw3Anchor,
        'sw-4': sw4Anchor,
      },
    },
    transmitAnchor,
  };
}
