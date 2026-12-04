/*
 * Other discrete electronic component builders:
 * - 5x20 mm glass cartridge fuse (fast-acting & coiled slow-blow / time-lag)
 * - Sealed PCB relay box (DH24D2-OT/M, VS-12MB-NR)
 * - HC-49/S metal-can quartz crystal
 * - 3-pin dipped ceramic resonator
 * - Single-turn square cermet trimmer potentiometer (VR.TRIM)
 * - 16 mm Alps-style rotary potentiometer (VR / VR.MTR)
 * - Air-core output copper coil (0.95/1.5 uH) & radial ferrite drum-core inductor (15..220 uH)
 * - PTC thermal posistor disc (TH601)
 * - 24 mm reference coin for optional 1:1 scale comparison
 */
import {
  BoxGeometry,
  CatmullRomCurve3,
  CircleGeometry,
  CylinderGeometry,
  Group,
  Mesh,
  PlaneGeometry,
  SphereGeometry,
  TubeGeometry,
  Vector3,
} from 'three';
import {
  bentWire,
  extrudeCenteredZ,
  latheY,
  PartBatcher,
  rbox,
  stadiumShape,
  xf,
} from '../geom.ts';
import {
  brushedAlumMat,
  capPrintMat,
  clearGlassMat,
  coinFaceMat,
  crystalTopMat,
  darkRubberMat,
  enamelledCopperMat,
  epoxyBlackMat,
  fuseCapMat,
  nickelMetalMat,
  PartResources,
  relayTopMat,
  resinCoatMat,
  tinnedLeadMat,
} from '../materials.ts';
import { COIN_REF, MM, OTHER_OUTLINES } from '../measurements.ts';
import type { ResolvedPackage } from '../types.ts';
import type { BuilderOutput, PartAnchor } from './common.ts';

/** 5x20 mm miniature glass cartridge fuse with visible internal filament (straight or slow-blow helix). */
function buildFuse5x20(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = OTHER_OUTLINES.fuse5x20;
  const len = d.len * MM;
  const capR = (d.dia / 2) * MM;
  const glassR = (d.glassDia / 2) * MM;
  const capLen = d.capLen * MM;
  const centerY = capR;

  const group = new Group();
  group.name = 'fuse-glass-5x20';

  const capMat = fuseCapMat(res, spec.marking);
  const metalMat = nickelMetalMat(res, 0.22);
  const wireMat = enamelledCopperMat(res);
  const glassMat = clearGlassMat(res);
  const batch = new PartBatcher();

  // Left and right nickel-plated brass end caps (with subtle chamfered rim)
  const capProfile = (sign: 1 | -1): [number, number][] => {
    const outer = sign * (len / 2);
    const inner = sign * (len / 2 - capLen);
    const pts: [number, number][] = [
      [0, outer],
      [capR * 0.85, outer],
      [capR, outer - sign * 0.03],
      [capR, inner + sign * 0.02],
      [glassR * 0.96, inner],
    ];
    return sign === 1 ? pts.reverse() : pts;
  };
  batch.add(capMat, latheY(capProfile(-1), 28), xf(0, centerY, 0, 0, 0, -Math.PI / 2));
  batch.add(capMat, latheY(capProfile(1), 28), xf(0, centerY, 0, 0, 0, -Math.PI / 2));

  // Internal fuse wire suspended between the two caps
  const span = len - capLen * 2 + 0.08;
  if (spec.slowBlow) {
    // Helical time-lag wire + tiny center solder bead
    const pts: Vector3[] = [];
    const steps = 40;
    const coilR = glassR * 0.22;
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      const x = -span / 2 + t * span;
      const a = t * Math.PI * 10;
      const env = Math.sin(t * Math.PI);
      pts.push(new Vector3(x, centerY + Math.sin(a) * coilR * env, Math.cos(a) * coilR * env));
    }
    const curve = new CatmullRomCurve3(pts);
    batch.add(wireMat, new TubeGeometry(curve, 52, 0.012, 8, false));
    batch.add(metalMat, new SphereGeometry(glassR * 0.24, 12, 10), xf(0, centerY, 0));
  } else {
    // Straight thin fast-blow element
    batch.add(wireMat, new CylinderGeometry(0.01, 0.01, span, 8), xf(0, centerY, 0, 0, 0, -Math.PI / 2));
  }
  batch.build(group, 'fuse-metal');

  // Clear borosilicate glass tube added as its own transparent mesh so internal filament stays crisp
  const glassCyl = new CylinderGeometry(glassR, glassR, len - capLen * 1.9, 28, 1, true);
  const glassMesh = new Mesh(glassCyl, glassMat);
  glassMesh.rotation.z = -Math.PI / 2;
  glassMesh.position.set(0, centerY, 0);
  group.add(glassMesh);

  const anchors: PartAnchor[] = [
    {
      id: 'filament',
      pos: new Vector3(0, centerY + glassR + 0.04, 0),
      normal: new Vector3(0, 1, 0),
      short: spec.slowBlow ? 'Slow-blow wire' : 'Fuse wire',
      label: spec.slowBlow ? 'Time-lag (T) coiled fuse element' : 'Fast-acting fuse filament',
      what: 'Look through the glass: a broken wire or darkened tube means the fuse blew. Always find the fault before fitting a new fuse.',
      danger: true,
    },
    {
      id: 'cap',
      pos: new Vector3(len / 2 - capLen / 2, centerY + capR * 0.5, capR * 0.8),
      short: spec.marking,
      label: `End cap stamped ${spec.marking}`,
      what: 'Replace only with the exact same current rating, voltage rating, and time characteristic (F vs T).',
      danger: true,
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.len, height: d.dia, depth: d.dia },
  };
}

