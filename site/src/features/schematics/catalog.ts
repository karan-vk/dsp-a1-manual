/*
 * The eight schematic sheets (pdf pages 54–61). Only used as a fallback description for sheets whose
 * transcription has not landed yet; once `data/manual/schematic-pNN.json` exists its own title and summary win.
 * The board names come from the connector pointers printed on the transcribed sheets ("P-E68/J66" etc.)
 * and from the survey of the scans that the extraction tasks started from.
 */
export interface SheetHint {
  pdf: number;
  name: string;
  hint: string;
}

export const SHEET_HINTS: SheetHint[] = [
  { pdf: 54, name: 'DSP (5)', hint: 'Analog inputs: phono amplifier, rear sockets, input and record-out selectors' },
  { pdf: 55, name: 'DSP (2)', hint: 'DTS decoder board' },
  { pdf: 56, name: 'DSP (1)', hint: 'Digital audio: digital inputs, Dolby Digital and DTS decoding, the sound-field processor and the converters' },
  { pdf: 57, name: 'FUNCTION', hint: 'Main microcomputer, protection supervision, master volume and the analog output path' },
  { pdf: 58, name: 'DSP (3, 4 & 6)', hint: 'Front display, front-panel keys and the remote sensor' },
  { pdf: 59, name: 'TONE CON', hint: 'Tone controls, headphone amplifier, front inputs and selector knobs' },
  { pdf: 60, name: 'VIDEO', hint: 'Video switching and on-screen display, front-effect power amplifiers and the power supplies' },
  { pdf: 61, name: 'MAIN', hint: 'Power amplifiers, speaker relays, protection detectors and the main supply' },
];

export const HINT_BASIS =
  'Expected content: from the connector pointers printed on the sheets already transcribed (e.g. "DSP (1) P-E68/J66") and a survey of the scan. Replaced by the real transcription when it lands.';

export const hintFor = (pdf: number) => SHEET_HINTS.find((h) => h.pdf === pdf);
