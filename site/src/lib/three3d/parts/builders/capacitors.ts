/*
 * Capacitor package builders:
 * - Radial electrolytic (C.EL): crimped aluminium can, PVC sleeve with minus stripe, K/X scored vent, unequal leads
 * - Large snap-in reservoir electrolytic (4700 uF 45V, 27000 uF 71V): wide flat snap-in lugs, black/gold sleeve
 * - Bipolar / non-polar electrolytic (NP/BP): green sleeve, equal leads, no polarity stripe
 * - C21 0.047 F (47000 uF) 5.5 V coin backup supercapacitor
 * - Film capacitors: stacked box (C.MYLAR.ML / C.POLY) and dipped pillow (C.MYLAR / C.POL / C.PP)
 * - Ceramic disc (C.CE), mains safety disc (C.CE.SAFTY), tubular ceramic (C.CE.TUBLR), silver mica (C.MICA), MLCC chip (C.CE.M.CHP)
 */
import { BoxGeometry, CircleGeometry, CylinderGeometry, Group, Mesh, PlaneGeometry, SphereGeometry, Vector3 } from 'three';
import { axialLead, bentWire, latheY, PartBatcher, rbox, steppedPin, xf } from '../geom.ts';
import {
  brushedAlumMat,
  capPrintMat,
  coinBackupTopMat,
  darkRubberMat,
  electrolyticSleeveMat,
  PartResources,
  resinCoatMat,
  tinnedLeadMat,
} from '../materials.ts';
import { CAP_ELECTROLYTIC, CAP_NON_POLAR, CHIP_SMD, MM } from '../measurements.ts';
import type { ResolvedPackage } from '../types.ts';
import type { BuilderOutput, PartAnchor } from './common.ts';

