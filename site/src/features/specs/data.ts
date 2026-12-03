import type { Bbox, Point, Provenanced, SrcObject, Worded, Levels } from '../../lib/types.ts';

export interface Fact extends Provenanced, Worded, Levels {
  beginnerSrc?: Provenanced;
  technicianSrc?: Provenanced;
  sic?: boolean | string;
  discrepancy?: boolean | string | (Provenanced & { text: string; localCopy?: string });
  read?: string;
}

export interface PanelItem extends Fact {
  id?: string;
  label: string;
  at?: Point;
  bbox?: Bbox;
  type?: string;
  group?: string;
  direction?: string | null;
  what?: string;
  whatSrc?: Provenanced;
  labelNote?: string;
  jacks?: { signal: string; at: Point }[];
}

export interface CoverFigure extends Fact {
  id: string;
  title: string;
  bbox: Bbox;
  description?: string;
  features?: PanelItem[];
  src: SrcObject;
}

export interface Notice extends Omit<Fact, 'kind'> {
  n?: number;
  heading?: string | null;
  title?: string;
  kind?: string;
}

export interface Leakage extends Fact {
  title: string;
  appliesTo?: string;
  appliesToSrc?: Provenanced;
  safetyNote?: string;
  safetyNoteSrc?: Provenanced;
  steps?: (Fact & { n: number })[];
  limits?: (Fact & { what: string; value: string; plainValue?: string })[];
  test?: { maxLeakage_mA?: number };
  figure?: { bbox: Bbox; description?: string };
  src: SrcObject;
}

export interface ContentsEntry extends Fact {
  title: string;
  manualPages?: string;
  pdfPages?: number[];
  noteSrc?: Provenanced;
}

export interface OverviewData {
  product?: Fact & { model?: string; type?: string; manualCode?: string; printedNote?: string; cover?: (Fact & { what: string })[] };
  coverFigures?: CoverFigure[];
  contents?: ContentsEntry[];
  contentsNotListed?: ContentsEntry[];
  contentsSrc?: SrcObject;
  importantNotice?: Notice[];
  importantNoticeSrc?: SrcObject;
  toServicePersonnel?: Notice[];
  chemicalNotice?: Fact & { heading: string; paragraphs?: Fact[] };
  leakageTest?: Leakage;
  finishes?: (Fact & { name: string; size: string; weight: string })[];
  finishesNote?: string;
  finishesNoteSrc?: Provenanced;
  markets?: (Fact & { code: string; region: string; asPrinted: string })[];
  marketsSrc?: SrcObject;
}

export interface SpecLine extends Fact {
  label?: string | null;
  value: string;
  models?: string[] | null;
  /** The same figure as printed in Yamaha's owner's manual, where it differs from the service manual. */
  ownerManual?: Provenanced & { value: string; source?: string; condition?: string; note?: string; localCopy?: string };
}

export interface SpecGroup extends Fact {
  title: string;
  titleAsPrinted?: string;
  models?: string[] | null;
  items?: SpecLine[];
}

export interface SpecsData {
  pageHeading?: Fact;
  groups?: SpecGroup[];
  legal?: (Fact & { about: string })[];
  footnotes?: Fact[];
}

export interface RearPanel {
  models: string[];
  pdfPage: number;
  bbox: Bbox;
  src: SrcObject;
  coverage?: string;
  differences?: string | string[];
  ratingPlate?: Fact & { lines?: string[]; symbols?: string[]; bbox: Bbox };
  features?: PanelItem[];
}

export interface RearData extends Fact {
  panels?: RearPanel[];
  orientation?: Fact;
  impedanceSelectorWarning?: Fact;
  impedanceSelector?: Fact & {
    label: string;
    tables?: {
      position: string;
      bbox: Bbox;
      pdfPage: number;
      rows?: (Fact & { channel: string; min: string })[];
    }[];
  };
  marketSummary?: {
    models: string[];
    mains: string;
    outlets: string;
    outletType: string;
    voltageSelector: boolean;
    palNtscSwitch: boolean | null;
  }[];
  marketSummaryNote?: Fact;
}

export interface MenuRow extends Fact {
  no: string;
  group: string;
  item: string;
  preset?: string | null;
  range?: string | null;
  param?: string;
  sublabel?: string;
  presetInterpreted?: string;
  rangeInterpreted?: string;
  isGroupHeader?: boolean;
}

export interface MenuData {
  tableSrc?: SrcObject;
  howToUse?: Fact;
  setMenu?: MenuRow[];
  dimensions?: {
    models: string;
    bbox: Bbox;
    src: SrcObject;
    weight?: Fact & { asPrinted: string };
    values?: { what: string; whatSrc?: Provenanced; asPrinted: string; at: Point }[];
    differencesFromBlack?: string;
    differencesSrc?: Provenanced;
  }[];
  checks?: Fact;
}

export interface InsideData {
  figure?: SrcObject & { description?: string };
  callouts?: (Fact & { n: number; label: string; at: Point; target: Point; where?: string })[];
  unlabelled?: (Fact & { name: string })[];
  viewingAssumption?: Fact;
  boardNaming?: Fact;
  notOnThisDrawing?: Fact;
}

export interface Program extends Fact {
  no: number;
  group: string;
  name: string;
  values?: Record<string, string>;
  src: SrcObject;
}

export interface DspColumn extends Fact {
  key: string;
  label: string;
  min?: string | null;
  max?: string | null;
  step?: string | null;
  meaning?: string;
  meaningKind?: Provenanced['kind'];
  src: SrcObject;
}

export interface DspData {
  tableSrc?: SrcObject;
  columns?: DspColumn[];
  programs?: Program[];
  inputSignals?: (Fact & { label: string; meaning: string })[];
  groups?: (Fact & { name: string; explain: string })[];
  legend?: Fact[];
  observations?: Fact[];
  otherTables?: (Fact & {
    title: string;
    explains?: string;
    explainsKind?: Provenanced['kind'];
    columns?: { key: string; label: string; meaning: string }[];
    rows?: (Fact & { case: number; cells: string[] })[];
    cases?: (Fact & { case: number })[];
  })[];
}
