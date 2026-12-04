/*
 * Pure part-to-package resolver for DSP-A1 parts data, resistor tables, and glossary entries.
 * No three.js imports: safe to call in the main React chunk to decide whether a 3D preview exists.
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
import { computeCap3DigitCode, formatOhms, parseOhms, parseWatts } from './resistorCode.ts';
import { LEADS_BCE, LEADS_BCE_TAB, LEADS_ECB, LEADS_SOT23_BEC, lookupSemi } from './semisDb.ts';
import type { PartInput, ResolvedPackage } from './types.ts';

function parseMicrofarads(raw: string | undefined): number | null {
  if (!raw) return null;
  const m = /(\d+(?:\.\d+)?)\s*(µF|μF|uF|pF|nF|F)\b/i.exec(raw);
  if (!m) return null;
  const n = Number(m[1]);
  if (!Number.isFinite(n)) return null;
  const unit = m[2]!.toLowerCase();
  if (unit === 'pf') return n / 1e6;
  if (unit === 'nf') return n / 1e3;
  if (unit === 'f') return n * 1e6;
  return n;
}

function parseVolts(raw: string | undefined): number | null {
  if (!raw) return null;
  const m = /(\d+(?:\.\d+)?)\s*V\b/i.exec(raw);
  return m ? Number(m[1]) : null;
}

function parseMicrohenries(raw: string | undefined): number | null {
  if (!raw) return null;
  const m = /(\d+(?:\.\d+)?)\s*(µH|μH|uH|mH|H)\b/i.exec(raw);
  if (!m) return null;
  const n = Number(m[1]);
  if (!Number.isFinite(n)) return null;
  const unit = m[2]!.toLowerCase();
  if (unit === 'mh') return n * 1e3;
  if (unit === 'h') return n * 1e6;
  return n;
}

function formatCapShort(uf: number): string {
  if (uf >= 47000) return `${Number((uf / 1e6).toPrecision(3))}F`;
  if (uf >= 1) return `${Number(uf.toPrecision(4))}µF`;
  if (uf >= 0.001) return `${Number(uf.toPrecision(3))}µF`;
  return `${Math.round(uf * 1e6)}pF`;
}

function extractFreq(raw: string): string {
  const m = /(\d+(?:\.\d+)?\s*[kKmM]Hz)/.exec(raw);
  return m ? m[1]!.replace(/\s+/g, '') : raw.trim() || '12.288MHz';
}

function parsePinCountFromText(raw: string, fallback: number): number {
  const m = /\b(8|9|10|14|16|20|22|24|28|30|32|44|64|80|100|128)\b/.exec(raw);
  return m ? Number(m[1]) : fallback;
}

function resolveDirectPackageName(tUpper: string, text: string, input: PartInput): ResolvedPackage | null {
  const model = (input.model ?? input.desc ?? '').split(/\s+/)[0] || '';
  if (/^TO-?3P\(?L\)?$/i.test(tUpper) || /\bTO-?3P\(L\)\b/i.test(tUpper)) {
    const label = model || '2SC5200';
    return {
      packageId: 'semi-to3pl',
      family: 'transistor',
      marking: label,
      caption: `TO-3P(L) power transistor (${label}) with leads B, C, E.`,
      leads: LEADS_BCE_TAB,
      viewNote: 'Marked front face toward you, leads pointing down (left to right).',
      exposedTab: true,
      outlineSource: SEMI_OUTLINES.to3pl.source,
    };
  }
  if (/^TO-?3P$/i.test(tUpper) || /^MT-?100$/i.test(tUpper)) {
    const label = model || '2SC4467';
    return {
      packageId: 'semi-to3p',
      family: 'transistor',
      marking: label,
      caption: `TO-3P power transistor (${label}) with leads B, C, E.`,
      leads: LEADS_BCE_TAB,
      viewNote: 'Marked front face toward you, leads pointing down (left to right).',
      exposedTab: true,
      outlineSource: SEMI_OUTLINES.to3p.source,
    };
  }
  if (/^MT-?200$/i.test(tUpper)) {
    const label = model || '2SC2922';
    return {
      packageId: 'semi-mt200',
      family: 'transistor',
      marking: label,
      caption: `MT-200 high-power audio transistor (${label}) with leads B, C, E.`,
      leads: LEADS_BCE_TAB,
      viewNote: 'Marked front face toward you, leads pointing down (left to right).',
      exposedTab: true,
      outlineSource: SEMI_OUTLINES.mt200.source,
    };
  }
  if (/^TO-?220F-?4$/i.test(tUpper)) {
    return {
      packageId: 'semi-to220f-4',
      family: 'transistor',
      marking: model || 'PQ05RF1',
      caption: '4-lead full-mould TO-220F regulator (1 VIN, 2 VO, 3 GND, 4 VC).',
      leads: lookupSemi('PQ05RF1')!.leads,
      viewNote: 'Marked front face toward you, leads pointing down (left to right).',
      exposedTab: false,
      outlineSource: SEMI_OUTLINES.to220f4.source,
    };
  }
  if (/^TO-?220(F|NIS)$/i.test(tUpper)) {
    const label = model || '2SC4793';
    return {
      packageId: 'semi-to220f',
      family: 'transistor',
      marking: label,
      caption: `Insulated TO-220F power transistor (${label}) with leads B, C, E.`,
      leads: LEADS_BCE,
      viewNote: 'Marked front face toward you, leads pointing down (left to right).',
      exposedTab: false,
      outlineSource: SEMI_OUTLINES.to220.source,
    };
  }
  if (/^TO-?220$/i.test(tUpper)) {
    const label = model || 'TO-220';
    return {
      packageId: 'semi-to220',
      family: 'transistor',
      marking: label,
      caption: `TO-220 metal-tab power transistor (${label}) with leads B, C, E.`,
      leads: LEADS_BCE_TAB,
      viewNote: 'Marked front face toward you, leads pointing down (left to right).',
      exposedTab: true,
      outlineSource: SEMI_OUTLINES.to220.source,
    };
  }
  if (/^TO-?126$/i.test(tUpper)) {
    const label = model || '2SC1846';
    return {
      packageId: 'semi-to126',
      family: 'transistor',
      marking: label,
      caption: `TO-126 medium-power transistor (${label}) with leads E, C, B.`,
      leads: LEADS_ECB,
      viewNote: 'Marked front face toward you, leads pointing down (left to right).',
      exposedTab: false,
      outlineSource: SEMI_OUTLINES.to126.source,
    };
  }
  if (/^SC-?71$/i.test(tUpper) || /^NMP$/i.test(tUpper)) {
    const label = model || '2SC4488';
    return {
      packageId: 'semi-sc71',
      family: 'transistor',
      marking: label,
      caption: `SC-71 / NMP pre-driver transistor (${label}) with leads E, C, B.`,
      leads: LEADS_ECB,
      viewNote: 'Marked front face toward you, leads pointing down (left to right).',
      outlineSource: SEMI_OUTLINES.sc71.source,
    };
  }
  if (/^TO-?92MOD$/i.test(tUpper)) {
    const label = model || '2SC2705';
    return {
      packageId: 'semi-to92-mod',
      family: 'transistor',
      marking: label,
      caption: `TO-92MOD tall small-signal transistor (${label}) with leads E, C, B.`,
      leads: LEADS_ECB,
      viewNote: 'Flat marked face toward you, leads pointing down (left to right).',
      outlineSource: SEMI_OUTLINES.to92Mod.source,
    };
  }
  if (/^TO-?92$/i.test(tUpper)) {
    const label = model || '2SC1815';
    return {
      packageId: 'semi-to92',
      family: 'transistor',
      marking: label,
      caption: `TO-92 small-signal transistor (${label}) with leads E, C, B.`,
      leads: LEADS_ECB,
      viewNote: 'Flat marked face toward you, leads pointing down (left to right).',
      outlineSource: SEMI_OUTLINES.to92.source,
    };
  }
  if (/^SOT-?23$/i.test(tUpper)) {
    const label = model || '2SC2412K';
    return {
      packageId: 'semi-sot23',
      family: 'transistor',
      marking: label,
      caption: `SOT-23 surface-mount transistor (${label}) with leads B, E, C.`,
      leads: LEADS_SOT23_BEC,
      viewNote: 'Top view, 2 leads on the near edge and 1 single lead on the far edge.',
      outlineSource: SEMI_OUTLINES.sot23.source,
    };
  }
  if (/^DO-?35$/i.test(tUpper)) {
    return {
      packageId: 'diode-do35',
      family: 'diode',
      marking: model || '1SS133',
      caption: 'DO-35 axial glass diode with black cathode band.',
      outlineSource: DIODE_OUTLINES.source,
    };
  }
  if (/^DO-?41$/i.test(tUpper)) {
    return {
      packageId: 'diode-do41',
      family: 'diode',
      marking: model || '1SR139',
      caption: 'DO-41 axial moulded diode with silver cathode band.',
      outlineSource: DIODE_OUTLINES.source,
    };
  }
  if (/^SOD-?323$/i.test(tUpper)) {
    return {
      packageId: 'diode-sod323',
      family: 'diode',
      marking: model || '1SS355',
      caption: 'SOD-323 surface-mount diode with cathode band.',
      outlineSource: DIODE_OUTLINES.source,
    };
  }
  if (/^S?DIP(-\d+)?$/i.test(tUpper)) {
    const pins = input.pins ?? parsePinCountFromText(tUpper + ' ' + text, 16);
    const shrink = /^SDIP/i.test(tUpper) || pins >= 20;
    return {
      packageId: 'ic-dip',
      family: 'ic',
      marking: model || `DIP-${pins}`,
      caption: `${pins}-pin ${shrink ? 'shrink ' : ''}DIP IC with pin-1 notch and index dot.`,
      pinCount: pins,
      shrinkPitch: shrink,
      outlineSource: IC_OUTLINES.dip.source,
    };
  }
  if (/^SIP(-\d+)?$/i.test(tUpper)) {
    const pins = input.pins ?? parsePinCountFromText(tUpper + ' ' + text, 8);
    return {
      packageId: 'ic-sip',
      family: 'ic',
      marking: model || `SIP-${pins}`,
      caption: `${pins}-pin single in-line (SIP) IC with pin-1 index on the left.`,
      pinCount: pins,
      sipIndexStyle: pins === 9 ? 'chamfer' : pins === 10 ? 'notch' : 'dot',
      outlineSource: IC_OUTLINES.sip.source,
    };
  }
  if (/^V?SOP(-\d+)?$/i.test(tUpper)) {
    const pins = input.pins ?? parsePinCountFromText(tUpper + ' ' + text, 16);
    return {
      packageId: 'ic-sop',
      family: 'ic',
      marking: model || `SOP-${pins}`,
      caption: `${pins}-pin surface-mount SOP IC with bevelled pin-1 edge.`,
      pinCount: pins,
      shrinkPitch: /^VSOP/i.test(tUpper) || pins === 24,
      outlineSource: IC_OUTLINES.sop.source,
    };
  }
  if (/^QFP(-\d+)?$/i.test(tUpper)) {
    const pins = input.pins ?? parsePinCountFromText(tUpper + ' ' + text, 80);
    return {
      packageId: 'ic-qfp',
      family: 'ic',
      marking: model || `QFP-${pins}`,
      caption: `${pins}-pin quad flat package (QFP) IC with pin-1 corner mark.`,
      pinCount: pins,
      qfpSides: pins === 100 ? [30, 20] : undefined,
      outlineSource: IC_OUTLINES.qfp.source,
    };
  }
  return null;
}

/**
 * Resolve any DSP-A1 part description/type/partNo into a concrete 3D package spec.
 * Returns null for mechanical hardware, board assemblies, connectors, and unknown types.
 */
