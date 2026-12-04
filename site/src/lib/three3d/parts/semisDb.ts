/*
 * Semiconductor package and lead-order database for the Yamaha DSP-A1.
 * Compiled directly from:
 * - data/manual/semiconductors.json (DSP-A1 Service Manual pdf p.53 pin connection chart)
 * - data/research/semiconductors.json (manufacturer datasheets and pin-order verification)
 *
 * Pure data module (no three.js imports).
 */
import type { LeadLabel, PackageId } from './types.ts';

export interface SemiEntry {
  packageId: PackageId;
  /** Lead labels in physical order (front face toward viewer, leads down; or SOT-23: near-left, near-right, far single lead). */
  leads?: LeadLabel[];
  /** Which face you are looking at to read the lead order. */
  viewNote?: string;
  /** Explicit comparison when manual p.53 and the maker datasheet disagree or differ in numbering. */
  leadDisagreement?: {
    manual: string;
    datasheet: string;
  };
  /** Exposed collector metal backplate / tab (true for TO-3P, TO-3P(L), MT-200, metal-tab TO-220). */
  exposedTab?: boolean;
  /** IC pin count when packageId is ic-dip / ic-sip / ic-sop / ic-qfp. */
  pinCount?: number;
  /** Shrink-DIP (1.778 mm pitch) or VSOP (0.65 mm pitch). */
  shrinkPitch?: boolean;
  /** Rectangular QFP [longSidePins, shortSidePins]. */
  qfpSides?: [number, number];
  /** SIP pin-1 index cue per manual pdf p.53. */
  sipIndexStyle?: 'dot' | 'chamfer' | 'notch';
  /** Short device role for captions. */
  role: string;
  /** Caution note where the manual pin chart disagrees with the maker datasheet or needs board verification. */
  caution?: string;
  /** Citation for measurements and pinout. */
  source: string;
}

const VIEW_FRONT = 'Marked front face toward you, leads pointing down (left to right).';
const VIEW_FLAT = 'Flat marked face toward you, leads pointing down (left to right).';
const VIEW_SOT23 = 'Top view, 2 leads on the near edge and 1 single lead on the far edge.';
const VIEW_SIP = 'Marked front face toward you, leads pointing down, pin-1 index at the left (left to right).';
const VIEW_DIP_SOP = 'Top view, pin-1 notch or bevel on the left, counting anticlockwise from bottom-left.';
const VIEW_QFP = 'Top view, pin-1 corner dot at bottom-left, counting anticlockwise around all four sides.';

const LEAD_B: LeadLabel = { short: 'B', label: 'Base', what: 'Control input lead (small base current switches or modulates collector current).' };
const LEAD_C: LeadLabel = { short: 'C', label: 'Collector', what: 'Main current-carrying collector lead.' };
const LEAD_C_TAB: LeadLabel = { short: 'C', label: 'Collector (also the metal back)', what: 'Collector lead, electrically connected to the exposed metal backplate. Keep the mica insulator fitted on the heatsink.', danger: true };
const LEAD_E: LeadLabel = { short: 'E', label: 'Emitter', what: 'Emitter lead (common return or output leg).' };
const LEAD_S: LeadLabel = { short: 'S', label: 'Source', what: 'JFET Source terminal.' };
const LEAD_G: LeadLabel = { short: 'G', label: 'Gate', what: 'JFET Gate control terminal.' };
const LEAD_D: LeadLabel = { short: 'D', label: 'Drain', what: 'JFET Drain terminal.' };

export const LEADS_ECB: LeadLabel[] = [LEAD_E, LEAD_C, LEAD_B];
export const LEADS_BCE: LeadLabel[] = [LEAD_B, LEAD_C, LEAD_E];
export const LEADS_BCE_TAB: LeadLabel[] = [LEAD_B, LEAD_C_TAB, LEAD_E];
export const LEADS_SGD: LeadLabel[] = [LEAD_S, LEAD_G, LEAD_D];
export const LEADS_SOT23_BEC: LeadLabel[] = [
  { short: 'B', label: 'Base (near-left, top view)', what: 'Base terminal on the near-left corner when looking from above with 2 leads near and 1 far.' },
  { short: 'E', label: 'Emitter (near-right, top view)', what: 'Emitter terminal on the near-right corner when looking from above with 2 leads near and 1 far.' },
  { short: 'C', label: 'Collector (far single lead, top view)', what: 'Collector terminal on the single lead on the far side (top view).' },
];