/** Sealed rectangular PCB relay box (Dec DH24D2-OT/M speaker relay, Takamisawa VS-12MB-NR mains relay). */
function buildRelayPcb(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = OTHER_OUTLINES.relayPcb;
  const w = d.w * MM;
  const h = d.h * MM;
  const depth = d.d * MM;
  const pinLen = d.pinLen * MM;

  const group = new Group();
  group.name = 'relay-pcb';

  const bodyMat = epoxyBlackMat(res, 0.34);
  const topMat = relayTopMat(res, spec.marking, spec.subMarking ?? '24V DC');
  const pinMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Main sealed housing with subtle lower seating flange
  batch.add(bodyMat, rbox(w, h, depth, 0.04, 3), xf(0, pinLen + h / 2, 0));
  batch.add(bodyMat, rbox(w * 1.01, h * 0.08, depth * 1.01, 0.015, 2), xf(0, pinLen + h * 0.05, 0));

  // PCB pins: 2 coil pins at left (-X), 4 or 6 contact pins toward right (+X)
  const pinZ = depth * 0.3;
  const pinXs = [-w * 0.38, w * 0.02, w * 0.22, w * 0.38];
  for (const px of pinXs) {
    for (const sz of [-1, 1]) {
      batch.add(pinMat, new BoxGeometry(d.pinW * MM, pinLen + 0.06, d.pinT * MM), xf(px, pinLen / 2, sz * pinZ));
    }
  }
  batch.build(group, 'relay');

  // Crisp silk-screened schematic and ratings on top face
  const top = new Mesh(new PlaneGeometry(w * 0.92, depth * 0.86), topMat);
  top.rotation.x = -Math.PI / 2;
  top.position.set(0, pinLen + h + 0.004, 0);
  group.add(top);

  const isMains = /12MB|DH12/i.test(spec.marking);
  const anchors: PartAnchor[] = [
    {
      id: 'coil',
      pos: new Vector3(-w * 0.38, pinLen * 0.45, pinZ + 0.04),
      short: 'Coil',
      label: `Relay coil pins (${spec.subMarking ?? '24V DC'})`,
      what: 'Electromagnet coil terminals that pull the internal contacts closed.',
    },
    {
      id: 'contacts',
      pos: new Vector3(w * 0.28, pinLen * 0.45, pinZ + 0.04),
      short: isMains ? 'Mains' : 'Contacts',
      label: isMains ? 'Mains switching contacts' : 'Speaker / signal switching contacts',
      what: isMains
        ? 'Switches live mains power to the main transformer. Unplug before testing.'
        : 'Sealed mechanical contacts. Oxidised speaker relay contacts cause intermittent or quiet audio channels.',
      danger: isMains,
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.w, height: d.pinLen + d.h, depth: d.d },
  };
}

