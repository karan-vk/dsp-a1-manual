/*
 * Transistor, voltage-regulator, diode, and bridge-rectifier package builders:
 * - TO-92, TO-92MOD, SOT-23, SC-71/NMP, TO-126, TO-220, TO-220F, TO-220F-4, TO-3P, TO-3P(L), MT-200
 * - DO-35 glass diode, DO-41 moulded diode, SOD-323 SMD diode
 * - DIP-4 bridge rectifier (S1NB20) and SIP-4 inline power bridge rectifier (D3SBA20 / D15XB20)
 */
import {
  BoxGeometry,
  CylinderGeometry,
  Group,
  Mesh,
  PlaneGeometry,
  Shape,
  Vector3,
} from 'three';
import {
  addCircleHole,
  axialLead,
  extrudeCenteredZ,
  gullWingLead,
  latheY,
  PartBatcher,
  rbox,
  steppedPin,
  xf,
} from '../geom.ts';
import {
  amberGlassMat,
  diodeBandMat,
  enamelledCopperMat,
  epoxyBlackMat,
  nickelMetalMat,
  PartResources,
  semiLegendMat,
  tinnedLeadMat,
} from '../materials.ts';
import { DIODE_OUTLINES, MM, SEMI_OUTLINES } from '../measurements.ts';
import { LEADS_BCE, LEADS_ECB, LEADS_SOT23_BEC } from '../semisDb.ts';
import type { LeadLabel, ResolvedPackage } from '../types.ts';
import type { BuilderOutput, PartAnchor } from './common.ts';

/**
 * Build anchors for N inline leads from left (-X) to right (+X).
 * Staggers anchor height along the legs so 3-lead and 4-lead chips (e.g. PQ05RF1, TO-92, SIP-4)
 * sit in separate horizontal bands and never overlap in <HotspotLayer />.
 */
function inlineLeadAnchors(
  leads: readonly LeadLabel[],
  xs: readonly number[],
  legLen: number,
  faceDesc: string,
): PartAnchor[] {
  const n = leads.length;
  const fracs =
    n === 4 ? [0.78, 0.54, 0.30, 0.08]
      : n === 3 ? [0.68, 0.38, 0.12]
        : n === 2 ? [0.58, 0.24]
          : [0.45];
  const posWords =
    n === 4 ? ['Left-most lead', '2nd lead from left', '3rd lead from left', 'Right-most lead']
      : n === 3 ? ['Left lead', 'Centre lead', 'Right lead']
        : n === 2 ? ['Left lead', 'Right lead']
          : ['Lead'];
  return leads.map((lead, i) => {
    const y = legLen * (fracs[i] ?? 0.42);
    const hasView = /face|view|left|right|centre|center/i.test(lead.label);
    const hasWhatView = /face|view|leads down/i.test(lead.what);
    return {
      id: `lead-${i + 1}`,
      pos: new Vector3(xs[i] ?? 0, y, 0.04),
      short: lead.short,
      label: hasView ? lead.label : `${posWords[i] ?? `Lead ${i + 1}`}: ${lead.label} (${faceDesc})`,
      what: hasWhatView ? lead.what : `${lead.what} (${faceDesc}.)`,
      danger: lead.danger,
    };
  });
}

/** TO-92 and TO-92MOD D-shaped plastic body (flat marked face on +Z, rounded back on -Z). */
function buildTo92(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const isMod = spec.packageId === 'semi-to92-mod';
  const d = isMod ? SEMI_OUTLINES.to92Mod : SEMI_OUTLINES.to92;
  const w = d.w * MM;
  const h = d.h * MM;
  const depth = d.d * MM;
  const pitch = d.pitch * MM;
  const legLen = d.legLen * MM;
  const r = w / 2;
  // Flat front face at z = +flatZ, rounded back reaches z = -r
  const flatZ = depth - r;

  // 2D D-shape in XY plane, then rotated around X so extrusion runs vertically along Y
  const s = new Shape();
  const halfChord = Math.sqrt(Math.max(0.0001, r * r - flatZ * flatZ));
  const startAngle = Math.atan2(flatZ, halfChord);
  const endAngle = Math.PI - startAngle;
  // Arc across the back (y < 0 in 2D shape -> maps to -Z after rotateX(PI/2))
  s.moveTo(-halfChord, flatZ);
  s.lineTo(halfChord, flatZ);
  s.absarc(0, 0, r, startAngle, -Math.PI - startAngle, true);
  s.closePath();
  void endAngle;

  const group = new Group();
  group.name = spec.packageId;

  const epoxyMat = epoxyBlackMat(res, 0.52);
  const faceMat = semiLegendMat(res, { line1: spec.marking, line2: isMod ? 'TO-92MOD' : undefined, aspect: 'tall' });
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  const body = extrudeCenteredZ(s, h, 0.015, 22);
  // Local shape +Y -> +Z after rotateX(+PI/2); local Z (height) -> -Y, so rotateX(PI/2) puts flat face at +Z!
  batch.add(epoxyMat, body, xf(0, legLen + h / 2, 0, Math.PI / 2, 0, 0));

  const xs = [-pitch, 0, pitch];
  for (const lx of xs) {
    batch.add(leadMat, new BoxGeometry(d.leadW * MM, legLen + 0.04, d.leadT * MM), xf(lx, legLen / 2, flatZ * 0.15));
  }
  batch.build(group, 'to92');

  // Front flat marking face (placed cleanly outside the 0.015 extrude bevel on the flat face!)
  const face = new Mesh(new PlaneGeometry(halfChord * 1.85, h * 0.82), faceMat);
  face.position.set(0, legLen + h / 2, flatZ + 0.02);
  group.add(face);

  const leads = spec.leads ?? LEADS_ECB;
  const anchors: PartAnchor[] = [
    ...inlineLeadAnchors(leads, xs, legLen, 'flat marked face toward you, leads down'),
    {
      id: 'flat-face',
      pos: new Vector3(0, legLen + h + 0.04, flatZ * 0.6),
      normal: new Vector3(0, 0.5, 0.86),
      short: 'Flat face',
      label: `Flat marked face (${spec.marking})`,
      what: `Read the lead order (${leads.map((l) => l.short).join(', ')}) from left to right looking at this flat face with the legs pointing down.${spec.caution ? ` Note: ${spec.caution}` : ''}`,
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.w, height: d.legLen + d.h, depth: d.d },
  };
}

