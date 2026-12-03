/*
 * Data shapes. These mirror the schemas the extraction agents were given (work/tasks/*.md).
 * The schemas are floors, not ceilings: agents add fields, and files may be partial while extraction runs.
 * So almost everything is optional, so always guard, and render honest empty states.
 */

// ---------- provenance ----------
export type Bbox = [x: number, y: number, w: number, h: number];
export type Point = [x: number, y: number];
export type SrcKind = 'manual' | 'derived' | 'general' | 'external';
export type Confidence = 'high' | 'medium' | 'low';

/** `src` object form: {pdfPage, manualPage?, bbox?} */
export interface SrcObject {
  pdfPage: number;
  manualPage?: string | number | null;
  bbox?: Bbox;
  at?: Point;
}
/** Compact tuple form used by parts rows: [pdfPage, x, y, w, h] */
export type SrcTuple = [number, number, number, number, number] | [number];
export type Src = SrcObject | SrcTuple;

/** Fields any fact-bearing object may carry alongside `src`. */
export interface Provenanced {
  src?: Src;
  kind?: SrcKind;
  basis?: string;
  confidence?: Confidence;
  url?: string;
  uncertain?: boolean;
  note?: string;
}

/** Two-level explanatory text. */
export interface Levels {
  beginner?: string;
  technician?: string;
}

/** Verbatim + rewritten prose. */
export interface Worded {
  text?: string;
  plain?: string;
}

export type Market = 'U' | 'C' | 'R' | 'T' | 'A' | 'B' | 'G' | 'J';

/** Every data file starts with these. */
export interface DataFileMeta {
  _doc?: string;
  _task?: string;
  _pages?: number[];
}

// ---------- parts (data/manual/parts-*.json) ----------
export interface PartRow {
  board: string;
  ref: string | null;
  partNo: string;
  type?: string;
  desc?: string;
  value?: string;
  rating?: string;
  remarks?: string;
  markets?: Market[] | string[];
  new?: boolean;
  safety?: boolean;
  notInAssy?: boolean;
  isAssembly?: boolean;
  uncertain?: boolean;
  note?: string;
  src?: SrcTuple | SrcObject;
}
export interface PartsFile extends DataFileMeta {
  rows: PartRow[];
  abbreviations?: { abbr: string; meaning: string }[];
  pageNotes?: { pdfPage: number; text: string }[];
  stats?: Record<string, unknown>;
}

// ---------- ICs ----------
export interface IcPin extends Provenanced {
  pin: number;
  name: string;
  activeLow?: boolean;
  port?: string;
  portName?: string;
  io?: string;
  function?: string;
  powerOn?: string;
  powerOff?: string;
  backup?: string;
  explain?: string;
  connectsTo?: string;
  group?: string;
}
export interface Ic extends Provenanced {
  id: string;
  ref: string;
  board: string;
  partNumber: string;
  title?: string;
  role?: Levels;
  package?: {
    type?: string; pinCount?: number; pinsPerSide?: number[]; pin1?: string; numbering?: string;
    sides?: Record<string, [number, number]>; drawingBbox?: Bbox; pdfPage?: number;
  };
  pinColumns?: string[];
  pins: IcPin[];
  ioLegend?: { code: string; meaning: string }[];
  blockDiagram?: { pdfPage: number; bbox: Bbox; description?: string; blocks?: string[] };
  diagnostics?: ({ what: string; pins?: number[] } & Provenanced)[];
  notes?: ({ text: string } & Provenanced)[];
}
export interface IcFile extends DataFileMeta {
  ics: Ic[];
}

