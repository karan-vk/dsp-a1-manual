/*
 * Data shapes for the Procedures area (safety · disassembly · adjustments). The foundation's types in
 * lib/types.ts only cover the minimum, so the full shapes of the files these pages read live here.
 * Everything is optional: data is untrusted and may be partial.
 */
import type { Bbox, Confidence, DataFileMeta, Point, Src, SrcKind } from '../../../lib/types.ts';

export interface Fact {
  plain: string;
  kind?: SrcKind;
  basis?: string;
  confidence?: Confidence;
  src?: Src;
}

// ---------- data/manual/disassembly.json ----------
export interface ScrewCount { mark: string; count: number }
export interface DisStep {
  id: string;
  text: string;
  plain?: string;
  screws?: ScrewCount[];
  knobs?: number;
  removes?: string;
  figure?: string;
  src?: Src;
}
export interface DisProcedure {
  n: number;
  title: string;
  steps: DisStep[];
  beginner?: string;
  beginnerKind?: SrcKind;
  beginnerBasis?: string;
  confidence?: Confidence;
  prerequisites?: number[];
  minimumPrerequisites?: {
    procedures: number[] | null; status?: 'unknown' | string; kind?: SrcKind; basis?: string; confidence?: Confidence;
    observation?: string; observationGuess?: number[];
  };
  modelDifferences?: string;
  src?: Src;
}
export interface DisFigureLabel { text: string; at: Point; type?: string; note?: string; screwAt?: Point }
export interface DisFigure {
  id: string;
  pdfPage: number;
  manualPage?: number;
  bbox: Bbox;
  caption?: string;
  models?: string;
  description?: string;
  usedBy?: number[];
  labels?: DisFigureLabel[];
  markersNote?: string;
}
export interface DisassemblyFile extends DataFileMeta {
  titleSrc?: Src;
  intro?: string;
  introPlain?: string;
  introSrc?: Src;
  safety?: Fact[];
  procedures?: DisProcedure[];
  figures?: DisFigure[];
  screwIndex?: { mark: string; count: number; procedure: number; holds: string; figure: string }[];
  notes?: { heading?: string; text: string; plain?: string; why?: string; whyKind?: SrcKind; whyBasis?: string; confidence?: Confidence; appliesTo?: string; src?: Src }[];
  coverage?: { text: string; kind?: SrcKind; basis?: string; confidence?: Confidence };
}

// ---------- data/manual/adjustments.json ----------
export interface IdleRow {
  item: string;
  itemMeaning?: string;
  testPoint?: string;
  testRefs?: string[];
  /** As printed in the manual's table (only where it is a misprint). */
  testRefsPrinted?: string[];
  testRefsCorrected?: string[];
  measureAcross?: string;
  testPlain?: string;
  uncertain?: boolean;
  note?: string;
  adjust?: string;
  adjustBoard?: string;
  adjustPrinted?: string;
  boardInInternalView?: string;
  rating?: string;
  ratingMin_mV?: number;
  ratingMax_mV?: number;
  location?: string;
  parts?: {
    testResistors?: { refs?: string[]; partNo?: string; description?: string; value?: string; meaning?: string };
    trimmer?: { ref?: string; partNo?: string; description?: string; value?: string };
  };
  schematic?: { pdfPage: number; bbox?: Bbox; note?: string };
  idleCurrent_mA?: { min: number; max: number; kind?: SrcKind; basis?: string; confidence?: Confidence };
  src?: Src;
}
export interface TestPointLabel {
  text: string;
  at: Point;
  symbolAt?: Point;
  type?: 'trimmer' | 'resistor';
  board?: string;
  channel?: string;
  uncertain?: boolean;
  note?: string;
  terminals?: Point[];
}
export interface AdjustmentsFull extends DataFileMeta {
  idlingCurrent?: {
    title?: string;
    titleSrc?: Src;
    precondition?: string;
    preconditionPlain?: string;
    preconditionWhy?: string;
    preconditionWhyKind?: SrcKind;
    preconditionWhyConfidence?: Confidence;
    preconditionSrc?: Src;
    tableColumns?: string[];
    tableSrc?: Src;
    rows?: IdleRow[];
    discrepancies?: { where: string; printed: string; shouldBe: string; evidence: string; kind?: SrcKind; confidence?: Confidence; src?: Src }[];
    procedure?: { n: number; id?: string; title?: string; plain: string; kind?: SrcKind; basis?: string; addedBenchGuidance?: boolean }[];
    safety?: Fact[];
    beginner?: string;
    beginnerKind?: SrcKind;
    beginnerBasis?: string;
    technician?: string;
    technicianKind?: SrcKind;
    technicianBasis?: string;
  };
  testPointFigure?: {
    pdfPage: number;
    bbox: Bbox;
    description?: string;
    titleSrc?: Src;
    videoBoardOutline?: { bbox: Bbox; board?: string; note?: string };
    labels?: TestPointLabel[];
    inset?: {
      bbox: Bbox;
      description?: string;
      basis?: string;
      confidence?: Confidence;
      appliesTo?: string[];
      notFor?: { refs: string[]; why: string };
      pins?: { role: string; at: Point }[];
    };
  };
}

// ---------- data/manual/overview.json (the parts these pages use) ----------
export interface Notice {
  n: number;
  heading?: string | null;
  kind?: string;
  text: string;
  plain?: string;
  beginner?: string;
  beginnerSrc?: { kind?: SrcKind; confidence?: Confidence; basis?: string };
  safetyNote?: string;
  safetyNoteSrc?: { kind?: SrcKind; confidence?: Confidence; basis?: string };
  sic?: string;
  src?: Src;
}
export interface LeakageTest {
  title?: string;
  appliesTo?: string;
  appliesToSrc?: { kind?: SrcKind; basis?: string; confidence?: Confidence };
  text?: string;
  steps?: { n: number; plain: string; kind?: SrcKind; basis?: string; confidence?: Confidence; url?: string }[];
  limits?: { what: string; value: string; plainValue?: string; src?: Src }[];
  figure?: { bbox: Bbox; description?: string; labels?: { text: string; at: Point }[] };
  beginner?: string;
  technician?: string;
  safetyNote?: string;
  src?: Src;
}
export interface OverviewSafety extends DataFileMeta {
  importantNotice?: Notice[];
  toServicePersonnel?: (Notice & { title?: string; bullets?: { text: string; plain?: string; src?: Src }[] })[];
  leakageTest?: LeakageTest;
  chemicalNotice?: { heading?: string; text?: string; plain?: string; beginner?: string; paragraphs?: { text: string; plain?: string; src?: Src }[]; src?: Src };
}

// ---------- data/research/video-bughunter.json ----------
export interface VideoFile extends DataFileMeta {
  source?: { url: string; title?: string; channel?: string; uploaded?: string; accessed?: string };
  disassemblyTips?: { tip: string; t: number }[];
  repairerVerdict?: string;
}

// ---------- data/manual/internal-view.json ----------
export interface InternalView extends DataFileMeta {
  figure?: { pdfPage: number; manualPage?: number; bbox: Bbox; description?: string };
  callouts?: { n: number; label: string; at: Point; target?: Point; where?: string; beginner?: string; src?: Src }[];
}