/** SOT-23 / SC-59 3-lead surface-mount transistor (2 leads near +Z, 1 lead far -Z). */
function buildSot23(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = SEMI_OUTLINES.sot23;
  const w = d.w * MM;
  const depth = d.d * MM;
  const h = d.h * MM;
  const pitch = d.pitch * MM;
  const reach = ((d.spanD - d.d) / 2) * MM;
  const standoff = 0.01;

  const group = new Group();
  group.name = 'semi-sot23';

  const epoxyMat = epoxyBlackMat(res, 0.5);
  const topMat = semiLegendMat(res, { line1: spec.marking.slice(0, 6), aspect: 'wide' });
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  batch.add(epoxyMat, rbox(w, h, depth, 0.012, 2), xf(0, standoff + h / 2, 0));

  const leadGeom = gullWingLead(d.leadW * MM, d.leadT * MM, standoff + h * 0.42, reach);
  // Near side (+Z): left = pin 1 (B), right = pin 2 (E)
  batch.add(leadMat, leadGeom.clone(), xf(-pitch / 2, 0, depth / 2));
  batch.add(leadMat, leadGeom.clone(), xf(pitch / 2, 0, depth / 2));
  // Far side (-Z): center = pin 3 (C)
  batch.add(leadMat, leadGeom, xf(0, 0, -depth / 2, 0, Math.PI, 0));
  batch.build(group, 'sot23');

  const top = new Mesh(new PlaneGeometry(w * 0.86, depth * 0.8), topMat);
  top.rotation.x = -Math.PI / 2;
  top.position.set(0, standoff + h + 0.003, 0);
  group.add(top);

  const leads = spec.leads ?? LEADS_SOT23_BEC;
  const anchors: PartAnchor[] = [
    { id: 'lead-1', pos: new Vector3(-pitch / 2, 0.02, depth / 2 + reach), short: leads[0]!.short, label: leads[0]!.label, what: leads[0]!.what },
    { id: 'lead-2', pos: new Vector3(pitch / 2, 0.02, depth / 2 + reach), short: leads[1]!.short, label: leads[1]!.label, what: leads[1]!.what },
    { id: 'lead-3', pos: new Vector3(0, 0.02, -(depth / 2 + reach)), short: leads[2]!.short, label: leads[2]!.label, what: leads[2]!.what },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.w, height: d.h + 0.1, depth: d.spanD },
  };
}

/** Sanyo NMP / SC-71 flat moulded power transistor with stepped top edge, no mounting hole. */
function buildSc71(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = SEMI_OUTLINES.sc71;
  const w = d.w * MM;
  const h = d.h * MM;
  const depth = d.d * MM;
  const stepH = d.stepH * MM;
  const stepW = d.stepW * MM;
  const pitch = d.pitch * MM;
  const legLen = d.legLen * MM;

  const s = new Shape();
  const hw = w / 2;
  const sw = stepW / 2;
  s.moveTo(-hw, 0);
  s.lineTo(hw, 0);
  s.lineTo(hw, h - stepH);
  s.lineTo(sw, h - stepH);
  s.lineTo(sw, h);
  s.lineTo(-sw, h);
  s.lineTo(-sw, h - stepH);
  s.lineTo(-hw, h - stepH);
  s.closePath();

  const group = new Group();
  group.name = 'semi-sc71';

  const epoxyMat = epoxyBlackMat(res);
  const faceMat = semiLegendMat(res, { line1: spec.marking, aspect: 'tall' });
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  batch.add(epoxyMat, extrudeCenteredZ(s, depth, 0.015, 8), xf(0, legLen, 0));

  const xs = [-pitch, 0, pitch];
  for (const lx of xs) {
    batch.add(leadMat, new BoxGeometry(d.leadW * MM, legLen + 0.04, d.leadT * MM), xf(lx, legLen / 2, 0));
  }
  batch.build(group, 'sc71');

  const face = new Mesh(new PlaneGeometry(w * 0.86, (h - stepH) * 0.86), faceMat);
  face.position.set(0, legLen + (h - stepH) / 2, depth / 2 + 0.004);
  group.add(face);

  const leads = spec.leads ?? LEADS_ECB;
  return {
    group,
    anchors: inlineLeadAnchors(leads, xs, legLen, 'marked front face toward you, leads down'),
    dimensionsMm: { width: d.w, height: d.legLen + d.h, depth: d.d },
  };
}

