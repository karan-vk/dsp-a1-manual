/*
 * Hinged front lid (Ref 2, CX680610) and complete left-edge hinge assembly
 * matching PDF p.89 Exploded View:
 * - Ref 2: LID (CX680610) with 29 real cutouts, sculpted channel, 3 hinge knuckles, SW4 boss
 * - Ref 3: BRACKET A (CX680060) outer U-channel hinge housing
 * - Ref 4: BRACKET B (CX680070) inner stamped retaining plate with 6 screw holes
 * - Ref 5: GUIDE PIN (CX680080) slotted end retainers (top and bottom of pin)
 * - Ref 6: PIN (CX680090) full-length steel pivot pin
 * - Ref 7: SCREW M1.7x13.5 (EX603910) six Phillips screws through Bracket B into Bracket A
 *
 * Each exploded part keeps its own Group for animation and picking, while static child pieces
 * inside each part are merged per material with Batcher.
 */
import {
  BoxGeometry,
  CylinderGeometry,
  Group,
  Mesh,
  Object3D,
  Vector3,
} from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { Batcher } from '../../../lib/three3d/three.ts';
import {
  BODY_MM,
  HINGE_MM,
  MM_TO_SCENE,
  SWITCHES_MM,
  type RemotePartId,
} from './measurements.ts';
import type { DisposableTracker, RemoteMaterials } from './materials.ts';
import { makeLidGeometry, makePhillipsScrewParts } from './shapes.ts';

const S = MM_TO_SCENE;

export interface ExplodePartNode {
  id: RemotePartId;
  group: Group;
  restPos: Vector3;
  anchor: Object3D;
}

export interface HingeLidBuildResult {
  hingeRoot: Group;
  /** Pivot group located on the hinge pin axis; rotate around Y to open/close the lid. */
  lidPivot: Group;
  /** Lid mesh container inside lidPivot (Ref 2). */
  lidGroup: Group;
  /** Map of exploded hinge + lid parts (`part-2` through `part-7`). */
  parts: Map<RemotePartId, ExplodePartNode>;
}

