// Safety facts confirmed by the second adversarial review (astra-B) of the schematic and parts data.
// Shared by safety, parts, specs, tools and the troubleshooting pages so the wording stays identical.
// Each fact carries the page it was checked against.
import type { Src } from './types.ts';

export interface SafetyFact {
  title: string;
  text: string;
  src: Src;
  /** Where the fact applies, for matching in the parts and schematic views. */
  refs?: { board: string; refs: string[] }[];
}

/** Fan and motor checks (MAIN (3), CB108). */
export const FAN_TEST: SafetyFact = {
  title: 'Fan checks: measure, never feed',
  text:
    'Measure only the signals (FAN DAC at FUNCTION CB4/CB901, FAN+/FAN− at CB108) with the set running. Never apply an external ' +
    'voltage to the fan while it is connected to MAIN (3). To test the motor itself: switch off, unplug, discharge, disconnect CB108, ' +
    'and test the motor side only. The printed fan readings on the MAIN sheet are the fan-off state (Q101 27.0 V, FAN+ 0 V).',
  src: { pdfPage: 61, manualPage: 73, bbox: [570, 3990, 850, 620] },
  refs: [{ board: 'MAIN', refs: ['CB108', 'Q101', 'Q102'] }],
};

/** DC-detect resistors on the power-amp outputs. */
export const DC_SENSE: SafetyFact = {
  title: 'Do not lift a DC-sense resistor and power up',
  text:
    'Do not lift a DC-sense resistor and power the amplifier to find a channel. Measure PRD (0.4 V printed) and the amplifier-side ' +
    'ends of R486/R466/R465/R531–R534 instead. If a part must be lifted, do it unpowered and discharged, and refit it before power is ' +
    'applied again.',
  src: { pdfPage: 61, manualPage: 73, bbox: [1080, 1720, 190, 240] },
  refs: [{ board: 'MAIN', refs: ['R486', 'R466', 'R465', 'R531', 'R532', 'R533', 'R534'] }],
};

/** SW701, the Canadian model's speaker-impedance selector (DSP (6)). */
export const SW701: SafetyFact = {
  title: 'SW701 is a speaker-impedance selector, not a mains tap',
  text:
    'SW701 (VZ075500, safety part) is the MAIN-amplifier 4 Ω/8 Ω speaker-impedance selector (Canadian model). It has two isolated ' +
    'poles. W701 and W702 are separate leads, switched between CB701 (8 Ω, red) and CB702 (4 Ω, blue). They must never be joined. ' +
    'Switch the amplifier off before moving it.',
  src: { pdfPage: 58, manualPage: 70 },
  refs: [{ board: 'DSP', refs: ['SW701'] }],
};

/** The 17 safety-marked transistors on the VIDEO board family (front-effect amplifier and standby). */
export const VIDEO_SAFETY_TRANSISTORS: SafetyFact = {
  title: '17 safety-marked transistors on VIDEO',
  text:
    'Q104 (R and T models only), Q301–Q309, Q310A/C, Q312, Q313, Q314A/C and Q316 are safety-marked in the VIDEO parts list. ' +
    'Replace them only with the listed part number and one of the listed ranks.',
  src: { pdfPage: 77, manualPage: 89 },
  refs: [{
    board: 'VIDEO',
    refs: ['Q104', 'Q301', 'Q302', 'Q303', 'Q304', 'Q305', 'Q306', 'Q307', 'Q308', 'Q309', 'Q310A', 'Q310C', 'Q312', 'Q313', 'Q314A', 'Q314C', 'Q316'],
  }],
};

