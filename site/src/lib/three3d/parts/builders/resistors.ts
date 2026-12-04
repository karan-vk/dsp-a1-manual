/*
 * Resistor package builders:
 * - Axial carbon film (R.CAR), flame-proof (R.CAR.FP), fusible (R.FUS), metal oxide (R.MTL.OXD), metal film (R.MTL.FLM)
 * - 5W wirewound ceramic cement boat (R.WW)
 * - 5W dual metal-plate ceramic emitter resistor (R.MTL.PLAT, 3 leads)
 * - SMD chip resistor 0603 / 0805 / 1206 (R.CAR.CHP, R.MTL.CHP)
 */
import { BoxGeometry, CylinderGeometry, Group, Mesh, PlaneGeometry, Vector3 } from 'three';
import { axialLead, latheY, PartBatcher, rbox, steppedPin, xf } from '../geom.ts';
import {
  ceramicPrintMat,
  ceramicWhiteMat,
  chipResistorTopMat,
  PartResources,
  resistorBandMat,
  tinnedLeadMat,
} from '../materials.ts';
import { CHIP_SMD, MM, RESISTOR_AXIAL, RESISTOR_CERAMIC } from '../measurements.ts';
import { computeResistorBands, computeSmdResistorCode, formatOhms } from '../resistorCode.ts';
import type { ResolvedPackage } from '../types.ts';
import type { BuilderOutput, PartAnchor } from './common.ts';

/** Body lacquer colours matching real 1990s Japanese hi-fi boards (Yamaha DSP-A1). */
const AXIAL_BODY_STYLE: Record<string, { hex: string; matte: boolean }> = {
  'resistor-axial-carbon': { hex: '#d8b98a', matte: false }, // classic beige carbon film
  'resistor-axial-fp': { hex: '#76899a', matte: true }, // matte blue-grey flame-proof
  'resistor-axial-fusible': { hex: '#b69894', matte: true }, // matte ash-rose non-flammable fusible
  'resistor-axial-mox': { hex: '#638291', matte: true }, // matte slate-teal metal oxide power
  'resistor-axial-metal-film': { hex: '#3876b8', matte: false }, // cobalt blue 1% metal film
};

/** Realistic dogbone axial resistor lathe profile (symmetric, wider end caps, slight waist in center). */
function buildDogboneProfile(bodyLen: number, endR: number, waistR: number): [number, number][] {
  const hl = bodyLen / 2;
  const capEdge = hl * 0.62;
  const shoulder = hl * 0.42;
  const neck = hl * 0.25;
  return [
    [0, -hl],
    [endR * 0.58, -hl],
    [endR * 0.88, -hl * 0.92],
    [endR, -hl * 0.78],
    [endR, -capEdge],
    [waistR + (endR - waistR) * 0.45, -shoulder],
    [waistR, -neck],
    [waistR, 0],
    [waistR, neck],
    [waistR + (endR - waistR) * 0.45, shoulder],
    [endR, capEdge],
    [endR, hl * 0.78],
    [endR * 0.88, hl * 0.92],
    [endR * 0.58, hl],
    [0, hl],
  ];
}