/** HC-49/S low-profile metal-can quartz crystal (XL1..XL4, XL301). */
function buildCrystalHc49(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = OTHER_OUTLINES.crystalHc49;
  const fl = d.flangeL * MM;
  const fw = d.flangeW * MM;
  const fh = d.flangeH * MM;
  const cl = d.canL * MM;
  const cw = d.canW * MM;
  const ch = d.canH * MM;
  const pitch = d.pitch * MM;
  const legLen = d.legLen * MM;
  const leadR = (d.leadDia / 2) * MM;

  const group = new Group();
  group.name = 'crystal-hc49';

  const metalMat = nickelMetalMat(res, 0.2);
  const topMat = crystalTopMat(res, spec.marking);
  const sealMat = darkRubberMat(res);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Wider bottom weld flange (stadium shape)
  const flangeGeom = extrudeCenteredZ(stadiumShape(fl, fw), fh, 0.008, 18);
  batch.add(metalMat, flangeGeom, xf(0, legLen + fh / 2, 0, Math.PI / 2, 0, 0));

  // Main brushed stainless steel oval can
  const canGeom = extrudeCenteredZ(stadiumShape(cl, cw), ch, 0.025, 18);
  batch.add(metalMat, canGeom, xf(0, legLen + fh + ch / 2 - 0.01, 0, Math.PI / 2, 0, 0));

  // Hermetic black glass insulator beads around the two lead exits underneath
  for (const sx of [-1, 1]) {
    batch.add(sealMat, new CylinderGeometry(leadR * 2.5, leadR * 2.5, 0.03, 14), xf(sx * (pitch / 2), legLen - 0.01, 0));
    batch.add(leadMat, new CylinderGeometry(leadR, leadR, legLen, 10), xf(sx * (pitch / 2), legLen / 2, 0));
  }
  batch.build(group, 'crystal');

  // Stamped frequency label on flat top of can
  const top = new Mesh(new PlaneGeometry(cl * 0.76, cw * 0.72), topMat);
  top.rotation.x = -Math.PI / 2;
  top.position.set(0, legLen + fh + ch - 0.002, 0);
  group.add(top);

  const anchors: PartAnchor[] = [
    {
      id: 'can',
      pos: new Vector3(0, legLen + fh + ch + 0.05, -cw * 0.65),
      normal: new Vector3(0, 1, 0),
      short: spec.marking,
      label: `HC-49/S quartz crystal (${spec.marking})`,
      what: 'Hermetically sealed metal can holding a vibrating quartz slice. Non-polarised.',
    },
    {
      id: 'lead',
      pos: new Vector3(-pitch / 2, legLen * 0.42, 0),
      short: 'Lead',
      label: 'Crystal lead (4.88 mm pitch)',
      what: 'Two-pin non-polarised through-hole leads.',
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.flangeL, height: d.legLen + d.flangeH + d.canH, depth: d.flangeW },
  };
}