// ---------- schematics (data/manual/schematic-pNN.json) ----------
export interface FailureMode extends Provenanced {
  symptom: string;
  suspects?: string[];
  why?: string;
  check?: string;
}
export interface KeyComponent {
  ref: string;
  type?: string;
  role?: string;
  at?: Point;
}
export interface SchematicRegion extends Levels {
  id: string;
  name: string;
  printedLabel?: string;
  bbox: Bbox;
  board?: string;
  category?: string;
  channel?: string;
  keyComponents?: KeyComponent[];
  signalsIn?: { name: string; from?: string }[];
  signalsOut?: { name: string; to?: string }[];
  supplies?: string[];
  voltages?: { where: string; value: string; unit?: string; at?: Point }[];
  adjustments?: { ref: string; purpose?: string; at?: Point }[];
  failureModes?: FailureMode[];
  src?: Src;
}
export interface SchematicFile extends DataFileMeta {
  sheet: {
    pdfPage: number; manualPage?: string; title?: string; size?: [number, number]; boards?: string[];
    designatorSeries?: string; gridRefs?: { cols?: string; rows?: string; colEdges?: number[]; rowEdges?: number[] };
  };
  summary?: Levels;
  regions?: SchematicRegion[];
  ics?: { ref: string; type?: string; function?: string; package?: string; bbox?: Bbox; region?: string; pins?: { pin: number; label?: string; net?: string }[] }[];
  transistors?: { ref: string; type?: string; fullType?: string; polarity?: string; role?: string; at?: Point; region?: string }[];
  connectors?: { ref: string; at?: Point; bbox?: Bbox; pinCount?: number; label?: string; toBoard?: string; toRef?: string; pins?: { pin: number; signal?: string }[] }[];
  jacks?: { ref: string; label?: string; at?: Point }[];
  relays?: { ref: string; type?: string; value?: string; purpose?: string; at?: Point; region?: string }[];
  fuses?: SchematicRegionPart[];
  trimmers?: SchematicRegionPart[];
  switches?: SchematicRegionPart[];
  crystals?: SchematicRegionPart[];
  waveforms?: Waveform[];
  tables?: PrintedTable[];
  notes?: { text: string; bbox?: Bbox }[];
  symbols?: { symbol: string; meaning: string }[];
  signalPaths?: { id: string; name: string; beginner?: string; steps: { region: string; what?: string; refs?: string[] }[] }[];
  crossSheet?: { signal: string; leavesVia?: string; goesTo?: string }[];
}
export interface SchematicRegionPart {
  ref: string; type?: string; value?: string; purpose?: string; at?: Point; region?: string;
}
export interface Waveform {
  id: string; where?: string; at?: Point; settings?: Record<string, string>; figureBbox?: Bbox; description?: string; board?: string;
}
export interface PrintedTable {
  title?: string; bbox?: Bbox; columns?: string[]; rows?: (string | number | null)[][]; explains?: string; src?: Src;
}

// ---------- PCB pages ----------
export interface PcbView {
  id: string;
  board: string;
  bbox: Bbox;
  side?: string;
  viewNote?: string;
  models?: string;
  connections?: { label: string; direction?: 'from' | 'to'; otherBoard?: string; connectorRef?: string; at?: Point }[];
  landmarks?: { ref: string; what?: string; at: Point }[];
  jackLabels?: { label: string; at: Point }[];
  adjustments?: { ref: string; label?: string; at: Point }[];
  testPoints?: { label: string; at: Point; describes?: string }[];
  notes?: { text: string; at?: Point }[];
}
export interface PcbFile extends DataFileMeta {
  pages: { pdfPage: number; manualPage?: string; title?: string; size?: [number, number]; views: PcbView[]; waveforms?: Waveform[]; notes?: { text: string; bbox?: Bbox }[] }[];
  boards?: { name: string; family?: string; function?: Levels; whereInUnit?: string; views?: string[]; connectsTo?: { board: string; via?: string; carries?: string }[]; variants?: string }[];
}