export function buildHingeAndLid(tracker: DisposableTracker, mats: RemoteMaterials): HingeLidBuildResult {
  const hingeRoot = new Group();
  hingeRoot.name = 'rav160-hinge-and-lid';

  const parts = new Map<RemotePartId, ExplodePartNode>();

  const px = HINGE_MM.pivotX;
  const pz = HINGE_MM.pivotZ;
  const hLen = HINGE_MM.length;
  const hCy = (HINGE_MM.yTop + HINGE_MM.yBottom) / 2;

  // =========================================================================
  // Ref 2: LID (CX680610) inside lidPivot
  // =========================================================================
  const lidPivot = new Group();
  lidPivot.name = 'lid-pivot';
  lidPivot.position.set(px * S, 0, pz * S);
  hingeRoot.add(lidPivot);

  const lidGroup = new Group();
  lidGroup.name = 'part-2';
  lidGroup.userData = { kind: 'part', partId: 'part-2', pickId: 'part-2', ref: '2' };
  const lidRestPos = new Vector3(-px * S, 0, (BODY_MM.zFront - pz) * S);
  lidGroup.position.copy(lidRestPos);
  lidPivot.add(lidGroup);

  // Main sculpted lid shell with all 29 cutouts and mapped p.86 Closed silk-screen texture
  const lidGeo = makeLidGeometry(tracker);
  const lidMesh = new Mesh(lidGeo, [mats.lidFace, mats.lidShell]);
  lidMesh.userData = lidGroup.userData;
  lidGroup.add(lidMesh);

  // Batch the 3 hinge knuckles, 3 webs, right snap latch, and SW4 boss into 1 mesh
  const lidExtras = new Batcher();
  for (const [y0, y1] of HINGE_MM.knucklesY) {
    const kLen = Math.abs(y0 - y1);
    const kCy = (y0 + y1) / 2;
    const knGeo = lidExtras.own(new CylinderGeometry(1.55 * S, 1.55 * S, kLen * S, 12));
    lidExtras.add(knGeo, mats.lidShell, { x: px * S, y: kCy * S, z: (pz - BODY_MM.zFront) * S });

    const webGeo = lidExtras.own(new BoxGeometry(2.0 * S, (kLen - 0.6) * S, 1.8 * S));
    lidExtras.add(webGeo, mats.lidShell, { x: (px + 1.1) * S, y: kCy * S, z: (pz - BODY_MM.zFront + 0.15) * S });
  }
  const snapGeo = lidExtras.own(new RoundedBoxGeometry(1.6 * S, 11.0 * S, 2.2 * S, 1, 0.35 * S));
  lidExtras.add(snapGeo, mats.lidShell, { x: (BODY_MM.width / 2 - 1.5) * S, y: -3.5 * S, z: -0.4 * S });

  const sw4BossGeo = lidExtras.own(new CylinderGeometry(1.25 * S, 1.45 * S, 1.7 * S, 10));
  sw4BossGeo.rotateX(Math.PI / 2);
  lidExtras.add(sw4BossGeo, mats.lidShell, { x: SWITCHES_MM.sw4.cx * S, y: SWITCHES_MM.sw4.cy * S, z: -0.5 * S });

  for (const m of lidExtras.build(lidGroup, 'part-2-extras')) {
    m.userData = lidGroup.userData;
    tracker.track(m.geometry);
  }

  const part2Anchor = new Object3D();
  part2Anchor.position.set(14 * S, 18 * S, 4 * S);
  lidGroup.add(part2Anchor);
  parts.set('part-2', { id: 'part-2', group: lidGroup, restPos: lidRestPos.clone(), anchor: part2Anchor });

  // =========================================================================
  // Ref 3: BRACKET A (CX680060) - outer U-channel hinge spine (batched to 1 mesh)
  // =========================================================================
  const bracketA = new Group();
  bracketA.name = 'part-3';
  bracketA.userData = { kind: 'part', partId: 'part-3', pickId: 'part-3', ref: '3' };
  const brARest = new Vector3((px - 0.9) * S, hCy * S, (pz - 0.6) * S);
  bracketA.position.copy(brARest);
  hingeRoot.add(bracketA);

  const aBatch = new Batcher();
  const aSpineGeo = aBatch.own(new RoundedBoxGeometry(1.5 * S, hLen * S, 6.2 * S, 1, 0.4 * S));
  aBatch.add(aSpineGeo, mats.hingePlastic);

  const aRearFlangeGeo = aBatch.own(new BoxGeometry(3.4 * S, (hLen - 2.0) * S, 1.2 * S));
  aBatch.add(aRearFlangeGeo, mats.hingePlastic, { x: 1.5 * S, z: -2.5 * S });

  const knuckleBreaks: [number, number][] = [
    [HINGE_MM.yTop, HINGE_MM.knucklesY[0]![0] + 1.0],
    [HINGE_MM.knucklesY[0]![1] - 1.0, HINGE_MM.knucklesY[1]![0] + 1.0],
    [HINGE_MM.knucklesY[1]![1] - 1.0, HINGE_MM.knucklesY[2]![0] + 1.0],
    [HINGE_MM.knucklesY[2]![1] - 1.0, HINGE_MM.yBottom],
  ];
  for (const [ya, yb] of knuckleBreaks) {
    const segLen = Math.abs(ya - yb);
    if (segLen < 1) continue;
    const segCy = (ya + yb) / 2 - hCy;
    const segGeo = aBatch.own(new RoundedBoxGeometry(3.1 * S, segLen * S, 1.4 * S, 1, 0.25 * S));
    aBatch.add(segGeo, mats.hingePlastic, { x: 1.3 * S, y: segCy * S, z: 2.3 * S });
  }

  const bossGeo = aBatch.own(new CylinderGeometry(1.6 * S, 1.6 * S, 2.4 * S, 10));
  bossGeo.rotateZ(Math.PI / 2);
  for (const sy of HINGE_MM.screwYs) {
    aBatch.add(bossGeo, mats.hingePlastic, { x: 1.2 * S, y: (sy - hCy) * S, z: -0.5 * S });
  }
  for (const m of aBatch.build(bracketA, 'part-3-mesh')) {
    m.userData = bracketA.userData;
    tracker.track(m.geometry);
  }

  const part3Anchor = new Object3D();
  part3Anchor.position.set(-4 * S, 32 * S, 4 * S);
  bracketA.add(part3Anchor);
  parts.set('part-3', { id: 'part-3', group: bracketA, restPos: brARest.clone(), anchor: part3Anchor });

  // =========================================================================
  // Ref 4: BRACKET B (CX680070) - inner retaining plate (batched to 2 meshes)
  // =========================================================================
  const bracketB = new Group();
  bracketB.name = 'part-4';
  bracketB.userData = { kind: 'part', partId: 'part-4', pickId: 'part-4', ref: '4' };
  const brBRest = new Vector3((-BODY_MM.width / 2 + 0.35) * S, hCy * S, (pz - 1.8) * S);
  bracketB.position.copy(brBRest);
  hingeRoot.add(bracketB);

  const bBatch = new Batcher();
  bBatch.add(bBatch.own(new BoxGeometry(1.0 * S, (hLen - 6.0) * S, 5.2 * S)), mats.bracketMetal);
  const holeRingGeo = bBatch.own(new CylinderGeometry(1.1 * S, 1.1 * S, 1.15 * S, 10));
  holeRingGeo.rotateZ(Math.PI / 2);
  for (const sy of HINGE_MM.screwYs) {
    bBatch.add(holeRingGeo, mats.absDark, { y: (sy - hCy) * S });
  }
  for (const m of bBatch.build(bracketB, 'part-4-mesh')) {
    m.userData = bracketB.userData;
    tracker.track(m.geometry);
  }

  const part4Anchor = new Object3D();
  part4Anchor.position.set(0, 26 * S, -6 * S);
  bracketB.add(part4Anchor);
  parts.set('part-4', { id: 'part-4', group: bracketB, restPos: brBRest.clone(), anchor: part4Anchor });

  // =========================================================================
  // Ref 6: PIN (CX680090) - long stainless steel hinge pivot rod
  // =========================================================================
  const pinGroup = new Group();
  pinGroup.name = 'part-6';
  pinGroup.userData = { kind: 'part', partId: 'part-6', pickId: 'part-6', ref: '6' };
  const pinRest = new Vector3(px * S, hCy * S, pz * S);
  pinGroup.position.copy(pinRest);
  hingeRoot.add(pinGroup);

  const pinGeo = tracker.track(new CylinderGeometry(HINGE_MM.pinRadius * S, HINGE_MM.pinRadius * S, (hLen - 4.0) * S, 12));
  const pinMesh = new Mesh(pinGeo, mats.steelPin);
  pinMesh.userData = pinGroup.userData;
  pinGroup.add(pinMesh);

  const part6Anchor = new Object3D();
  part6Anchor.position.set(0, 52 * S, 4 * S);
  pinGroup.add(part6Anchor);
  parts.set('part-6', { id: 'part-6', group: pinGroup, restPos: pinRest.clone(), anchor: part6Anchor });

  // =========================================================================
  // Ref 5: GUIDE PIN (CX680080) - two slotted end retainers
  // =========================================================================
  const blockGeo = tracker.track(new RoundedBoxGeometry(3.2 * S, 6.4 * S, 5.4 * S, 1, 0.5 * S));
  const slotGeo = tracker.track(new BoxGeometry(1.5 * S, 4.2 * S, 2.2 * S));
  const buildGuidePin = (id: 'part-5-top' | 'part-5-bottom', yMm: number) => {
    const grp = new Group();
    grp.name = id;
    grp.userData = { kind: 'part', partId: id, pickId: id, ref: '5' };
    const rest = new Vector3(px * S, yMm * S, (pz - 0.5) * S);
    grp.position.copy(rest);
    hingeRoot.add(grp);

    const bMesh = new Mesh(blockGeo, mats.hingePlastic);
    bMesh.userData = grp.userData;
    grp.add(bMesh);
    const sMesh = new Mesh(slotGeo, mats.absDark);
    sMesh.position.set(0, (id === 'part-5-top' ? -1.0 : 1.0) * S, 1.8 * S);
    sMesh.userData = grp.userData;
    grp.add(sMesh);

    const anchor = new Object3D();
    anchor.position.set(0, (id === 'part-5-top' ? 6 : -6) * S, 4 * S);
    grp.add(anchor);
    parts.set(id, { id, group: grp, restPos: rest.clone(), anchor });
  };
  buildGuidePin('part-5-top', HINGE_MM.yTop - 2.0);
  buildGuidePin('part-5-bottom', HINGE_MM.yBottom + 2.0);

  // =========================================================================
  // Ref 7: SCREW M1.7x13.5 (EX603910) - 6 Phillips screws (batched to 2 meshes)
  // =========================================================================
  const screwsGroup = new Group();
  screwsGroup.name = 'part-7';
  screwsGroup.userData = { kind: 'part', partId: 'part-7', pickId: 'part-7', ref: '7' };
  const screwsRest = new Vector3((-BODY_MM.width / 2 + 1.0) * S, 0, (pz - 1.8) * S);
  screwsGroup.position.copy(screwsRest);
  hingeRoot.add(screwsGroup);

  const scBatch = new Batcher();
  const scParts = makePhillipsScrewParts(HINGE_MM.screwLength, HINGE_MM.screwDia, HINGE_MM.screwHeadDia, true);
  scParts.metal.forEach((g) => scBatch.own(g));
  scParts.dark.forEach((g) => scBatch.own(g));
  for (const sy of HINGE_MM.screwYs) {
    for (const g of scParts.metal) scBatch.add(g, mats.screwMetal, { y: sy * S });
    for (const g of scParts.dark) scBatch.add(g, mats.absDark, { y: sy * S });
  }
  for (const m of scBatch.build(screwsGroup, 'part-7-mesh')) {
    m.userData = screwsGroup.userData;
    tracker.track(m.geometry);
  }

  const part7Anchor = new Object3D();
  part7Anchor.position.set(2 * S, HINGE_MM.screwYs[5]! * S, 0);
  screwsGroup.add(part7Anchor);
  parts.set('part-7', { id: 'part-7', group: screwsGroup, restPos: screwsRest.clone(), anchor: part7Anchor });

  return {
    hingeRoot,
    lidPivot,
    lidGroup,
    parts,
  };
}