/** JEDEC TO-126 / SOT-32 flat moulded transistor or regulator with central mounting hole. */
function buildTo126(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = SEMI_OUTLINES.to126;
  const w = d.w * MM;
  const h = d.h * MM;
  const depth = d.d * MM;
  const pitch = d.pitch * MM;
  const legLen = d.legLen * MM;
  const holeR = (d.holeDia / 2) * MM;
  const holeY = h - d.holeFromTop * MM;

  const s = new Shape();
  s.moveTo(-w / 2, 0);
  s.lineTo(w / 2, 0);
  s.lineTo(w / 2, h);
  s.lineTo(-w / 2, h);
  s.closePath();
  addCircleHole(s, 0, holeY, holeR);

  const group = new Group();
  group.name = 'semi-to126';

  const epoxyMat = epoxyBlackMat(res);
  const faceMat = semiLegendMat(res, { line1: spec.marking, aspect: 'tall' });
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  batch.add(epoxyMat, extrudeCenteredZ(s, depth, 0.015, 20), xf(0, legLen, 0));
  const xs = [-pitch, 0, pitch];
  for (const lx of xs) {
    batch.add(leadMat, new BoxGeometry(d.leadW * MM, legLen + 0.04, d.leadT * MM), xf(lx, legLen / 2, 0));
  }
  batch.build(group, 'to126');

  // Marking on lower half below the mounting hole
  const markH = holeY - holeR - 0.05;
  const face = new Mesh(new PlaneGeometry(w * 0.86, Math.max(0.2, markH)), faceMat);
  face.position.set(0, legLen + markH / 2 + 0.03, depth / 2 + 0.004);
  group.add(face);

  const leads = spec.leads ?? LEADS_ECB;
  return {
    group,
    anchors: inlineLeadAnchors(leads, xs, legLen, 'marked front face toward you, leads down'),
    dimensionsMm: { width: d.w, height: d.legLen + d.h, depth: d.d },
  };
}