// ---------- DIAG ----------
export interface ProtectionDisplay extends Levels {
  id: string;
  flLines: string[];
  /** Box of the drawn display inside the manual page. */
  flBbox?: Bbox;
  heading?: string;
  /** One-line technical meaning ("I = current. Over-current in …"). */
  meaning?: string;
  /** CPU input that trips it (e.g. "PRI"). */
  signal?: string;
  powerOff?: string;
  showsPercent?: boolean;
  behaviour?: string;
  cause?: string;
  supplementary?: string;
  detail?: string[];
  src?: Src;
}
export interface DiagSubMenu {
  name: string;
  flLines?: string[];
  text?: string;
  signalPath?: { figureBbox?: Bbox; pdfPage?: number; blocks?: { id: string; label: string; state: string }[]; flow?: string[]; outputs?: string[]; legend?: string };
  conditions?: Record<string, string>;
  expected?: { output: string; level: string }[];
  notes?: string[];
  src?: Src;
}
export interface DiagMenu extends Levels {
  no: number;
  name: string;
  title?: string;
  intro?: string;
  subMenus?: DiagSubMenu[];
  tables?: PrintedTable[];
  src?: Src;
}
export interface DiagFile extends DataFileMeta {
  intro?: { text?: string; beginner?: string };
  start?: { text?: string; keys?: string[]; where?: string; src?: Src };
  cancel?: ({ text: string } & Provenanced)[];
  cautions?: ({ text: string; plain?: string } & Provenanced)[];
  opening?: { flLines?: string[]; explain?: string; monitorMenu?: string[]; src?: Src };
  protection?: {
    intro?: string;
    displays?: ProtectionDisplay[];
    history?: { text?: string; plain?: string; src?: Src };
    otherCauses?: string;
  };
  operation?: { text?: string; src?: Src };
  menuTable?: { no: number; menu: string; subMenus?: string[] }[];
  troubleCauses?: { symptom: string; causes?: { title: string; check?: string; menus?: number[]; ics?: string[]; src?: Src }[]; src?: Src }[];
  troubleCausesFootnote?: string;
  generalConditions?: string;
  menus?: DiagMenu[];
  blocksCatalog?: { id: string; label: string; ic?: string; what?: string }[];
}