/** 3-pin dipped ceramic resonator (Murata CST 8 MHz / 20 MHz). */
function buildCeramicResonator(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = OTHER_OUTLINES.resonatorCeramic;
  const w = d.w * MM;
  const h = d.h * MM;
  const depth = d.d * MM;
  const pitch = d.pitch * MM;
  const legLen = d.legLen * MM;
  const leadR = (d.leadDia / 2) * MM;

  const group = new Group();
  group.name = 'resonator-ceramic';

  const coatMat = resinCoatMat(res, 0xc94a24, 0.24);
  const printMat = capPrintMat(res, '#c94a24', '#f4ede4', spec.marking.replace(/Hz$/i, ''), 'CST', 0.24);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  batch.add(coatMat, rbox(w, h, depth, depth * 0.42, 4), xf(0, legLen + h / 2, 0));

  for (const lx of [-pitch, 0, pitch]) {
    batch.add(coatMat, new CylinderGeometry(leadR * 2.1, leadR * 1.15, h * 0.22, 10), xf(lx, legLen + h * 0.02, 0));
    batch.add(leadMat, new CylinderGeometry(leadR, leadR, legLen + 0.04, 10), xf(lx, legLen / 2, 0));
  }
  batch.build(group, 'resonator');

  const face = new Mesh(new PlaneGeometry(w * 0.66, h * 0.56), printMat);
  face.position.set(0, legLen + h / 2, depth / 2 + 0.004);
  group.add(face);

  const anchors: PartAnchor[] = [
    { id: 'in', pos: new Vector3(-pitch, legLen * 0.68, 0.03), short: 'In', label: 'Oscillator pin 1', what: 'Outer pins are symmetric (either way round).' },
    { id: 'gnd', pos: new Vector3(0, legLen * 0.38, 0.03), short: 'GND', label: 'Center ground pin', what: 'Built-in load capacitors connect internally to this center ground leg.' },
    { id: 'out', pos: new Vector3(pitch, legLen * 0.12, 0.03), short: 'Out', label: 'Oscillator pin 3', what: 'Second oscillator pin (interchangeable with pin 1).' },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.w, height: d.legLen + d.h, depth: d.d },
  };
}

/** Single-turn square cermet trimmer potentiometer (VR301 B330 / B470 idling current preset). */
function buildTrimmerPot(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = OTHER_OUTLINES.trimmerPot;
  const w = d.w * MM;
  const h = d.h * MM;
  const depth = d.d * MM;
  const legLen = d.legLen * MM;
  const rotorR = (d.rotorDia / 2) * MM;

  const group = new Group();
  group.name = 'trimmer-pot';

  const blueBodyMat = resinCoatMat(res, 0x1b589a, 0.36);
  const whiteRotorMat = resinCoatMat(res, 0xeae8e0, 0.34);
  const slotDarkMat = epoxyBlackMat(res, 0.7);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Blue cermet housing
  batch.add(blueBodyMat, rbox(w, h, depth, 0.025, 2), xf(0, legLen + h / 2, 0));

  // White rotary adjustment rotor flush on top
  batch.add(whiteRotorMat, new CylinderGeometry(rotorR, rotorR, 0.04, 24), xf(0, legLen + h - 0.01, 0));

  // Cross-slot Phillips/screwdriver recess on rotor
  const slotL = rotorR * 1.4;
  const slotW = rotorR * 0.24;
  batch.add(slotDarkMat, new BoxGeometry(slotL, 0.02, slotW), xf(0, legLen + h + 0.008, 0));
  batch.add(slotDarkMat, new BoxGeometry(slotW, 0.02, slotL), xf(0, legLen + h + 0.008, 0));

  // 3 pins in triangular footprint: outer ends at (-px/2, -pz/2) and (+px/2, -pz/2), wiper at (0, +pz/2)
  const px = (d.pitchX / 2) * MM;
  const pz = (d.pitchZ / 2) * MM;
  const pinCoords: [number, number][] = [
    [-px, -pz],
    [0, pz],
    [px, -pz],
  ];
  for (const [x, z] of pinCoords) {
    batch.add(leadMat, new BoxGeometry(d.leadW * MM, legLen + 0.04, d.leadT * MM), xf(x, legLen / 2, z));
  }
  batch.build(group, 'trimmer');

  const anchors: PartAnchor[] = [
    {
      id: 'rotor',
      pos: new Vector3(0, legLen + h + 0.05, 0),
      normal: new Vector3(0, 1, 0),
      short: 'Adjust',
      label: `Screwdriver adjustment slot (${spec.marking})`,
      what: 'Turn very gently with an insulated trimmer tool while watching the millivoltmeter. Mark the starting angle first.',
    },
    { id: 'wiper', pos: new Vector3(0, legLen * 0.42, pz + 0.04), short: 'Wiper', label: 'Center wiper leg', what: 'Moving contact whose resistance to the outer legs changes as you turn the rotor.' },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.w, height: d.legLen + d.h, depth: d.d },
  };
}