const REG_IN_GND_OUT: LeadLabel[] = [
  { short: '1 IN', label: 'Pin 1: Input', what: 'Unregulated DC supply input (left lead, marked front face toward you, leads down).' },
  { short: '2 GND', label: 'Pin 2: Common (GND)', what: 'Ground / common reference pin (centre lead, marked front face toward you, leads down).' },
  { short: '3 OUT', label: 'Pin 3: Output', what: 'Regulated DC output voltage (right lead, marked front face toward you, leads down).' },
];

const REG_78M_DISPUTED: LeadLabel[] = [
  { short: 'IN (1/3)', label: 'Left: Input (datasheet pin 1, manual pin 3)', what: 'Physical left lead looking at the marked front face with leads down. Maker datasheet numbers this Pin 1 (IN); manual p.64 ic-03 prints 3:INPUT.' },
  { short: 'GND (2)', label: 'Centre: Common / GND (pin 2)', what: 'Centre lead looking at the marked front face with leads down. Both datasheet and manual agree: Pin 2 COMMON (GND).' },
  { short: 'OUT (3/1)', label: 'Right: Output (datasheet pin 3, manual pin 1)', what: 'Physical right lead looking at the marked front face with leads down. Maker datasheet numbers this Pin 3 (OUT); manual p.64 ic-03 prints 1:OUTPUT.' },
];

const REG_79M_DISPUTED: LeadLabel[] = [
  { short: 'GND?', label: 'Left: Maker 1 COMMON (manual draws 3 OUT)', what: 'DISAGREEMENT (front face toward you, leads down): NJR datasheet says left = 1 COMMON (GND); manual p.64 ic-02 mirrors the drawing as 3 OUTPUT. Check board ground before fitting.', danger: true },
  { short: '2 IN', label: 'Centre: Input (pin 2)', what: 'Centre lead looking at the marked front face with leads down. Both datasheet and manual agree: Pin 2 INPUT (negative supply).' },
  { short: 'OUT?', label: 'Right: Maker 3 OUT (manual draws 1 COMMON)', what: 'DISAGREEMENT (front face toward you, leads down): NJR datasheet says right = 3 OUTPUT; manual p.64 ic-02 mirrors the drawing as 1 COMMON. Check board continuity before fitting.', danger: true },
];

const REG_PQ05RF1: LeadLabel[] = [
  { short: '1 VIN', label: 'Pin 1: VIN', what: 'Left-most lead (marked front face toward you, leads down): unregulated DC supply input.' },
  { short: '2 VO', label: 'Pin 2: VOUT (+5 V)', what: 'Second lead from left (marked front face toward you, leads down): regulated +5 V output.' },
  { short: '3 GND', label: 'Pin 3: GND', what: 'Third lead from left (marked front face toward you, leads down): ground reference.' },
  { short: '4 VC', label: 'Pin 4: VC (ON/OFF)', what: 'Right-most lead (marked front face toward you, leads down): standby enable control input.' },
];

/** Normalise a device name for lookup ("2SC5200 O,R" -> "2SC5200", "µPC4570HA" -> "UPC4570HA"). */
export function normDevice(raw: string): string {
  return raw
    .trim()
    .replace(/[µμΜ]/g, 'U')
    .toUpperCase()
    .replace(/\s+\(?[A-Z](?:\s*,\s*[A-Z]){0,3}\)?$/, '')
    .replace(/\s*\([^)]*\)$/, '')
    .replace(/\s+/g, '')
    .trim();
}

const DB: Record<string, SemiEntry> = {};

function addMany(names: string[], entry: SemiEntry): void {
  for (const n of names) {
    DB[normDevice(n)] = entry;
  }
}

// ---------- Power output & driver transistors ----------
addMany(['2SC5200', '2SA1943', 'TTC5200', 'TTA1943'], {
  packageId: 'semi-to3pl',
  leads: LEADS_BCE_TAB,
  viewNote: VIEW_FRONT,
  exposedTab: true,
  role: 'Main power output transistor',
  source: 'Toshiba 2-21F1A TO-3P(L) datasheet; manual pdf p.53 tr-09 (B, C, E).',
});

