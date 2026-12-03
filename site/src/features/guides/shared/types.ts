/*
 * Shapes of data/synth/troubleshooting.json, journeys.json and symptoms.json (see each file's _doc and
 * data/notes/SYNTH-diagnosis.md). Data is untrusted: every field beyond `id` is optional here and guarded.
 * Shared by the `guides` and `troubleshoot` features (both owned by the same agent).
 */
import type { Bbox, Confidence, Point, SrcKind, SrcObject } from '../../../lib/types.ts';

/** `src` in these files is one object or a list of objects. */
export type MultiSrc = SrcObject | SrcObject[];

export interface Prov {
  kind?: SrcKind;
  src?: MultiSrc;
  basis?: string;
  confidence?: Confidence;
  url?: string;
  /** Video seconds (external records from the Bughunter video). */
  t?: number;
  sourceId?: string;
  corroboration?: string;
}

// ---------------------------------------------------------------- troubleshooting.json

export interface Tier { id: string; label?: string; plain?: string }

export interface EntryPoint { id: string; label?: string; node?: string; group?: string; display?: string; urgent?: boolean }

export interface Cause extends Prov { id: string; label?: string; plain?: string; journey?: string }

export interface Answer {
  id: string;
  label?: string;
  next?: string;
  raises?: string[];
  lowers?: string[];
  notSure?: boolean;
  /** How to find out (notSure answers). */
  how?: string;
  /** One line under the label (reading lists). */
  detail?: string;
}

export interface DiagRef { menu?: number | string; subMenu?: string; what?: string }

export interface Measure { what?: string; where?: string; expect?: string; tool?: string; safety?: string }

export type OutcomeKind = 'journey' | 'info' | 'stop' | 'measure' | 'technician' | 'diag';

export interface TreeNode extends Prov {
  id: string;
  type?: 'question' | 'outcome';
  // question
  tier?: string;
  question?: string;
  whyWeAsk?: string;
  help?: string;
  do?: string;
  answers?: Answer[];
  readingList?: boolean;
  // outcome
  outcome?: OutcomeKind;
  title?: string;
  plain?: string;
  technician?: string;
  journey?: string;
  alsoSee?: string[];
  ifNotFixed?: string;
  stop?: string;
  measure?: Measure;
  diag?: DiagRef;
}

export interface TroubleshootingFile {
  sources?: { id: string; kind?: SrcKind; url?: string; title?: string; corroboration?: string }[];
  tiers?: Tier[];
  entryPoints?: EntryPoint[];
  causes?: Cause[];
  nodes?: TreeNode[];
}

// ---------------------------------------------------------------- symptoms.json

export interface SymptomMap { id: string; label?: string; entryPoint?: string; node?: string; journeys?: string[]; protection?: string; urgent?: boolean; note?: string }
export interface SymptomsFile { existing?: SymptomMap[]; new?: SymptomMap[] }

// ---------------------------------------------------------------- journeys.json

export interface Figure { pdfPage?: number; manualPage?: number | string; bbox?: Bbox; caption?: string; kind?: SrcKind; /** The exact region inside a widened display crop. */ highlight?: Bbox }
export interface Tip extends Prov { text?: string; label?: string }
export interface StepTest { plain?: string; expect?: string; diag?: DiagRef }

export interface Step extends Prov {
  n?: number;
  title?: string;
  plain?: string;
  technician?: string;
  warning?: string;
  /** The step is done with the unit powered (astra-C-003): qualified person only. */
  live?: boolean;
  figures?: Figure[];
  tips?: Tip[];
  test?: StepTest;
}

export interface PartVariant {
  partNo?: string;
  type?: string;
  description?: string;
  /** The parts list's own wording when `description` corrects it (astra-C-035). */
  printedDescription?: string;
  /** Holder, market or misprint note for this variant. */
  note?: string;
  src?: MultiSrc;
  markets?: string[];
}

export interface Part extends Prov {
  ref?: string;
  board?: string;
  partNo?: string;
  type?: string;
  description?: string;
  role?: string;
  note?: string;
  variants?: PartVariant[];
}

export interface Tool { name?: string; why?: string }
export interface SafetyLine extends Prov { plain?: string }
export interface Branch { label?: string; journey?: string; node?: string }
export interface Explore { type?: 'part' | 'board' | 'schematic' | string; board?: string; ref?: string; pdfPage?: number; bbox?: Bbox; at?: Point }

export interface Journey {
  id: string;
  title?: string;
  summary?: {
    plain?: string;
    skill?: string;
    time?: string;
    cost?: string;
    boards?: string[];
    keyCount?: string | number;
    timeProv?: Prov;
    costProv?: Prov;
  };
  safetyLevel?: 'none' | 'unplugged' | 'live' | string;
  safety?: SafetyLine[];
  tools?: Tool[];
  parts?: Part[];
  steps?: Step[];
  ifNotFixed?: Branch[];
  why?: Prov & { beginner?: string; technician?: string };
  evidence?: { strength?: 'strong' | 'moderate' | 'thin' | string; note?: string };
  sources?: (Prov & { id?: string; title?: string; note?: string })[];
  wizardEntry?: string;
  symptoms?: string[];
  explore?: Explore[];
  seenItDone?: Prov & { plain?: string };
}

export interface JourneysFile {
  sources?: { id: string; kind?: SrcKind; url?: string; title?: string; corroboration?: string }[];
  journeys?: Journey[];
}