function buildElectrolyticCan(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const uf = spec.numericValue ?? 47;
  const volts = spec.volts ?? 50;
  const bipolar = spec.packageId === 'cap-el-bipolar' || Boolean(spec.bipolar);
  const sz = CAP_ELECTROLYTIC.caseSize(uf, volts);
  const snapIn = spec.packageId === 'cap-el-snapin' || sz.snapIn;

  const r = (sz.dia / 2) * MM;
  const h = sz.h * MM;
  const pitch = sz.pitch * MM;
  const leadR = (sz.leadDia / 2) * MM;

  // Unequal lead lengths for polarised radial electrolytics (longer + anode, shorter - cathode on stripe side!)
  const plusLegMm = snapIn ? 6.2 : Math.min(11.0, Math.max(6.5, sz.dia * 0.95));
  const minusLegMm = bipolar ? plusLegMm : snapIn ? 6.2 : plusLegMm - 2.2;
  const baseY = plusLegMm * MM;

  const group = new Group();
  group.name = spec.packageId;

  const sleeveMat = electrolyticSleeveMat(res, {
    value: spec.marking,
    volts: spec.subMarking ?? `${volts}V`,
    bipolar,
    large: snapIn || sz.dia >= 16,
  });
  const ventMat = electrolyticVentTopMatSafe(res, sz.dia >= 12.5 ? 'X' : 'K');
  const rubberMat = darkRubberMat(res);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Outer crimped PVC sleeve profile (with authentic crimp groove near the base & rolled top lip)
  const crimpY = h * 0.14;
  const crimpR = r * 0.945;
  const topLipR = r * 0.88;
  const sleeveProfile: [number, number][] = [
    [r * 0.86, 0],
    [r * 0.96, h * 0.02],
    [r, h * 0.06],
    [r, crimpY - h * 0.025],
    [crimpR, crimpY],
    [r, crimpY + h * 0.025],
    [r, h * 0.94],
    [r * 0.97, h * 0.985],
    [topLipR, h],
    [topLipR * 0.94, h * 0.985],
  ];
  batch.add(sleeveMat, latheY(sleeveProfile, 36), xf(0, baseY, 0));

  // Exposed brushed aluminium top deck with stamped vent cross
  const topDisc = new CircleGeometry(topLipR * 0.99, 32);
  batch.add(ventMat, topDisc, xf(0, baseY + h * 0.992, 0, -Math.PI / 2, 0, 0));

  // Bottom rubber bung seal
  batch.add(rubberMat, new CylinderGeometry(r * 0.87, r * 0.87, h * 0.04, 28), xf(0, baseY + h * 0.015, 0));

  // Leads: + on -X (left), - on +X (right, directly underneath the vertical minus stripe!)
  if (snapIn) {
    // Wide flat snap-in lug terminals
    const lugW = Math.min(2.2, sz.dia * 0.065) * MM;
    const lugT = 0.8 * MM;
    const lugH = plusLegMm * MM;
    for (const sx of [-1, 1]) {
      batch.add(leadMat, steppedPin(lugW * 1.25, lugH * 0.35, lugW, lugH, lugT), xf(sx * (pitch / 2), baseY + 0.02, 0));
    }
  } else {
    // Round wire leads: left (-X) = longer + anode, right (+X) = shorter - cathode
    const plusH = plusLegMm * MM;
    const minusH = minusLegMm * MM;
    batch.add(leadMat, new CylinderGeometry(leadR, leadR, plusH, 12), xf(-pitch / 2, baseY - plusH / 2, 0));
    batch.add(leadMat, new CylinderGeometry(leadR, leadR, minusH, 12), xf(pitch / 2, baseY - minusH / 2, 0));
  }

  batch.build(group, 'cap-el');

  const highCharge = uf >= 1000 && volts >= 25;
  const anchors: PartAnchor[] = bipolar
    ? [
        {
          id: 'np-body',
          pos: new Vector3(r * 0.95, baseY + h * 0.55, r * 0.45),
          normal: new Vector3(0.85, 0, 0.5).normalize(),
          short: 'NP',
          label: 'Non-polar (bipolar) marking',
          what: 'Marked NP / BP with no polarity stripe. Both legs are equal length and it can be fitted either way round.',
        },
        {
          id: 'vent',
          pos: new Vector3(0, baseY + h + 0.04, -r * 0.65),
          normal: new Vector3(0, 1, 0),
          short: 'Vent',
          label: 'Scored pressure-relief vent',
          what: 'Top aluminium cap must sit completely flat. Bulging or leaking here means the capacitor has failed.',
        },
      ]
    : [
        {
          id: 'minus-stripe',
          pos: new Vector3(r * 1.12, baseY + h * 0.54, 0),
          normal: new Vector3(1, 0, 0),
          short: '− stripe',
          label: 'Minus stripe: this lead goes to the hole marked −',
          what: 'The bright stripe and arrows on the sleeve always point to the negative (−) lead (also the shorter leg on new parts).',
        },
        {
          id: 'plus-lead',
          pos: new Vector3(-pitch / 2, baseY - (plusLegMm * MM) * 0.68, 0),
          short: '+',
          label: 'Positive (+) anode lead',
          what: snapIn
            ? 'Positive snap-in terminal on the unmarked side of the can.'
            : 'Longer leg on a new capacitor: goes to the + hole on the board.',
          danger: highCharge,
        },
        {
          id: 'minus-lead',
          pos: new Vector3(pitch / 2, baseY - (minusLegMm * MM) * 0.34, 0),
          short: '−',
          label: 'Negative (−) cathode lead',
          what: snapIn
            ? 'Negative snap-in terminal directly beneath the stripe.'
            : 'Shorter leg directly beneath the minus stripe.',
        },
        {
          id: 'vent',
          pos: new Vector3(0, baseY + h + 0.04, -r * 0.65),
          normal: new Vector3(0, 1, 0),
          short: 'Vent',
          label: 'Pressure-relief vent score',
          what: highCharge
            ? 'Large supply capacitor: discharge safely and confirm 0 V before touching. A domed top means failure.'
            : 'Stamped aluminium relief vent. Must be flat; bulging indicates a dried or failed capacitor.',
          danger: highCharge,
        },
      ];

  return {
    group,
    anchors,
    dimensionsMm: {
      width: sz.dia,
      height: plusLegMm + sz.h,
      depth: sz.dia,
    },
  };
}