/** TO-220 (metal tab), TO-220F / TO-220NIS (fully moulded 3-lead), and PQ05RF1 (4-lead). */
function buildTo220(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const is4 = spec.packageId === 'semi-to220f-4';
  const exposedTab = spec.packageId === 'semi-to220' || Boolean(spec.exposedTab);
  const d = is4 ? SEMI_OUTLINES.to220f4 : SEMI_OUTLINES.to220;
  const w = d.w * MM;
  const bodyH = d.bodyH * MM;
  const tabH = d.tabH * MM;
  const depth = d.d * MM;
  const pitch = d.pitch * MM;
  const legLen = d.legLen * MM;
  const holeR = (d.holeDia / 2) * MM;
  const holeY = bodyH + tabH - d.holeFromTop * MM;

  const group = new Group();
  group.name = spec.packageId;

  const epoxyMat = epoxyBlackMat(res, 0.54);
  const tabMetalMat = nickelMetalMat(res, 0.24);
  const faceMat = semiLegendMat(res, { line1: spec.marking, line2: spec.subMarking, aspect: 'tall' });
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Lower thick moulded body
  batch.add(epoxyMat, rbox(w, bodyH, depth, 0.02, 2), xf(0, legLen + bodyH / 2, 0));

  // Upper mounting tab (metal for TO-220, full-mould resin for TO-220F/NIS)
  const tabShape = new Shape();
  const hw = w / 2;
  const notch = exposedTab ? 0.06 : 0;
  tabShape.moveTo(-hw, 0);
  tabShape.lineTo(hw, 0);
  if (notch > 0) {
    tabShape.lineTo(hw, tabH * 0.48);
    tabShape.lineTo(hw - notch, tabH * 0.55);
    tabShape.lineTo(hw - notch, tabH * 0.72);
    tabShape.lineTo(hw, tabH * 0.79);
  }
  tabShape.lineTo(hw, tabH);
  tabShape.lineTo(-hw, tabH);
  if (notch > 0) {
    tabShape.lineTo(-hw, tabH * 0.79);
    tabShape.lineTo(-hw + notch, tabH * 0.72);
    tabShape.lineTo(-hw + notch, tabH * 0.55);
    tabShape.lineTo(-hw, tabH * 0.48);
  }
  tabShape.closePath();
  addCircleHole(tabShape, 0, holeY - bodyH, holeR);

  const tabDepth = exposedTab ? SEMI_OUTLINES.to220.tabT * MM : depth * 0.62;
  const tabZ = -depth / 2 + tabDepth / 2;
  batch.add(exposedTab ? tabMetalMat : epoxyMat, extrudeCenteredZ(tabShape, tabDepth, exposedTab ? 0.005 : 0.015, 22), xf(0, legLen + bodyH, tabZ));

  // Metal backplate behind lower body when exposed metal tab
  if (exposedTab) {
    const backPlate = new BoxGeometry(w * 0.99, bodyH, tabDepth * 0.55);
    batch.add(tabMetalMat, backPlate, xf(0, legLen + bodyH / 2, -depth / 2 + tabDepth * 0.25));
  }

  // Stepped leads (3 or 4)
  const xs = is4
    ? [-1.5 * pitch, -0.5 * pitch, 0.5 * pitch, 1.5 * pitch]
    : [-pitch, 0, pitch];
  const shoulderW = is4 ? d.leadW * 1.3 * MM : SEMI_OUTLINES.to220.shoulderW * MM;
  const shoulderH = is4 ? 0.26 : SEMI_OUTLINES.to220.shoulderH * MM;
  for (const lx of xs) {
    batch.add(leadMat, steppedPin(shoulderW, shoulderH, d.leadW * MM, legLen, d.leadT * MM), xf(lx, legLen + 0.03, 0.02));
  }
  batch.build(group, 'to220');

  // Front epoxy marking
  const face = new Mesh(new PlaneGeometry(w * 0.88, bodyH * 0.82), faceMat);
  face.position.set(0, legLen + bodyH / 2, depth / 2 + 0.004);
  group.add(face);

  const leads = spec.leads ?? LEADS_BCE;
  const anchors: PartAnchor[] = [
    ...inlineLeadAnchors(leads, xs, legLen, 'marked front face toward you, leads down'),
    {
      id: 'tab',
      pos: new Vector3(0, legLen + holeY, tabZ + tabDepth / 2 + 0.04),
      short: exposedTab ? 'Metal tab (C)' : 'Insulated tab',
      label: exposedTab ? 'Metal mounting tab (connected to Collector)' : 'Fully insulated moulded tab',
      what: exposedTab
        ? 'Bare metal tab is electrically live (Collector). Requires an insulating washer and bush on the heatsink.'
        : 'Resin-encapsulated TO-220F/NIS tab is electrically isolated from the heatsink (still use thermal paste).',
      danger: exposedTab,
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.w, height: d.legLen + (d.bodyH + d.tabH), depth: d.d },
  };
}