addMany(['2SC4467', '2SA1694'], {
  packageId: 'semi-to3p',
  leads: LEADS_BCE_TAB,
  viewNote: VIEW_FRONT,
  exposedTab: true,
  role: 'Center/rear power output transistor',
  source: 'Sanken MT-100 / TO-3P datasheet; manual pdf p.53 tr-08 (B, C, E).',
});

// Classic Sanken MT-200 audio power transistors (explicitly supported package family)
addMany(['2SC2922', '2SA1216', '2SC3264', '2SA1295', '2SC3858', '2SA1494'], {
  packageId: 'semi-mt200',
  leads: LEADS_BCE_TAB,
  viewNote: VIEW_FRONT,
  exposedTab: true,
  role: 'MT-200 high-power audio output transistor',
  source: 'Sanken MT-200 outline drawing (B, C, E; metal backplate is Collector).',
});

addMany(['2SC4793', '2SA1837', '2SB1375', '2SD2396'], {
  packageId: 'semi-to220f',
  leads: LEADS_BCE,
  viewNote: VIEW_FRONT,
  exposedTab: false,
  role: 'Driver / regulator power transistor (insulated TO-220F)',
  source: 'Toshiba 2-10R1A / ROHM TO-220FN datasheet; manual pdf p.53 tr-07 (B, C, E).',
});

addMany(['2SC1846'], {
  packageId: 'semi-to126',
  leads: LEADS_ECB,
  viewNote: VIEW_FRONT,
  exposedTab: false,
  role: 'Bias / medium-power transistor',
  source: 'Panasonic TO-126B-A1 datasheet; manual pdf p.53 tr-06 (E, C, B).',
});

addMany(['2SA1708', '2SC4488'], {
  packageId: 'semi-sc71',
  leads: LEADS_ECB,
  viewNote: VIEW_FRONT,
  exposedTab: false,
  role: 'Pre-driver transistor (SC-71 / NMP)',
  source: 'Sanyo NMP / SC-71 datasheet; manual pdf p.53 tr-05 (E, C, B).',
});

// ---------- Small-signal transistors & FET ----------
addMany(['2SC2705', '2SA1145'], {
  packageId: 'semi-to92-mod',
  leads: LEADS_ECB,
  viewNote: VIEW_FLAT,
  role: 'Voltage-amplifier transistor (TO-92MOD)',
  source: 'Toshiba 2-5J1A TO-92MOD datasheet; manual pdf p.53 tr-03 (E, C, B).',
});

addMany(['2SC1145'], {
  packageId: 'semi-to92-mod',
  leads: LEADS_ECB,
  viewNote: VIEW_FLAT,
  role: 'Voltage-amplifier transistor (TO-92MOD; likely misprint for 2SA1145)',
  caution: 'Check before fitting: manual pdf p.53 tr-03 prints "2SC1145 (O, Y)", while the parts list has only PNP 2SA1145. Verify the marking on the board part.',
  source: 'Toshiba 2-5J1A TO-92MOD datasheet; manual pdf p.53 tr-03.',
});

addMany(['2SA970', '2SA1015', '2SC535', '2SC1815', '2SC2240', '2SC2878'], {
  packageId: 'semi-to92',
  leads: LEADS_ECB,
  viewNote: VIEW_FLAT,
  role: 'Small-signal transistor (TO-92)',
  source: 'Toshiba 2-5F1B / Hitachi TO-92 datasheet (E, C, B looking at flat marked face); manual pdf p.53 tr-03.',
});

addMany(['2SA933S', '2SC1740S', '2SC2603', 'DTC114ES', 'DTC143XS', 'DTC144ES'], {
  packageId: 'semi-to92',
  leads: LEADS_ECB,
  viewNote: VIEW_FLAT,
  leadDisagreement: {
    manual: 'Manual p.64 (tr-01) perspective sketch (rounded side up): labels leads B, C, E top to bottom.',
    datasheet: 'Maker datasheet (flat marked face toward you, leads down): left to right E, C, B.',
  },
  role: 'Small-signal / digital transistor (TO-92 / SPT)',
  caution: 'Check before fitting: ROHM/Mitsubishi datasheets specify E, C, B looking at the flat marked face (leads down), whereas manual p.64 tr-01 draws the leads B, C, E from the rounded side. Confirm E/B pads on the board before soldering.',
  source: 'ROHM SPT / Mitsubishi 2SC2603 datasheet vs manual pdf p.53 tr-01.',
});

