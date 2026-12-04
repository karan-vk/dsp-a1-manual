/*
 * Pure TypeScript types for DSP-A1 3D part-package previews.
 * No three.js imports in this module so main-chunk UI code can import types and resolvePartPackage() cheaply.
 */

/** Canonical identifier for every supported 3D component package. */
export type PackageId =
  | 'resistor-axial-carbon'
  | 'resistor-axial-fp'
  | 'resistor-axial-fusible'
  | 'resistor-axial-mox'
  | 'resistor-axial-metal-film'
  | 'resistor-ceramic-ww'
  | 'resistor-ceramic-dual'
  | 'resistor-chip'
  | 'cap-el-radial'
  | 'cap-el-snapin'
  | 'cap-el-bipolar'
  | 'cap-el-coin'
  | 'cap-film-box'
  | 'cap-film-dipped'
  | 'cap-ceramic-disc'
  | 'cap-ceramic-safety'
  | 'cap-ceramic-tubular'
  | 'cap-mica'
  | 'cap-mlcc-chip'
  | 'semi-to92'
  | 'semi-to92-mod'
  | 'semi-sot23'
  | 'semi-sc71'
  | 'semi-to126'
  | 'semi-to220'
  | 'semi-to220f'
  | 'semi-to220f-4'
  | 'semi-to3p'
  | 'semi-to3pl'
  | 'semi-mt200'
  | 'diode-do35'
  | 'diode-do41'
  | 'diode-sod323'
  | 'diode-bridge-dip4'
  | 'diode-bridge-sip4'
  | 'ic-dip'
  | 'ic-sip'
  | 'ic-sop'
  | 'ic-qfp'
  | 'fuse-glass-5x20'
  | 'relay-pcb'
  | 'crystal-hc49'
  | 'resonator-ceramic'
  | 'trimmer-pot'
  | 'pot-rotary'
  | 'coil-air'
  | 'coil-inductor'
  | 'posistor-disc';

export type PackageFamily =
  | 'resistor'
  | 'capacitor'
  | 'transistor'
  | 'diode'
  | 'ic'
  | 'protection'
  | 'relay'
  | 'clock'
  | 'potentiometer'
  | 'inductor';

/** Input passed to buildPart() or resolvePartPackage(). Mirrors CatRow fields from site/src/features/parts/model.ts. */
export interface PartInput {
  /** Manual part type code (e.g. "C.EL", "R.CAR.FP", "TR", "DIODE.BRG", "IC", "FUSE") or package name (e.g. "TO-3P", "MT-200"). */
  type?: string;
  /** Description printed in the parts list (e.g. "4700µF 45V", "2SC5200 O,R", "150Ω 1/4W", "DH24D2-OT/M"). */
  desc?: string;
  /** Yamaha part number (e.g. "VU545000", "HJ356100", "VZ726000"). */
  partNo?: string;
  /** Value string if already split out (e.g. "4700µF", "180Ω", "12.288MHz", "T5.0A"). */
  value?: string;
  /** Voltage, wattage, or current rating (e.g. "45V", "1/4W", "5W", "250V"). */
  rating?: string;
  /** Semiconductor or component model name (e.g. "2SC5200", "NJM2068L-D", "S1NB20"). */
  model?: string;
  /** Board reference designator (e.g. "C21", "Q305", "R445", "F101"). */
  ref?: string;
  /** Optional tolerance override for resistors (e.g. 5 or 1, percent). */
  tolerancePct?: number;
  /** Optional pin count override for ICs (e.g. 8, 14, 16, 28, 64, 80, 100, 128). */
  pins?: number;
  /** When true, places a 24 mm reference coin beside the part at true 1:1 scale. */
  showCoin?: boolean;
}

export interface PartDimensionsMm {
  width: number;
  height: number;
  depth: number;
}

export interface LeadLabel {
  /** Short pin code shown in chips, e.g. "B", "C", "E", "+", "-", "1", "K", "A". */
  short: string;
  /** Full human-readable label, e.g. "Collector (also the metal tab)". */
  label: string;
  /** Plain explanation shown on hover or focus. */
  what: string;
  /** Highlight with danger marker (e.g. mains or high-voltage collector tab). */
  danger?: boolean;
}

export interface ResolvedPackage {
  packageId: PackageId;
  family: PackageFamily;
  /** Display label printed on the package body or sleeve. */
  marking: string;
  /** Secondary marking line (e.g. voltage/temp or wattage). */
  subMarking?: string;
  /** Short plain caption for the preview card. */
  caption: string;
  /** Numeric value in base units where applicable (ohms, microfarads, MHz, amps, microhenries). */
  numericValue?: number;
  /** Rated voltage in volts where applicable. */
  volts?: number;
  /** Rated power in watts where applicable. */
  watts?: number;
  /** Resistor tolerance in percent (5 or 1). */
  tolerancePct?: number;
  /** Resistor lead span override in mm (e.g. 10 mm HJ35 vs 5 mm HF45/HF85). */
  leadPitchMm?: number;
  /** True for glass/wirewound slow-blow (time-lag) fuses. */
  slowBlow?: boolean;
  /** True for dual ceramic emitter resistor (e.g. 0.22 + 0.22 ohm). */
  dualElement?: boolean;
  /** True for bipolar / non-polar electrolytic capacitor. */
  bipolar?: boolean;
  /** Chip resistor / MLCC imperial size code. */
  chipSize?: '0603' | '0805' | '1206';
  /** Semiconductor lead order left-to-right (front view, leads down) or pin labels. */
  leads?: LeadLabel[];
  /** Explicit viewing orientation for reading the lead order (e.g. "Flat marked face toward you, leads down, left to right"). */
  viewNote?: string;
  /** Present when the manual pin chart (pdf p.53) and the manufacturer datasheet disagree or are ambiguous. */
  leadDisagreement?: {
    manual: string;
    datasheet: string;
  };
  /** True when the transistor has an exposed collector metal backplate / tab. */
  exposedTab?: boolean;
  /** IC pin count. */
  pinCount?: number;
  /** IC shrink pitch (1.778 mm SDIP vs 2.54 mm DIP) or rectangular QFP side counts. */
  shrinkPitch?: boolean;
  /** Rectangular QFP long-side x short-side pin counts (e.g. [30, 20] for 100-pin PM4007A/YSS249). */
  qfpSides?: [number, number];
  /** SIP pin-1 visual cue from manual pdf 53. */
  sipIndexStyle?: 'dot' | 'chamfer' | 'notch';
  /** Dipped film colour family. */
  filmStyle?: 'mylar-green' | 'pol-brown' | 'pp-terracotta' | 'box-red' | 'box-grey';
  /** Optional caution string (e.g. manual pin-chart discrepancy). */
  caution?: string;
  /** Outline citation key in measurements.ts. */
  outlineSource: string;
}