/** TO-3P (MT-100), TO-3P(L) (2SC5200/2SA1943 with side clamp notches), and MT-200 (wide dual-hole Sanken). */
function buildLargePowerTransistor(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const kind = spec.packageId;
  const group = new Group();
  group.name = kind;

  const epoxyMat = epoxyBlackMat(res, 0.56);
  const backMetalMat = nickelMetalMat(res, 0.26);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  let wMm = 15.6;
  let hMm = 20.0;
  let dMm = 4.8;
  let pitchMm = 5.45;
  let legMm = 17.0;
  let leadWMm = 1.0;
  let shoulderWMm = 2.0;
  let shoulderHMm = 3.5;
  let leadTMm = 0.6;
  let markCenterY = 0;
  let markW = 0;
  let markH = 0;
  let backAnchorY = 0;

  const shape = new Shape();

  if (kind === 'semi-mt200') {
    const o = SEMI_OUTLINES.mt200;
    wMm = o.w; hMm = o.h; dMm = o.d; pitchMm = o.pitch; legMm = o.legLen;
    leadWMm = o.leadW; shoulderWMm = o.shoulderW; shoulderHMm = o.shoulderH; leadTMm = o.leadT;
    const w = wMm * MM;
    const h = hMm * MM;
    const wingH = o.wingH * MM;
    const hw = w / 2;
    const topHalfW = (wMm * 0.56) * MM * 0.5;
    // Iconic Sanken MT-200 wide body with stepped side mounting ears and two 3.2 mm screw holes
    shape.moveTo(-hw, 0);
    shape.lineTo(hw, 0);
    shape.lineTo(hw, wingH);
    shape.lineTo(topHalfW + 0.14, wingH);
    shape.lineTo(topHalfW, h);
    shape.lineTo(-topHalfW, h);
    shape.lineTo(-topHalfW - 0.14, wingH);
    shape.lineTo(-hw, wingH);
    shape.closePath();

    const holeY = h - o.holeFromTop * MM;
    const holeX = (o.holePitch / 2) * MM;
    const holeR = (o.holeDia / 2) * MM;
    addCircleHole(shape, -holeX, holeY, holeR);
    addCircleHole(shape, holeX, holeY, holeR);

    markCenterY = legMm * MM + h * 0.44;
    markW = w * 0.48;
    markH = h * 0.48;
    backAnchorY = legMm * MM + h * 0.52;
  } else if (kind === 'semi-to3pl') {
    const o = SEMI_OUTLINES.to3pl;
    wMm = o.w; hMm = o.h; dMm = o.d; pitchMm = o.pitch; legMm = o.legLen;
    leadWMm = o.leadW; shoulderWMm = o.shoulderW; shoulderHMm = o.shoulderH; leadTMm = o.leadT;
    const w = wMm * MM;
    const h = hMm * MM;
    const hw = w / 2;
    const ch = o.chamfer * MM;
    const nY = o.notchY * MM;
    const nH = o.notchH * MM;
    const nD = o.notchDepth * MM;
    // TO-3P(L) outline with chamfered top corners and side spring-clamp notches (manual pdf p.53 tr-09)
    shape.moveTo(-hw, 0);
    shape.lineTo(hw, 0);
    shape.lineTo(hw, nY - nH / 2);
    shape.lineTo(hw - nD, nY - nH * 0.35);
    shape.lineTo(hw - nD, nY + nH * 0.35);
    shape.lineTo(hw, nY + nH / 2);
    shape.lineTo(hw, h - ch);
    shape.lineTo(hw - ch, h);
    shape.lineTo(-hw + ch, h);
    shape.lineTo(-hw, h - ch);
    shape.lineTo(-hw, nY + nH / 2);
    shape.lineTo(-hw + nD, nY + nH * 0.35);
    shape.lineTo(-hw + nD, nY - nH * 0.35);
    shape.lineTo(-hw, nY - nH / 2);
    shape.closePath();

    const holeY = h - o.holeFromTop * MM;
    addCircleHole(shape, 0, holeY, (o.holeDia / 2) * MM);
    markCenterY = legMm * MM + h * 0.34;
    markW = w * 0.78;
    markH = h * 0.44;
    backAnchorY = legMm * MM + holeY;
  } else {
    const o = SEMI_OUTLINES.to3p;
    wMm = o.w; hMm = o.h; dMm = o.d; pitchMm = o.pitch; legMm = o.legLen;
    leadWMm = o.leadW; shoulderWMm = o.shoulderW; shoulderHMm = o.shoulderH; leadTMm = o.leadT;
    const w = wMm * MM;
    const h = hMm * MM;
    const hw = w / 2;
    const ch = o.chamfer * MM;
    shape.moveTo(-hw, 0);
    shape.lineTo(hw, 0);
    shape.lineTo(hw, h - ch);
    shape.lineTo(hw - ch, h);
    shape.lineTo(-hw + ch, h);
    shape.lineTo(-hw, h - ch);
    shape.closePath();

    const holeY = h - o.holeFromTop * MM;
    addCircleHole(shape, 0, holeY, (o.holeDia / 2) * MM);
    markCenterY = legMm * MM + h * 0.34;
    markW = w * 0.8;
    markH = h * 0.44;
    backAnchorY = legMm * MM + holeY;
  }

  const depth = dMm * MM;
  const legLen = legMm * MM;
  const pitch = pitchMm * MM;

  // Front epoxy body (90% of thickness)
  const epoxyDepth = depth * 0.86;
  const backDepth = depth * 0.14;
  batch.add(epoxyMat, extrudeCenteredZ(shape, epoxyDepth, 0.025, 22), xf(0, legLen, backDepth / 2));

  // Exposed nickel-plated copper collector heat-spreader backplate on -Z
  const backW = (wMm * (kind === 'semi-mt200' ? 0.98 : 0.94)) * MM;
  const backH = (hMm * 0.78) * MM;
  batch.add(backMetalMat, new BoxGeometry(backW, backH, backDepth * 1.15), xf(0, legLen + backH / 2 + 0.04, -depth / 2 + backDepth * 0.5));

  // Subtle recessed metallic/molded mounting-hole collar rings on front face
  const collarMat = epoxyBlackMat(res, 0.4);
  if (kind === 'semi-mt200') {
    const o = SEMI_OUTLINES.mt200;
    const holeY = legLen + (o.h - o.holeFromTop) * MM;
    const holeX = (o.holePitch / 2) * MM;
    const collarR = (o.holeDia / 2 + 0.85) * MM;
    for (const sx of [-1, 1]) {
      const ringShape = new Shape();
      ringShape.absarc(0, 0, collarR, 0, Math.PI * 2, false);
      addCircleHole(ringShape, 0, 0, (o.holeDia / 2) * MM);
      batch.add(collarMat, extrudeCenteredZ(ringShape, 0.03, 0.006, 20), xf(sx * holeX, holeY, depth / 2 + 0.008));
    }
  } else {
    const o = kind === 'semi-to3pl' ? SEMI_OUTLINES.to3pl : SEMI_OUTLINES.to3p;
    const holeY = legLen + (o.h - o.holeFromTop) * MM;
    const ringShape = new Shape();
    ringShape.absarc(0, 0, (o.holeDia / 2 + 1.1) * MM, 0, Math.PI * 2, false);
    addCircleHole(ringShape, 0, 0, (o.holeDia / 2) * MM);
    batch.add(collarMat, extrudeCenteredZ(ringShape, 0.03, 0.006, 20), xf(0, holeY, depth / 2 + 0.008));
  }

  // Heavy stepped leads (Base, Collector, Emitter)
  const xs = [-pitch, 0, pitch];
  for (const lx of xs) {
    batch.add(
      leadMat,
      steppedPin(shoulderWMm * MM, shoulderHMm * MM, leadWMm * MM, legLen, leadTMm * MM),
      xf(lx, legLen + 0.04, 0.04),
    );
  }
  batch.build(group, kind);

  // Laser-etched device number on front face
  const faceMat = semiLegendMat(res, {
    line1: spec.marking,
    line2: kind === 'semi-mt200' ? 'MT-200' : kind === 'semi-to3pl' ? 'TO-3P(L)' : 'TO-3P',
    aspect: 'tall',
  });
  const face = new Mesh(new PlaneGeometry(markW, markH), faceMat);
  face.position.set(0, markCenterY, depth / 2 + 0.005);
  group.add(face);

  const leads = spec.leads ?? LEADS_BCE;
  const anchors: PartAnchor[] = [
    ...inlineLeadAnchors(leads, xs, legLen, 'marked front face toward you, leads down'),
    {
      id: 'collector-back',
      pos: new Vector3(0, backAnchorY, -depth / 2 - 0.04),
      normal: new Vector3(0, 0, -1),
      short: 'Metal back (C)',
      label: 'Exposed metal backplate (Collector)',
      what: 'Electrically connected to the center Collector leg. Always fit an insulating mica/silpad sheet between this backplate and the heatsink.',
      danger: true,
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: wMm, height: legMm + hMm, depth: dMm },
  };
}

