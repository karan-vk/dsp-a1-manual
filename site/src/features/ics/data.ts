import { useData } from '../../lib/data.ts';
import type { Bbox, Confidence, Ic, IcPin, Levels, Provenanced, Src } from '../../lib/types.ts';

export type Side = 'top' | 'right' | 'bottom' | 'left';
export type Sides = Partial<Record<Side, [number, number]>>;

type WordedFact = Provenanced & { text: string };
type PinLink = { ic: string; pin: number };

export interface Pin extends IcPin {
  signal?: string;
  used?: boolean;
  ioDerived?: string;
  nameOnDrawing?: string;
  nameOnBlockDiagram?: string;
  nameOnSchematic?: string;
  drawingNote?: string;
  activeLowBasis?: string;
  sic?: string | boolean;
  discrepancy?: string | boolean;
  schematic?: { label?: string; dcV?: string; uncertain?: boolean; note?: string };
  links?: PinLink[];
  connectsConfidence?: Confidence;
  diagStatus?: WordedFact;
  protection?: {
    display: string; plain?: string; srcDisplay?: Src;
    adItem?: string; srcAd?: Src; normalPercent?: [number, number];
  };
  adCheck?: {
    adItem: string; adItemText?: string; srcAd?: Src; standardValuesTitle?: string; srcStandardValues?: Src;
    standardValues?: { label: string; percent: number; volts: number }[];
  };
}

export type Schematic = Provenanced & {
  pdfPage: number;
  bbox?: Bbox;
  dcVoltagesPrinted?: Record<string, string>;
  uncertainVoltages?: Record<string, string>;
};

export interface Chip extends Omit<Ic, 'package' | 'pins' | 'blockDiagram'> {
  heading?: string;
  headingSrc?: Src;
  role?: Levels & Provenanced;
  package?: {
    type?: string; pinCount?: number; sides?: Sides; pin1?: string;
    pdfPage?: number; drawingBbox?: Bbox; note?: string;
  };
  pins?: Pin[];
  signalGroups?: { name: string; pins: number[]; plain?: string }[];
  schematicRef?: Schematic;
  schematicCrossRef?: Schematic;
  boardNote?: WordedFact;
  diagnostics?: (Provenanced & { what: string; pins?: number[]; plain?: string; symptoms?: string[] })[];
  ioLegend?: (Provenanced & { code: string; meaning: string })[];
  blockDiagram?: {
    pdfPage: number; bbox: Bbox; plain?: string; description?: string; blocks?: string[];
    readingNote?: string; readingConfidence?: Confidence;
  } | null;
}

type IcFile = {
  ics?: Chip[];
  crossLinks?: Provenanced & { protection?: (PinLink & { display: string; signal: string })[] };
  relatedIcData?: Provenanced & {
    items?: { expectedId: string; src?: Src; controlledBy?: { ic: string; pins: number[] }[] }[];
  };
  signalChain?: Provenanced & {
    audio?: { step: number; ic?: string | null; text: string }[];
    sharedNets?: { net: string; pins?: PinLink[] }[];
    symptomMap?: { symptom: string; checkFirst: string[]; text: string }[];
  };
};

export const icFiles = ['manual/ics-a', 'manual/ics-b'] as const;
export const semiconductorsFile = 'manual/semiconductors';
export const researchFile = 'research/semiconductors';

export function useChips(enabled = true) {
  const a = useData<IcFile>(enabled ? icFiles[0] : null);
  const b = useData<IcFile>(enabled ? icFiles[1] : null);
  return {
    chips: [...(a.data?.ics ?? []), ...(b.data?.ics ?? [])],
    loading: a.loading || b.loading,
    unavailable: icFiles.filter((_, index) => ![a, b][index]?.data?.ics?.length),
    crossLinks: a.data?.crossLinks,
    relatedIcData: a.data?.relatedIcData,
    signalChain: b.data?.signalChain,
  };
}

export const shortRoles: Record<string, string> = {
  'function-ic1': 'Reads the front panel and remote, switches power, and watches for faults.',
  'dsp-ic1': 'Configures the digital audio chips and relays their status to the main controller.',
  'dsp-ic2': 'Adds the amplifier’s concert hall and cinema sound effects.',
  'dsp-ic5': 'Unpacks Dolby Digital and Pro Logic sound into separate channels.',
  'dsp-ic6': 'Turns LaserDisc RF sound into a digital audio stream.',
  'dsp-ic8': 'Recovers digital audio and timing from the selected input.',
  'video-ic12': 'Draws the amplifier’s menus and messages over the TV picture.',
};

export type CpuLine = Provenanced & { pin: number; name?: string; voltage?: string | null; direction?: string };

export function schematicSource(chip: Chip): Src | undefined {
  const sheet = chip.schematicCrossRef ?? chip.schematicRef;
  return sheet && { pdfPage: sheet.pdfPage, bbox: sheet.bbox };
}

