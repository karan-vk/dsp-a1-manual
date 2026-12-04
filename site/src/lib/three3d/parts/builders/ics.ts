/*
 * Integrated circuit (IC) package builders using InstancedMesh for multi-pin leads:
 * - DIP & Shrink-DIP (8, 14, 16, 20, 22, 28, 30, 64 pins) with semicircular pin-1 notch and index dot
 * - SIP (8, 9, 10 pins) with dot, top-left chamfer, or left-end notch per manual pdf p.53
 * - SOP / VSOP (8, 14, 16, 24, 28, 32 pins) with bevelled pin-1 edge and gull-wing leads
 * - QFP (44, 64, 80, 100 rectangular, 128 pins) with pin-1 chamfered corner and 4-sided gull-wing leads
 */
import { BoxGeometry, CylinderGeometry, Group, Matrix4, Mesh, PlaneGeometry, Shape, Vector3 } from 'three';
import {
  buildInstanced,
  dipSideLeg,
  extrudeCenteredZ,
  gullWingLead,
  PartBatcher,
  rbox,
  steppedPin,
  xf,
} from '../geom.ts';
import { epoxyBlackMat, PartResources, semiLegendMat, tinnedLeadMat } from '../materials.ts';
import { IC_OUTLINES, MM } from '../measurements.ts';
import type { ResolvedPackage } from '../types.ts';
import type { BuilderOutput, PartAnchor } from './common.ts';

