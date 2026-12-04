/*
 * Public entry point for DSP-A1 3D electronic component package builders.
 * Pure three.js geometry builders: no renderer, no React, no DOM lifecycle.
 *
 * Main API:
 *   buildPart({ type, desc, partNo, value, rating, model, ref, showCoin }) -> BuiltPart | null
 *   resolvePartPackage(input) -> ResolvedPackage | null  (also re-exported from ./resolve.ts with zero three.js)
 */
import { Box3, Group, Vector3 } from 'three';
import { buildCapacitor } from './builders/capacitors.ts';
import type { BuilderOutput, PartAnchor } from './builders/common.ts';
import { buildIc } from './builders/ics.ts';
import { buildCoinReference as buildCoinMesh, buildOther } from './builders/other.ts';
import { buildResistor } from './builders/resistors.ts';
import { buildSemiconductor } from './builders/semiconductors.ts';
import { measureGroupStats } from './geom.ts';
import { PartResources } from './materials.ts';
import { COIN_REF, MM } from './measurements.ts';
import { resolvePartPackage } from './resolve.ts';
import type { PackageId, PartDimensionsMm, PartInput, ResolvedPackage } from './types.ts';

export type { PartAnchor } from './builders/common.ts';
export * from './measurements.ts';
export * from './resistorCode.ts';
export { resolvePartPackage } from './resolve.ts';
export * from './semisDb.ts';
export * from './types.ts';

export interface BuiltPart {
  /** Three.js Group containing the procedural part meshes, resting with its base at y = 0. */
  group: Group;
  /** Lead and landmark anchors in the Group's local space (compatible with anchors.ts / HotspotLayer). */
  anchors: PartAnchor[];
  /** Plain human-readable caption describing the package and key markings. */
  caption: string;
  /** Resolved canonical package id. */
  packageId: PackageId;
  /** Full resolved metadata (value, pinout, caution, outline citation). */
  spec: ResolvedPackage;
  /** Physical bounding dimensions in real millimetres. */
  dimensionsMm: PartDimensionsMm;
  /** Recommended orbit target point (center of mass of the part in local space). */
  center: Vector3;
  /** Recommended camera distance for a 28-deg vertical FOV to fill ~62% of the viewport cleanly. */
  cameraDistance: number;
  /** Triangle and draw-call counts for this built part. */
  stats: { triangles: number; drawCalls: number };
  /** Dispose every BufferGeometry, Material, and CanvasTexture created for this part. */
  dispose(): void;
}

/**
 * Build a 3D Three.js Group, lead anchors, and caption for any supported DSP-A1 part.
 * Returns null for mechanical hardware, board assemblies, connectors, and unknown types.
 */
export function buildPart(input: PartInput): BuiltPart | null {
  const spec = resolvePartPackage(input);
  if (!spec) return null;

  const res = new PartResources();
  let built: BuilderOutput;

  switch (spec.family) {
    case 'resistor':
      built = buildResistor(spec, res);
      break;
    case 'capacitor':
      built = buildCapacitor(spec, res);
      break;
    case 'transistor':
    case 'diode':
      built = buildSemiconductor(spec, res);
      break;
    case 'ic':
      built = buildIc(spec, res);
      break;
    default:
      built = buildOther(spec, res);
      break;
  }

  // Optional 1:1 scale reference coin placed neatly beside the part
  if (input.showCoin) {
    const coin = buildCoinMesh(res);
    const partHalfW = (built.dimensionsMm.width / 2) * MM;
    const coinR = (COIN_REF.diameter / 2) * MM;
    const gap = Math.max(0.25, partHalfW * 0.25);
    coin.position.set(partHalfW + coinR + gap, 0, 0);
    built.group.add(coin);
    built.anchors.push({
      id: 'scale-coin',
      pos: new Vector3(coin.position.x, COIN_REF.thickness * MM + 0.05, coinR * 0.78),
      normal: new Vector3(0, 1, 0),
      short: '24 mm coin',
      label: '24 mm scale reference coin',
      what: 'Shown at true 1:1 physical scale next to the component (about the size of a US quarter or EUR 1 coin).',
    });
  }

  // Compute exact bounding box center and framing distance
  const box = new Box3().setFromObject(built.group);
  const center = new Vector3();
  const size = new Vector3();
  box.getCenter(center);
  box.getSize(size);
  const radius = Math.max(size.length() * 0.5, 0.12);
  // 28 deg vertical FOV -> sin(14 deg) ~ 0.242; multiply by 1.35 breathing room
  const cameraDistance = Math.max(radius / Math.sin((14 * Math.PI) / 180) * 1.15, 0.55);

  const stats = measureGroupStats(built.group);

  const dispose = () => {
    built.group.traverse((obj) => {
      if ('geometry' in obj && obj.geometry && typeof (obj.geometry as { dispose?: () => void }).dispose === 'function') {
        (obj.geometry as { dispose: () => void }).dispose();
      }
    });
    res.dispose();
  };

  return {
    group: built.group,
    anchors: built.anchors,
    caption: spec.caption,
    packageId: spec.packageId,
    spec,
    dimensionsMm: built.dimensionsMm,
    center,
    cameraDistance,
    stats,
    dispose,
  };
}

