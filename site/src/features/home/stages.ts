/**
 * The six stages of the "Follow the signal" strip on the Bench. `id` is the value of
 * /signal-flow?stage=<id> (URL contract: the signal-flow feature must accept these).
 * `chips` are the IC type numbers printed in the manual for that stage.
 */
export interface SignalStage {
  id: string;
  title: string;
  detail: string;
  /** IC ids in data/manual/ics-*.json that belong to this stage. */
  ics?: string[];
}

export const SIGNAL_STAGES: SignalStage[] = [
  { id: 'inputs', title: 'Inputs', detail: 'Analog, optical, coaxial, AC-3 RF', ics: ['dsp-ic6'] },
  { id: 'dir', title: 'Digital receiver', detail: 'DIR · YM3436', ics: ['dsp-ic8'] },
  { id: 'decoders', title: 'Decoders', detail: 'AC-3 · YSS249 / DTS · DSP56009', ics: ['dsp-ic5'] },
  { id: 'sound-fields', title: 'Sound fields', detail: 'CDSP · YSS214 + SRAM', ics: ['dsp-ic2'] },
  { id: 'dac', title: 'D/A converters', detail: 'AK4324' },
  { id: 'power-amp', title: 'Power amplifiers', detail: 'Main, center, rear, front' },
];