/** DIP and Shrink-DIP builder (all leads instanced in 1 draw call). */
function buildDip(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const o = IC_OUTLINES.dip;
  const pins = Math.max(8, spec.pinCount ?? 16);
  const perSide = Math.floor(pins / 2);
  const shrink = Boolean(spec.shrinkPitch) || pins === 20 || pins === 28 || pins === 30 || pins >= 40;
  const pitchMm = shrink ? o.shrinkPitch : o.stdPitch;
  const bodyLenMm = (perSide - 1) * pitchMm + (shrink ? 3.2 : 4.0);
  const rowSpanMm = pins >= 60 ? o.sdip64RowSpan : pins >= 22 ? o.wideRowSpan : o.narrowRowSpan;
  const bodyWMm = pins >= 60 ? o.sdip64BodyW : pins >= 22 ? o.wideBodyW : o.narrowBodyW;

  const bl = bodyLenMm * MM;
  const bw = bodyWMm * MM;
  const bh = o.bodyH * MM;
  const pitch = pitchMm * MM;
  const rowHalf = (rowSpanMm / 2) * MM;
  const legLen = o.legLen * MM;
  const standoff = o.standoff * MM;
  const bodyBottomY = legLen + standoff;

  const group = new Group();
  group.name = 'ic-dip';

  const epoxyMat = epoxyBlackMat(res, 0.56);
  const topMat = semiLegendMat(res, { line1: spec.marking, pin1Dot: true, aspect: 'wide' });
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Epoxy body with authentic semicircular pin-1 notch carved into the left (-X) end
  const notchR = Math.min(bw * 0.19, 0.14);
  const s = new Shape();
  const hl = bl / 2;
  const hw = bw / 2;
  s.moveTo(-hl, -hw);
  s.lineTo(hl, -hw);
  s.lineTo(hl, hw);
  s.lineTo(-hl, hw);
  s.lineTo(-hl, notchR);
  s.absarc(-hl, 0, notchR, Math.PI / 2, -Math.PI / 2, true);
  s.lineTo(-hl, -hw);
  s.closePath();

  // Extrude vertically (shape XY -> world XZ after rotateX(PI/2))
  batch.add(epoxyMat, extrudeCenteredZ(s, bh, 0.025, 16), xf(0, bodyBottomY + bh / 2, 0, Math.PI / 2, 0, 0));
  batch.build(group, 'dip-body');

  // Top marking face (pin 1 dot at bottom-left = -X, +Z)
  const topW = bl - notchR * 2.2;
  const top = new Mesh(new PlaneGeometry(topW, bw * 0.84), topMat);
  top.rotation.x = -Math.PI / 2;
  top.position.set(notchR * 0.5, bodyBottomY + bh + 0.004, 0);
  group.add(top);

  // Instanced stepped DIP legs exiting horizontally from body walls then bending 90 deg down
  const shoulderW = (shrink ? 1.0 : 1.45) * MM;
  const pinW = (shrink ? 0.45 : 0.5) * MM;
  const pinT = 0.28 * MM;
  const reachZ = Math.max(0.03, rowHalf - bw / 2);
  const legExitY = bodyBottomY + bh * 0.45;
  const legGeom = dipSideLeg(reachZ, shoulderW, standoff + bh * 0.48, pinW, legExitY, pinT);
  const matrices: Matrix4[] = [];
  const startX = -((perSide - 1) / 2) * pitch;
  for (let i = 0; i < perSide; i++) {
    const x = startX + i * pitch;
    // Near row (+Z): pin 1 at left (-X)
    matrices.push(xf(x, legExitY, bw / 2 - 0.01));
    // Far row (-Z): pin N at left (-X), rotated 180 deg around Y
    matrices.push(xf(x, legExitY, -(bw / 2 - 0.01), 0, Math.PI, 0));
  }
  group.add(buildInstanced(legGeom, leadMat, matrices, 'dip-leads'));

  // Subtle horizontal bridge connecting body side to each row's shoulder plane
  const anchors: PartAnchor[] = [
    {
      id: 'pin-1',
      pos: new Vector3(startX, legLen * 0.45, rowHalf + 0.04),
      short: 'Pin 1',
      label: 'Pin 1 (beside the notch and dot)',
      what: `Count anticlockwise seen from above: 1 to ${perSide} left-to-right along the front row, then ${perSide + 1} to ${pins} right-to-left along the back row.`,
    },
    {
      id: 'notch',
      pos: new Vector3(-hl - 0.06, bodyBottomY + bh + 0.07, 0.04),
      normal: new Vector3(0, 1, 0),
      short: 'Notch',
      label: 'Pin-1 orientation notch',
      what: 'Match this semicircular notch to the U-shaped mark printed on the circuit board.',
    },
    {
      id: 'pin-last',
      pos: new Vector3(startX + pitch * 1.4, legLen * 0.45, -rowHalf - 0.1),
      short: `Pin ${pins}`,
      label: `Pin ${pins} (opposite pin 1)`,
      what: `Last pin of the ${pins}-pin DIP, directly across the notch from pin 1.`,
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: bodyLenMm, height: o.legLen + o.standoff + o.bodyH, depth: rowSpanMm + 0.6 },
  };
}