/** 16 mm rotary panel potentiometer (Alps RK16 style, VR101 / VR801..VR803). */
function buildPotRotary(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = OTHER_OUTLINES.potRotary;
  const bw = d.bodyW * MM;
  const bh = d.bodyH * MM;
  const bd = d.bodyD * MM;
  const bushR = (d.bushDia / 2) * MM;
  const bushL = d.bushLen * MM;
  const shaftR = (d.shaftDia / 2) * MM;
  const shaftL = d.shaftLen * MM;
  const pinLen = d.pinLen * MM;
  const pitch = d.pitch * MM;
  const centerY = pinLen + bh / 2;

  const group = new Group();
  group.name = 'pot-rotary';

  const metalMat = brushedAlumMat(res);
  const greenBodyMat = resinCoatMat(res, 0x265b42, 0.44);
  const brassMat = res.mat(nickelMetalMat(res, 0.28).clone());
  brassMat.color.setHex(0xcab678);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Rear phenolic/green wafer + front metal mounting plate
  batch.add(greenBodyMat, rbox(bw, bh, bd * 0.72, 0.04, 2), xf(0, centerY, -bd * 0.14));
  batch.add(metalMat, rbox(bw * 1.02, bh * 1.02, bd * 0.28, 0.03, 2), xf(0, centerY, bd * 0.36));

  // Threaded bushing extending along +Z with visible thread grooves
  const zFace = bd * 0.5;
  batch.add(brassMat, new CylinderGeometry(bushR, bushR, bushL, 24), xf(0, centerY, zFace + bushL / 2, Math.PI / 2, 0, 0));
  for (let i = 1; i <= 5; i++) {
    const tz = zFace + (bushL * i) / 6;
    batch.add(brassMat, new CylinderGeometry(bushR * 1.05, bushR * 1.05, 0.045, 20), xf(0, centerY, tz, Math.PI / 2, 0, 0));
  }
  // Hex mounting nut on bushing
  batch.add(metalMat, new CylinderGeometry(bushR * 1.55, bushR * 1.55, 0.2, 6), xf(0, centerY, zFace + bushL * 0.38, Math.PI / 2, 0, 0));

  // Slotted/knurled aluminium shaft along +Z with split tip slot
  const shaftZ = zFace + bushL + shaftL / 2;
  batch.add(metalMat, new CylinderGeometry(shaftR, shaftR, shaftL, 24), xf(0, centerY, shaftZ, Math.PI / 2, 0, 0));
  const slotMat = epoxyBlackMat(res, 0.72);
  batch.add(slotMat, new BoxGeometry(shaftR * 2.02, shaftR * 0.28, shaftL * 0.42), xf(0, centerY, zFace + bushL + shaftL * 0.8));

  // 3 inline bottom PCB lugs
  for (const lx of [-pitch, 0, pitch]) {
    batch.add(leadMat, new BoxGeometry(d.pinW * MM, pinLen + 0.08, d.pinT * MM), xf(lx, pinLen / 2, -bd * 0.2));
  }
  batch.build(group, 'pot-rotary');

  const anchors: PartAnchor[] = [
    {
      id: 'shaft',
      pos: new Vector3(0, centerY + shaftR + 0.05, zFace + bushL + shaftL * 0.75),
      short: 'Shaft',
      label: `Control shaft (${spec.marking})`,
      what: 'Front-panel knob fits onto this 6 mm metal shaft.',
    },
    { id: 'pin-2', pos: new Vector3(0, pinLen * 0.4, -bd * 0.2), short: 'Wiper', label: 'Center wiper terminal', what: 'Variable output tap between the two outer track ends.' },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.bodyW, height: d.pinLen + d.bodyH, depth: d.bodyD + d.bushLen + d.shaftLen },
  };
}