// Re-export wrapper to keep imports clean
import { electrolyticVentTopMat as electrolyticVentTopMatSafe } from '../materials.ts';

function buildCoinBackupCap(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = CAP_ELECTROLYTIC.coinBackup;
  const r = (d.dia / 2) * MM;
  const h = d.h * MM;
  const pitch = d.pitch * MM;
  const legDrop = d.legDrop * MM;

  const group = new Group();
  group.name = 'cap-el-coin';

  const bodyMat = resinCoatMat(res, 0x1d2e27, 0.36);
  const topMat = coinBackupTopMat(res, spec.marking);
  const alumMat = brushedAlumMat(res);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Squat cylindrical coin-cell supercapacitor casing
  const profile: [number, number][] = [
    [0, 0],
    [r * 0.94, 0],
    [r, h * 0.14],
    [r, h * 0.86],
    [r * 0.93, h],
    [r * 0.82, h],
  ];
  batch.add(bodyMat, latheY(profile, 36), xf(0, legDrop, 0));

  // Brushed metal inner top cap with printed 0.047F 5.5V + / -
  batch.add(topMat, new CircleGeometry(r * 0.88, 32), xf(0, legDrop + h + 0.004, 0, -Math.PI / 2, 0, 0));
  // Subtle metallic lower rim
  batch.add(alumMat, new CylinderGeometry(r * 0.95, r * 0.95, h * 0.12, 32), xf(0, legDrop + h * 0.08, 0));

  // Two flat bent PCB pin tabs (+ left, - right)
  for (const sx of [-1, 1]) {
    batch.add(
      leadMat,
      steppedPin(d.leadW * 1.4 * MM, legDrop * 0.35, d.leadW * MM, legDrop + 0.04, d.leadT * MM),
      xf(sx * (pitch / 2), legDrop + 0.02, 0),
    );
  }
  batch.build(group, 'cap-coin');

  const anchors: PartAnchor[] = [
    {
      id: 'top',
      pos: new Vector3(0, legDrop + h + 0.04, -r * 0.78),
      normal: new Vector3(0, 1, 0),
      short: '0.047F 5.5V',
      label: 'C21 memory backup supercapacitor',
      what: 'Flat coin-shaped 0.047 F (47000 uF) 5.5 V supercapacitor on the FUNCTION board. Keeps user presets when unplugged.',
    },
    {
      id: 'plus',
      pos: new Vector3(-pitch / 2, legDrop * 0.45, 0),
      short: '+',
      label: 'Positive (+) pin',
      what: 'Must match the + mark on the PCB silkscreen.',
    },
    {
      id: 'minus',
      pos: new Vector3(pitch / 2, legDrop * 0.45, 0),
      short: '−',
      label: 'Negative (−) pin',
      what: 'Connected to ground on the FUNCTION board.',
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.dia, height: d.legDrop + d.h, depth: d.dia },
  };
}