/** SIP (Single In-Line Package, 8/9/10 pins) matching manual pdf p.53 ic-05..ic-07. */
function buildSip(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const o = IC_OUTLINES.sip;
  const pins = Math.max(6, spec.pinCount ?? 8);
  const slim = pins === 9;
  const pitchMm = o.pitch;
  const bodyLenMm = (pins - 1) * pitchMm + 3.2;
  const bodyHMm = slim ? o.slimBodyH : o.bodyH;
  const bodyDMm = slim ? o.slimBodyD : o.bodyD;

  const bl = bodyLenMm * MM;
  const bh = bodyHMm * MM;
  const bd = bodyDMm * MM;
  const pitch = pitchMm * MM;
  const legLen = o.legLen * MM;
  const indexStyle = spec.sipIndexStyle ?? (pins === 9 ? 'chamfer' : pins === 10 ? 'notch' : 'dot');

  const group = new Group();
  group.name = 'ic-sip';

  const epoxyMat = epoxyBlackMat(res, 0.54);
  const faceMat = semiLegendMat(res, {
    line1: spec.marking,
    pin1Dot: indexStyle === 'dot',
    aspect: 'wide',
  });
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  const s = new Shape();
  const hl = bl / 2;
  s.moveTo(-hl, 0);
  s.lineTo(hl, 0);
  s.lineTo(hl, bh);
  if (indexStyle === 'chamfer') {
    const ch = bh * 0.28;
    s.lineTo(-hl + ch, bh);
    s.lineTo(-hl, bh - ch);
  } else if (indexStyle === 'notch') {
    const nr = bh * 0.16;
    s.lineTo(-hl, bh);
    s.lineTo(-hl, bh * 0.5 + nr);
    s.absarc(-hl, bh * 0.5, nr, Math.PI / 2, -Math.PI / 2, true);
  } else {
    s.lineTo(-hl, bh);
  }
  s.closePath();

  batch.add(epoxyMat, extrudeCenteredZ(s, bd, 0.015, 14), xf(0, legLen, 0));
  batch.build(group, 'sip-body');

  const face = new Mesh(new PlaneGeometry(bl * 0.86, bh * 0.78), faceMat);
  face.position.set(0, legLen + bh / 2, bd / 2 + 0.004);
  group.add(face);

  // Instanced inline stepped pins
  const legGeom = steppedPin(1.0 * MM, 1.2 * MM, 0.5 * MM, legLen + 0.04, 0.3 * MM);
  const startX = -((pins - 1) / 2) * pitch;
  const matrices: Matrix4[] = [];
  for (let i = 0; i < pins; i++) {
    matrices.push(xf(startX + i * pitch, legLen + 0.03, 0));
  }
  group.add(buildInstanced(legGeom, leadMat, matrices, 'sip-leads'));

  const cueText =
    indexStyle === 'chamfer' ? 'chamfered top-left corner'
      : indexStyle === 'notch' ? 'left-end semicircular notch'
        : 'round index dot at left';

  const anchors: PartAnchor[] = [
    {
      id: 'pin-1',
      pos: new Vector3(startX, legLen * 0.42, 0.04),
      short: 'Pin 1',
      label: `Pin 1 (marked by ${cueText})`,
      what: `Looking at the marked front face with leads down, pins run 1 to ${pins} from left to right.`,
    },
    {
      id: 'pin-last',
      pos: new Vector3(-startX, legLen * 0.42, 0.04),
      short: `Pin ${pins}`,
      label: `Pin ${pins}`,
      what: `Right-most lead of the ${pins}-pin single in-line package.`,
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: bodyLenMm, height: o.legLen + bodyHMm, depth: bodyDMm },
  };
}