// ---------- adjustments ----------
/** One idling-current row (data/manual/adjustments.json). Full shape adopted from features/safety/kit/types.ts. */
export interface IdleRow {
  item: string;
  itemMeaning?: string;
  testPoint?: string;
  /** The corrected designators (CENTER R445, REAR L R511). */
  testRefs?: string[];
  /** The manual's misprint as printed in the table (R455, R551): show "the table prints X" from this. */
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
export interface IdleProcedureStep {
  n: number;
  id?: 'access' | 'discharge' | 'meter' | 'clip' | 'power' | 'stop' | 'warm' | 'adjust' | 'next' | (string & {});
  title?: string;
  plain: string;
  /** True for bench guidance the reviewer added that the manual itself does not print. */
  addedBenchGuidance?: boolean;
  kind?: SrcKind;
  basis?: string;
  confidence?: Confidence;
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
/** A short sourced statement (plain words + provenance). */
export interface Fact {
  plain: string;
  kind?: SrcKind;
  basis?: string;
  confidence?: Confidence;
  src?: Src;
}
export interface AdjustmentsFile extends DataFileMeta {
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
    /** Nine steps since the astra-A review. Key behaviour by `id`, not `n`:
     *  access · discharge · meter · clip · power · stop · warm · adjust · next. */
    procedure?: IdleProcedureStep[];
    safety?: Fact[];
    beginnerKind?: SrcKind;
    beginnerBasis?: string;
    technicianKind?: SrcKind;
    technicianBasis?: string;
  } & Levels;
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

// ---------- specs / overview ----------
export interface SpecsFile extends DataFileMeta {
  groups?: { title: string; items: { label: string; value: string; models?: string | null; src?: Src }[]; beginner?: string; src?: Src }[];
  footnotes?: string[];
  legal?: string[];
}
export interface OverviewFile extends DataFileMeta {
  product?: { model?: string; type?: string; maker?: string; manualCode?: string; printed?: string; src?: Src };
  contents?: { title: string; manualPages?: string; pdfPages?: number[] }[];
  importantNotice?: ({ heading?: string; text?: string; plain?: string } & Provenanced)[];
  toServicePersonnel?: ({ n: number; title?: string; text?: string; plain?: string } & Provenanced)[];
  markets?: { code: string; name: string; src?: Src }[];
  [k: string]: unknown;
}

// ---------- block diagram ----------
export interface BlockNode extends Levels {
  id: string; label: string; ic?: string; refs?: string[]; board?: string; kind?: string; domain?: string;
  channels?: string[]; bbox?: Bbox; pdfPage?: number; layout?: { col: number; row: number };
}
export interface BlockDiagramFile extends DataFileMeta {
  sheets?: { pdfPage: number; manualPage?: string; title?: string; size?: [number, number]; covers?: string }[];
  nodes?: BlockNode[];
  edges?: { from: string; to: string; signal?: string; domain?: string; channels?: string[]; label?: string; via?: string; certain?: boolean }[];
  ioTerminals?: { id: string; label: string; direction?: string; group?: string; domain?: string; at?: Point; pdfPage?: number }[];
  lanes?: { id: string; name: string }[];
  paths?: { id: string; name: string; beginner?: string; nodes: string[] }[];
  notes?: { text: string; bbox?: Bbox; pdfPage?: number }[];
}

// ---------- research ----------
export interface ExternalSource {
  url: string; title?: string; site?: string; type?: string; date?: string; quote?: string; language?: string;
}
/** A reviewed correction of a claim, with the evidence behind it (manual pages by pdfPage + bbox, or outside documents by url). */
export interface ResearchEvidence {
  pdfPage?: number; manualPage?: number | string; bbox?: [number, number, number, number]; what?: string; kind?: SrcKind; url?: string; page?: string; title?: string;
}
export interface ResearchCorrection { text: string; kind?: SrcKind; confidence?: Confidence; evidence?: ResearchEvidence[] }
export interface ResearchFact {
  id: string; topic?: string; claim: string; detail?: string;
  correction?: ResearchCorrection; manualEvidence?: ResearchEvidence[];
  appliesTo?: { model?: string; boards?: string[]; refs?: string[]; symptoms?: string[] };
  sources: ExternalSource[];
  corroboration?: string; confidence?: Confidence; caveat?: string;
}
export interface ResearchUnitFile extends DataFileMeta {
  searchedOn?: string;
  facts?: ResearchFact[];
  faultReports?: { id: string; symptom: string; reportedCause?: string; reportedFix?: string; model?: string; partsInvolved?: string[]; sources: ExternalSource[]; corroboration?: string; confidence?: Confidence; notes?: string; correction?: ResearchCorrection; manualEvidence?: ResearchEvidence[] }[];
  resources?: { title: string; url: string; what?: string; type?: string }[];
  deadEnds?: string[];
}

// ---------- generated by build-data ----------
export interface DataIndexEntry {
  path: string;          // e.g. "manual/diag" (no extension)
  bytes: number;
  task?: string;
  doc?: string;
  pages?: number[];
  shape?: string;        // detected shape: parts | ics | schematic | pcb | diag | …
  counts?: Record<string, number>;
  problems?: string[];   // validation messages (non-fatal)
}
export interface DataIndex {
  generated: string;
  files: DataIndexEntry[];
}

export interface RefPartInfo {
  partNo: string; type?: string; desc?: string; value?: string; rating?: string; remarks?: string;
  markets?: string[]; safety?: boolean; new?: boolean; src?: SrcTuple | SrcObject;
}
export interface RefLocation {
  pdfPage: number; at?: Point; bbox?: Bbox; board?: string; label?: string; from?: string;
}
export interface RefEntry {
  ref: string;          // "R333"
  board: string;        // board key (family), e.g. "MAIN"
  boardName?: string;   // as printed, e.g. "MAIN (1)"
  kind?: string;        // R, C, Q, IC, D, VR, CB, …
  parts?: RefPartInfo[];
  sch?: RefLocation[];
  pcb?: RefLocation[];
  ic?: string;          // IC data id, e.g. "function-ic1"
  role?: string;        // short role from a schematic (keyComponents / transistors / ics)
}
export interface RefsFile {
  generated: string;
  boards: Record<string, { names: string[]; count: number }>;
  refs: Record<string, RefEntry>;  // key "MAIN:R333"
}

export interface SearchDoc {
  id: string;
  type: SearchType;
  title: string;
  subtitle?: string;
  text?: string;
  url: string;
  keywords?: string;
}
export type SearchType = 'section' | 'region' | 'part' | 'pin' | 'ic' | 'diag' | 'display' | 'symptom' | 'glossary' | 'spec' | 'board' | 'page' | 'procedure' | 'other';

// ---------- disassembly (data/manual/disassembly.json; adopted from features/safety/kit/types.ts) ----------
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
  /** `procedures` is null where the shortest route is not known (procedures 2, 4, 5, 6): fall back to `prerequisites`. */
  minimumPrerequisites?: {
    procedures: number[] | null;
    status?: 'unknown' | (string & {});
    observation?: string;
    observationGuess?: number[];
    kind?: SrcKind;
    basis?: string;
    confidence?: Confidence;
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

// ---------- research/video-bughunter, manual/internal-view ----------
export interface VideoFile extends DataFileMeta {
  source?: { url: string; title?: string; channel?: string; uploaded?: string; accessed?: string };
  /** Timestamped tips; `t` in seconds (use ui VideoChip / videoAt to link the moment). */
  disassemblyTips?: { tip: string; t: number }[];
  repairerVerdict?: string;
}
export interface InternalViewFile extends DataFileMeta {
  figure?: { pdfPage: number; manualPage?: number; bbox: Bbox; description?: string };
  callouts?: { n: number; label: string; at: Point; target?: Point; where?: string; beginner?: string; src?: Src }[];
}

// ---------- research/modern-parts (built by work/tmp/modern-parts-merge.py) ----------
export type ModernStatus = 'verified' | 'candidate' | 'common' | 'none' | 'unresolved';
export interface ModernLink {
  distributor: string;
  url: string;
  linkVerified?: boolean;
  price?: string | null;
  currency?: string | null;
  qty?: number | null;
  stock?: string | null;
  accessed?: string;
  note?: string;
  reason?: string;
  linkUnverifiedReason?: string;
  urlKind?: string;
}
export interface ModernSearch {
  site: string;
  url: string;
  query?: string;
  kind?: 'search';
  caution?: string;
}
export interface ModernOption {
  rank: number;
  maker?: string | null;
  mpn?: string | null;
  series?: string | null;
  specs?: string;
  why?: string;
  fitNotes?: string;
  confidence?: 'high' | 'medium' | 'low';
  links: ModernLink[];
  search?: ModernSearch[];
}
export interface ModernItem {
  specId: string;
  type: string;
  desc: string;
  partNos: string[];
  count?: number;
  refs?: string[];
  refsTotal?: number;
  plain: string;
  safety: boolean;
  safetyNote?: string | null;
  notes?: string;
  status: ModernStatus;
  noModernEquivalent?: boolean;
  options: ModernOption[];
  search: ModernSearch[];
  guide?: unknown;
  researchStatus?: string;
  /** Items from the refurbishment plan rather than the parts list. */
  extra?: boolean;
  source?: string;
}
export interface ModernPartsFile extends DataFileMeta {
  accessed?: string;
  counts?: Partial<Record<ModernStatus | 'items' | 'links' | 'linksVerified', number>>;
  items: ModernItem[];
  /** Yamaha part number to specId. */
  byPartNo: Record<string, string>;
}
