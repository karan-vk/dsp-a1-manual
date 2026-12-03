/*
 * Authored (not extracted) material for the protection cards: ranked likely causes and the first checks.
 * The manual ranks nothing, so every entry says where it comes from:
 *   display / history / other / trouble → the manual's own sentence (or the extractor's reading of it) at that spot
 *   general                             → ordinary amplifier practice, never presented as the manual's word
 * Order inside a list = suggested order of trying (cheap, safe and common first).
 */
import type { SrcKind } from '../../lib/types.ts';

export type Where = 'display' | 'history' | 'other' | 'trouble' | 'none';

export interface Cause {
  text: string;
  kind: SrcKind;
  where: Where;
  /** Shown in the chip popover. */
  basis: string;
}
export interface Check {
  id: string;
  title: string;
  body: string;
  /** Needs the cover off or a meter: hazard callout first. */
  tech?: boolean;
  where?: Where;
  kind?: SrcKind;
  basis?: string;
}
export interface Extra {
  causes: Cause[];
  checks: Check[];
  /** DIAG menu 9 sub-menu that shows this input. */
  diagSub?: string;
}

export const EXTRA: Record<string, Extra> = {
  'I PROTECTION': {
    diagSub: 'REC KEY THM',
    causes: [
      { text: 'A short circuit in the speaker cables or at the speaker terminals: a stray strand touching the next terminal or the chassis. Or a speaker with far lower impedance than the amplifier is rated for, driven loudly.', kind: 'derived', where: 'display', basis: 'The manual says the cause can be the user’s speaker or setting; the wiring examples are the extractor’s plain-language reading.' },
      { text: 'An old event. The amplifier remembers the last trip, so the message may describe something that happened long ago at the owner’s home, not a present fault.', kind: 'manual', where: 'history', basis: 'Protection history box, manual p.9.' },
      { text: 'A damaged power-amplifier channel, for example a failed output transistor. The message comes back with every speaker disconnected.', kind: 'derived', where: 'display', basis: 'Over-current is sensed on each channel’s output transistors; a failed device draws too much (extractor reading of manual p.9 and the IC1 pin table).' },
      { text: 'A fault in the detection circuit itself, or a connector that has come off (connectors #1, #3, #4 and others).', kind: 'manual', where: 'trouble', basis: 'Trouble table, manual p.11.' },
    ],
    checks: [
      { id: 'off', title: 'Switch off and unplug the amplifier.', body: 'Do not keep switching it on to “see if it comes back”.' },
      { id: 'speakers', title: 'Disconnect all speaker cables and inspect them.', body: 'Look at both ends of every cable and at the terminals for stray strands touching each other or the chassis. Put right what you find.', where: 'display', kind: 'derived', basis: 'Plain-language advice from the manual’s remark that the cause can be the user’s speaker or setting.' },
      { id: 'noload', title: 'Try again with no speakers connected, volume at minimum.', body: 'If the message does not come back, reconnect the speakers one at a time to find the bad speaker or cable.', kind: 'general', basis: 'General amplifier practice.' },
      { id: 'inside', title: 'If it comes back with nothing connected, stop.', body: 'The fault is inside the amplifier (a damaged power-amplifier channel). It needs a bench repair. Do not keep re-powering it.', where: 'display', kind: 'derived', basis: 'Extractor reading of manual p.9.' },
      { id: 'cold', title: 'Check each channel’s output devices, cold.', body: 'Mains unplugged and the reservoir capacitors discharged. The manual says the abnormal channel is found by checking the transistor where current is detected. On the block diagram the PROTECTION block lists Q317, 318, 339, 340, 355, 356, 375, 376; check those and the emitter resistors of the output stage.', tech: true, where: 'display', kind: 'derived', basis: 'Manual p.9 supplementary sentence; transistor list from the block diagram (low confidence).' },
      { id: 'conn', title: 'Check connectors #1, #3, #4, flat cables, solder and tracks around the detection circuit.', body: 'A loose connector gives the same message as a failed part. PRI (CPU pin 65) arrives on FUNCTION CB1 pin 16 = MAIN CB305 pin 6 (MAIN CB305 pin = 22 − FUNCTION CB1 pin).', tech: true, where: 'trouble', kind: 'manual', basis: 'Trouble table, manual p.11; CB305/CB1 pin mapping from the MAIN and FUNCTION sheets (pdf 57, 61).' },
      { id: 'w311', title: 'Front-effect channels: W311 only with the set off and discharged.', body: 'W311 carries ±B2, FLI/FRI, FL/FR and PRI from VIDEO (5). The manual gives no “unplug W311 and look for 47.1 V” procedure. Watch the detectors during the fault event; a static reading after the trip proves nothing.', tech: true, where: 'none', kind: 'derived', basis: 'MAIN and VIDEO sheets (pdf 60, 61), reviewed against the scan; the factory hint on manual p.9 gives no unplug sequence.' },
    ],
  },
  'PS PRT': {
    diagSub: 'PRD PRV',
    causes: [
      { text: 'One internal supply voltage is missing or wrong: a blown internal fuse, a failed voltage regulator, or a short on one supply line.', kind: 'derived', where: 'display', basis: 'Extractor’s plain-language reading of the monitored supplies on manual p.9.' },
      { text: 'A loose or broken connection from a transformer secondary winding (connectors CB104 and CB202).', kind: 'derived', where: 'display', basis: 'The manual lists the secondary windings as monitored sources; connectors as printed.' },
      { text: 'A connector that has come off, or a fault around the microprocessor that does the monitoring.', kind: 'manual', where: 'other', basis: 'Manual p.9: “the cause may exist in the connector which has come off or around CPU”.' },
    ],
    checks: [
      { id: 'off', title: 'Switch off and unplug the amplifier.', body: 'This is an internal fault. It is not caused by the speakers or the source, so nothing outside can fix it.', where: 'display', kind: 'derived', basis: 'Extractor reading of manual p.9.' },
      { id: 'note', title: 'Write down the number after “PS PRT :”.', body: 'It is the reading of the supply monitor at the moment of the trip, in percent of 5 V. Normal is 3 to 20.', where: 'display', kind: 'manual', basis: 'Manual pp.9 and 19.' },
      { id: 'blank', title: 'If the display shows nothing at all, that can still be PS PRT.', body: 'The manual says the display may stay dark when the supply that feeds the display itself has failed. Start DIAG: the stored message appears for two seconds.', where: 'display', kind: 'manual', basis: 'Manual p.9.' },
      { id: 'rails', title: 'Measure the supplies the monitor watches.', body: 'The two transformer secondary connections (CB104, CB202) and the stabilised rails: ±15 V, ±5 V, +5D1, +5D2 and VP (the display’s negative supply). Look for the one that is missing, low, or sagging. The percentage does not tell you which rail it was.', tech: true, where: 'display', kind: 'derived', basis: 'Monitored sources as listed on manual p.9; “combined reading” from the extractor.' },
      { id: 'pin', title: 'Compare PRV in DIAG menu 9, page 2, with the pin.', body: 'About 0.5 V is printed at CPU pin 30 on the FUNCTION schematic, which is 10 on the percent scale, inside 3–20.', tech: true, where: 'none', kind: 'derived', basis: 'IC1 pin table and FUNCTION schematic.' },
    ],
  },
  'DC PRT': {
    diagSub: 'PRD PRV',
    causes: [
      { text: 'A failed power-amplifier channel: a shorted output transistor or a fault in its driver stage puts a steady voltage on the speaker output. Almost always the cause when the message is real.', kind: 'derived', where: 'display', basis: 'Extractor’s plain-language reading of manual p.9: the DC output is detected in each channel.' },
      { text: 'A fault in the DC-detect circuit, or a connector that has come off, so a healthy channel is reported as bad.', kind: 'manual', where: 'other', basis: 'Manual p.9 and the trouble table on p.11.' },
    ],
    checks: [
      { id: 'off', title: 'Switch off, unplug, and disconnect the speakers.', body: 'A steady DC voltage at a speaker output can burn out a loudspeaker. Do not keep switching it on.', where: 'display', kind: 'derived', basis: 'Extractor’s plain-language reading of manual p.9.' },
      { id: 'inside', title: 'Treat it as a bench repair.', body: 'There is nothing to adjust from outside. Note the percentage shown after “DC PRT :”; normal on menu 9 is 1 to 13.', where: 'display', kind: 'manual', basis: 'Manual pp.9 and 19.' },
      { id: 'dc', title: 'Measure DC at each power-amplifier output, speakers disconnected.', body: 'It should be within a few tens of millivolts of 0 V. The channel sitting near a supply rail is the faulty one. Measure at the amplifier-side ends of R486/R466/R465/R531–R534. Do not lift a DC-sense resistor and power the amplifier to find a channel; if a part must be lifted, do it unpowered and discharged, and refit it before power is applied again.', tech: true, kind: 'general', basis: 'General amplifier practice; DC-sense resistors from the MAIN sheet (pdf 61). The manual prints no figure.' },
      { id: 'det', title: 'Check the detect circuit: PRD at CPU pin 31 (about 0.4 V printed, 8 on the percent scale).', body: 'Each channel’s output is combined into one detector. Check its resistors, capacitors and connectors. PRD comes from MAIN CB305 pin 2 to FUNCTION CB1 pin 20.', tech: true, where: 'display', kind: 'derived', basis: 'IC1 pin table and FUNCTION schematic; combination of channels per extractor reading.' },
    ],
  },
  'TMP PRT': {
    diagSub: 'REC KEY THM',
    causes: [
      { text: 'Poor cooling: ventilation slots covered, the amplifier boxed into a closed cabinet, or sitting on another hot component.', kind: 'derived', where: 'display', basis: 'Extractor’s plain-language reading of manual p.9.' },
      { text: 'Speakers of too low an impedance, making the power stage work much harder than rated.', kind: 'derived', where: 'display', basis: 'Extractor’s plain-language reading of manual p.9.' },
      { text: 'A power-amplifier channel that draws too much current even at rest. It trips when cold or at low volume.', kind: 'derived', where: 'display', basis: 'Extractor’s plain-language reading of manual p.9.' },
      { text: 'The temperature sensor or its wiring. A THM reading above 40 on menu 9 points at the sensing circuit, not at the heat sink.', kind: 'manual', where: 'none', basis: 'Menu 9 text, manual p.19.' },
    ],
    checks: [
      { id: 'cool', title: 'Switch off and let it cool completely.', body: 'Give it time before trying again.', where: 'display', kind: 'derived', basis: 'Extractor reading of manual p.9.' },
      { id: 'air', title: 'Clear the ventilation slots and give it room.', body: 'Do not stack things on it or put it in a closed cabinet. Check that the speakers are not of too low an impedance.', where: 'display', kind: 'derived', basis: 'Extractor reading of manual p.9.' },
      { id: 'low', title: 'Switch on again at low volume.', body: 'If it trips again when cold or at low volume, the fault is the sensor circuit or a power-amplifier channel: bench repair.', where: 'display', kind: 'derived', basis: 'Extractor reading of manual p.9.' },
      { id: 'thm', title: 'Read THM in DIAG menu 9, page 1, with the amplifier cold.', body: 'Normal is 6 to 40. The number falls as the heat sink warms: below 5 the amplifier switches off. Above 40 suspect the sensing circuit.', tech: true, where: 'none', kind: 'manual', basis: 'Menu 9, manual p.19.' },
      { id: 'sensor', title: 'Check the sensor and its wiring.', body: 'The signal arrives on connector CB13 (TH1/TH4) of the FUNCTION board. The manual associates the rectifier heat sink and D101 on MAIN (3) with models J, U, C, and the amplifier heat sink with R, T, A, B, G; the sentence is ambiguous as printed.', tech: true, where: 'display', kind: 'derived', basis: 'Manual p.9 (ambiguous), FUNCTION schematic.' },
    ],
  },
};