function buildAxialResistor(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const watts = spec.watts ?? 0.25;
  const dims =
    spec.leadPitchMm === 5.0 || watts <= 0.17
      ? RESISTOR_AXIAL.compact
      : watts >= 2
        ? RESISTOR_AXIAL.twoW
        : watts >= 1
          ? RESISTOR_AXIAL.oneW
          : watts >= 0.5
            ? RESISTOR_AXIAL.halfW
            : RESISTOR_AXIAL.quarterW;

  const pitchMm = spec.leadPitchMm ?? dims.pitch;
  const bodyLen = dims.bodyLen * MM;
  const endR = (dims.endDia / 2) * MM;
  const waistR = (dims.waistDia / 2) * MM;
  const leadR = (dims.leadDia / 2) * MM;
  const pitchHalf = (pitchMm / 2) * MM;
  const bodyCenterY = dims.legDrop * MM;

  const ohms = spec.numericValue ?? 1000;
  const tol = spec.tolerancePct ?? (spec.packageId === 'resistor-axial-metal-film' ? 1 : 5);
  const { bands, summary } = computeResistorBands(ohms, tol);
  const style = AXIAL_BODY_STYLE[spec.packageId] ?? AXIAL_BODY_STYLE['resistor-axial-carbon']!;

  const group = new Group();
  group.name = spec.packageId;

  const bodyMat = resistorBandMat(res, style.hex, bands, style.matte);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Dogbone body rotated horizontal along X (Lathe +Y -> +X when rotated -PI/2 around Z)
  const bodyGeom = latheY(buildDogboneProfile(bodyLen, endR, waistR), 32);
  batch.add(bodyMat, bodyGeom, xf(0, bodyCenterY, 0, 0, 0, -Math.PI / 2));

  // Two smooth bent axial leads
  batch.add(leadMat, axialLead(-1, bodyLen / 2, pitchHalf, bodyCenterY, 0, leadR));
  batch.add(leadMat, axialLead(1, bodyLen / 2, pitchHalf, bodyCenterY, 0, leadR));
  batch.build(group, 'res-axial');

  const anchors: PartAnchor[] = [
    {
      id: 'bands',
      pos: new Vector3(0, bodyCenterY + endR * 1.08, endR * 0.4),
      normal: new Vector3(0, 0.7, 0.7).normalize(),
      short: formatOhms(ohms),
      label: `Colour bands: ${summary}`,
      what: `Read left to right (${summary}) for ${formatOhms(ohms)} +/-${tol}%. Resistors have no polarity.`,
    },
    {
      id: 'lead-l',
      pos: new Vector3(-pitchHalf, bodyCenterY * 0.4, 0),
      short: 'Lead',
      label: 'Non-polar lead',
      what: `Formed to ${pitchMm} mm lead pitch. Resistors can be fitted either way round.`,
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: {
      width: Math.max(pitchMm + dims.leadDia, dims.bodyLen + 2),
      height: dims.legDrop + dims.endDia / 2,
      depth: dims.endDia,
    },
  };
}

function buildCeramicWirewound(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = RESISTOR_CERAMIC.ww5W;
  const w = d.w * MM;
  const h = d.h * MM;
  const depth = d.d * MM;
  const leadR = (d.leadDia / 2) * MM;
  const pitchHalf = (d.pitch / 2) * MM;
  const bodyCenterY = d.legDrop * MM;

  const group = new Group();
  group.name = 'resistor-ceramic-ww';

  const bodyMat = ceramicWhiteMat(res);
  const printMat = ceramicPrintMat(res, spec.marking, spec.subMarking);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Slightly chamfered white ceramic boat
  batch.add(bodyMat, rbox(w, h, depth, 0.04, 2), xf(0, bodyCenterY, 0));
  // Recessed cement fill on bottom slightly darker ceramic
  batch.add(bodyMat, rbox(w * 0.92, h * 0.08, depth * 0.84, 0.01, 1), xf(0, bodyCenterY - h * 0.48, 0));
  // Bent thick wire leads
  batch.add(leadMat, axialLead(-1, w / 2, pitchHalf, bodyCenterY, 0, leadR));
  batch.add(leadMat, axialLead(1, w / 2, pitchHalf, bodyCenterY, 0, leadR));
  batch.build(group, 'res-ww');

  // Front printed face decal slightly proud of front ceramic wall
  const frontPlane = new PlaneGeometry(w * 0.9, h * 0.84);
  const frontMesh = new Mesh(frontPlane, printMat);
  frontMesh.position.set(0, bodyCenterY, depth / 2 + 0.004);
  group.add(frontMesh);

  // Also print on top face for overhead view
  const topPlane = new PlaneGeometry(w * 0.9, depth * 0.84);
  const topMesh = new Mesh(topPlane, printMat);
  topMesh.rotation.x = -Math.PI / 2;
  topMesh.position.set(0, bodyCenterY + h / 2 + 0.004, 0);
  group.add(topMesh);

  const anchors: PartAnchor[] = [
    {
      id: 'body',
      pos: new Vector3(0, bodyCenterY + h / 2 + 0.05, 0),
      short: spec.marking,
      label: `Ceramic cement body (${spec.marking})`,
      what: 'High-power wirewound element potted in fire-proof white ceramic. Runs warm in normal use.',
    },
    {
      id: 'lead-1',
      pos: new Vector3(-pitchHalf, bodyCenterY * 0.35, 0),
      short: 'Lead',
      label: 'Axial power lead (non-polar)',
      what: 'Heavy 0.8 mm tinned wire lead. Non-polarised.',
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: {
      width: d.pitch + d.leadDia,
      height: d.legDrop + d.h / 2,
      depth: d.d,
    },
  };
}

function buildCeramicDualPlate(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = RESISTOR_CERAMIC.dualPlate5W;
  const w = d.w * MM;
  const h = d.h * MM;
  const depth = d.d * MM;
  const pitch = d.pitch * MM;
  const legDrop = d.legDrop * MM;
  const standoff = d.standoff * MM;
  const bodyBottomY = legDrop + standoff;
  const bodyCenterY = bodyBottomY + h / 2;

  const group = new Group();
  group.name = 'resistor-ceramic-dual';

  const bodyMat = ceramicWhiteMat(res);
  const printMat = ceramicPrintMat(res, spec.marking, '0.22Ω + 0.22Ω');
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Upright flat white ceramic block
  batch.add(bodyMat, rbox(w, h, depth, 0.04, 2), xf(0, bodyCenterY, 0));
  // Molded ceramic standoff feet at bottom corners
  for (const sx of [-1, 1]) {
    batch.add(bodyMat, rbox(w * 0.14, standoff, depth * 0.86, 0.01, 1), xf(sx * w * 0.4, legDrop + standoff / 2, 0));
  }

  // Three stepped flat vertical leads: Emitter A, Common output center, Emitter B
  const leadX = [-pitch, 0, pitch];
  for (const lx of leadX) {
    batch.add(
      leadMat,
      steppedPin(d.leadW * 1.45 * MM, standoff + 0.08, d.leadW * MM, bodyBottomY, d.leadT * MM),
      xf(lx, bodyBottomY + 0.03, 0),
    );
  }
  batch.build(group, 'res-dual');

  // Front printed marking
  const face = new Mesh(new PlaneGeometry(w * 0.9, h * 0.82), printMat);
  face.position.set(0, bodyCenterY, depth / 2 + 0.004);
  group.add(face);

  const anchors: PartAnchor[] = [
    {
      id: 'pin-l',
      pos: new Vector3(-pitch, legDrop * 0.68, 0),
      short: 'E1',
      label: 'Outer lead 1 (NPN emitter)',
      what: 'Connects to one output transistor emitter (0.22 ohm to center pin).',
    },
    {
      id: 'pin-c',
      pos: new Vector3(0, legDrop * 0.38, 0),
      short: 'COM',
      label: 'Center lead (common speaker output)',
      what: 'Shared midpoint between both 0.22 ohm emitter resistors; feeds the speaker relay.',
    },
    {
      id: 'pin-r',
      pos: new Vector3(pitch, legDrop * 0.12, 0),
      short: 'E2',
      label: 'Outer lead 2 (PNP emitter)',
      what: 'Connects to the complementary output transistor emitter (0.22 ohm to center pin).',
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: {
      width: d.w,
      height: d.legDrop + d.standoff + d.h,
      depth: d.d,
    },
  };
}

function buildChipResistor(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const sizeKey = spec.chipSize ?? '0805';
  const d = CHIP_SMD[sizeKey];
  const l = d.l * MM;
  const w = d.w * MM;
  const h = d.h * MM;
  const term = d.term * MM;
  const ohms = spec.numericValue ?? 10000;
  const precision = (spec.tolerancePct ?? 5) <= 1;
  const code = computeSmdResistorCode(ohms, precision);

  const group = new Group();
  group.name = 'resistor-chip';

  const ceramicMat = ceramicWhiteMat(res);
  const topMat = chipResistorTopMat(res, code, precision);
  const termMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // White alumina ceramic substrate core
  batch.add(ceramicMat, new BoxGeometry(l - term * 1.4, h * 0.9, w * 0.96), xf(0, h / 2, 0));

  // Wrap-around tinned solder end terminations
  for (const sx of [-1, 1]) {
    batch.add(termMat, rbox(term, h * 1.02, w, 0.004, 2), xf(sx * (l / 2 - term / 2), h / 2, 0));
  }
  batch.build(group, 'res-chip');

  // Dark resistive glaze top surface with crisp SMD code
  const glazeW = l - term * 1.9;
  const topMesh = new Mesh(new PlaneGeometry(glazeW, w * 0.94), topMat);
  topMesh.rotation.x = -Math.PI / 2;
  topMesh.position.set(0, h * 0.965, 0);
  group.add(topMesh);

  // Subtle dark side skirt of glaze
  const glazeSide = new Mesh(new BoxGeometry(glazeW, h * 0.14, w * 0.94), topMat);
  glazeSide.position.set(0, h * 0.89, 0);
  group.add(glazeSide);

  const anchors: PartAnchor[] = [
    {
      id: 'code',
      pos: new Vector3(0, h + 0.02, 0),
      normal: new Vector3(0, 1, 0),
      short: code,
      label: `SMD code "${code}" (${formatOhms(ohms)})`,
      what: `${sizeKey} surface-mount chip resistor. Code ${code} decodes to ${formatOhms(ohms)}.`,
    },
    {
      id: 'pad-r',
      pos: new Vector3(l / 2, h / 2, 0),
      short: 'Pad',
      label: 'Solder end termination',
      what: 'Tin-plated wrap-around pad soldered straight to the copper foil (non-polar).',
    },
  ];

  // Unused import guard not needed, remove CylinderGeometry if unused
  void CylinderGeometry;

  return {
    group,
    anchors,
    dimensionsMm: { width: d.l, height: d.h, depth: d.w },
  };
}

export function buildResistor(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  if (spec.packageId === 'resistor-chip') return buildChipResistor(spec, res);
  if (spec.packageId === 'resistor-ceramic-ww') return buildCeramicWirewound(spec, res);
  if (spec.packageId === 'resistor-ceramic-dual') return buildCeramicDualPlate(spec, res);
  return buildAxialResistor(spec, res);
}