function buildBoxFilmCap(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const uf = spec.numericValue ?? 0.1;
  const d = uf >= 0.47 ? CAP_NON_POLAR.boxFilmLarge : CAP_NON_POLAR.boxFilmSmall;
  const w = d.w * MM;
  const h = d.h * MM;
  const depth = d.d * MM;
  const pitch = d.pitch * MM;
  const legDrop = d.legDrop * MM;
  const leadR = (d.leadDia / 2) * MM;

  const isRed = spec.filmStyle === 'box-red';
  const bodyColor = isRed ? 0xa92a28 : 0xc6c3b9;
  const bgHex = isRed ? '#a92a28' : '#c6c3b9';
  const inkHex = isRed ? '#f5efe6' : '#1d2026';

  const group = new Group();
  group.name = 'cap-film-box';

  const bodyMat = resinCoatMat(res, bodyColor, 0.32);
  const printMat = capPrintMat(res, bgHex, inkHex, spec.marking, spec.subMarking, 0.34);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  batch.add(bodyMat, rbox(w, h, depth, 0.025, 2), xf(0, legDrop + h / 2, 0));
  for (const sx of [-1, 1]) {
    batch.add(leadMat, new CylinderGeometry(leadR, leadR, legDrop + 0.05, 10), xf(sx * (pitch / 2), legDrop / 2, 0));
  }
  batch.build(group, 'cap-box');

  // Front and top markings
  const front = new Mesh(new PlaneGeometry(w * 0.88, h * 0.8), printMat);
  front.position.set(0, legDrop + h / 2, depth / 2 + 0.004);
  group.add(front);

  const anchors: PartAnchor[] = [
    {
      id: 'body',
      pos: new Vector3(0, legDrop + h + 0.03, 0),
      normal: new Vector3(0, 1, 0),
      short: spec.marking,
      label: `Stacked box film capacitor (${spec.marking})`,
      what: 'Non-polar plastic-film box capacitor. Can be fitted either way round; very long-lived.',
    },
    {
      id: 'lead',
      pos: new Vector3(-pitch / 2, legDrop * 0.45, 0),
      short: 'Lead',
      label: `Radial lead (${d.pitch} mm pitch)`,
      what: 'Non-polarised radial wire leads.',
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.w, height: d.legDrop + d.h, depth: d.d },
  };
}

function buildDippedFilmOrMica(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const isMica = spec.packageId === 'cap-mica';
  const d = isMica ? CAP_NON_POLAR.silverMica : CAP_NON_POLAR.dippedFilm;
  const w = d.w * MM;
  const h = d.h * MM;
  const depth = d.d * MM;
  const pitch = d.pitch * MM;
  const legDrop = d.legDrop * MM;
  const leadR = (d.leadDia / 2) * MM;

  const palette = isMica
    ? { hex: '#5f2523', col: 0x5f2523, ink: '#efe7dc', rough: 0.2 }
    : spec.filmStyle === 'mylar-green'
      ? { hex: '#1e6e43', col: 0x1e6e43, ink: '#e8f1eb', rough: 0.24 }
      : spec.filmStyle === 'pp-terracotta'
        ? { hex: '#9e3b24', col: 0x9e3b24, ink: '#f2e8dc', rough: 0.24 }
        : { hex: '#6e3422', col: 0x6e3422, ink: '#f2e8dc', rough: 0.24 };

  const group = new Group();
  group.name = spec.packageId;

  const coatMat = resinCoatMat(res, palette.col, palette.rough);
  const printMat = capPrintMat(res, palette.hex, palette.ink, spec.marking, spec.subMarking, palette.rough);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Glossy dipped pillow body (squashed rounded ellipsoid-pillow + flared dipped lead shoulders)
  const pillow = rbox(w, h, depth, Math.min(w, depth) * 0.42, 4);
  batch.add(coatMat, pillow, xf(0, legDrop + h / 2, 0));

  for (const sx of [-1, 1]) {
    // Epoxy meniscus flare around lead exit
    const flare = new CylinderGeometry(leadR * 2.1, leadR * 1.15, h * 0.22, 12);
    batch.add(coatMat, flare, xf(sx * (pitch / 2), legDrop + h * 0.02, 0));
    // Radial wire lead
    batch.add(leadMat, new CylinderGeometry(leadR, leadR, legDrop + 0.04, 10), xf(sx * (pitch / 2), legDrop / 2, 0));
  }
  batch.build(group, 'cap-dipped');

  // Marking decal on front face
  const face = new Mesh(new PlaneGeometry(w * 0.66, h * 0.56), printMat);
  face.position.set(0, legDrop + h / 2, depth / 2 + 0.004);
  group.add(face);

  const anchors: PartAnchor[] = [
    {
      id: 'body',
      pos: new Vector3(0, legDrop + h + 0.03, 0),
      normal: new Vector3(0, 1, 0),
      short: spec.marking,
      label: isMica ? `Silver-mica body (${spec.marking})` : `Dipped film body (${spec.marking})`,
      what: 'Non-polarised dipped capacitor. Either lead can go in either hole.',
    },
    {
      id: 'lead',
      pos: new Vector3(-pitch / 2, legDrop * 0.45, 0),
      short: 'Lead',
      label: 'Non-polar radial lead',
      what: `${d.pitch} mm lead pitch. No polarity.`,
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.w, height: d.legDrop + d.h, depth: d.d },
  };
}