export function resolvePartPackage(input: PartInput): ResolvedPackage | null {
  const tRaw = (input.type ?? '').trim();
  const tUpper = tRaw.toUpperCase();
  const desc = (input.desc ?? '').trim();
  const valStr = (input.value ?? '').trim();
  const ratStr = (input.rating ?? '').trim();
  const pn = (input.partNo ?? '').trim().toUpperCase();
  const modelStr = (input.model ?? '').trim();
  const combined = `${valStr} ${ratStr} ${desc} ${modelStr}`.trim();

  // 1. Direct package-name override (useful for glossary cards and demos)
  const direct = resolveDirectPackageName(tUpper, combined, input);
  if (direct) return direct;

  // 2. Check explicit semiconductor lookup first if type is TR / FET / DIODE / IC / C.TRIM or omitted
  if (
    !tUpper ||
    /^(TR|FET|DIOD|IC|C\.TRIM)/.test(tUpper)
  ) {
    const semiHit = lookupSemi(modelStr || desc);
    if (semiHit) {
      const label = (modelStr || desc.split(/\s+/)[0] || '').trim() || tRaw;
      const leadStr = semiHit.leads ? ` (${semiHit.leads.map((l) => l.short).join(', ')})` : '';
      return {
        packageId: semiHit.packageId,
        family:
          semiHit.packageId.startsWith('ic-') ? 'ic'
            : semiHit.packageId.startsWith('diode-') ? 'diode'
              : 'transistor',
        marking: label,
        subMarking: ratStr || undefined,
        caption: `${semiHit.role}: ${label}${leadStr}.`,
        leads: semiHit.leads,
        viewNote: semiHit.viewNote,
        leadDisagreement: semiHit.leadDisagreement,
        exposedTab: semiHit.exposedTab,
        pinCount: semiHit.pinCount,
        shrinkPitch: semiHit.shrinkPitch,
        qfpSides: semiHit.qfpSides,
        sipIndexStyle: semiHit.sipIndexStyle,
        caution: semiHit.caution,
        outlineSource: semiHit.source,
      };
    }
  }

  // 2b. Glossary plain-English concept names
  if (tUpper === 'BRIDGE RECTIFIER') {
    return resolvePartPackage({ ...input, type: 'DIODE.BRG', desc: input.desc || 'D15XB20' });
  }
  if (tUpper === 'CERAMIC RESONATOR') {
    return resolvePartPackage({ ...input, type: 'RSNR.CE', value: '8MHz', desc: '8MHz' });
  }
  if (tUpper === 'RESERVOIR CAPACITOR') {
    return resolvePartPackage({ ...input, type: 'C.EL', value: '27000µF', rating: '71V', desc: '27000µF 71V' });
  }
  if (tUpper === 'ELECTROLYTIC CAPACITOR') {
    return resolvePartPackage({ ...input, type: 'C.EL', value: '47µF', rating: '50V', desc: '47µF 50V' });
  }
  if (tUpper === 'ZENER DIODE') {
    return resolvePartPackage({ ...input, type: 'DIODE.ZENR', model: 'MTZJ5.1B', desc: 'MTZJ5.1B' });
  }
  if (tUpper === 'SPEAKER RELAY') {
    return resolvePartPackage({ ...input, type: 'RELAY', desc: 'DH24D2-OT/M' });
  }
  if (tUpper === 'FUSIBLE RESISTOR') {
    return resolvePartPackage({ ...input, type: 'R.FUS', value: '3.3KΩ', rating: '1/4W', desc: '3.3KΩ 1/4W' });
  }
  if (tUpper === 'FLAME-PROOF RESISTOR' || tUpper === 'FLAMEPROOF RESISTOR') {
    return resolvePartPackage({ ...input, type: 'R.CAR.FP', value: '180Ω', rating: '1/4W', desc: '180Ω 1/4W' });
  }

  // 3. Resistors
  if (/^R\./.test(tUpper) || tUpper === 'RESISTOR') {
    const ohms = parseOhms(valStr || desc) ?? 1000;
    const watts = parseWatts(ratStr || desc) ?? (tUpper === 'R.MTL.OXD' || tUpper === 'R.MTL.FLM' ? 1 : tUpper === 'R.WW' || tUpper === 'R.MTL.PLAT' || tUpper === 'R.TW.CEM' ? 5 : 0.25);

    if (tUpper === 'R.CAR.CHP' || tUpper === 'R.MTL.CHP') {
      const chipSize: '0603' | '0805' | '1206' =
        /1206/.test(combined) ? '1206' : /0603/.test(combined) ? '0603' : '0805';
      const fourDigit = tUpper === 'R.MTL.CHP';
      return {
        packageId: 'resistor-chip',
        family: 'resistor',
        marking: formatOhms(ohms),
        subMarking: `${chipSize} ${watts <= 0.125 ? '1/10W' : `${watts}W`}`,
        caption: `Surface-mount ${chipSize} ${fourDigit ? 'metal-film ' : ''}chip resistor, ${formatOhms(ohms)}.`,
        numericValue: ohms,
        watts,
        tolerancePct: input.tolerancePct ?? (fourDigit ? 1 : 5),
        chipSize,
        outlineSource: CHIP_SMD.source,
      };
    }

    if (tUpper === 'R.MTL.PLAT' || tUpper === 'R.TW.CEM' || /\+/.test(valStr || desc)) {
      const dualOhms = parseOhms(valStr || desc) ?? 0.22;
      const dualLabel = `${formatOhms(dualOhms)}+${formatOhms(dualOhms).replace(/\s*Ω$/, '')}`;
      return {
        packageId: 'resistor-ceramic-dual',
        family: 'resistor',
        marking: `${watts}W ${formatOhms(dualOhms)}×2`,
        subMarking: 'K',
        caption: `Dual ceramic emitter resistor (${dualLabel}, ${watts} W, 3 leads).`,
        numericValue: dualOhms,
        watts,
        dualElement: true,
        outlineSource: RESISTOR_CERAMIC.source,
      };
    }

    if (tUpper === 'R.WW' || watts >= 3) {
      return {
        packageId: 'resistor-ceramic-ww',
        family: 'resistor',
        marking: `${watts}W ${formatOhms(ohms)}`,
        subMarking: 'J',
        caption: `Wirewound ceramic cement power resistor, ${formatOhms(ohms)}, ${watts} W.`,
        numericValue: ohms,
        watts,
        outlineSource: RESISTOR_CERAMIC.source,
      };
    }

    // Axial leaded resistors (carbon, flame-proof, fusible, metal oxide, metal film)
    let packageId: ResolvedPackage['packageId'] = 'resistor-axial-carbon';
    let kindLabel = 'Carbon-film axial resistor';
    let defaultTol = 5;
    if (tUpper === 'R.CAR.FP') {
      packageId = 'resistor-axial-fp';
      kindLabel = 'Flame-proof carbon-film resistor';
    } else if (tUpper === 'R.FUS') {
      packageId = 'resistor-axial-fusible';
      kindLabel = 'Fusible safety resistor';
    } else if (tUpper === 'R.MTL.OXD') {
      packageId = 'resistor-axial-mox';
      kindLabel = 'Metal-oxide power resistor';
    } else if (tUpper === 'R.MTL.FLM') {
      packageId = 'resistor-axial-metal-film';
      kindLabel = 'Metal-film precision resistor';
      defaultTol = 1;
    }

    // Detect Yamaha 5 mm compact pitch (HF45 / HF85 or 1/6W) vs 10 mm standard (HJ35)
    let leadPitchMm: number | undefined;
    if (/^HF(45|85)/.test(pn) || watts <= 0.17 || /\b5\s*mm\b/i.test(combined)) {
      leadPitchMm = 5.0;
    } else if (/^HJ35/.test(pn) || /\b10\s*mm\b/i.test(combined)) {
      leadPitchMm = 10.0;
    }

    const tol = input.tolerancePct ?? defaultTol;
    const wLabel = watts === 0.25 ? '1/4 W' : Math.abs(watts - 1 / 6) < 0.02 ? '1/6 W' : watts === 0.5 ? '1/2 W' : `${watts} W`;
    return {
      packageId,
      family: 'resistor',
      marking: formatOhms(ohms),
      subMarking: `${wLabel} ±${tol}%`,
      caption: `${kindLabel}, ${formatOhms(ohms)}, ${wLabel} (±${tol}%).`,
      numericValue: ohms,
      watts,
      tolerancePct: tol,
      leadPitchMm,
      outlineSource: RESISTOR_AXIAL.source,
    };
  }

  // 4. Capacitors
  if (/^C\./.test(tUpper) || tUpper === 'CAPACITOR' || tUpper === 'C21') {
    const uf = parseMicrofarads(valStr || desc);
    const volts = parseVolts(ratStr || desc) ?? 50;

    // Special case: C21 0.047 F (47000 uF) 5.5 V memory backup coin supercapacitor (VU545000)
    const isCoinBackup =
      tUpper === 'C21' ||
      pn === 'VU545000' ||
      (uf !== null && uf >= 40000 && volts <= 6.5) ||
      (/0\.047\s*F\b/i.test(combined) && volts <= 6.5) ||
      (input.ref?.toUpperCase() === 'C21' && (uf === null || uf >= 10000));
    if (isCoinBackup) {
      return {
        packageId: 'cap-el-coin',
        family: 'capacitor',
        marking: '0.047F 5.5V',
        subMarking: 'BACKUP',
        caption: 'C21 coin-type memory backup supercapacitor (0.047 F / 47000 µF, 5.5 V).',
        numericValue: 47000,
        volts: 5.5,
        outlineSource: CAP_ELECTROLYTIC.source,
      };
    }

    // Electrolytic capacitors (radial, snap-in reservoir, bipolar)
    if (tUpper === 'C.EL' || tUpper === 'C.EL.BP' || tUpper === 'C.A.EL.CHP' || tUpper === 'C.TNTL') {
      const capUf = uf ?? 47;
      const bipolar = tUpper === 'C.EL.BP' || /\b(NP|BP|BIPOLAR|NON-?POLAR)\b/i.test(combined);
      const size = CAP_ELECTROLYTIC.caseSize(capUf, volts);
      const valText = formatCapShort(capUf);
      if (bipolar) {
        return {
          packageId: 'cap-el-bipolar',
          family: 'capacitor',
          marking: valText,
          subMarking: `${volts}V NP`,
          caption: `Bipolar (non-polar) electrolytic capacitor, ${valText} ${volts} V (marked NP, no polarity stripe).`,
          numericValue: capUf,
          volts,
          bipolar: true,
          outlineSource: CAP_ELECTROLYTIC.source,
        };
      }
      if (size.snapIn) {
        return {
          packageId: 'cap-el-snapin',
          family: 'capacitor',
          marking: valText,
          subMarking: `${volts}V`,
          caption: `Large snap-in reservoir electrolytic capacitor, ${valText} ${volts} V (Ø${size.dia}×${size.h} mm).`,
          numericValue: capUf,
          volts,
          outlineSource: CAP_ELECTROLYTIC.source,
        };
      }
      return {
        packageId: 'cap-el-radial',
        family: 'capacitor',
        marking: valText,
        subMarking: `${volts}V`,
        caption: `Radial electrolytic capacitor, ${valText} ${volts} V (Ø${size.dia}×${size.h} mm). Stripe marks the minus leg.`,
        numericValue: capUf,
        volts,
        outlineSource: CAP_ELECTROLYTIC.source,
      };
    }

    // MLCC surface-mount chip ceramic
    if (tUpper === 'C.CE.M.CHP' || tUpper === 'C.CE.CHP') {
      const capUf = uf ?? 0.1;
      return {
        packageId: 'cap-mlcc-chip',
        family: 'capacitor',
        marking: formatCapShort(capUf),
        subMarking: `${volts}V`,
        caption: `Surface-mount MLCC chip capacitor, ${formatCapShort(capUf)} ${volts} V (unmarked ceramic body).`,
        numericValue: capUf,
        volts,
        chipSize: '0805',
        outlineSource: CHIP_SMD.source,
      };
    }

    // Stacked box film (ECQ-V / C.MYLAR.ML / C.POLY / C.MP)
    if (tUpper === 'C.MYLAR.ML' || tUpper === 'C.POLY' || tUpper === 'C.MP' || /ECQ-?V/i.test(combined)) {
      const capUf = uf ?? (/104/.test(combined) ? 0.1 : 0.047);
      const code = computeCap3DigitCode(capUf);
      return {
        packageId: 'cap-film-box',
        family: 'capacitor',
        marking: `${code}J`,
        subMarking: `${volts}V`,
        caption: `Stacked box film capacitor, ${formatCapShort(capUf)} ${volts} V (marked ${code}J).`,
        numericValue: capUf,
        volts,
        filmStyle: tUpper === 'C.MYLAR.ML' ? 'box-red' : 'box-grey',
        outlineSource: CAP_NON_POLAR.source,
      };
    }

    // Dipped film (C.MYLAR, C.POL, C.PP, C.PLS, C.PAPER)
    if (/^C\.(MYLAR|POL|PP|PLS|PAPER|ML\.FLM)/.test(tUpper)) {
      const capUf = uf ?? 0.01;
      const code = computeCap3DigitCode(capUf);
      const filmStyle =
        tUpper === 'C.MYLAR' ? 'mylar-green'
          : tUpper === 'C.PP' ? 'pp-terracotta'
            : 'pol-brown';
      const labelName =
        tUpper === 'C.MYLAR' ? 'Mylar (polyester) dipped film capacitor'
          : tUpper === 'C.PP' ? 'Polypropylene film capacitor'
            : 'Polyester dipped film capacitor';
      return {
        packageId: 'cap-film-dipped',
        family: 'capacitor',
        marking: `${code}J`,
        subMarking: `${volts}V`,
        caption: `${labelName}, ${formatCapShort(capUf)} ${volts} V (non-polar).`,
        numericValue: capUf,
        volts,
        filmStyle,
        outlineSource: CAP_NON_POLAR.source,
      };
    }

    // Silver mica
    if (tUpper === 'C.MICA') {
      const capUf = uf ?? 22e-6;
      return {
        packageId: 'cap-mica',
        family: 'capacitor',
        marking: formatCapShort(capUf),
        subMarking: `${volts}V`,
        caption: `Dipped silver-mica capacitor, ${formatCapShort(capUf)} ${volts} V.`,
        numericValue: capUf,
        volts,
        outlineSource: CAP_NON_POLAR.source,
      };
    }

    // Safety-rated mains ceramic disc
    if (tUpper === 'C.CE.SAFTY') {
      const capUf = uf ?? 0.01;
      return {
        packageId: 'cap-ceramic-safety',
        family: 'capacitor',
        marking: computeCap3DigitCode(capUf),
        subMarking: 'Y2 250V~',
        caption: `Mains-rated safety ceramic disc capacitor, ${formatCapShort(capUf)} (safety-critical).`,
        numericValue: capUf,
        volts: 250,
        outlineSource: CAP_NON_POLAR.source,
      };
    }

    // Tubular axial ceramic
    if (tUpper === 'C.CE.TUBLR') {
      const capUf = uf ?? 0.01;
      return {
        packageId: 'cap-ceramic-tubular',
        family: 'capacitor',
        marking: computeCap3DigitCode(capUf),
        subMarking: `${volts}V`,
        caption: `Tubular axial ceramic capacitor, ${formatCapShort(capUf)} ${volts} V.`,
        numericValue: capUf,
        volts,
        outlineSource: CAP_NON_POLAR.source,
      };
    }

    // Ceramic disc (C.CE, C.CE.SMI, C.CE.ML, fallback)
    if (tUpper === 'C.CE' || tUpper === 'C.CE.SMI' || tUpper === 'C.CE.ML' || tUpper === 'CAPACITOR') {
      const capUf = uf ?? 0.01;
      return {
        packageId: 'cap-ceramic-disc',
        family: 'capacitor',
        marking: computeCap3DigitCode(capUf),
        subMarking: `${volts}V`,
        caption: `Ceramic disc capacitor, ${formatCapShort(capUf)} ${volts} V (non-polar).`,
        numericValue: capUf,
        volts,
        outlineSource: CAP_NON_POLAR.source,
      };
    }
  }

  // 5. Generic semiconductor fallbacks (when exact part name was not in semisDb)
  if (tUpper === 'TR.CHP' || tUpper === 'TR.DGT.CHP') {
    return {
      packageId: 'semi-sot23',
      family: 'transistor',
      marking: modelStr || desc || 'SOT-23',
      caption: `Surface-mount transistor (SOT-23): ${modelStr || desc || 'generic'}.`,
      leads: LEADS_SOT23_BEC,
      viewNote: 'Top view, 2 leads on the near edge and 1 single lead on the far edge.',
      outlineSource: SEMI_OUTLINES.sot23.source,
    };
  }
  if (tUpper === 'TR' || tUpper === 'TR.DGT' || tUpper === 'FET' || tUpper === 'TRANSISTOR') {
    return {
      packageId: 'semi-to92',
      family: 'transistor',
      marking: modelStr || desc || 'TO-92',
      caption: `Small-signal transistor (TO-92): ${modelStr || desc || 'generic'}.`,
      leads: LEADS_ECB,
      viewNote: 'Flat marked face toward you, leads pointing down (left to right).',
      outlineSource: SEMI_OUTLINES.to92.source,
    };
  }

  // 6. Diodes & Bridge Rectifiers
  if (tUpper === 'DIODE.BRG') {
    const isDip = /S1NB/i.test(combined) || /DIP/i.test(combined);
    return {
      packageId: isDip ? 'diode-bridge-dip4' : 'diode-bridge-sip4',
      family: 'diode',
      marking: (modelStr || desc.split(/\s+/)[0] || (isDip ? 'S1NB20' : 'D3SBA20')).replace(/\(.*\)$/, ''),
      subMarking: ratStr || undefined,
      caption: isDip
        ? '4-pin DIP bridge rectifier (+, -, ~, ~).'
        : '4-lead in-line bridge rectifier (+, ~, ~, - with chamfered + corner).',
      viewNote: isDip
        ? 'Top/front view with bevelled end on the left: left pins are AC (~), near-right is +, far-right is -.'
        : 'Marked front face toward you, leads down, chamfered corner at top-left: left to right +, ~, ~, -.',
      outlineSource: DIODE_OUTLINES.source,
    };
  }
  if (tUpper === 'DIODE.ZENR' || tUpper === 'DIODE' || tUpper === 'DIODE.SHOT' || tUpper === 'DIODE.CHP' || tUpper === 'DIOD.Z.CHP') {
    const isSmd = tUpper === 'DIODE.CHP' || tUpper === 'DIOD.Z.CHP' || /UDZ|1SS355|SOD/i.test(combined);
    const isGlass = !isSmd && (tUpper === 'DIODE.ZENR' || /1SS|MA185|MTZ/i.test(combined));
    const pkg = isSmd ? 'diode-sod323' : isGlass ? 'diode-do35' : 'diode-do41';
    return {
      packageId: pkg,
      family: 'diode',
      marking: (modelStr || desc.split(/\s+/)[0] || (isGlass ? 'MTZJ5.1B' : '1SR139')).trim(),
      subMarking: ratStr || valStr || undefined,
      caption:
        pkg === 'diode-sod323'
          ? 'Surface-mount SOD-323 diode with cathode band.'
          : pkg === 'diode-do35'
            ? 'Axial DO-35 glass diode with black cathode band.'
            : 'Axial DO-41 moulded diode with silver cathode band.',
      viewNote: 'Band marks the Cathode (K) end; plain end is Anode (A).',
      outlineSource: DIODE_OUTLINES.source,
    };
  }

  // 7. Generic IC fallback
  if (tUpper === 'IC') {
    const pins = input.pins ?? parsePinCountFromText(combined, 16);
    const isQfp = pins >= 44 || /QFP/i.test(combined);
    const isSop = !isQfp && /SOP|SOIC|MD|AF|G2|BF/i.test(combined);
    const isSip = !isQfp && !isSop && (/SIP|HA\b|L-D\b|AL\b/i.test(combined) || pins === 9 || pins === 10);
    const packageId = isQfp ? 'ic-qfp' : isSop ? 'ic-sop' : isSip ? 'ic-sip' : 'ic-dip';
    return {
      packageId,
      family: 'ic',
      marking: (modelStr || desc || 'IC').split(/\s+/)[0]!,
      caption: `${pins}-pin ${packageId.replace('ic-', '').toUpperCase()} integrated circuit with pin-1 mark.`,
      pinCount: pins,
      outlineSource:
        packageId === 'ic-qfp' ? IC_OUTLINES.qfp.source
          : packageId === 'ic-sop' ? IC_OUTLINES.sop.source
            : packageId === 'ic-sip' ? IC_OUTLINES.sip.source
              : IC_OUTLINES.dip.source,
    };
  }

  // 8. Fuses
  if (tUpper === 'FUSE') {
    const slow = /\bT[H]?\d/i.test(combined) || /slow|time-?lag/i.test(combined);
    const current = (valStr || desc).replace(/\([^)]*\)/g, '').trim() || 'T5.0A 250V';
    const label = ratStr && !current.includes('V') ? `${current} ${ratStr}` : current;
    return {
      packageId: 'fuse-glass-5x20',
      family: 'protection',
      marking: label,
      caption: `5x20 mm glass cartridge fuse (${label}, ${slow ? 'time-lag / slow-blow' : 'fast-acting'}).`,
      slowBlow: slow,
      outlineSource: OTHER_OUTLINES.fuse5x20.source,
    };
  }

  // 9. Relays
  if (tUpper === 'RELAY') {
    const label = (modelStr || desc || 'DH24D2-OT/M').replace(/^DC\s+/i, '').trim();
    const volts = /12/i.test(label) ? 12 : 24;
    return {
      packageId: 'relay-pcb',
      family: 'relay',
      marking: label,
      subMarking: `${volts}V DC`,
      caption: `Sealed PCB relay (${label}, ${volts} V DC coil).`,
      volts,
      outlineSource: OTHER_OUTLINES.relayPcb.source,
    };
  }

  // 10. Crystals & Ceramic Resonators
  if (tUpper === 'RSNR.CRYS' || tUpper === 'RESONATOR' || tUpper === 'CRYSTAL') {
    const freq = extractFreq(valStr || desc);
    return {
      packageId: 'crystal-hc49',
      family: 'clock',
      marking: freq,
      caption: `HC-49/S metal-can quartz crystal (${freq}).`,
      outlineSource: OTHER_OUTLINES.crystalHc49.source,
    };
  }
  if (tUpper === 'RSNR.CE') {
    const freq = extractFreq(valStr || desc);
    return {
      packageId: 'resonator-ceramic',
      family: 'clock',
      marking: freq,
      caption: `3-lead dipped ceramic resonator (${freq}).`,
      outlineSource: OTHER_OUTLINES.resonatorCeramic.source,
    };
  }

  // 11. Trimmers & Rotary Potentiometers
  if (tUpper === 'VR.TRIM' || tUpper === 'TRIMMER') {
    const ohms = parseOhms(valStr || desc) ?? 330;
    return {
      packageId: 'trimmer-pot',
      family: 'potentiometer',
      marking: formatOhms(ohms),
      subMarking: (valStr || desc).trim() || 'B330Ω',
      caption: `Single-turn preset trimmer potentiometer (${formatOhms(ohms)}).`,
      numericValue: ohms,
      outlineSource: OTHER_OUTLINES.trimmerPot.source,
    };
  }
  if (tUpper === 'VR' || tUpper === 'VR.MTR') {
    const ohms = parseOhms(valStr || desc);
    const label = ohms ? formatOhms(ohms) : modelStr || desc || '16KΩ';
    return {
      packageId: 'pot-rotary',
      family: 'potentiometer',
      marking: label,
      subMarking: tUpper === 'VR.MTR' ? 'MOTOR' : undefined,
      caption: tUpper === 'VR.MTR' ? `Motorised rotary volume potentiometer (${label}).` : `Rotary panel potentiometer (${label}).`,
      numericValue: ohms ?? undefined,
      outlineSource: OTHER_OUTLINES.potRotary.source,
    };
  }

  // 12. Coils & Inductors
  if (tUpper === 'COIL' || tUpper === 'COIL.OUTPT' || tUpper === 'FLTR.LC' || tUpper === 'INDUCTOR') {
    const uh = parseMicrohenries(valStr || desc);
    const isAirCore = tUpper === 'COIL.OUTPT' || (uh !== null && uh <= 3.0);
    if (isAirCore) {
      const airUh = uh ?? 1.5;
      return {
        packageId: 'coil-air',
        family: 'inductor',
        marking: `${airUh}µH`,
        caption: `Output-stage air-core copper coil (${airUh} µH).`,
        numericValue: airUh,
        outlineSource: OTHER_OUTLINES.coilAir.source,
      };
    }
    const label = uh !== null ? `${uh}µH` : modelStr || desc || '68µH';
    return {
      packageId: 'coil-inductor',
      family: 'inductor',
      marking: label,
      caption: `Radial ferrite drum-core inductor (${label}).`,
      numericValue: uh ?? undefined,
      outlineSource: OTHER_OUTLINES.coilDrum.source,
    };
  }

  // 13. Posistor (PTC thermistor)
  if (tUpper === 'POSISTOR') {
    return {
      packageId: 'posistor-disc',
      family: 'protection',
      marking: '90°C',
      subMarking: 'PTC',
      caption: `PTC thermal posistor (${modelStr || desc || 'PTH9M04 BE'}).`,
      outlineSource: OTHER_OUTLINES.posistorDisc.source,
    };
  }

  // Unknown or mechanical/connector/board-assembly types return null.
  return null;
}
