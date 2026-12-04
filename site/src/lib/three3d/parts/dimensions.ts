/*
 * Pure real-world mm dimension estimator for any ResolvedPackage (no three.js imports).
 * Lets the SVG poster and fallback view display dimensions in mm before the lazy 3D chunk loads.
 */
import {
  CAP_ELECTROLYTIC,
  CAP_NON_POLAR,
  CHIP_SMD,
  DIODE_OUTLINES,
  IC_OUTLINES,
  OTHER_OUTLINES,
  RESISTOR_AXIAL,
  RESISTOR_CERAMIC,
  SEMI_OUTLINES,
} from './measurements.ts';
import type { PartDimensionsMm, ResolvedPackage } from './types.ts';

function round1(n: number): number {
  return Math.round(n * 10) / 10;
}

export function estimateDimensionsMm(spec: ResolvedPackage): PartDimensionsMm {
  switch (spec.packageId) {
    case 'resistor-axial-carbon':
    case 'resistor-axial-fp':
    case 'resistor-axial-fusible':
    case 'resistor-axial-mox':
    case 'resistor-axial-metal-film': {
      const w = spec.watts ?? 0.25;
      const d =
        spec.leadPitchMm === 5.0 || w <= 0.17 ? RESISTOR_AXIAL.compact
          : w >= 2 ? RESISTOR_AXIAL.twoW
            : w >= 1 ? RESISTOR_AXIAL.oneW
              : w >= 0.5 ? RESISTOR_AXIAL.halfW
                : RESISTOR_AXIAL.quarterW;
      const pitch = spec.leadPitchMm ?? d.pitch;
      return { width: round1(pitch + d.leadDia), height: round1(d.legDrop + d.endDia / 2), depth: round1(d.endDia) };
    }
    case 'resistor-ceramic-ww': {
      const d = RESISTOR_CERAMIC.ww5W;
      return { width: d.pitch, height: round1(d.legDrop + d.h / 2), depth: d.d };
    }
    case 'resistor-ceramic-dual': {
      const d = RESISTOR_CERAMIC.dualPlate5W;
      return { width: d.w, height: round1(d.legDrop + d.standoff + d.h), depth: d.d };
    }
    case 'resistor-chip':
    case 'cap-mlcc-chip': {
      const d = CHIP_SMD[spec.chipSize ?? '0805'];
      return { width: d.l, height: d.h, depth: d.w };
    }
    case 'cap-el-radial':
    case 'cap-el-snapin':
    case 'cap-el-bipolar': {
      const sz = CAP_ELECTROLYTIC.caseSize(spec.numericValue ?? 47, spec.volts ?? 50);
      const leg = sz.snapIn ? 6.0 : 12.0;
      return { width: sz.dia, height: round1(sz.h + leg), depth: sz.dia };
    }
    case 'cap-el-coin': {
      const d = CAP_ELECTROLYTIC.coinBackup;
      return { width: d.dia, height: round1(d.h + d.legDrop), depth: d.dia };
    }
    case 'cap-film-box': {
      const d = (spec.numericValue ?? 0.1) >= 0.22 ? CAP_NON_POLAR.boxFilmLarge : CAP_NON_POLAR.boxFilmSmall;
      return { width: d.w, height: round1(d.h + d.legDrop), depth: d.d };
    }
    case 'cap-film-dipped': {
      const d = CAP_NON_POLAR.dippedFilm;
      return { width: d.w, height: round1(d.h + d.legDrop), depth: d.d };
    }
    case 'cap-mica': {
      const d = CAP_NON_POLAR.silverMica;
      return { width: d.w, height: round1(d.h + d.legDrop), depth: d.d };
    }
    case 'cap-ceramic-disc': {
      const d = CAP_NON_POLAR.ceramicDisc;
      return { width: d.dia, height: round1(d.dia + d.legDrop), depth: d.thick };
    }
    case 'cap-ceramic-safety': {
      const d = CAP_NON_POLAR.ceramicSafety;
      return { width: d.dia, height: round1(d.dia + d.legDrop), depth: d.thick };
    }
    case 'cap-ceramic-tubular': {
      const d = CAP_NON_POLAR.ceramicTubular;
      return { width: d.pitch, height: round1(d.legDrop + d.dia / 2), depth: d.dia };
    }
    case 'semi-to92': {
      const d = SEMI_OUTLINES.to92;
      return { width: d.w, height: round1(d.legLen + d.h), depth: d.d };
    }
    case 'semi-to92-mod': {
      const d = SEMI_OUTLINES.to92Mod;
      return { width: d.w, height: round1(d.legLen + d.h), depth: d.d };
    }
    case 'semi-sot23': {
      const d = SEMI_OUTLINES.sot23;
      return { width: d.w, height: round1(d.h + 0.1), depth: d.spanD };
    }
    case 'semi-sc71': {
      const d = SEMI_OUTLINES.sc71;
      return { width: d.w, height: round1(d.legLen + d.h), depth: d.d };
    }
    case 'semi-to126': {
      const d = SEMI_OUTLINES.to126;
      return { width: d.w, height: round1(d.legLen + d.h), depth: d.d };
    }
    case 'semi-to220':
    case 'semi-to220f': {
      const d = SEMI_OUTLINES.to220;
      return { width: d.w, height: round1(d.legLen + d.bodyH + d.tabH), depth: d.d };
    }
    case 'semi-to220f-4': {
      const d = SEMI_OUTLINES.to220f4;
      return { width: d.w, height: round1(d.legLen + d.bodyH + d.tabH), depth: d.d };
    }
    case 'semi-to3p': {
      const d = SEMI_OUTLINES.to3p;
      return { width: d.w, height: round1(d.legLen + d.h), depth: d.d };
    }
    case 'semi-to3pl': {
      const d = SEMI_OUTLINES.to3pl;
      return { width: d.w, height: round1(d.legLen + d.h), depth: d.d };
    }
    case 'semi-mt200': {
      const d = SEMI_OUTLINES.mt200;
      return { width: d.w, height: round1(d.legLen + d.h), depth: d.d };
    }
    case 'diode-do35': {
      const d = DIODE_OUTLINES.do35;
      return { width: round1(d.pitch + d.leadDia), height: round1(d.legDrop + d.dia / 2), depth: d.dia };
    }
    case 'diode-do41': {
      const d = DIODE_OUTLINES.do41;
      return { width: round1(d.pitch + d.leadDia), height: round1(d.legDrop + d.dia / 2), depth: d.dia };
    }
    case 'diode-sod323': {
      const d = DIODE_OUTLINES.sod323;
      return { width: d.totalL, height: round1(d.bodyH + 0.08), depth: d.bodyW };
    }
    case 'diode-bridge-dip4': {
      const d = DIODE_OUTLINES.bridgeDip4;
      return { width: d.w, height: round1(d.legDrop + d.h), depth: d.pitchZ };
    }
    case 'diode-bridge-sip4': {
      const isLarge = /D15XB|RBV1306/i.test(spec.marking);
      const d = isLarge ? DIODE_OUTLINES.bridgeSip4Large : DIODE_OUTLINES.bridgeSip4;
      return { width: d.w, height: round1(d.legLen + d.h), depth: d.d };
    }
    case 'ic-dip': {
      const pins = spec.pinCount ?? 16;
      const d = IC_OUTLINES.dip;
      const pitch = spec.shrinkPitch ? d.shrinkPitch : d.stdPitch;
      const perSide = Math.max(4, Math.round(pins / 2));
      const rowSpan = pins >= 64 ? d.sdip64RowSpan : pins >= 24 ? d.wideRowSpan : d.narrowRowSpan;
      const bodyL = round1((perSide - 1) * pitch + 3.0);
      return { width: bodyL, height: round1(d.bodyH + d.legLen), depth: rowSpan };
    }
    case 'ic-sip': {
      const pins = spec.pinCount ?? 8;
      const d = IC_OUTLINES.sip;
      return { width: round1((pins - 1) * d.pitch + 2.4), height: round1(d.bodyH + d.legLen), depth: d.bodyD };
    }
    case 'ic-sop': {
      const pins = spec.pinCount ?? 16;
      const d = IC_OUTLINES.sop;
      const pitch = spec.shrinkPitch ? d.vsopPitch : d.stdPitch;
      const perSide = Math.max(4, Math.round(pins / 2));
      const bodyW = pins >= 32 ? d.soic32BodyW : pins >= 24 ? d.wideBodyW : d.narrowBodyW;
      return { width: round1((perSide - 1) * pitch + 1.8), height: round1(d.bodyH + d.standoff), depth: round1(bodyW + d.footLen * 2) };
    }
    case 'ic-qfp': {
      const pins = spec.pinCount ?? 80;
      const d = IC_OUTLINES.qfp.byPins(pins, spec.qfpSides);
      return { width: round1(d.bw + d.footLen * 2), height: d.bh, depth: round1(d.bd + d.footLen * 2) };
    }
    case 'fuse-glass-5x20': {
      const d = OTHER_OUTLINES.fuse5x20;
      return { width: d.len, height: d.dia, depth: d.dia };
    }
    case 'relay-pcb': {
      const d = OTHER_OUTLINES.relayPcb;
      return { width: d.w, height: round1(d.h + d.pinLen), depth: d.d };
    }
    case 'crystal-hc49': {
      const d = OTHER_OUTLINES.crystalHc49;
      return { width: d.flangeL, height: round1(d.flangeH + d.canH + d.legLen), depth: d.flangeW };
    }
    case 'resonator-ceramic': {
      const d = OTHER_OUTLINES.resonatorCeramic;
      return { width: d.w, height: round1(d.h + d.legLen), depth: d.d };
    }
    case 'trimmer-pot': {
      const d = OTHER_OUTLINES.trimmerPot;
      return { width: d.w, height: round1(d.h + d.legLen), depth: d.d };
    }
    case 'pot-rotary': {
      const d = OTHER_OUTLINES.potRotary;
      return { width: d.bodyW, height: round1(d.bodyH + d.pinLen), depth: round1(d.bodyD + d.bushLen + d.shaftLen) };
    }
    case 'coil-air': {
      const d = OTHER_OUTLINES.coilAir;
      return { width: d.len, height: round1(d.outerDia + d.legDrop), depth: d.outerDia };
    }
    case 'coil-inductor': {
      const d = OTHER_OUTLINES.coilDrum;
      return { width: d.dia, height: round1(d.h + d.legDrop), depth: d.dia };
    }
    case 'posistor-disc': {
      const d = OTHER_OUTLINES.posistorDisc;
      return { width: d.dia, height: round1(d.dia + d.legDrop), depth: d.thick };
    }
  }
}

export function formatDimensionsMm(d: PartDimensionsMm): string {
  const fmt = (n: number) => (Number.isInteger(n) ? `${n}` : n.toFixed(1));
  return `${fmt(d.width)} × ${fmt(d.height)} × ${fmt(d.depth)} mm`;
}