export function schematicPin(chip: Chip, pin: Pin, cpu?: CpuLine) {
  const sheet = chip.schematicCrossRef ?? chip.schematicRef;
  const value = cpu?.voltage ?? pin.schematic?.dcV ?? sheet?.dcVoltagesPrinted?.[pin.pin];
  const uncertainNote = sheet?.uncertainVoltages?.[pin.pin] ?? (cpu?.uncertain ? cpu.note : undefined) ??
    (pin.schematic?.uncertain ? pin.schematic.note : undefined);
  const uncertain = Boolean(uncertainNote || cpu?.uncertain || pin.schematic?.uncertain);
  const src = cpu?.src ?? schematicSource(chip);
  const nominal = value !== undefined && /^[-−+]?\d+(\.\d+)?$/.test(value.trim()) ? Number(value.trim().replace('−', '-')) : undefined;
  return {
    value, nominal, uncertain, uncertainNote, src,
    net: cpu?.name ?? pin.schematic?.label ?? /\bnet ([A-Z/][A-Z0-9/+-]*)\b/i.exec(pin.connectsTo ?? '')?.[1] ?? pin.nameOnSchematic,
    direction: cpu?.direction,
    source: cpu?.src ? { src: cpu.src } : { ...sheet, src, basis: sheet?.basis ?? sheet?.note },
  };
}

export function pinGroup(chip: Chip, pin: Pin) {
  const explicitGroup = pin.group ?? chip.signalGroups?.find((g) => g.pins.includes(pin.pin))?.name;
  if (explicitGroup) return explicitGroup;
  if (pin.used === false || /^(\(?N\.?\s?C\.?\)?|NOT USED)$/i.test(pin.name) || /^(not connected|no connection|not used)\b/i.test(pin.function ?? '')) return 'Unused';
  if (/^(a?v(dd|ss|cc)|vdda?|vssa?|a?gnd)/i.test(pin.name) || ['ground', 'power'].includes(pin.ioDerived ?? '')) return 'Supply and ground';
  if (/^(test|itest|tst|tm\d)/i.test(pin.name)) return 'Test';
  if (pin.ioDerived === 'oscillator') return 'Oscillators';
  if (chip.id === 'video-ic12') {
    if ([3, 4, 5].includes(pin.pin)) return 'CPU interface';
    if ([8, 9, 10, 18, 19].includes(pin.pin)) return 'Video and sync';
    if ([12, 13, 14, 15].includes(pin.pin)) return 'Output ports';
    if (pin.pin === 6) return 'Reset';
  }
  return 'Other pins';
}

export type ChartPin = { n: number; label: string; position: string };
export interface ChartCell extends Provenanced {
  id: string;
  types: string[];
  typeDetails?: { base: string }[];
  package?: string;
  packageProvenance?: Provenanced;
  pinCount?: number;
  pinout?: string;
  pins?: ChartPin[];
  numbersPrinted?: boolean;
  indexMark?: string;
  plain?: string;
  plainProvenance?: Provenanced;
  caution?: WordedFact;
  /** Lead list and wording exactly as the service manual's chart draws it, where that differs from the maker's order in `pins`. */
  pinsAsPrinted?: ChartPin[];
  pinoutAsPrinted?: string;
  discrepancy?: WordedFact & { printed?: string; manufacturer?: string };
  uncertainItem?: string;
  viewNote?: WordedFact;
  standardOrder?: WordedFact;
}
export interface ChartFile {
  title?: WordedFact;
  beginner?: WordedFact;
  technician?: WordedFact;
  groups?: { category: string; headingSrc?: Src; cells?: ChartCell[] }[];
  doubts?: { cell: string; item: string; severity: string; note: string }[];
}
type ResearchSource = { url: string; title: string; type?: string; quote?: string };
export interface ResearchPart extends Provenanced {
  type: string;
  pinout?: string;
  sources?: ResearchSource[];
  replacements?: { type: string; relation: string; caveats?: string; sources?: ResearchSource[] }[];
}
export interface ResearchFile { parts?: ResearchPart[] }

export const typeKey = (s: string) => s.toUpperCase().replace(/Μ/g, 'U').replace(/[^A-Z0-9]/g, '');
export const cellMatches = (cell: ChartCell, type: string) =>
  [...(cell.typeDetails?.map((t) => t.base) ?? []), ...(cell.types ?? [])].some((t) => typeKey(t) === typeKey(type));

export type PinItem = { row: Pin; group: string; schematic: ReturnType<typeof schematicPin> };

export function voltageLabel(schematic: PinItem['schematic']) {
  if (schematic.nominal !== undefined) return `${schematic.value} V`;
  if (schematic.value === '~') return 'Pulsing signal';
  return schematic.value || 'No DC value printed';
}