/** Output-stage bare enamelled copper air-core helical coil (L301 0.95 uH, L304 1.5 uH). */
function buildCoilAir(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = OTHER_OUTLINES.coilAir;
  const coilR = ((d.outerDia - d.wireDia) / 2) * MM;
  const wireR = (d.wireDia / 2) * MM;
  const len = d.len * MM;
  const legDrop = d.legDrop * MM;
  const centerY = legDrop + coilR;

  const group = new Group();
  group.name = 'coil-air';

  const copperMat = enamelledCopperMat(res);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Continuous helical winding around the X axis (lean segment count keeps triangle budget tight)
  const pts: Vector3[] = [];
  const turns = d.turns;
  const steps = turns * 8;
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const x = -len / 2 + t * len;
    const angle = t * turns * Math.PI * 2;
    pts.push(new Vector3(x, centerY - Math.cos(angle) * coilR, Math.sin(angle) * coilR));
  }
  const curve = new CatmullRomCurve3(pts);
  batch.add(copperMat, new TubeGeometry(curve, steps, wireR, 8, false));

  // Two vertical tinned drop legs from start and end of helix
  batch.add(
    leadMat,
    bentWire([new Vector3(-len / 2, centerY - coilR, 0), new Vector3(-len / 2, legDrop * 0.5, 0), new Vector3(-len / 2, 0, 0)], wireR, 8, 8),
  );
  batch.add(
    leadMat,
    bentWire([new Vector3(len / 2, centerY - coilR, 0), new Vector3(len / 2, legDrop * 0.5, 0), new Vector3(len / 2, 0, 0)], wireR, 8, 8),
  );
  batch.build(group, 'coil-air');

  const anchors: PartAnchor[] = [
    {
      id: 'winding',
      pos: new Vector3(0, centerY + coilR + 0.05, 0),
      normal: new Vector3(0, 1, 0),
      short: spec.marking,
      label: `Air-core copper coil (${spec.marking})`,
      what: 'Heavy enamelled copper output-stage damping inductor. Non-polarised; never crush or short turns together.',
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.len + d.wireDia, height: d.legDrop + d.outerDia, depth: d.outerDia },
  };
}

/** Radial ferrite drum-core inductor (L1 15/68 uH, L401 220 uH). */
function buildCoilDrum(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = OTHER_OUTLINES.coilDrum;
  const r = (d.dia / 2) * MM;
  const h = d.h * MM;
  const flangeH = d.flangeH * MM;
  const pitch = d.pitch * MM;
  const legDrop = d.legDrop * MM;
  const leadR = (d.leadDia / 2) * MM;

  const group = new Group();
  group.name = 'coil-inductor';

  const ferriteMat = epoxyBlackMat(res, 0.74);
  const copperMat = enamelledCopperMat(res);
  const sleeveMat = darkRubberMat(res);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Bottom and top matte charcoal ferrite flanges
  batch.add(ferriteMat, new CylinderGeometry(r, r, flangeH, 28), xf(0, legDrop + flangeH / 2, 0));
  batch.add(ferriteMat, new CylinderGeometry(r, r, flangeH, 28), xf(0, legDrop + h - flangeH / 2, 0));

  // Visible stacked enamelled copper winding rings around the central drum
  const windH = h - flangeH * 2;
  const windR = r * 0.88;
  const rings = 9;
  const ringH = windH / rings;
  for (let i = 0; i < rings; i++) {
    const y = legDrop + flangeH + ringH * (i + 0.5);
    batch.add(copperMat, new CylinderGeometry(windR, windR * 0.96, ringH * 0.88, 24), xf(0, y, 0));
  }
  // Thin protective dark sleeve collar near base
  batch.add(sleeveMat, new CylinderGeometry(r * 0.92, r * 0.92, flangeH * 0.4, 24), xf(0, legDrop + flangeH, 0));

  for (const sx of [-1, 1]) {
    batch.add(leadMat, new CylinderGeometry(leadR, leadR, legDrop + 0.04, 10), xf(sx * (pitch / 2), legDrop / 2, 0));
  }
  batch.build(group, 'coil-drum');

  // Printed inductance marking on top ferrite flange
  const topPrintMat = capPrintMat(res, '#202227', '#dce2ec', spec.marking, undefined, 0.65);
  const topPrint = new Mesh(new PlaneGeometry(r * 1.4, r * 1.4), topPrintMat);
  topPrint.rotation.x = -Math.PI / 2;
  topPrint.position.set(0, legDrop + h + 0.004, 0);
  group.add(topPrint);

  const anchors: PartAnchor[] = [
    {
      id: 'core',
      pos: new Vector3(0, legDrop + h + 0.04, 0),
      normal: new Vector3(0, 1, 0),
      short: spec.marking,
      label: `Ferrite drum inductor (${spec.marking})`,
      what: 'Copper wire wound on a ferrite spool to filter high-frequency noise. Non-polarised.',
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.dia, height: d.legDrop + d.h, depth: d.dia },
  };
}