/** SOP / VSOP surface-mount IC with bevelled pin-1 chamfer edge and instanced gull-wing leads. */
function buildSop(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const o = IC_OUTLINES.sop;
  const pins = Math.max(8, spec.pinCount ?? 16);
  const perSide = Math.floor(pins / 2);
  const vsop = Boolean(spec.shrinkPitch) || pins === 24;
  const pitchMm = vsop ? o.vsopPitch : o.stdPitch;
  const bodyLenMm = (perSide - 1) * pitchMm + (vsop ? 1.6 : 2.2);
  const bodyWMm = pins >= 32 ? o.soic32BodyW : pins >= 20 ? o.wideBodyW : o.narrowBodyW;

  const bl = bodyLenMm * MM;
  const bw = bodyWMm * MM;
  const bh = o.bodyH * MM;
  const pitch = pitchMm * MM;
  const standoff = o.standoff * MM;
  const footLen = o.footLen * MM;

  const group = new Group();
  group.name = 'ic-sop';

  const epoxyMat = epoxyBlackMat(res, 0.52);
  const topMat = semiLegendMat(res, { line1: spec.marking, pin1Dot: true, aspect: 'wide' });
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Extrude cross-section along X so the pin-1 edge (+Z) carries the authentic JEDEC 45-deg chamfer
  const cross = new Shape();
  const hw = bw / 2;
  const cham = bh * 0.28;
  cross.moveTo(-hw, 0);
  cross.lineTo(hw, 0);
  cross.lineTo(hw, bh - cham);
  cross.lineTo(hw - cham, bh); // bevelled pin-1 side (+Z)
  cross.lineTo(-hw, bh);
  cross.closePath();

  const body = extrudeCenteredZ(cross, bl, 0.008, 6);
  // Rotate so shape +X -> +Z, shape +Y -> +Y, extrude Z -> X
  batch.add(epoxyMat, body, xf(0, standoff, 0, 0, -Math.PI / 2, 0));
  batch.build(group, 'sop-body');

  const top = new Mesh(new PlaneGeometry(bl * 0.9, (bw - cham) * 0.86), topMat);
  top.rotation.x = -Math.PI / 2;
  top.position.set(0, standoff + bh + 0.003, -cham * 0.35);
  group.add(top);

  // Instanced gull-wing leads (1 draw call!)
  const leadW = (vsop ? 0.28 : 0.42) * MM;
  const leadT = 0.18 * MM;
  const leadGeom = gullWingLead(leadW, leadT, standoff + bh * 0.46, footLen);
  const startX = -((perSide - 1) / 2) * pitch;
  const matrices: Matrix4[] = [];
  for (let i = 0; i < perSide; i++) {
    const x = startX + i * pitch;
    matrices.push(xf(x, 0, bw / 2));
    matrices.push(xf(x, 0, -bw / 2, 0, Math.PI, 0));
  }
  group.add(buildInstanced(leadGeom, leadMat, matrices, 'sop-leads'));

  const anchors: PartAnchor[] = [
    {
      id: 'pin-1',
      pos: new Vector3(startX, 0.02, bw / 2 + footLen),
      short: 'Pin 1',
      label: 'Pin 1 (bevelled edge and dot)',
      what: `Surface-mount ${pins}-pin ${vsop ? 'VSOP' : 'SOP'}. Pins run 1 to ${perSide} left to right along this bevelled edge, then ${perSide + 1} to ${pins} back along the opposite edge.`,
    },
    {
      id: 'pin-last',
      pos: new Vector3(startX, 0.02, -(bw / 2 + footLen)),
      short: `Pin ${pins}`,
      label: `Pin ${pins}`,
      what: `Last pin, directly opposite pin 1.`,
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: bodyLenMm, height: o.bodyH + o.standoff, depth: bodyWMm + o.footLen * 2 },
  };
}

