/*
 * Loose shapes of data/manual/diag.json and the pieces of data/manual/ics-a.json that DIAG and protection use.
 * Everything is optional: the extraction file can be partial, and every reader must guard.
 */
import type { Bbox, Confidence, Provenanced, Src, SrcKind } from '../../lib/types.ts';

export type { Bbox, Confidence, Src, SrcKind };
export type Prov = Provenanced;

export interface Block {
  id: string;
  label: string;
  state?: string;
  shaded?: boolean;
  inAnalogTestPath?: boolean;
}
export interface SignalPath {
  pdfPage?: number;
  figureBbox?: Bbox;
  blocks?: Block[];
  bypass?: { id?: string; state?: string; drawnAs?: string };
  switches?: { id: string; position?: string; selectable?: boolean; note?: string }[];
  routing?: string;
  flow?: string[];
  outputs?: string[];
  outputsExplain?: string;
  legend?: string | null;
  sameAs?: string;
  note?: string;
  appliesTo?: string;
}
export interface Expected {
  output: string;
  level: string;
  levelDbv?: number | null;
  volts?: string;
}
export interface Conditions {
  input?: string;
  inputVolts?: string;
  frequency?: string;
  volume?: string;
}
export interface SubNote extends Prov {
  label?: string;
  text?: string;
  plain?: string;
  severity?: string;
  boxed?: boolean;
}
export interface SubMenu extends Prov {
  name: string;
  nameInMenuTable?: string;
  flLines?: string[] | null;
  flLinesProbable?: string[] | null;
  flLine2Probable?: string | null;
  flUncertain?: boolean;
  flNote?: string;
  text?: string | null;
  plain?: string;
  plainKind?: SrcKind;
  signalPath?: SignalPath;
  conditions?: Conditions | null;
  expected?: Expected[];
  expectedAt?: string;
  expectedNote?: string;
  notes?: SubNote[];
  // menu 5
  no?: number;
  settings?: Record<string, string>;
  changedSettings?: string[];
  explain?: string;
  // menu 8
  effectOnBackupMemory?: string;
  shippingInstruction?: string;
  severity?: string;
  // menu 10
  status?: number;
  prefix?: string;
  bytes?: number;
}
export interface Menu extends Prov {
  no: number;
  name: string;
  title?: string;
  titleNote?: string;
  intro?: string;
  beginner?: string;
  technician?: string;
  beginnerKind?: SrcKind;
  technicianKind?: SrcKind;
  priority?: string[];
  icsUnderTest?: { ic: string; ref?: string }[];
  signalProcessing?: { sameAs?: string; note?: string; text?: string; plain?: string };
  noiseSource?: unknown;
  subMenus?: SubMenu[];
  relatedCaution?: SubNote;
  defaultNote?: string;
  whatIsInitialized?: { text?: string; plain?: string; alsoClears?: string; src?: Src };
  // menu 3
  statusBits?: StatusBit[];
  statusBitsNote?: Prov & { text?: string };
  // menu 5
  table?: Record<string, unknown>[];
  tableHeader?: string[];
  tableKeys?: string[];
  legend?: { term: string; text?: string; plain?: string }[];
  columnsExplain?: Record<string, string>;
  // menu 6
  sequence?: SeqStep[];
  // menu 9
  scale?: { text?: string; voltsPerPercent?: number; plain?: string };
  pages?: Ad9Page[] | number[];
  standardValues?: {
    recOut?: StdTable<{ recOut: string; standardValue?: string; percent?: number | null; volts?: string; note?: string }>;
    key?: StdTable<{ key: string; standardValue?: string; percent?: number | null; volts?: string; note?: string; meaning?: string }> & {
      keyNote?: Prov & { text?: string; plain?: string; note?: string };
      unlistedSteps?: Prov & { text?: string };
    };
  };
  abnormal?: (Prov & { signals?: string[]; text?: string; plain?: string; consequence?: string; check?: string })[];
  purpose?: Prov & { text?: string; plain?: string };
  // menu 10
  bits?: StatusBit[];
  statusBytes?: StatusByte[];
  hexTable?: { indicate: string; bits: string; b3: number; b2: number; b1: number; b0: number }[];
  howToRead?: { steps?: string[]; examples?: { status: number; byte: number; hex: string; binary: string; reading: string }[] };
  iec958Note?: Prov & { text?: string };
  bsiNote?: Prov & { text?: string };
  checkTable?: { symptom: string; plainSymptom?: string; causes?: TroubleCause[]; src?: Src }[];
  checkTableNote?: string;
  // menu 6
  explanation?: Prov & { text?: string; plain?: string; ics?: string[]; parts?: string[] };
  // menu 11
  versionFields?: (Prov & { field: string; label?: string; text?: string; plain?: string; ic?: string; example?: string })[];
  compatibilityRule?: Prov & { text?: string; rule?: string; plain?: string };
}
export interface StdTable<R> extends Prov {
  title?: string;
  rows?: R[];
  unit?: string;
  tolerance?: string;
}
export interface Ad9Field extends Prov {
  name: string;
  labelCols?: [number, number];
  valueCols?: [number, number];
  example?: string;
  text?: string;
  plain?: string;
  normal?: string;
  normalMin?: number;
  normalMax?: number;
  protectionBelow?: number;
  abnormalAbove?: number;
  protectionMessage?: string;
  cpuPin?: number;
  step?: string;
}
export interface Ad9Page extends Prov {
  page: number;
  label?: string;
  flLine1?: string;
  fields?: Ad9Field[];
}
export interface StatusBit extends Prov {
  status?: number;
  byte?: number;
  bit: number;
  name?: string | null;
  text?: string;
  meaning1?: string | null;
  meaning0?: string | null;
  normal?: string | null;
  expansion?: string;
  polarityStated?: boolean;
}
export interface StatusByte extends Prov {
  status: number;
  byte: number;
  heading?: string;
  name?: string;
  plain?: string;
  exampleHex?: string;
  bitDefinitions?: string;
  flCols?: [number, number];
}
export interface SeqStep extends Prov {
  step: number;
  id: string;
  label: string;
  display?: { type: string; flLines?: string[] };
  dimmerPercent?: number | null;
  durationSeconds?: number | null;
  duration?: string;
  durationNote?: string;
  plain?: string;
  next?: { to?: string; trigger?: string; uncertain?: boolean; note?: string };
}
export interface TroubleCause extends Prov {
  title: string;
  check?: string;
  text?: string;
  plain?: string;
  menus?: number[];
  ics?: string[];
}
export interface Trouble extends Prov {
  symptom: string;
  plainSymptom?: string;
  causes?: TroubleCause[];
}
export interface SplitRow {
  section: string;
  provedGoodBy?: string;
  suspectWhen?: string;
  menus?: number[];
}
export interface UsageStep {
  step: number;
  title: string;
  menus?: number[];
  do?: string;
  result?: string;
  points?: string[];
}
export interface ProtDisplay extends Prov {
  id: string;
  signal?: string;
  flLines?: string[];
  flBbox?: Bbox;
  heading?: string;
  behaviour?: string;
  cause?: string;
  causeNote?: string;
  supplementary?: string;
  detail?: (Prov & { group: string; items?: string; explain?: string; explainKind?: SrcKind })[];
  powerOff?: string;
  showsPercent?: boolean;
  exampleValue?: string;
  percentMeaning?: string;
  meaning?: string;
  beginner?: string;
  technician?: string;
  technicianKind?: SrcKind;
}
export interface CpuInput extends Prov {
  signal: string;
  message?: string;
  ic?: string;
  pin?: number;
  terminal?: string;
  function?: string;
  type?: string;
  schematicVoltage?: string;
}
export interface DiagData {
  title?: Prov & { text?: string };
  intro?: Prov & { text?: string; beginner?: string; technician?: string };
  start?: Prov & { heading?: string; text?: string; keys?: string[]; keysNote?: string; where?: string; plain?: string; plainKind?: SrcKind };
  opening?: Prov & {
    heading?: string;
    text?: string;
    plain?: string;
    flLines?: string[];
    explain?: string;
    explainKind?: SrcKind;
    durationSeconds?: number;
    figureNote?: string;
    monitorMenu?: { title?: string; lines?: string[]; layout?: string; note?: string };
  };
  protection?: {
    heading?: string;
    intro?: string;
    footnote?: string;
    plain?: string;
    src?: Src;
    displays?: ProtDisplay[];
    otherCauses?: Prov & { text?: string; plain?: string; note?: string };
    history?: Prov & { heading?: string; text?: string; plain?: string };
    cpuInputs?: CpuInput[];
    cpuInputsNote?: Prov & { text?: string };
  };
  operation?: Prov & {
    text?: string;
    plain?: string;
    note?: string;
    menuSelect?: { mainUnit?: { forward?: string; reverse?: string }; remote?: { forward?: string; reverse?: string; direct?: string } };
    subMenuSelect?: { mainUnit?: { forward?: string; reverse?: string }; remote?: { forward?: string; reverse?: string; direct?: string } };
    stillUsable?: string[];
    notUsable?: string[];
  };
  menuTable?: { no: number; menu: string; subMenus?: string[]; src?: Src }[];
  cancel?: (Prov & { heading?: string; no?: number; text: string; plain?: string })[];
  cautions?: (Prov & { label?: string; text: string; plain?: string; severity?: string })[];
  troubleCauses?: Trouble[];
  troubleCausesFootnote?: Prov & { text?: string; plain?: string; note?: string };
  generalConditions?: Prov & { text?: string; plain?: string; explain?: string; explainKind?: SrcKind; settings?: { item: string; value: string }[] };
  blocksCatalog?: { id: string; label: string; ic?: string | null; icRef?: string; kind?: string; what?: string; channel?: string; note?: string }[];
  menus?: Menu[];
  usage?: Prov & {
    title?: string;
    safety?: Prov & { text?: string };
    principle?: string;
    steps?: UsageStep[];
    splitTable?: SplitRow[];
    undetectable?: Prov & { text?: string };
    splitTableNote?: string;
  };
  openDoubts?: { where: string; doubt: string; src?: Src }[];
  manualTypos?: { printed: string; read: string; where?: string; src?: Src }[];
  flDisplay?: Prov & { explain?: string; upperRowDigits?: number; lowerRowDigits?: number };
}

/** The slice of data/manual/ics-a.json (main CPU pin table) that protection uses. */
export interface CpuPin {
  pin: number;
  name?: string;
  port?: string;
  portName?: string;
  signal?: string;
  function?: string;
  drawingAt?: [number, number];
  schematic?: { label?: string; dcV?: string; uncertain?: boolean; note?: string };
  explain?: string;
  connectsTo?: string;
  connectsConfidence?: Confidence;
  protection?: {
    adItem?: string;
    adItemText?: string;
    normalPercent?: [number, number];
    normalVolts?: string;
    display?: string;
    action?: string;
    cause?: string;
    supplementary?: string;
    plain?: string;
    srcAd?: Src;
    srcDisplay?: Src;
    srcAction?: Src;
    adNote?: string;
    adNotePlain?: string;
  };
  src?: Src;
}
export interface IcsFileLoose {
  ics?: { id: string; ref?: string; board?: string; partNumber?: string; title?: string; pins?: CpuPin[]; diagnostics?: ({ what?: string; pins?: number[]; kind?: SrcKind; confidence?: Confidence; src?: Src })[] }[];
}
