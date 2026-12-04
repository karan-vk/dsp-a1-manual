/*
 * Main RAV160 body shell, top IR window (D1/D2), right-side thumb catch,
 * rear battery bay (LR6 AA x2 + springs + contacts), rear assembly screws,
 * and removable battery cover (Ref 1, CX680040, pdf p.89).
 *
 * Static parts are merged per material with Batcher from lib/three3d/three.ts;
 * moving/toggleable sub-assemblies (batteryCover, batteriesGroup) stay separate.
 */
import {
  BoxGeometry,
  CylinderGeometry,
  ExtrudeGeometry,
  Group,
  Mesh,
  Object3D,
  PlaneGeometry,
  Shape,
  SphereGeometry,
  Vector3,
} from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { Batcher, xf } from '../../../lib/three3d/three.ts';
import {
  BATTERY_MM,
  BODY_MM,
  IR_WINDOW_MM,
  MM_TO_SCENE,
  THUMB_CATCH_MM,
} from './measurements.ts';
import type { DisposableTracker, RemoteMaterials } from './materials.ts';
import { extrudeBeveledMm, makeCoilSpringGeo, makePhillipsScrewParts, roundedRectPath } from './shapes.ts';

const S = MM_TO_SCENE;

export interface BodyBuildResult {
  bodyGroup: Group;
  /** Part 1: COVER, BATTERY (CX680040). Moves on batteryCoverOpen and explode. */
  batteryCover: Group;
  /** Batteries sub-group (toggleable via option or visibility). */
  batteriesGroup: Group;
  /** Additive glow halo around D1 (visible while IR flashes). */
  irHaloMesh: Mesh;
  /** Anchor object for top IR window. */
  irAnchor: Object3D;
  /** Anchor object for rear battery bay interior. */
  batteryBayAnchor: Object3D;
  /** Anchor object for balloon Ref 1 on the battery cover. */
  part1Anchor: Object3D;
  /** Resting local position of batteryCover when closed (scene units). */
  batteryCoverRestPos: Vector3;
}

