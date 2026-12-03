/*
 * Shapes of data/research/refurbishment.json (T22c) as the refurbish feature reads them.
 * Data is untrusted: almost everything is optional and every reader guards.
 */
import type { Confidence, ResearchCorrection, ResearchEvidence, Src, SrcKind } from '../../lib/types.ts';

export type TierId = 'essential' | 'recommended' | 'full';

export interface Range {
  low: number;
  high: number;
}

export interface RawSource {
  url?: string;
  title?: string;
  type?: string;
  quote?: string;
  date?: string;
  accessed?: string;
  accessedVia?: string;
  language?: string;
}

export interface RawPrice {
  id: string;
  item: string;
  spec?: string;
  priceUSD: { low: number; high: number; per?: string };
  qtyBasis?: string;
  url?: string;
  retailer?: string;
  accessed?: string;
  verification?: string;
  partNo?: string;
  status?: string;
  note?: string;
}

export interface CapGroupRaw {
  value: string;
  rating: string;
  count: number;
  refs: string[];
  partNos?: string[];
  priceClass: string;
  marketNote?: string;
}

export interface PriceClass {
  what: string;
  low: number;
  high: number;
  anchor?: string[];
  basis?: string;
}

export interface WearRow {
  board: string;
  ref: string;
  partNo?: string;
  type?: string;
  desc?: string;
  model?: string;
  markets?: string;
  safety?: boolean;
  src?: Src;
}
export interface WearGroup {
  rows?: WearRow[];
  count?: string;
  note?: string;
  src?: { pdfPage: number; note?: string };
  sizeInference?: { text?: string; kind?: SrcKind; basis?: string; confidence?: Confidence };
}

export interface RawTier {
  id: TierId;
  name: string;
  goal?: string;
  work?: string[];
  partsCostUSD?: Range & { withConditionalLow?: number; withConditionalHigh?: number; note?: string };
  toolsCostUSD?: Range & { note?: string };
  tools?: string[];
  hours?: Range;
  hoursKind?: string;
  hoursConfidence?: string;
  skill?: string;
  risk?: string;
  valueNote?: string;
  /** Work an owner can do with the unit unplugged and discharged. */
  ownerSafeWork?: string[];
  /** Work that is only for a qualified person (mains wiring, any powered test). */
  qualifiedOnlyWork?: string[];
}

export interface RawPractice {
  id: string;
  title: string;
  beginner?: string;
  technician?: string;
  cautions?: string[];
  sources?: RawSource[];
  sourceConflict?: string;
  kind?: SrcKind;
  confidence?: string;
}

export interface RawNotWorth {
  item: string;
  why: string;
  kind?: SrcKind;
  confidence?: Confidence;
  sources?: RawSource[];
}

export interface RawDebate {
  question: string;
  positions?: { view: string; argument: string; sources?: RawSource[] }[];
  ourRecommendationInput?: string;
}

export interface RawAging {
  id: string;
  component?: string;
  what?: string;
  likelihood?: string;
  whereFirst?: string;
  sources?: RawSource[];
  kind?: SrcKind;
  confidence?: string;
}

export interface RawEffort {
  task: string;
  hours: Range;
  difficulty?: string;
  kind?: SrcKind;
  confidence?: string;
  note?: string;
  sources?: RawSource[];
}

export interface IdleChannel {
  channel: string;
  board: string;
  trimmer: string;
  measure: string;
  erratum?: string;
}

export interface RefurbData {
  searchedOn?: string;
  bomCensus: {
    totalElectrolytics: number;
    fittedInAllMarkets: number;
    basis?: string;
    marketOnly?: { board: string; ref: string; desc?: string; markets?: string }[];
    byBoard: { board: string; total: number; byValue: CapGroupRaw[] }[];
    distinctValueVoltagePairs?: number;
    notElectrolytic?: string;
  };
  wearParts: Record<string, WearGroup>;
  priceClasses: Record<string, PriceClass>;
  prices: RawPrice[];
  tiers: RawTier[];
  tools?: { tier: string; item: string; why?: string; priceUSD: Range | null; url?: string | null; priceRef?: string | string[]; note?: string }[];
  effort?: RawEffort[];
  agingMechanisms?: RawAging[];
  practices?: RawPractice[];
  firstPowerUp?: { steps: string[]; audience?: string; neverTouch?: string; label?: string; kind?: SrcKind; confidence?: Confidence; sources?: RawSource[] };
  cleaning?: { what: string[]; products?: string[]; sources?: RawSource[]; confidence?: Confidence };
  idlingCurrent?: {
    src?: { pdfPage: number; manualPage?: number };
    precondition?: string;
    target?: string;
    channels?: IdleChannel[];
    procedure?: { steps: string[]; audience?: string; neverTouch?: string; why?: string; confidence?: Confidence };
    whenToDo?: string;
  };
  notWorthDoing?: RawNotWorth[];
  debates?: RawDebate[];
  deadEnds?: string[];
  capacitorGuide?: { use: string; recommend?: string[]; why?: string; avoid?: string; sources?: RawSource[] }[];
}

/* data/research/unit.json (T22a): only what this page uses */
export interface UnitFault {
  id: string;
  correction?: ResearchCorrection;
  manualEvidence?: ResearchEvidence[];
  symptom: string;
  reportedCause?: string;
  reportedFix?: string;
  model?: string;
  partsInvolved?: string[];
  sources?: RawSource[];
  corroboration?: string;
  confidence?: Confidence;
  notes?: string;
}
export interface UnitData {
  faultReports?: UnitFault[];
}

/* data/research/video-bughunter.json */
export interface VideoData {
  source?: { url: string; title?: string; channel?: string; uploaded?: string };
  repairs?: { id: string; board?: string; timestamps?: { t: number; what: string }[]; confidence?: Confidence }[];
  figuresQuoted?: { totalRepairCostUSD2014?: string };
}