/** Axial diodes: DO-35 translucent orange glass with visible die, or DO-41 matte black body with silver band. */
function buildAxialDiode(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const isGlass = spec.packageId === 'diode-do35';
  const d = isGlass ? DIODE_OUTLINES.do35 : DIODE_OUTLINES.do41;
  const len = d.bodyLen * MM;
  const r = (d.dia / 2) * MM;
  const pitchHalf = (d.pitch / 2) * MM;
  const leadR = (d.leadDia / 2) * MM;
  const bodyCenterY = d.legDrop * MM;

  const group = new Group();
  group.name = spec.packageId;

  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  if (isGlass) {
    // Internal copper die slug visible through amber DO-35 glass
    const slugMat = enamelledCopperMat(res);
    batch.add(slugMat, new CylinderGeometry(r * 0.56, r * 0.56, len * 0.46, 16), xf(0, bodyCenterY, 0, 0, 0, -Math.PI / 2));

    // Translucent orange-amber glass envelope
    const glassMat = amberGlassMat(res);
    const profile: [number, number][] = [
      [0, -len / 2],
      [r * 0.72, -len / 2],
      [r, -len * 0.38],
      [r, len * 0.38],
      [r * 0.72, len / 2],
      [0, len / 2],
    ];
    const glassMesh = new Mesh(latheY(profile, 28), glassMat);
    glassMesh.rotation.z = -Math.PI / 2;
    glassMesh.position.set(0, bodyCenterY, 0);
    group.add(glassMesh);

    // Bold black cathode band ring wrapped around the +X end
    const bandMat = epoxyBlackMat(res, 0.35);
    const bandRing = new CylinderGeometry(r * 1.02, r * 1.02, len * 0.18, 24, 1, true);
    batch.add(bandMat, bandRing, xf(len * 0.28, bodyCenterY, 0, 0, 0, -Math.PI / 2));
  } else {
    // DO-41 black moulded axial cylinder with crisp silver cathode band on +X
    const bodyMat = diodeBandMat(res, {
      bodyHex: '#1b1d22',
      bandHex: '#d8dee6',
      marking: spec.marking,
    });
    const profile: [number, number][] = [
      [0, -len / 2],
      [r * 0.92, -len / 2],
      [r, -len * 0.44],
      [r, len * 0.44],
      [r * 0.92, len / 2],
      [0, len / 2],
    ];
    batch.add(bodyMat, latheY(profile, 28), xf(0, bodyCenterY, 0, 0, 0, -Math.PI / 2));
  }

  batch.add(leadMat, axialLead(-1, len / 2, pitchHalf, bodyCenterY, 0, leadR));
  batch.add(leadMat, axialLead(1, len / 2, pitchHalf, bodyCenterY, 0, leadR));
  batch.build(group, 'diode-axial');

  const anchors: PartAnchor[] = [
    {
      id: 'anode',
      pos: new Vector3(-pitchHalf, bodyCenterY * 0.42, 0),
      short: 'A (Anode)',
      label: 'Anode lead (plain end)',
      what: 'Plain unmarked end of the diode body.',
    },
    {
      id: 'cathode-band',
      pos: new Vector3(len * 0.28, bodyCenterY + r + 0.04, 0),
      normal: new Vector3(0, 1, 0),
      short: 'Cathode band',
      label: `${isGlass ? 'Black' : 'Silver'} cathode band`,
      what: 'The band marks the Cathode end (the bar side of the diode schematic symbol). Fit the band to match the board silkscreen.',
    },
    {
      id: 'cathode',
      pos: new Vector3(pitchHalf, bodyCenterY * 0.42, 0),
      short: 'K (Cathode)',
      label: 'Cathode lead (banded end)',
      what: 'Lead at the banded end of the diode.',
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.pitch + d.leadDia, height: d.legDrop + d.dia / 2, depth: d.dia },
  };
}