/** QFP (Quad Flat Package, 44..128 pins, square or rectangular 30x20) with instanced 4-sided gull-wing leads. */
function buildQfp(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const pins = Math.max(44, spec.pinCount ?? 80);
  const d = IC_OUTLINES.qfp.byPins(pins, spec.qfpSides);
  const bw = d.bw * MM;
  const bd = d.bd * MM;
  const bh = d.bh * MM;
  const pitch = d.pitch * MM;
  const footLen = d.footLen * MM;
  const standoff = 0.015;

  const group = new Group();
  group.name = 'ic-qfp';

  const epoxyMat = epoxyBlackMat(res, 0.54);
  const topMat = semiLegendMat(res, { line1: spec.marking, line2: `QFP-${pins}`, pin1Dot: true, aspect: 'square' });
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Chamfered QFP body with a wider bevel at the pin-1 corner (-X, +Z)
  const hw = bw / 2;
  const hd = bd / 2;
  const cStd = 0.08;
  const cPin1 = 0.16;
  const s = new Shape();
  s.moveTo(-hw + cStd, -hd);
  s.lineTo(hw - cStd, -hd);
  s.lineTo(hw, -hd + cStd);
  s.lineTo(hw, hd - cStd);
  s.lineTo(hw - cStd, hd);
  s.lineTo(-hw + cPin1, hd);
  s.lineTo(-hw, hd - cPin1); // wider chamfer at pin-1 corner
  s.lineTo(-hw, -hd + cStd);
  s.closePath();

  batch.add(epoxyMat, extrudeCenteredZ(s, bh, 0.02, 4), xf(0, standoff + bh / 2, 0, Math.PI / 2, 0, 0));

  // Recessed molded pin-1 dimple at (-hw + 0.22, +hd - 0.22) + subtle mold ejector circles (as drawn in manual pdf p.53)
  const dimple = new CylinderGeometry(0.065, 0.045, 0.02, 16);
  const dimpleMat = res.mat(epoxyBlackMat(res, 0.72).clone());
  dimpleMat.color.setHex(0x111317);
  batch.add(dimpleMat, dimple, xf(-hw + 0.22, standoff + bh + 0.002, hd - 0.22));
  const ejectorMat = res.mat(epoxyBlackMat(res, 0.62).clone());
  ejectorMat.color.setHex(0x191b20);
  for (const sx of [-1, 1]) {
    batch.add(ejectorMat, new CylinderGeometry(0.09, 0.09, 0.01, 18), xf(sx * bw * 0.34, standoff + bh + 0.001, 0));
  }
  batch.build(group, 'qfp-body');

  const top = new Mesh(new PlaneGeometry(bw * 0.84, bd * 0.84), topMat);
  top.rotation.x = -Math.PI / 2;
  top.position.set(0, standoff + bh + 0.004, 0);
  group.add(top);

  // Instanced gull-wing leads on all 4 sides in a single InstancedMesh!
  const leadW = Math.min(d.pitch * 0.44, 0.34) * MM;
  const leadT = 0.15 * MM;
  const leadGeom = gullWingLead(leadW, leadT, standoff + bh * 0.48, footLen);
  const matrices: Matrix4[] = [];

  // South (+Z) and North (-Z) edges: nx pins each
  const startX = -((d.nx - 1) / 2) * pitch;
  for (let i = 0; i < d.nx; i++) {
    const x = startX + i * pitch;
    matrices.push(xf(x, 0, hd));
    matrices.push(xf(x, 0, -hd, 0, Math.PI, 0));
  }
  // East (+X) and West (-X) edges: nz pins each
  const startZ = -((d.nz - 1) / 2) * pitch;
  for (let i = 0; i < d.nz; i++) {
    const z = startZ + i * pitch;
    matrices.push(xf(hw, 0, z, 0, Math.PI / 2, 0));
    matrices.push(xf(-hw, 0, z, 0, -Math.PI / 2, 0));
  }
  group.add(buildInstanced(leadGeom, leadMat, matrices, 'qfp-leads'));

  // Suppress unused import warnings
  void BoxGeometry;
  void rbox;

  const anchors: PartAnchor[] = [
    {
      id: 'pin-1',
      pos: new Vector3(startX, 0.03, hd + footLen),
      short: 'Pin 1',
      label: 'Pin 1 (chamfered corner and dimple)',
      what: `Fine-pitch (${d.pitch} mm) ${pins}-pin QFP. Pin 1 starts at the chamfered corner dot and counts anticlockwise around all four sides.`,
    },
    {
      id: 'corner-dot',
      pos: new Vector3(-hw + 0.22, standoff + bh + 0.04, hd - 0.22),
      normal: new Vector3(0, 1, 0),
      short: 'Index',
      label: 'Pin-1 corner index mark',
      what: 'Line up this recessed dot and chamfered corner with the arrow on the board silkscreen.',
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: {
      width: d.bw + d.footLen * 2,
      height: d.bh + 0.15,
      depth: d.bd + d.footLen * 2,
    },
  };
}

export function buildIc(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  switch (spec.packageId) {
    case 'ic-sip':
      return buildSip(spec, res);
    case 'ic-sop':
      return buildSop(spec, res);
    case 'ic-qfp':
      return buildQfp(spec, res);
    default:
      return buildDip(spec, res);
  }
}