/** Build a standalone 24 mm scale reference coin Group (with its own dispose). */
export function buildCoinReference(): { group: Group; dispose(): void } {
  const res = new PartResources();
  const group = buildCoinMesh(res);
  return {
    group,
    dispose() {
      group.traverse((obj) => {
        if ('geometry' in obj && obj.geometry && typeof (obj.geometry as { dispose?: () => void }).dispose === 'function') {
          (obj.geometry as { dispose: () => void }).dispose();
        }
      });
      res.dispose();
    },
  };
}

/**
 * Representative real DSP-A1 parts spanning every supported package family.
 * Used by site/dev-3d/parts.html for visual verification and side-by-side comparison.
 */
export const PART_SHOWCASE_SAMPLES: readonly { title: string; input: PartInput }[] = [
  // Resistors
  { title: 'R.CAR 1/4W 10kΩ', input: { type: 'R.CAR', partNo: 'HJ357100', value: '10KΩ', rating: '1/4W', desc: '10KΩ 1/4W' } },
  { title: 'R.CAR.FP 180Ω', input: { type: 'R.CAR.FP', partNo: 'HV455180', value: '180Ω', rating: '1/4W', desc: '180Ω 1/4W' } },
  { title: 'R.FUS 3.3kΩ', input: { type: 'R.FUS', partNo: 'VK189500', value: '3.3KΩ', rating: '1/4W', desc: '3.3KΩ 1/4W' } },
  { title: 'R.MTL.OXD 27Ω 2W', input: { type: 'R.MTL.OXD', partNo: 'HL324270', value: '27Ω', rating: '2W', desc: '27Ω 2W' } },
  { title: 'R.MTL.FLM 4.7Ω 1W', input: { type: 'R.MTL.FLM', partNo: 'VP939700', value: '4.7Ω', rating: '1W', desc: '4.7Ω 1W' } },
  { title: 'R.WW 0.22Ω 5W', input: { type: 'R.WW', partNo: 'HZ003050', value: '0.22Ω', rating: '5W', desc: '0.22Ω 5W' } },
  { title: 'R.MTL.PLAT 0.22×2', input: { type: 'R.MTL.PLAT', partNo: 'VJ787600', value: '0.22Ω+0.22', rating: '5W', desc: '0.22Ω+0.22 5W' } },
  { title: 'R.CAR.CHP 4.7Ω', input: { type: 'R.CAR.CHP', partNo: 'RD253470', value: '4.7Ω', rating: '1/10W', desc: '4.7Ω 1/10W' } },
  // Capacitors
  { title: 'C.EL 47µF 50V', input: { type: 'C.EL', partNo: 'Vi846100', value: '47µF', rating: '50V', desc: '47µF 50V' } },
  { title: 'C.EL 4700µF 45V', input: { type: 'C.EL', partNo: 'VG875500', value: '4700µF', rating: '45V', desc: '4700µF 45V' } },
  { title: 'C.EL 27000µF 71V', input: { type: 'C.EL', partNo: 'VZ726000', value: '27000µF', rating: '71V', desc: '27000µF 71V' } },
  { title: 'C.EL Bipolar NP', input: { type: 'C.EL', value: '10µF', rating: '50V', desc: '10µF 50V NP Bipolar' } },
  { title: 'C21 0.047F 5.5V', input: { type: 'C.EL', ref: 'C21', partNo: 'VU545000', value: '47000µF', rating: '5.5V', desc: '47000µF 5.5V' } },
  { title: 'C.MYLAR.ML Box', input: { type: 'C.MYLAR.ML', partNo: 'VR168300', desc: 'ECQ-V1H104JL3', value: '0.1µF', rating: '50V' } },
  { title: 'C.MYLAR Dipped', input: { type: 'C.MYLAR', partNo: 'UA654470', value: '0.047µF', rating: '50V', desc: '0.047µF 50V' } },
  { title: 'C.CE Ceramic Disc', input: { type: 'C.CE', partNo: 'FG214100', value: '0.01µF', rating: '50V', desc: '0.01µF 50V' } },
  { title: 'C.CE.SAFTY Y2', input: { type: 'C.CE.SAFTY', value: '0.01µF', rating: '250V', desc: '0.01µF 250V' } },
  { title: 'C.CE.TUBLR 0.1µF', input: { type: 'C.CE.TUBLR', partNo: 'VH053100', value: '0.1µF', rating: '50V', desc: '0.1µF 50V' } },
  { title: 'C.MICA 22pF 500V', input: { type: 'C.MICA', partNo: 'FU351220', value: '22pF', rating: '500V', desc: '22pF 500V' } },
  { title: 'C.CE.M.CHP MLCC', input: { type: 'C.CE.M.CHP', partNo: 'UB245100', value: '0.1µF', rating: '25V', desc: '0.1µF 25V' } },
  // Transistors & Regulators
  { title: 'TO-92 2SC1815', input: { type: 'TR', model: '2SC1815', desc: '2SC1815 Y' } },
  { title: 'TO-92MOD 2SC2705', input: { type: 'TR', model: '2SC2705', desc: '2SC2705 O,Y' } },
  { title: 'SOT-23 2SC2412K', input: { type: 'TR.CHP', model: '2SC2412K', desc: '2SC2412K Q,R,S' } },
  { title: 'SC-71 2SC4488', input: { type: 'TR', model: '2SC4488', desc: '2SC4488 S,T' } },
  { title: 'TO-126 2SC1846', input: { type: 'TR', model: '2SC1846', desc: '2SC1846 S' } },
  { title: 'TO-220 Metal Tab', input: { type: 'TO-220', model: '2SD2396', desc: 'TO-220' } },
  { title: 'TO-220F 2SC4793', input: { type: 'TR', model: '2SC4793', desc: '2SC4793' } },
  { title: 'TO-220F-4 PQ05RF1', input: { type: 'IC', model: 'PQ05RF1', desc: 'PQ05RF1' } },
  { title: 'TO-3P 2SC4467', input: { type: 'TR', model: '2SC4467', desc: '2SC4467 O,P,Y' } },
  { title: 'TO-3P(L) 2SC5200', input: { type: 'TR', model: '2SC5200', desc: '2SC5200 O,R' } },
  { title: 'MT-200 2SC2922', input: { type: 'MT-200', model: '2SC2922', desc: '2SC2922' } },
  // Diodes & Bridges
  { title: 'DO-35 1SS133', input: { type: 'DIODE', model: '1SS133', desc: '1SS133' } },
  { title: 'DO-41 1SR139-400', input: { type: 'DIODE', model: '1SR139-400', desc: '1SR139-400' } },
  { title: 'SOD-323 1SS355', input: { type: 'DIODE', model: '1SS355', desc: '1SS355' } },
  { title: 'DIP-4 S1NB20', input: { type: 'DIODE.BRG', model: 'S1NB20', desc: 'S1NB20 1.0A 200V' } },
  { title: 'SIP-4 D15XB20', input: { type: 'DIODE.BRG', model: 'D15XB20', desc: 'D15XB20' } },
  // ICs
  { title: 'DIP-16 LC7824', input: { type: 'IC', model: 'LC7824', desc: 'LC7824' } },
  { title: 'SDIP-64 HD6473257', input: { type: 'IC', model: 'HD6473257P10', desc: 'HD6473257P10' } },
  { title: 'SIP-8 NJM2068L-D', input: { type: 'IC', model: 'NJM2068L-D', desc: 'NJM2068L-D' } },
  { title: 'SIP-9 uPC4570HA', input: { type: 'IC', model: 'µPC4570HA', desc: 'µPC4570HA' } },
  { title: 'SIP-10 LB1641', input: { type: 'IC', model: 'LB1641', desc: 'LB1641' } },
  { title: 'SOP-16 TC4052BF', input: { type: 'IC', model: 'TC4052BF', desc: 'TC4052BF' } },
  { title: 'QFP-80 HD64F3337', input: { type: 'IC', model: 'HD64F3337YF16', desc: 'HD64F3337YF16' } },
  { title: 'QFP-100 YSS249', input: { type: 'IC', model: 'YSS249', desc: 'YSS249' } },
  // Other
  { title: 'Fuse T5.0A 250V', input: { type: 'FUSE', value: 'T5.0A', rating: '250V', desc: 'T5.0A 250V' } },
  { title: 'Fuse 4A 125V Fast', input: { type: 'FUSE', value: '4A', rating: '125V', desc: '4A 125V' } },
  { title: 'Relay DH24D2-OT', input: { type: 'RELAY', desc: 'DH24D2-OT/M' } },
  { title: 'Crystal 12.288MHz', input: { type: 'RSNR.CRYS', value: '12.288MHz', desc: '12.288MHz' } },
  { title: 'Resonator 8MHz', input: { type: 'RSNR.CE', value: '8MHz', desc: '8MHz' } },
  { title: 'Trimmer B330Ω', input: { type: 'VR.TRIM', value: '330Ω', desc: 'B330Ω' } },
  { title: 'Pot RK16 16kΩ', input: { type: 'VR', value: '16KΩ', desc: '16KΩ' } },
  { title: 'Coil 1.5µH Air', input: { type: 'COIL', value: '1.5µH', desc: '1.5µH' } },
  { title: 'Inductor 68µH', input: { type: 'COIL', value: '68µH', desc: '68µH' } },
  { title: 'Posistor TH601 90°C', input: { type: 'POSISTOR', model: 'PTH9M04 BE', rating: '90°C', desc: 'PTH9M04 BE (90°C)' } },
];
