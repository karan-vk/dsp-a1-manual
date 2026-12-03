import type { Bbox, Provenanced } from '../../lib/types.ts';

/** The object form of a source; the synth files always use this one. */
export interface ObjSrc {
  pdfPage: number;
  manualPage?: number | string;
  bbox?: Bbox;
}
type Src = ObjSrc;
interface P extends Omit<Provenanced, 'src'> {
  src?: ObjSrc;
}

export interface HiwFigure extends P {
  label: string;
  pdfPage: number;
  manualPage?: number | string;
  bbox: Bbox;
}

export interface HiwClaim extends P {
  beginner?: string;
  technician?: string;
  sources?: Src[];
}

export interface HiwKeyPart extends P {
  /** Parts-list family ("DSP", "MAIN"…): the board key designators are scoped to. */
  board: string;
  ref: string;
  role?: string;
  /** Numbered physical PCB, e.g. "DSP (1)". */
  pcbBoard?: string;
}

export interface HiwWrong extends P {
  label: string;
  symptomId: string;
  href: string;
  beginner?: string;
  technician?: string;
  diagMenu?: number;
  diagHref?: string;
}

export interface HiwMessage extends P {
  label: string;
  href?: string;
  text?: string;
  beginner?: string;
  technician?: string;
  sources?: Src[];
}

export interface HiwBoard extends P {
  board: string;
  role: string;
  schematicPdfPage?: number;
  sources?: Src[];
}

export interface HiwChapter extends P {
  id: string;
  title: string;
  beginner?: string;
  technician?: string;
  claims?: HiwClaim[];
  figures?: HiwFigure[];
  keyParts?: HiwKeyPart[];
  whatGoesWrong?: HiwWrong[];
  messages?: HiwMessage[];
  boards?: HiwBoard[];
}

export interface HiwFile {
  chapters: HiwChapter[];
}

export interface InternalCallout {
  n: number;
  label: string;
  at: [number, number];
  target: [number, number];
  where?: string;
  beginner?: string;
  technician?: string;
}

export interface InternalViewLite {
  figure?: { pdfPage: number; bbox: Bbox; description?: string };
  callouts?: InternalCallout[];
  notOnThisDrawing?: { text?: string } | string;
}

/** Glossary entry as stored in data/synth/glossary.json. */
export interface GlossaryTerm extends P {
  id: string;
  term: string;
  short: string;
  technician?: string;
  aka?: string[];
  related?: string[];
  /** Printed expansion for parts-table abbreviations. */
  text?: string;
  category: string;
}
