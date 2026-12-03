/**
 * Entry symptoms shown on the Bench (home) and accepted by the troubleshooter as `?symptom=<id>`.
 * `manual` is the exact symptom heading in diag.json → troubleCauses[].symptom (when the manual has one),
 * so the troubleshooter can join to the manual's cause list. Ids are part of the URL contract: never rename.
 */
export interface SymptomEntry {
  id: string;
  label: string;
  manual?: string;
  /** Protection display id this symptom usually leads to. */
  protection?: string;
  /** Position among the Bench (home) tiles; entries without it appear only in the troubleshooter and search. */
  home?: number;
  /** Stop-now symptom (smell, smoke): shown first and styled as a warning. */
  urgent?: boolean;
}

export const SYMPTOMS: SymptomEntry[] = [
  { id: 'shuts-off', label: 'Turns on, then shuts off', manual: 'Power turns OFF after being turned ON (The protection function works.)', home: 1 },
  { id: 'no-digital', label: 'No digital sound', manual: 'Digital sound is not produced', home: 5 },
  { id: 'no-ac3', label: 'AC-3 sound is not produced', manual: 'AC-3 sound is not produced' },
  { id: 'no-pro-logic', label: 'Pro Logic sound is not produced', manual: 'PRO LOGIC sound is not produced' },
  { id: 'no-effect', label: 'Effect sound is not produced', manual: 'EFFECT sound is not produced' },
  // Wizard entry points from data/synth/symptoms.json → new (one per entry point).
  { id: 'wont-turn-on', label: 'It won’t turn on', home: 2 },
  { id: 'i-protection', label: 'It switches off instantly (I PROTECTION)', protection: 'I PROTECTION' },
  { id: 'ps-prt', label: 'It switches off after 2 seconds (PS PRT)', protection: 'PS PRT' },
  { id: 'dc-prt', label: 'It switches off after about 3 seconds (DC PRT)', protection: 'DC PRT' },
  { id: 'tmp-prt', label: 'It switches off when hot (TMP PRT)', protection: 'TMP PRT' },
  { id: 'no-sound', label: 'No sound from some or all speakers', home: 3 },
  { id: 'main-lr-silent', label: 'Main left and right are silent or weak' },
  { id: 'one-channel', label: 'One speaker or one pair is silent', home: 4 },
  { id: 'distortion-hum', label: 'One channel distorted, or hum', home: 6 },
  { id: 'display', label: 'Display flickers, has a blank line, or is dim', home: 7 },
  { id: 'forgets-settings', label: 'It forgets my settings', home: 8 },
  { id: 'controls', label: 'Buttons or remote not responding' },
  { id: 'noise-controls', label: 'Crackle when turning the volume or switching', home: 9 },
  { id: 'video', label: 'Picture or on-screen menus missing' },
  { id: 'smoke', label: 'It smells hot or smokes', urgent: true },
  { id: 'stored-unit', label: 'It has been stored for years' },
  { id: 'after-refurb', label: 'I have just repaired or refurbished it' },
];

/** The Bench tiles, in order (urgent first). */
export const HOME_SYMPTOMS: SymptomEntry[] = [
  ...SYMPTOMS.filter((s) => s.urgent),
  ...SYMPTOMS.filter((s) => s.home !== undefined && !s.urgent).sort((a, b) => a.home! - b.home!),
];

/** The "something else" entry (free description / guided questions). */
export const OTHER_SYMPTOM: SymptomEntry = { id: 'other', label: 'Something else: describe it' };

export const symptomById = (id: string | null | undefined) =>
  id ? (SYMPTOMS.find((s) => s.id === id) ?? (id === OTHER_SYMPTOM.id ? OTHER_SYMPTOM : undefined)) : undefined;