addMany(['2SD1915F'], {
  packageId: 'semi-to92',
  leads: LEADS_ECB,
  viewNote: VIEW_FLAT,
  leadDisagreement: {
    manual: 'Manual p.64 (tr-01) perspective sketch (rounded side up): labels leads B, C, E top to bottom.',
    datasheet: 'Single-part Panasonic datasheet not verified; standard flat-face order for this group is E, C, B.',
  },
  role: 'Small-signal switching transistor (TO-92)',
  caution: 'Check before fitting: manual p.64 tr-01 draws leads B, C, E with the rounded side up, and no single-package Panasonic datasheet was verified. Confirm E, C, B pads on the board with a meter before fitting.',
  source: 'Manual pdf p.53 tr-01; data/research/semiconductors.json.',
});

addMany(['DTA143ES'], {
  packageId: 'semi-to92',
  leads: LEADS_ECB,
  viewNote: VIEW_FLAT,
  leadDisagreement: {
    manual: 'Manual p.64 (tr-02) mistakenly groups DTA143ES under the SOT-23 SMD sketch (B near-left, E near-right, C far).',
    datasheet: 'ROHM SPT through-hole datasheet & parts list (TR.DGT): flat marked face toward you, leads down: 1 E (common), 2 C (output), 3 B (input).',
  },
  role: 'Digital transistor with built-in resistors (ROHM SPT through-hole)',
  caution: 'Check before fitting: manual p.64 tr-02 mistakenly lists DTA143ES under the SOT-23 SMD drawing, while the parts list (TR.DGT) and ROHM datasheet specify the leaded SPT package (E, C, B looking at the flat face, leads down). Inspect the installed part first.',
  source: 'ROHM DTA/DTC databook pp. 802-803 vs manual pdf p.53 tr-02.',
});

addMany(['2SK246'], {
  packageId: 'semi-to92',
  leads: LEADS_SGD,
  viewNote: VIEW_FLAT,
  role: 'N-channel JFET (TO-92)',
  source: 'Toshiba 2SK246 2-5F1C TO-92 datasheet (S, G, D flat face toward you, leads down); manual pdf p.53 tr-04.',
});

addMany(['2SC3326'], {
  packageId: 'semi-sot23',
  leads: LEADS_SOT23_BEC,
  viewNote: VIEW_SOT23,
  role: 'Surface-mount muting transistor (SOT-23)',
  source: 'Toshiba 2-3F1A SOT-23 datasheet (1 B, 2 E near; 3 C far); manual pdf p.53 tr-02.',
});

addMany(['2SC2412K', '2SA1037K'], {
  packageId: 'semi-sot23',
  leads: LEADS_SOT23_BEC,
  viewNote: VIEW_SOT23,
  leadDisagreement: {
    manual: 'Manual p.64 (tr-02) top view (2 leads near, 1 far): B near-left, E near-right, C far single lead.',
    datasheet: 'ROHM SMT3 datasheet numbers pins 1 E, 2 B, 3 C (single lead); physical B/E side depends on orientation. Verify against the board pads.',
  },
  role: 'Surface-mount transistor (SOT-23 / SMT3)',
  caution: 'Check before fitting: ROHM SMT3 datasheets number pins differently from JEDEC SOT-23 (1 E, 2 B, 3 C vs manual tr-02 near-left B, near-right E, far C). Confirm B and E pads on the PCB before soldering.',
  source: 'ROHM SMT3 datasheet vs manual pdf p.53 tr-02.',
});