/** Resistor classes that are easy to confuse: fire-proof is not fusible. */
export const RESISTOR_CLASSES: { code: string; name: string; plain: string; examples: string; src: Src }[] = [
  {
    code: 'R.CAR.FP',
    name: 'Fire-proof carbon-film resistor',
    plain: 'Built not to catch fire when overloaded. It is not a fuse and is not meant to open on purpose. Replace with the same fire-proof type.',
    examples: 'MAIN R111, R383, R384, R440, R480, R481; R475/R476 on the DSP (5) sheet (HV455100); TONE CONTROL R838/R839 (HV453330, 3.3 Ω)',
    src: { pdfPage: 61, manualPage: 73 },
  },
  {
    code: 'R.FUS',
    name: 'Fusible resistor',
    plain: 'Designed to open like a fuse when a fault draws too much current. An open one points to a fault further along the circuit.',
    examples: 'MAIN R382, R439, R441, R482',
    src: { pdfPage: 61, manualPage: 73 },
  },
  {
    code: 'R.MTL.FLM',
    name: 'Metal-film resistor (safety part)',
    plain: 'A safety-marked precision resistor. It is not designed to burn open like a fuse; replace it only with the listed part.',
    examples: 'VIDEO R206–R209 (VP939700 4.7 Ω 1 W, VP939500 1 Ω 1 W)',
    src: { pdfPage: 60, manualPage: 72 },
  },
];

/** Rear AC outlets (TE101 on VIDEO; J/U/C/R/T models). */
export const AC_OUTLETS: SafetyFact = {
  title: 'The unswitched AC outlet is always live',
  text:
    'The unswitched AC outlet is live whenever the amplifier is plugged in, including standby. The switched outlets follow the power ' +
    'relay. The mains interference capacitor is C104 (0.01 µF / 275 V) across the RY101 contacts.',
  src: { pdfPage: 60, manualPage: 72 },
  refs: [{ board: 'VIDEO', refs: ['TE101', 'C104', 'RY101'] }],
};

/** Service-sheet names for the low-voltage rails. */
export const RAIL_NAMES: { name: string; from: string; value: string }[] = [
  { name: '+5D1', from: 'IC206', value: '5.2 V' },
  { name: '+5D2', from: 'IC205', value: '5.0 V' },
  { name: '+5V', from: 'IC203', value: '4.8 V' },
  { name: '−5V', from: 'IC204', value: '−4.8 V' },
  { name: '+10', from: 'unregulated', value: 'about 9.0 V' },
];
export const RAIL_NAMES_NOTE = 'Use the service-sheet names when you measure. The block diagram’s “+5D” means +5D1 and +5D2, and its “−5D” is −5V: there is no −5D test point.';

/**
 * Procedure rules from the third adversarial review (astra-C). Same wording as the repair guides and the wizard
 * (work/tmp/syn_common.py), so the safety page and the guides never disagree. `src` is set where the manual prints it.
 */
export interface SafetyRule {
  title: string;
  text: string;
  src?: Src;
  basis?: string;
}

/** astra-C-007: a plain variac is not a current limiter. */
export const CURRENT_LIMITER: SafetyRule = {
  title: 'First switch-on through a real current limiter',
  text:
    'Use a real current limiter: a dim-bulb (series lamp) tester, or a variac that has its own current limit or ammeter. ' +
    'A plain variac only lowers the voltage; on its own it does not limit the current into a fault. No speakers, no source, ' +
    'volume at minimum. A lamp that stays bright means a fault: switch off and stop.',
  basis: 'Bench practice for a first or post-repair switch-on (refurbishment research, firstPowerUp); not printed in the service manual.',
};

/** astra-C-007: what happens between the limited switch-on and the normal-voltage checks. */
export const LIMITER_TRANSITION: SafetyRule = {
  title: 'Then take the limiter out',
  text:
    'When the limited switch-on has passed: switch off, unplug, take the limiter out of circuit and check the big capacitors are ' +
    'discharged. All later checks (idling current, output DC, DIAG readings) are made at normal mains voltage, because a lamp or a ' +
    'low variac setting changes relay operation, idling current and the protection readings.',
  basis: 'Bench practice (refurbishment research, firstPowerUp).',
};