export function buildBody(
  tracker: DisposableTracker,
  mats: RemoteMaterials,
  showBatteries = true,
): BodyBuildResult {
  const bodyGroup = new Group();
  bodyGroup.name = 'rav160-body';

  const W = BODY_MM.width;
  const H = BODY_MM.height;
  const upperD = BODY_MM.upperShellDepth;
  const lowerD = BODY_MM.lowerShellDepth;
  const zFront = BODY_MM.zFront;
  const zBack = BODY_MM.zBack;
  const zPart = BODY_MM.zParting;

  const staticBatch = new Batcher();

  // 1. Upper case shell (from parting line zPart forward to zFront)
  const upperShape = roundedRectPath(0, 0, W, H, BODY_MM.cornerRadius);
  const upperGeo = staticBatch.own(
    new ExtrudeGeometry(upperShape, {
      depth: upperD - 0.8,
      bevelEnabled: true,
      bevelThickness: 0.4,
      bevelSize: 0.35,
      bevelSegments: 2,
      curveSegments: 8,
    }),
  );
  upperGeo.translate(0, 0, 0.4);
  upperGeo.scale(S, S, S);
  staticBatch.add(upperGeo, mats.absCase, { z: zPart * S });

  // Subtle dark parting-line seam strip around perimeter
  const seamGeo = staticBatch.own(new RoundedBoxGeometry((W - 0.4) * S, (H - 0.4) * S, 0.55 * S, 1, 1.8 * S));
  staticBatch.add(seamGeo, mats.absDark, { z: zPart * S });

  // 2. Lower rear shell (from zBack to zPart) with real rectangular cavity cutout for the battery bay
  const bayW = BATTERY_MM.bayWidth;
  const bayH = BATTERY_MM.bayLength;
  const bayCy = BATTERY_MM.yBottom + bayH / 2 + 2.2;

  const lowerShape = roundedRectPath(0, 0, W, H, BODY_MM.cornerRadius);
  lowerShape.holes.push(roundedRectPath(0, bayCy, bayW, bayH, 1.4, true));

  const rearBevel = BODY_MM.rearBevelDepth;
  const lowerMainGeo = staticBatch.own(
    new ExtrudeGeometry(lowerShape, {
      depth: lowerD - rearBevel,
      bevelEnabled: false,
      curveSegments: 8,
    }),
  );
  lowerMainGeo.scale(S, S, S);
  staticBatch.add(lowerMainGeo, mats.absCase, { z: (zBack + rearBevel) * S });

  // Chamfered rear back-plate skirt with battery bay cutout
  const rearSkirtShape = roundedRectPath(0, 0, W - 3.6, H - 3.6, BODY_MM.cornerRadius);
  rearSkirtShape.holes.push(roundedRectPath(0, bayCy, bayW + 1.0, bayH + 1.0, 1.4, true));
  const rearSkirtGeo = staticBatch.own(
    new ExtrudeGeometry(rearSkirtShape, {
      depth: 0.4,
      bevelEnabled: true,
      bevelThickness: rearBevel - 0.2,
      bevelSize: 1.8,
      bevelSegments: 2,
      curveSegments: 8,
    }),
  );
  const skirtPos = rearSkirtGeo.getAttribute('position');
  const maxZ = 0.4 + (rearBevel - 0.2);
  const minZ = -(rearBevel - 0.2);
  for (let i = 0; i < skirtPos.count; i++) {
    const z = skirtPos.getZ(i);
    skirtPos.setZ(i, ((z - minZ) / (maxZ - minZ)) * rearBevel);
  }
  skirtPos.needsUpdate = true;
  rearSkirtGeo.scale(S, S, S);
  rearSkirtGeo.computeVertexNormals();
  staticBatch.add(rearSkirtGeo, mats.absCase, { z: zBack * S });

  // Raised perimeter lip around the inner front deck bezel
  const lipOuter = roundedRectPath(0, 0, W - 0.5, H - 0.5, BODY_MM.cornerRadius);
  lipOuter.holes.push(roundedRectPath(0, 0, W - BODY_MM.deckInset * 2, H - BODY_MM.deckInset * 2, 1.4, true));
  const lipGeo = staticBatch.own(extrudeBeveledMm(lipOuter, 0.55, 0.16, 1, 6));
  staticBatch.add(lipGeo, mats.absCase, { z: zFront * S });

  // 3. Open front deck silk-screen plane (sits flush on front face zFront)
  const deckGeo = tracker.track(new PlaneGeometry((W - 1.2) * S, (H - 1.2) * S));
  const deckMesh = new Mesh(deckGeo, mats.openDeck);
  deckMesh.position.z = (zFront + 0.04) * S;
  bodyGroup.add(deckMesh);

  // 4. Right sidewall silk-screen plate (+X face)
  const rightSideGeo = tracker.track(new PlaneGeometry((BODY_MM.depth - 0.8) * S, (H - 3.6) * S));
  rightSideGeo.rotateY(Math.PI / 2);
  const rightSideMesh = new Mesh(rightSideGeo, mats.rightSide);
  rightSideMesh.position.set((W / 2 + 0.38) * S, 0, 0);
  bodyGroup.add(rightSideMesh);

  // 5. Right-side semicircular lid-release thumb scoop + front latch catch pocket
  const scoopShape = new Shape();
  const scoopR = THUMB_CATCH_MM.length / 2;
  scoopShape.absarc(0, 0, scoopR, -Math.PI / 2, Math.PI / 2, false);
  scoopShape.closePath();
  const scoopGeo = staticBatch.own(extrudeBeveledMm(scoopShape, 1.4, 0.35, 1, 6));
  scoopGeo.rotateY(Math.PI / 2);
  staticBatch.add(scoopGeo, mats.absDark, {
    x: (W / 2 - 0.1) * S,
    y: THUMB_CATCH_MM.yCenter * S,
    z: (zPart - 0.3) * S,
  });

  const catchGeo = staticBatch.own(new RoundedBoxGeometry(3.8 * S, 13.5 * S, 1.2 * S, 1, 0.35 * S));
  staticBatch.add(catchGeo, mats.absDark, {
    x: THUMB_CATCH_MM.xDeckCenter * S,
    y: THUMB_CATCH_MM.yCenter * S,
    z: (zFront + 0.45) * S,
  });

  // 6. Rear case silk-screen label panel (upper rear above battery cover)
  const rearUpperH = H - BATTERY_MM.length - 12;
  const rearPanelGeo = tracker.track(new PlaneGeometry((W - 6.0) * S, rearUpperH * S));
  rearPanelGeo.rotateY(Math.PI);
  const rearUv = rearPanelGeo.getAttribute('uv');
  const vSplit = (BATTERY_MM.length + 10) / H;
  rearUv.setXY(0, 0, 1);
  rearUv.setXY(1, 1, 1);
  rearUv.setXY(2, 0, vSplit);
  rearUv.setXY(3, 1, vSplit);
  rearUv.needsUpdate = true;
  const rearPanelMesh = new Mesh(rearPanelGeo, mats.rearCase);
  rearPanelMesh.position.set(0, (H / 2 - rearUpperH / 2 - 4.0) * S, (zBack - 0.04) * S);
  bodyGroup.add(rearPanelMesh);

  // 4 recessed rear assembly screws on the back shell
  const rearScrewPos: [number, number][] = [
    [-W / 2 + 5.8, H / 2 - 7.5],
    [W / 2 - 5.8, H / 2 - 7.5],
    [-W / 2 + 5.8, 12],
    [W / 2 - 5.8, 12],
  ];
  const screwWellGeo = staticBatch.own(new CylinderGeometry(2.0 * S, 1.8 * S, 0.8 * S, 12));
  screwWellGeo.rotateX(Math.PI / 2);
  const rearScrew = makePhillipsScrewParts(2.0, 1.7, 2.7, false);
  rearScrew.metal.forEach((g) => staticBatch.own(g));
  rearScrew.dark.forEach((g) => staticBatch.own(g));

  for (const [sx, sy] of rearScrewPos) {
    staticBatch.add(screwWellGeo, mats.absDark, { x: sx * S, y: sy * S, z: (zBack + 0.3) * S });
    const m = xf(sx * S, sy * S, (zBack + 0.5) * S, 0, Math.PI / 2, 0);
    for (const g of rearScrew.metal) staticBatch.add(g, mats.screwMetal, m);
    for (const g of rearScrew.dark) staticBatch.add(g, mats.absDark, m);
  }

  // 7. Top translucent smoky IR window + internal D1 IR emitter LED & D2 photodiode
  const irZCenter = (IR_WINDOW_MM.zFront + IR_WINDOW_MM.zBack) / 2;
  const irX = IR_WINDOW_MM.xCenter * S;
  const irYBase = (H / 2) * S;
  const irZ = irZCenter * S;

  const irPocketGeo = staticBatch.own(
    new BoxGeometry((IR_WINDOW_MM.width - 1.6) * S, (IR_WINDOW_MM.protrusion + 0.4) * S, (IR_WINDOW_MM.depth - 1.8) * S),
  );
  staticBatch.add(irPocketGeo, mats.absDark, {
    x: irX,
    y: irYBase + IR_WINDOW_MM.protrusion * 0.25 * S,
    z: irZ,
  });

  const diodeCylGeo = staticBatch.own(new CylinderGeometry(2.3 * S, 2.3 * S, 2.2 * S, 12));
  const diodeDomeGeo = staticBatch.own(new SphereGeometry(2.3 * S, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2));

  // D1 (IR emitter diode, left-center)
  staticBatch.add(diodeCylGeo, mats.irEmitter, { x: irX - 4.8 * S, y: irYBase + 0.2 * S, z: irZ });
  staticBatch.add(diodeDomeGeo, mats.irEmitter, { x: irX - 4.8 * S, y: irYBase + 1.3 * S, z: irZ });

  // D2 (IR learning photodiode, right-center)
  staticBatch.add(diodeCylGeo, mats.irReceiver, { x: irX + 4.8 * S, y: irYBase + 0.2 * S, z: irZ });
  staticBatch.add(diodeDomeGeo, mats.irReceiver, { x: irX + 4.8 * S, y: irYBase + 1.3 * S, z: irZ });

  // Soft additive halo sphere around D1 so the IR flash reads clearly from front/3-quarter views
  const haloGeo = tracker.track(new SphereGeometry(5.6 * S, 12, 10));
  const irHaloMesh = new Mesh(haloGeo, mats.irHalo);
  irHaloMesh.position.set(irX - 4.8 * S, irYBase + 2.4 * S, irZ + 0.6 * S);
  irHaloMesh.visible = false;
  bodyGroup.add(irHaloMesh);

  // Outer smoky ruby polycarbonate lens cap protruding 2.32 mm above the top edge
  const irCapGeo = tracker.track(
    new RoundedBoxGeometry(IR_WINDOW_MM.width * S, (IR_WINDOW_MM.protrusion + 2.2) * S, IR_WINDOW_MM.depth * S, 2, 1.3 * S),
  );
  const irCap = new Mesh(irCapGeo, mats.irWindow);
  irCap.position.set(irX, irYBase + (IR_WINDOW_MM.protrusion / 2 - 0.6) * S, irZ);
  irCap.userData = { kind: 'ir', pickId: 'ir-window' };
  bodyGroup.add(irCap);

  const irAnchor = new Object3D();
  irAnchor.position.set(irX, (H / 2 + IR_WINDOW_MM.protrusion) * S, irZ);
  bodyGroup.add(irAnchor);

  // 8. Rear Battery Bay Cavity (floor, center divider, springs, contact plates)
  const bayFloorZ = zBack + BATTERY_MM.bayDepth;
  const bayFloorGeo = tracker.track(new PlaneGeometry((bayW - 0.4) * S, (bayH - 0.4) * S));
  bayFloorGeo.rotateY(Math.PI);
  const bayFloor = new Mesh(bayFloorGeo, mats.batteryBay);
  bayFloor.position.set(0, bayCy * S, bayFloorZ * S);
  bodyGroup.add(bayFloor);

  const wallSideGeo = staticBatch.own(new BoxGeometry(1.0 * S, bayH * S, BATTERY_MM.bayDepth * S));
  for (const sx of [-1, 1]) {
    staticBatch.add(wallSideGeo, mats.absDark, {
      x: sx * (bayW / 2 + 0.2) * S,
      y: bayCy * S,
      z: (zBack + BATTERY_MM.bayDepth / 2) * S,
    });
  }
  const wallEndGeo = staticBatch.own(new BoxGeometry(bayW * S, 1.2 * S, BATTERY_MM.bayDepth * S));
  for (const sy of [-1, 1]) {
    staticBatch.add(wallEndGeo, mats.absDark, {
      x: 0,
      y: (bayCy + sy * (bayH / 2 + 0.2)) * S,
      z: (zBack + BATTERY_MM.bayDepth / 2) * S,
    });
  }
  const ribGeo = staticBatch.own(new BoxGeometry(1.4 * S, (bayH - 3.0) * S, (BATTERY_MM.bayDepth - 2.0) * S));
  staticBatch.add(ribGeo, mats.absDark, {
    x: 0,
    y: bayCy * S,
    z: (bayFloorZ - (BATTERY_MM.bayDepth - 2.0) / 2) * S,
  });

  // Conical nickel coil springs + flat positive contact plates
  const springGeo = staticBatch.own(makeCoilSpringGeo(3.8, 1.7, 5.2, 4.5));
  const plateGeo = staticBatch.own(new BoxGeometry(7.2 * S, 0.7 * S, 7.6 * S));
  const cellZ = zBack + BATTERY_MM.cellRadius + 1.8;
  const cellHalfX = BATTERY_MM.cellSpacingX / 2;

  staticBatch.add(springGeo, mats.batterySpring, { x: -cellHalfX * S, y: (bayCy - bayH / 2 + 0.5) * S, z: cellZ * S });
  staticBatch.add(plateGeo, mats.batterySpring, { x: -cellHalfX * S, y: (bayCy + bayH / 2 - 0.8) * S, z: cellZ * S });
  staticBatch.add(springGeo, mats.batterySpring, {
    x: cellHalfX * S,
    y: (bayCy + bayH / 2 - 0.5) * S,
    z: cellZ * S,
    rz: Math.PI,
  });
  staticBatch.add(plateGeo, mats.batterySpring, { x: cellHalfX * S, y: (bayCy - bayH / 2 + 0.8) * S, z: cellZ * S });

  // Build all merged static body meshes (6 meshes total)
  for (const m of staticBatch.build(bodyGroup, 'body-static')) {
    tracker.track(m.geometry);
  }

  // Two generic LR6 AA cells inside the bay (batched into 3 meshes inside toggleable group)
  const batteriesGroup = new Group();
  batteriesGroup.name = 'aa-batteries';
  batteriesGroup.visible = showBatteries;
  bodyGroup.add(batteriesGroup);

  const cellBatch = new Batcher();
  const cellR = BATTERY_MM.cellRadius * S;
  const cellLen = BATTERY_MM.cellLength * S;
  const bodyCylGeo = cellBatch.own(new CylinderGeometry(cellR, cellR, cellLen * 0.72, 18));
  const accentCylGeo = cellBatch.own(new CylinderGeometry(cellR + 0.04 * S, cellR + 0.04 * S, cellLen * 0.24, 18));
  const posCapGeo = cellBatch.own(new CylinderGeometry(2.4 * S, 2.6 * S, 1.4 * S, 12));
  const negCapGeo = cellBatch.own(new CylinderGeometry(cellR * 0.86, cellR * 0.86, 0.5 * S, 14));

  const addCellToBatch = (cx: number, flipY: boolean) => {
    const dir = flipY ? -1 : 1;
    const rz = flipY ? Math.PI : 0;
    cellBatch.add(bodyCylGeo, mats.aaBody, { x: cx, y: bayCy * S - dir * cellLen * 0.12, z: cellZ * S, rz });
    cellBatch.add(accentCylGeo, mats.aaAccent, { x: cx, y: bayCy * S + dir * cellLen * 0.36, z: cellZ * S, rz });
    cellBatch.add(posCapGeo, mats.aaCap, { x: cx, y: bayCy * S + dir * cellLen * 0.5, z: cellZ * S, rz });
    cellBatch.add(negCapGeo, mats.aaCap, { x: cx, y: bayCy * S - dir * cellLen * 0.49, z: cellZ * S, rz });
  };
  addCellToBatch(-cellHalfX * S, false);
  addCellToBatch(cellHalfX * S, true);
  for (const m of cellBatch.build(batteriesGroup, 'aa-cells')) {
    tracker.track(m.geometry);
  }

  const batteryBayAnchor = new Object3D();
  batteryBayAnchor.position.set(0, bayCy * S, (zBack - 2.0) * S);
  bodyGroup.add(batteryBayAnchor);

  // 9. Removable Battery Cover (Ref 1, CX680040, pdf p.89) batched into 2 meshes inside its moving Group
  const batteryCover = new Group();
  batteryCover.name = 'part-1';
  batteryCover.userData = { kind: 'part', partId: 'part-1', pickId: 'part-1', ref: '1' };

  const covW = BATTERY_MM.width;
  const covH = BATTERY_MM.length;
  const covT = BATTERY_MM.coverThickness;
  const batteryCoverRestPos = new Vector3(0, bayCy * S, (zBack - covT * 0.15) * S);
  batteryCover.position.copy(batteryCoverRestPos);

  const covBatch = new Batcher();
  const covShape = roundedRectPath(0, 0, covW, covH, 2.0);
  const covGeo = covBatch.own(extrudeBeveledMm(covShape, covT, 0.45, 2, 6));
  covGeo.rotateY(Math.PI);
  covBatch.add(covGeo, mats.absCase, { z: covT * 0.5 * S });

  const botLipGeo = covBatch.own(new RoundedBoxGeometry((covW + 3.0) * S, 4.2 * S, 3.6 * S, 1, 0.6 * S));
  covBatch.add(botLipGeo, mats.absCase, { y: (-covH / 2 + 1.2) * S, z: 1.3 * S });

  const latchBaseGeo = covBatch.own(new RoundedBoxGeometry(9.2 * S, 6.5 * S, 2.2 * S, 1, 0.4 * S));
  covBatch.add(latchBaseGeo, mats.absDark, { y: (covH / 2 + 1.8) * S, z: 1.4 * S });

  const latchHookGeo = covBatch.own(new BoxGeometry(7.0 * S, 2.4 * S, 3.8 * S));
  covBatch.add(latchHookGeo, mats.absCase, { y: (covH / 2 + 3.8) * S, z: 2.6 * S });

  const gripGeo = covBatch.own(new RoundedBoxGeometry(16.0 * S, 1.1 * S, 0.7 * S, 1, 0.25 * S));
  for (let i = 0; i < 4; i++) {
    covBatch.add(gripGeo, mats.absDark, { y: (covH / 2 - 8.5 - i * 2.5) * S, z: -covT * 0.55 * S });
  }

  const railGeo = covBatch.own(new BoxGeometry(1.6 * S, (covH - 12.0) * S, 2.2 * S));
  for (const sx of [-1, 1]) {
    covBatch.add(railGeo, mats.absDark, { x: sx * (bayW / 2 - 1.2) * S, y: -1.0 * S, z: 1.4 * S });
  }

  for (const m of covBatch.build(batteryCover, 'part-1-mesh')) {
    m.userData = batteryCover.userData;
    tracker.track(m.geometry);
  }

  const part1Anchor = new Object3D();
  part1Anchor.position.set(-16 * S, -8 * S, -4 * S);
  batteryCover.add(part1Anchor);

  bodyGroup.add(batteryCover);

  return {
    bodyGroup,
    batteryCover,
    batteriesGroup,
    irHaloMesh,
    irAnchor,
    batteryBayAnchor,
    part1Anchor,
    batteryCoverRestPos,
  };
}