addMany(['DTA144EK'], {
  packageId: 'semi-sot23',
  leads: LEADS_SOT23_BEC,
  viewNote: VIEW_SOT23,
  leadDisagreement: {
    manual: 'Manual p.64 (tr-02) top view (2 leads near, 1 far): B near-left, E near-right, C far single lead.',
    datasheet: 'ROHM SMT Fig. 5 numbers 1 E (common), 2 C (out), 3 B (in); NXP PDTA144EK numbers 1 B, 2 E, 3 C. Match by function, not pin number.',
  },
  role: 'Surface-mount digital transistor (SOT-23 / SMT3)',
  caution: 'Check before fitting: ROHM and Philips/NXP number the same terminals differently (ROHM 1 E, 2 C, 3 B vs NXP 1 B, 2 E, 3 C; manual tr-02 draws near-left B, near-right E, far C). Match by function and verify PCB pads.',
  source: 'ROHM DTA/DTC databook & NXP PDTA144E datasheet vs manual pdf p.53 tr-02.',
});

// ---------- Linear regulators (listed under ICs in the manual) ----------
addMany(['AN78N05'], {
  packageId: 'semi-to126',
  leads: REG_IN_GND_OUT,
  viewNote: VIEW_FRONT,
  role: '+5 V linear regulator (TO-126)',
  source: 'Panasonic AN78N05 datasheet; manual pdf p.53 ic-01 (1 IN, 2 COMMON, 3 OUT).',
});

addMany(['NJM78M15FA', 'NJM78M05FA', 'NJM78M12FA'], {
  packageId: 'semi-to220f',
  leads: REG_78M_DISPUTED,
  viewNote: VIEW_FRONT,
  leadDisagreement: {
    manual: 'Manual p.64 (ic-03) front view, leads down: draws numbers 3, 2, 1 left to right (3:INPUT, 2:COMMON, 1:OUTPUT).',
    datasheet: 'NJR NJM78M00FA datasheet front view, leads down: numbers 1, 2, 3 left to right (1:IN, 2:GND, 3:OUT).',
  },
  role: 'Positive voltage regulator (TO-220F)',
  caution: 'Check before fitting: physical order is IN (left), COMMON/GND (centre), OUT (right) looking at the marked front face with leads down, but manual p.64 ic-03 swaps pin numbers 1 and 3 (3=IN, 1=OUT) compared to the NJR datasheet (1=IN, 3=OUT). Go by position and board legend, not pin number.',
  source: 'Nisshinbo/NJR NJM78M00FA TO-220F datasheet vs manual pdf p.53 ic-03.',
});

addMany(['NJM79M05FA', 'NJM79M15FA', 'NJM79M12FA'], {
  packageId: 'semi-to220f',
  leads: REG_79M_DISPUTED,
  viewNote: VIEW_FRONT,
  leadDisagreement: {
    manual: 'Manual p.64 (ic-02) front view, leads down: draws numbers 3, 2, 1 left to right with 1:COMMON, 2:INPUT, 3:OUTPUT (physically OUT, IN, COMMON).',
    datasheet: 'NJR NJM79M00FA datasheet front view, leads down: 1:COMMON (left), 2:IN (centre), 3:OUT (right).',
  },
  role: 'Negative voltage regulator (TO-220F)',
  caution: 'Check before fitting (SAFETY-CRITICAL): manual p.64 ic-02 mirrors the physical leads (left to right: 3 OUT, 2 IN, 1 COMMON) vs the NJR NJM79M00FA datasheet (left to right, marked front face toward you, leads down: 1 COMMON, 2 IN, 3 OUT). A reversed regulator is destroyed at power-on; confirm GND and IN pads on the PCB before soldering.',
  source: 'Nisshinbo/NJR NJM79M00FA TO-220F datasheet vs manual pdf p.53 ic-02.',
});

addMany(['PQ05RF1'], {
  packageId: 'semi-to220f-4',
  leads: REG_PQ05RF1,
  viewNote: VIEW_FRONT,
  role: '4-lead +5 V low-dropout regulator (TO-220F-4)',
  source: 'Sharp PQ05RF1 datasheet; manual pdf p.53 ic-04 (1 VIN, 2 VO, 3 GND, 4 VC).',
});

// ---------- Diodes & Bridge Rectifiers ----------
addMany(['1SS133', '1SS270A', 'MA185', 'MTZJ2.0B', 'MTZJ5.1B', 'MTZJ6.8B', 'MTZJ11.0B', 'MTZJ12.0C', 'MTZJ15.0B', 'MTZJ27.0B', 'MTZJ30.0D'], {
  packageId: 'diode-do35',
  viewNote: 'Axial glass body: black band marks the Cathode (K) end; plain end is Anode (A).',
  role: 'Axial glass diode (DO-35)',
  source: 'JEDEC DO-35 glass axial package; manual pdf p.53 di-01.',
});