/** SOD-323 surface-mount diode with white cathode bar on +X end. */
function buildSod323(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = DIODE_OUTLINES.sod323;
  const bl = d.bodyL * MM;
  const bw = d.bodyW * MM;
  const bh = d.bodyH * MM;
  const reach = ((d.totalL - d.bodyL) / 2) * MM;
  const standoff = 0.008;

  const group = new Group();
  group.name = 'diode-sod323';

  const epoxyMat = epoxyBlackMat(res, 0.46);
  const bandMat = res.mat(epoxyBlackMat(res, 0.35).clone());
  bandMat.color.setHex(0xe0e5ec);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  batch.add(epoxyMat, rbox(bl, bh, bw, 0.012, 2), xf(0, standoff + bh / 2, 0));
  // Flush silk-screened cathode band wrapping top and side walls at +X end
  batch.add(bandMat, new BoxGeometry(bl * 0.14, bh * 0.96, bw * 1.015), xf(bl * 0.32, standoff + bh * 0.51, 0));

  const lead = gullWingLead(d.leadW * MM, d.leadT * MM, standoff + bh * 0.44, reach);
  batch.add(leadMat, lead.clone(), xf(bl / 2, 0, 0, 0, Math.PI / 2, 0));
  batch.add(leadMat, lead, xf(-bl / 2, 0, 0, 0, -Math.PI / 2, 0));
  batch.build(group, 'sod323');

  const anchors: PartAnchor[] = [
    { id: 'anode', pos: new Vector3(-(bl / 2 + reach), 0.02, 0), short: 'A', label: 'Anode pad', what: 'Plain (unbanded) end.' },
    { id: 'cathode', pos: new Vector3(bl / 2 + reach, 0.02, 0), short: 'K (band)', label: 'Cathode pad (banded end)', what: `White band on the ${spec.marking} body marks this cathode lead.` },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.totalL, height: d.bodyH + 0.08, depth: d.bodyW },
  };
}

/** 4-pin DIP bridge rectifier (Shindengen S1NB20, manual pdf p.53 di-04). */
function buildBridgeDip4(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = DIODE_OUTLINES.bridgeDip4;
  const w = d.w * MM;
  const depth = d.d * MM;
  const h = d.h * MM;
  const px = (d.pitchX / 2) * MM;
  const pz = (d.pitchZ / 2) * MM;
  const legDrop = d.legDrop * MM;

  const group = new Group();
  group.name = 'diode-bridge-dip4';

  const epoxyMat = epoxyBlackMat(res, 0.5);
  const topMat = semiLegendMat(res, { line1: spec.marking, line2: '+   ~   −', aspect: 'wide' });
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Rectangular block with bevelled AC end (-X)
  const s = new Shape();
  const hw = w / 2;
  const hd = depth / 2;
  const bev = 0.09;
  s.moveTo(-hw + bev, -hd);
  s.lineTo(hw, -hd);
  s.lineTo(hw, hd);
  s.lineTo(-hw + bev, hd);
  s.lineTo(-hw, hd - bev);
  s.lineTo(-hw, -hd + bev);
  s.closePath();
  batch.add(epoxyMat, extrudeCenteredZ(s, h, 0.015, 6), xf(0, legDrop + h / 2, 0, Math.PI / 2, 0, 0));

  // Four pins: near row (+Z) = + (right) & ~ (left); far row (-Z) = - (right) & ~ (left)
  for (const sx of [-1, 1]) {
    for (const sz of [-1, 1]) {
      batch.add(leadMat, new BoxGeometry(d.leadW * MM, legDrop + 0.06, d.leadT * MM), xf(sx * px, legDrop / 2, sz * pz));
    }
  }
  batch.build(group, 'bridge-dip4');

  const top = new Mesh(new PlaneGeometry(w * 0.84, depth * 0.8), topMat);
  top.rotation.x = -Math.PI / 2;
  top.position.set(0, legDrop + h + 0.004, 0);
  group.add(top);

  const anchors: PartAnchor[] = [
    { id: 'plus', pos: new Vector3(px, legDrop * 0.28, pz), short: '+', label: 'DC Positive (+) output (near-right, bevelled end left)', what: 'Rectified positive DC output pin on the near-right corner (top/front view, bevelled end on left).' },
    { id: 'minus', pos: new Vector3(px, legDrop * 0.70, -pz), short: '−', label: 'DC Negative (−) output (far-right, bevelled end left)', what: 'Rectified negative DC output pin on the far-right corner (top/front view, bevelled end on left).' },
    { id: 'ac1', pos: new Vector3(-px, legDrop * 0.28, pz), short: '~ AC', label: 'AC input (~) (near-left, bevelled end)', what: 'Transformer secondary AC input on the near-left bevelled end.' },
    { id: 'ac2', pos: new Vector3(-px, legDrop * 0.70, -pz), short: '~ AC', label: 'AC input (~) (far-left, bevelled end)', what: 'Second transformer secondary AC input on the far-left bevelled end.' },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.w, height: d.legDrop + d.h, depth: d.pitchZ },
  };
}