function buildCeramicDisc(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const isSafety = spec.packageId === 'cap-ceramic-safety';
  const d = isSafety ? CAP_NON_POLAR.ceramicSafety : CAP_NON_POLAR.ceramicDisc;
  const r = (d.dia / 2) * MM;
  const thick = d.thick * MM;
  const pitch = d.pitch * MM;
  const legDrop = d.legDrop * MM;
  const leadR = (d.leadDia / 2) * MM;
  const centerY = legDrop + r * 0.92;

  const col = isSafety ? 0x1e5ca8 : 0xc88743;
  const hex = isSafety ? '#1e5ca8' : '#c88743';
  const ink = isSafety ? '#eef4fb' : '#261a10';

  const group = new Group();
  group.name = spec.packageId;

  const coatMat = resinCoatMat(res, col, 0.34);
  const printMat = capPrintMat(res, hex, ink, spec.marking, spec.subMarking, 0.34);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  // Lenticular dipped disc (squashed sphere flattened along Z)
  const disc = new SphereGeometry(r, 28, 18);
  batch.add(coatMat, disc, xf(0, centerY, 0, 0, 0, 0, 1, 1, (thick / 2) / r));

  // Dipped shoulder collars + crimped radial legs
  for (const sx of [-1, 1]) {
    const startX = sx * Math.min(pitch * 0.42, r * 0.52);
    const targetX = sx * (pitch / 2);
    const collar = new CylinderGeometry(leadR * 2.2, leadR * 1.15, r * 0.46, 12);
    batch.add(coatMat, collar, xf(startX, legDrop + r * 0.14, 0));

    const wire = bentWire(
      [
        new Vector3(startX, legDrop + r * 0.35, 0),
        new Vector3(startX, legDrop * 0.85, 0),
        new Vector3(targetX, legDrop * 0.62, 0),
        new Vector3(targetX, 0, 0),
      ],
      leadR,
      14,
      10,
    );
    batch.add(leadMat, wire);
  }
  batch.build(group, 'cap-disc');

  // Printed code on flat front disc face
  const face = new Mesh(new CircleGeometry(r * 0.68, 24), printMat);
  face.position.set(0, centerY, thick * 0.49 + 0.004);
  group.add(face);

  const anchors: PartAnchor[] = [
    {
      id: 'disc',
      pos: new Vector3(0, centerY + r + 0.03, 0),
      normal: new Vector3(0, 1, 0),
      short: isSafety ? 'Y2 Safety' : spec.marking,
      label: isSafety ? 'Mains safety-rated ceramic disc' : `Ceramic disc (${spec.marking})`,
      what: isSafety
        ? 'Across-the-line / mains-isolation safety capacitor (blue disc). Replace only with an identical X1/Y2 safety-rated part.'
        : 'Small non-polarised ceramic disc capacitor. Either lead goes in either hole.',
      danger: isSafety,
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: Math.max(d.dia, d.pitch + 1), height: d.legDrop + d.dia, depth: d.thick },
  };
}