addMany(['1SR139-400', 'AK04', 'RB441Q-40'], {
  packageId: 'diode-do41',
  viewNote: 'Axial moulded body: silver band marks the Cathode (K) end; plain end is Anode (A).',
  role: 'Axial rectifier / Schottky diode (DO-41)',
  source: 'JEDEC DO-41 moulded axial package; manual pdf p.53 di-01.',
});

addMany(['1SS355', 'UDZ4.7BTE-17', 'UDZ6.8BTE-17', 'UDZS5.1BTE-17', 'UDZS6.8BTE-17'], {
  packageId: 'diode-sod323',
  viewNote: 'Top view: band across one end marks the Cathode (K); plain end is Anode (A).',
  role: 'Surface-mount diode (SOD-323)',
  source: 'ROHM UMD2 / JEDEC SOD-323 datasheet; manual pdf p.53 di-02.',
});

addMany(['KV1851-TL'], {
  packageId: 'semi-sot23',
  leads: [
    { short: 'A', label: 'Anode (near-left, top view)', what: 'Varactor diode anode pin on the near-left lead (inferred from diode symbol in manual di-03).' },
    { short: 'NC', label: 'Not connected (near-right, top view)', what: 'Unused support pin on the near-right lead.' },
    { short: 'K', label: 'Cathode (far single lead, top view)', what: 'Varactor diode cathode pin on the far single lead (inferred from diode symbol in manual di-03).' },
  ],
  viewNote: VIEW_SOT23,
  caution: 'Check before fitting: manual p.64 di-03 prints no pin text (Anode/Cathode inferred from the drawn varicap symbol) and no TL-suffix datasheet was verified. Check orientation against the PCB before soldering.',
  role: 'Surface-mount varactor diode (SOT-23)',
  source: 'Manual pdf p.53 di-03 (SOT-23 3-lead mini-mould).',
});

addMany(['S1NB20'], {
  packageId: 'diode-bridge-dip4',
  viewNote: 'Top/front view with bevelled end on the left: left pins are AC (~), near-right is +, far-right is -.',
  caution: 'Check before fitting: verify the +, - and ~ symbols moulded on the body against the PCB silkscreen.',
  role: '1 A DIP-4 bridge rectifier',
  source: 'Shindengen S1NB20 DIP-4 datasheet; manual pdf p.53 di-04.',
});

addMany(['D3SBA20', 'D15XB20', 'RBA-406B'], {
  packageId: 'diode-bridge-sip4',
  viewNote: 'Marked front face toward you, leads down, chamfered corner at top-left: left to right +, ~, ~, -.',
  role: 'In-line power bridge rectifier (SIP-4)',
  source: 'Shindengen D3SBA20 / D15XB20 SIP-4 datasheet; manual pdf p.53 di-05 (+, ~, ~, -).',
});

addMany(['RBV1306'], {
  packageId: 'diode-bridge-sip4',
  viewNote: 'Marked front face toward you, leads down, chamfered corner at top-left: left to right +, ~, ~, -.',
  caution: 'Check before fitting: RBV1306 is not on manual p.64 di-05. Confirm the +, ~, ~, - symbols printed on the Sanken body and PCB silkscreen before fitting.',
  role: 'In-line power bridge rectifier (SIP-4 / RBV)',
  source: 'Sanken RBV1306 datasheet; data/research/semiconductors.json.',
});

// ---------- SIP ICs ----------
addMany(['NJM2068L-D', 'NJM4556AL'], {
  packageId: 'ic-sip',
  pinCount: 8,
  sipIndexStyle: 'dot',
  viewNote: VIEW_SIP,
  role: '8-pin SIP dual op-amp',
  source: 'NJR SIP8 outline; manual pdf p.53 ic-05.',
});

addMany(['UPC4570HA'], {
  packageId: 'ic-sip',
  pinCount: 9,
  sipIndexStyle: 'chamfer',
  viewNote: VIEW_SIP,
  role: '9-pin slim SIP dual op-amp',
  source: 'NEC SIP9 outline; manual pdf p.53 ic-06.',
});