/** 4-lead SIP inline power bridge rectifier (D3SBA20, D15XB20, RBA-406B, manual pdf p.53 di-05). */
function buildBridgeSip4(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const isLarge = /D15XB|RBV1306/i.test(spec.marking);
  const d = isLarge ? DIODE_OUTLINES.bridgeSip4Large : DIODE_OUTLINES.bridgeSip4;
  const w = d.w * MM;
  const h = d.h * MM;
  const depth = d.d * MM;
  const pitch = d.pitch * MM;
  const legLen = d.legLen * MM;
  const ch = d.chamfer * MM;
  const holeY = h - d.holeFromTop * MM;

  const s = new Shape();
  const hw = w / 2;
  s.moveTo(-hw, 0);
  s.lineTo(hw, 0);
  s.lineTo(hw, h);
  s.lineTo(-hw + ch, h); // Top-left chamfer marks the + lead end (manual pdf p.53 di-05!)
  s.lineTo(-hw, h - ch);
  s.closePath();
  addCircleHole(s, 0, holeY, (d.holeDia / 2) * MM);

  const group = new Group();
  group.name = 'diode-bridge-sip4';

  const epoxyMat = epoxyBlackMat(res, 0.54);
  const faceMat = semiLegendMat(res, {
    line1: spec.marking,
    bottomLegend: '+   ~   ~   −',
    aspect: 'wide',
  });
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  batch.add(epoxyMat, extrudeCenteredZ(s, depth, 0.02, 20), xf(0, legLen, 0));

  const xs = [-1.5 * pitch, -0.5 * pitch, 0.5 * pitch, 1.5 * pitch];
  for (const lx of xs) {
    batch.add(leadMat, new BoxGeometry(d.leadW * MM, legLen + 0.04, d.leadT * MM), xf(lx, legLen / 2, 0));
  }
  batch.build(group, 'bridge-sip4');

  const face = new Mesh(new PlaneGeometry(w * 0.88, h * 0.56), faceMat);
  face.position.set(0, legLen + h * 0.34, depth / 2 + 0.004);
  group.add(face);

  const anchors: PartAnchor[] = [
    { id: 'plus', pos: new Vector3(xs[0]!, legLen * 0.76, 0.04), short: '+', label: 'Left-most: DC Positive (+) lead (marked front face, chamfer top-left)', what: 'Left-most lead under the chamfered top corner (marked front face toward you, leads down).' },
    { id: 'ac1', pos: new Vector3(xs[1]!, legLen * 0.52, 0.04), short: '~', label: '2nd from left: AC input (~) (marked front face, leads down)', what: 'Inner AC input from transformer secondary (marked front face toward you, leads down).' },
    { id: 'ac2', pos: new Vector3(xs[2]!, legLen * 0.28, 0.04), short: '~', label: '3rd from left: AC input (~) (marked front face, leads down)', what: 'Second inner AC input from transformer secondary (marked front face toward you, leads down).' },
    { id: 'minus', pos: new Vector3(xs[3]!, legLen * 0.08, 0.04), short: '−', label: 'Right-most: DC Negative (−) lead (marked front face, leads down)', what: 'Right-most lead: negative DC output (marked front face toward you, leads down).' },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.w, height: d.legLen + d.h, depth: d.d },
  };
}

export function buildSemiconductor(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  switch (spec.packageId) {
    case 'semi-to92':
    case 'semi-to92-mod':
      return buildTo92(spec, res);
    case 'semi-sot23':
      return buildSot23(spec, res);
    case 'semi-sc71':
      return buildSc71(spec, res);
    case 'semi-to126':
      return buildTo126(spec, res);
    case 'semi-to220':
    case 'semi-to220f':
    case 'semi-to220f-4':
      return buildTo220(spec, res);
    case 'semi-to3p':
    case 'semi-to3pl':
    case 'semi-mt200':
      return buildLargePowerTransistor(spec, res);
    case 'diode-do35':
    case 'diode-do41':
      return buildAxialDiode(spec, res);
    case 'diode-sod323':
      return buildSod323(spec, res);
    case 'diode-bridge-dip4':
      return buildBridgeDip4(spec, res);
    case 'diode-bridge-sip4':
      return buildBridgeSip4(spec, res);
    default:
      return buildTo92(spec, res);
  }
}