function buildTubularCeramic(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const d = CAP_NON_POLAR.ceramicTubular;
  const len = d.bodyLen * MM;
  const r = (d.dia / 2) * MM;
  const pitchHalf = (d.pitch / 2) * MM;
  const leadR = (d.leadDia / 2) * MM;
  const bodyCenterY = d.legDrop * MM;

  const group = new Group();
  group.name = 'cap-ceramic-tubular';

  const coatMat = resinCoatMat(res, 0xd49c54, 0.3);
  const leadMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  const profile: [number, number][] = [
    [0, -len / 2],
    [r * 0.72, -len / 2],
    [r, -len * 0.36],
    [r, len * 0.36],
    [r * 0.72, len / 2],
    [0, len / 2],
  ];
  batch.add(coatMat, latheY(profile, 24), xf(0, bodyCenterY, 0, 0, 0, -Math.PI / 2));
  batch.add(leadMat, axialLead(-1, len / 2, pitchHalf, bodyCenterY, 0, leadR));
  batch.add(leadMat, axialLead(1, len / 2, pitchHalf, bodyCenterY, 0, leadR));
  batch.build(group, 'cap-tubular');

  const anchors: PartAnchor[] = [
    {
      id: 'body',
      pos: new Vector3(0, bodyCenterY + r + 0.03, 0),
      normal: new Vector3(0, 1, 0),
      short: spec.marking,
      label: `Tubular ceramic capacitor (${spec.marking})`,
      what: 'Axial-lead cylindrical ceramic capacitor (looks like a tiny smooth resistor without colour bands). Non-polar.',
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.pitch + d.leadDia, height: d.legDrop + d.dia / 2, depth: d.dia },
  };
}

function buildMlccChip(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  const sizeKey = spec.chipSize ?? '0805';
  const d = CHIP_SMD[sizeKey];
  const l = d.l * MM;
  const w = d.w * MM;
  const h = d.h * MM;
  const term = d.term * MM;

  const group = new Group();
  group.name = 'cap-mlcc-chip';

  // Authentic unmarked tan-brown multilayer ceramic body + shiny nickel/tin end caps
  const bodyMat = resinCoatMat(res, 0x9b6d43, 0.32);
  const termMat = tinnedLeadMat(res);
  const batch = new PartBatcher();

  batch.add(bodyMat, new BoxGeometry(l - term * 1.6, h * 0.96, w * 0.96), xf(0, h / 2, 0));
  for (const sx of [-1, 1]) {
    batch.add(termMat, rbox(term, h, w, 0.004, 2), xf(sx * (l / 2 - term / 2), h / 2, 0));
  }
  batch.build(group, 'cap-mlcc');

  const anchors: PartAnchor[] = [
    {
      id: 'body',
      pos: new Vector3(0, h + 0.02, 0),
      normal: new Vector3(0, 1, 0),
      short: spec.marking,
      label: `Unmarked ${sizeKey} MLCC (${spec.marking})`,
      what: 'Multilayer ceramic chip capacitors carry no printed value on the body. Non-polarised.',
    },
  ];

  return {
    group,
    anchors,
    dimensionsMm: { width: d.l, height: d.h, depth: d.w },
  };
}

export function buildCapacitor(spec: ResolvedPackage, res: PartResources): BuilderOutput {
  switch (spec.packageId) {
    case 'cap-el-coin':
      return buildCoinBackupCap(spec, res);
    case 'cap-film-box':
      return buildBoxFilmCap(spec, res);
    case 'cap-film-dipped':
    case 'cap-mica':
      return buildDippedFilmOrMica(spec, res);
    case 'cap-ceramic-disc':
    case 'cap-ceramic-safety':
      return buildCeramicDisc(spec, res);
    case 'cap-ceramic-tubular':
      return buildTubularCeramic(spec, res);
    case 'cap-mlcc-chip':
      return buildMlccChip(spec, res);
    default:
      return buildElectrolyticCan(spec, res);
  }
}