addMany(['LB1641'], {
  packageId: 'ic-sip',
  pinCount: 10,
  sipIndexStyle: 'notch',
  viewNote: VIEW_SIP,
  role: '10-pin SIP motor driver IC',
  source: 'Sanyo SIP10 outline; manual pdf p.53 ic-07.',
});

// ---------- DIP & Shrink-DIP ICs ----------
addMany(['MC14576CP', 'MC14577CP'], {
  packageId: 'ic-dip',
  pinCount: 8,
  viewNote: VIEW_DIP_SOP,
  role: '8-pin DIP video amp IC',
  source: 'JEDEC MS-001 DIP-8; manual pdf p.53 ic-08.',
});

addMany(['TC74HCU04AP'], {
  packageId: 'ic-dip',
  pinCount: 14,
  viewNote: VIEW_DIP_SOP,
  role: '14-pin DIP hex inverter IC',
  source: 'JEDEC MS-001 DIP-14; manual pdf p.53 ic-09.',
});

addMany(['LC7824', 'UPD4051BC', 'UPD4053BC'], {
  packageId: 'ic-dip',
  pinCount: 16,
  viewNote: VIEW_DIP_SOP,
  role: '16-pin DIP analogue switch IC',
  source: 'JEDEC MS-001 DIP-16; manual pdf p.53 ic-10.',
});

addMany(['M35013-076SP'], {
  packageId: 'ic-dip',
  pinCount: 20,
  shrinkPitch: true,
  viewNote: VIEW_DIP_SOP,
  role: '20-pin shrink-DIP OSD IC',
  source: 'Mitsubishi SDIP-20 (1.778 mm pitch); manual pdf p.53 ic-11.',
});

addMany(['LC7535'], {
  packageId: 'ic-dip',
  pinCount: 22,
  viewNote: VIEW_DIP_SOP,
  role: '22-pin DIP electronic volume IC',
  source: 'Sanyo DIP-22; manual pdf p.53 ic-12.',
});

addMany(['TC9162AN', 'TC9273N-004'], {
  packageId: 'ic-dip',
  pinCount: 28,
  shrinkPitch: true,
  viewNote: VIEW_DIP_SOP,
  role: '28-pin shrink-DIP analogue switch IC',
  source: 'Toshiba SDIP28-P-400-1.78; manual pdf p.53 ic-13.',
});

addMany(['LC78211', 'LC78213'], {
  packageId: 'ic-dip',
  pinCount: 30,
  shrinkPitch: true,
  viewNote: VIEW_DIP_SOP,
  role: '30-pin shrink-DIP function switch IC',
  source: 'Sanyo SDIP-30; manual pdf p.53 ic-14.',
});

addMany(['HD6473257P10'], {
  packageId: 'ic-dip',
  pinCount: 64,
  shrinkPitch: true,
  viewNote: VIEW_DIP_SOP,
  role: '64-pin shrink-DIP sub-CPU',
  source: 'Hitachi SDIP-64 (1.778 mm pitch); manual pdf p.53 ic-15.',
});

// ---------- SOP / VSOP ICs ----------
addMany(['NJM2068MD-T1', 'NJM2904M-T1', 'NJM2904G-T1', 'UPC4570G2'], {
  packageId: 'ic-sop',
  pinCount: 8,
  viewNote: VIEW_DIP_SOP,
  role: '8-pin SOP dual op-amp',
  source: 'JEDEC MS-012 SOP-8; manual pdf p.53 ic-19.',
});

addMany(['TC74HC00AF', 'TC74HC02AF-TP1', 'TC74HCU04AF-TP1', 'UPC4574G2'], {
  packageId: 'ic-sop',
  pinCount: 14,
  viewNote: VIEW_DIP_SOP,
  role: '14-pin SOP logic / quad op-amp IC',
  source: 'Toshiba SOP14-P-300-1.27A; manual pdf p.53 ic-20.',
});

addMany(['TC4052BF', 'TC74HC151AF', 'TC74HC153AF', 'TC74HC157AF'], {
  packageId: 'ic-sop',
  pinCount: 16,
  viewNote: VIEW_DIP_SOP,
  role: '16-pin SOP logic / mux IC',
  source: 'Toshiba SOP16-P-300-1.27A; manual pdf p.53 ic-24.',
});