/** Radial PTC thermal posistor disc (TH601 PTH9M04 BE). */
function buildPosistor(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = OTHER_OUTLINES.posistorDisc;
  const r = (d.dia / 2) * MM;
  const thick = d.thick * MM;
  const pitch = d.pitch * MM;
  const legDrop = d.legDrop * MM;
  const leadR = (d.leadDia / 2) * MM;
  const centerY = legDrop + r * 0.92;

  const group = new Group();
  group.name = 'posistor-disc';

  const coatMat = resinCoatMat(res, 0x222c3c, 0.44);
  const printMat = capPrintMat(res, '#222c3c', '#dce4f0', spec.marking, spec.subMarking, 0.44);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  batch.add(coatMat, new SphereGeometry(r, 24, 16), xf(0, centerY, 0, 0, 0, 0, 1, 1, (thick / 2) / r));
  for (const sx of [-1, 1]) {
    batch.add(leadMat, new CylinderGeometry(leadR, leadR, legDrop + r * 0.3, 10), xf(sx * (pitch / 2), legDrop / 2, 0));
  }
  batch.build(group, 'posistor');

  const face = new Mesh(new CircleGeometry(r * 0.72, 24), printMat);
  face.position.set(0, centerY, thick * 0.49 + 0.005);
  group.add(face);

  const anchors: PartAnchor[] = [
    {
      id: 'ptc',
      pos: new Vector3(0, centerY + r + 0.04, 0),
      normal: new Vector3(0, 1, 0),
      short: '90°C PTC',
      label: 'Over-temperature posistor sensor',
      what: 'Mounted against the heatsink: its resistance jumps sharply at 90 degC to trip thermal protection.',
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.dia, height: d.legDrop + d.dia, depth: d.thick },
  };
}

/** Optional 1:1 scale reference coin (24.26 mm diameter x 1.75 mm thick). */
export function buildCoinReference(res: PartResources): Group {
  const r = (COIN_REF.diameter / 2) * MM;
  const t = COIN_REF.thickness * MM;
  const group = new Group();
  group.name = 'scale-coin-ref';

  const rimMat = brushedAlumMat(res);
  const faceMat = coinFaceMat(res);
  const batch = new PartBatcher();
  batch.add(rimMat, new CylinderGeometry(r, r, t, 40), xf(0, t / 2, 0));
  batch.build(group, 'coin-rim');

  const top = new Mesh(new CylinderGeometry(r * 0.96, r * 0.96, 0.005, 40), faceMat);
  top.position.set(0, t + 0.002, 0);
  group.add(top);

  return group;
}

export function buildOther(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  switch (spec.packageId) {
    case 'fuse-glass-5x20':
      return buildFuse5x20(spec, res);
    case 'relay-pcb':
      return buildRelayPcb(spec, res);
    case 'crystal-hc49':
      return buildCrystalHc49(spec, res);
    case 'resonator-ceramic':
      return buildCeramicResonator(spec, res);
    case 'trimmer-pot':
      return buildTrimmerPot(spec, res);
    case 'pot-rotary':
      return buildPotRotary(spec, res);
    case 'coil-air':
      return buildCoilAir(spec, res);
    case 'coil-inductor':
      return buildCoilDrum(spec, res);
    default:
      return buildPosistor(spec, res);
  }
}