/** astra-C-010/027: the safe idling-current order. */
export const BIAS_ORDER: SafetyRule = {
  title: 'Idling current: the safe order',
  text:
    'Discharge first, clip the meter on with the power off, then watch the meter as you switch on. If a channel reads 0 mV, rises ' +
    'quickly or is far above 6 mV, switch off and unplug at once: repair it, do not trim it. Only a steady, plausible reading gets ' +
    'the 10-minute warm-up with no signal and then the adjustment to 2.5–6 mV. Switch off, unplug and check the capacitors again ' +
    'before moving the clips.',
  src: { pdfPage: 10, manualPage: 8, bbox: [277, 718, 1826, 399] },
};

/** BIAS_ORDER as numbered steps, for pages that show the order as a list. Same wording and order as BIAS_ORDER.text. */
export interface BiasStep {
  id: string;
  text: string;
  /** The step that tells the reader to stop; shown with a "Stop step" badge. */
  stop?: boolean;
}
export const BIAS_STEPS: BiasStep[] = [
  { id: 'discharge', text: 'Switch off, unplug and check the big capacitors are discharged.' },
  { id: 'clip', text: 'Clip the meter on to the channel’s test resistor with the power off.' },
  { id: 'watch', text: 'Volume down, no signal. Switch on while watching the meter.' },
  {
    id: 'stop',
    stop: true,
    text: 'Stop at once if the channel reads 0 mV, rises quickly or is far above 6 mV. Switch off and unplug. Repair it; do not trim it.',
  },
  { id: 'warm', text: 'Only if the reading is steady and plausible: warm up for 10 minutes with no signal, still watching the meter.' },
  { id: 'adjust', text: 'Then adjust to 2.5–6 mV. Switch off, unplug and check the capacitors again before moving the clips.' },
];

/** astra-C-001/002: the MAIN IN test without a full-power blast. */
export const MAIN_IN_TEST: SafetyRule = {
  title: 'A safe MAIN IN test',
  text:
    'Only with a source that has its own volume control, or an in-line attenuator, turned fully down: never a fixed-output CD ' +
    'player, because the amplifier’s volume knob is before these sockets. Switch off and unplug, pull the coupler bar for the ' +
    'channel, plug the source into MAIN IN, switch on and raise the source volume slowly. Afterwards switch off, unplug and put ' +
    'every coupler bar back firmly.',
  src: { pdfPage: 3, manualPage: 1, bbox: [1040, 2620, 500, 360] },
};

/** astra-C-011: owner’s manual ventilation clearance. */
export const VENTILATION: SafetyRule = {
  title: 'Ventilation',
  text:
    'At least 30 cm of free space above the top panel and 10 cm behind and on both sides; not in a closed cabinet, not on top of ' +
    'other hot equipment. After a heat shutdown (TMP PRT) do not keep playing it to test the cooling.',
  basis: 'Owner’s manual CAUTIONS (ventilation clearance).',
};

/** astra-C-008: post-service leakage test (TO SERVICE PERSONNEL). */
export const LEAKAGE_TEST: SafetyRule = {
  title: 'Leakage test before release (120 V models)',
  text:
    'An approved AC leakage tester (1500 Ω in parallel with 0.15 µF) from earth to every exposed metal part: at most 0.5 mA, ' +
    'repeated with the supply polarity reversed by the tester. Playing music does not test this.',
  src: { pdfPage: 3, manualPage: 1, bbox: [210, 320, 2060, 1420] },
};

/** Which of the facts above names this board-scoped part. */
export function factsForRef(board: string | undefined, ref: string | undefined): SafetyFact[] {
  if (!board || !ref) return [];
  const b = board.toUpperCase();
  return [FAN_TEST, DC_SENSE, SW701, VIDEO_SAFETY_TRANSISTORS, AC_OUTLETS].filter((f) =>
    f.refs?.some((r) => b.startsWith(r.board) && r.refs.includes(ref.toUpperCase())));
}

export function resistorClass(code: string | undefined) {
  return code ? RESISTOR_CLASSES.find((c) => c.code === code) : undefined;
}