addMany(['AK4324-VF'], {
  packageId: 'ic-sop',
  pinCount: 24,
  shrinkPitch: true,
  viewNote: VIEW_DIP_SOP,
  role: '24-pin VSOP delta-sigma DAC',
  source: 'AKM VSOP-24 (0.65 mm pitch); manual pdf p.53 ic-25.',
});

addMany(['AK5391-VS', 'UM61256FS-15Q'], {
  packageId: 'ic-sop',
  pinCount: 28,
  viewNote: VIEW_DIP_SOP,
  role: '28-pin SOP ADC / SRAM IC',
  source: 'JEDEC SOP-28; manual pdf p.53 ic-16.',
});

addMany(['M5M51008BFP-55', 'MSM27C131ZB'], {
  packageId: 'ic-sop',
  pinCount: 32,
  viewNote: VIEW_DIP_SOP,
  role: '32-pin wide SOP memory IC',
  source: 'Mitsubishi 525-mil SOP-32; manual pdf p.53 ic-21.',
});

// ---------- QFP ICs ----------
addMany(['YM3436DK'], {
  packageId: 'ic-qfp',
  pinCount: 44,
  viewNote: VIEW_QFP,
  role: '44-pin QFP digital audio interface receiver',
  source: 'Yamaha QFP-44 (11 pins/side); manual pdf p.53 ic-26.',
});

addMany(['LC75710NE'], {
  packageId: 'ic-qfp',
  pinCount: 64,
  viewNote: VIEW_QFP,
  role: '64-pin QFP fluorescent display driver',
  source: 'Sanyo QFP-64 (16 pins/side); manual pdf p.53 ic-17.',
});

addMany(['HD64F3337YF16', 'DSPI56009FJ81', 'DSP56009FJ81', 'CPU'], {
  packageId: 'ic-qfp',
  pinCount: 80,
  viewNote: VIEW_QFP,
  role: '80-pin QFP microprocessor / DSP',
  source: 'Hitachi FP-80A / Motorola QFP-80 (14x14 mm, 20 pins/side); manual pdf p.53 ic-22.',
});

addMany(['PM4007A', 'YSS249'], {
  packageId: 'ic-qfp',
  pinCount: 100,
  qfpSides: [30, 20],
  viewNote: VIEW_QFP,
  role: '100-pin rectangular QFP DSP',
  source: 'Yamaha QFP-100 rectangular (30x20 pins, 20x14 mm); manual pdf p.53 ic-18.',
});

addMany(['YSS214'], {
  packageId: 'ic-qfp',
  pinCount: 128,
  viewNote: VIEW_QFP,
  role: '128-pin QFP sound-field DSP',
  source: 'Yamaha QFP-128 (32 pins/side, 20x20 mm); manual pdf p.53 ic-23.',
});

/** Look up a semiconductor entry by model name or first token of desc. */
export function lookupSemi(nameOrDesc: string | undefined): SemiEntry | null {
  if (!nameOrDesc) return null;
  const trimmed = nameOrDesc.trim();
  const full = normDevice(trimmed);
  if (DB[full]) return DB[full]!;
  // Try first whitespace token (e.g. "2SC5200 O,R" -> "2SC5200", "UDZ 6.8BTE-17 6.8V" -> "UDZ6.8BTE-17")
  const tokens = trimmed.split(/\s+/);
  if (tokens[0]) {
    const t0 = normDevice(tokens[0]);
    if (DB[t0]) return DB[t0]!;
  }
  if (tokens.length >= 2) {
    const t01 = normDevice(`${tokens[0]}${tokens[1]}`);
    if (DB[t01]) return DB[t01]!;
  }
  // Prefix / pattern match for zener series (MTZJ*, UDZ*)
  const upper = full.toUpperCase();
  if (/^MTZJ/.test(upper)) {
    return {
      packageId: 'diode-do35',
      role: 'Axial glass Zener diode (DO-35)',
      source: 'ROHM MTZJ series DO-35 glass axial outline; manual pdf p.53 di-01.',
    };
  }
  if (/^UDZ/.test(upper)) {
    return {
      packageId: 'diode-sod323',
      role: 'Surface-mount Zener diode (SOD-323)',
      source: 'ROHM UDZ series SOD-323 outline; manual pdf p.53 di-02.',
    };
  }
  return null;
}
