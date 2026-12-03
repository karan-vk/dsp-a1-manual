import type { Bbox, Provenanced, SrcObject } from '../../lib/types.ts';

export const displayFile = 'manual/display';
export const schematicFile = 'manual/schematic-p58';
export const diagFile = 'manual/diag';
export const videoFile = 'research/video-bughunter';
export const displayBoard = 'DSP (3)';

export interface Grid {
  grid: string;
  row: 'upper' | 'upper / icons' | 'lower';
  covers: string;
  tubePin: number;
  bbox?: Bbox;
}

export interface Dot {
  name: string;
  column: number;
  row: number;
  anode: string;
  bbox?: Bbox;
}

export interface Legend {
  text: string;
  anode: string;
  bbox?: Bbox;
  beside?: string;
  which?: string;
}

export interface Anode extends Provenanced {
  anode: string;
  tubePin: number;
  dot: { column: number; row: number };
  cells: Record<string, string>;
  icon16GA?: string | null;
}

export interface TubePin extends Provenanced {
  pin: number;
  connection: string;
  type: string;
  edge: 'lower' | 'upper';
}

export interface Fault extends Provenanced {
  symptom: string;
  likely?: string[];
  check?: string;
}

export interface DisplayData {
  tube?: { ref: string; type: string; partNumber: string; src?: SrcObject; plain?: string };
  patternArea?: { src?: SrcObject; pinNumbering?: Provenanced & { text: string } };
  gridAssignment?: {
    src?: SrcObject;
    headingNote?: string;
    grids?: Grid[];
    iconsArtwork?: Legend[];
    s1Detail?: { bbox?: Bbox; meaning?: Provenanced & { text: string } };
  };
  segmentDesignation?: {
    src?: SrcObject;
    matrices?: { letter: 'A' | 'B'; dots?: Dot[] }[];
  };
  pinConnectionTable?: { src?: SrcObject };
  pinConnection?: TubePin[];
  pinNotesSrc?: SrcObject;
  pinNotesExplained?: (Provenanced & { code: string; text?: string | null; plain: string })[];
  pinSummary?: Provenanced & { fittedPins?: number };
  anodeConnection?: { rows?: Anode[] }[];
  drivers?: Provenanced & {
    src?: SrcObject;
    ics?: (Provenanced & { ref: string; type: string; drives: string; anodePins: string; gridPins: string })[];
  };
  explainProvenance?: { beginner?: Provenanced; technician?: Provenanced };
  faultGuide?: Fault[];
  doubts?: { item: string; note: string }[];
}

export interface SchematicPin {
  pin: number;
  label?: string | null;
  icPinName?: string;
  net?: string;
  voltage?: string;
}

export interface Driver {
  ref: string;
  type: string;
  marking?: 'A' | 'B';
  src?: SrcObject;
  pins?: SchematicPin[];
}

export interface DisplaySchematic {
  display?: { src?: SrcObject; pins?: SchematicPin[] };
  ics?: Driver[];
  regions?: { id: string; src?: SrcObject }[];
  bufferedLines?: (Provenanced & { line: string; buffer: string })[];
  insets?: (Provenanced & { id: string; title: string })[];
  notes?: (Provenanced & { text: string; plain?: string })[];
}

export interface Phase extends Provenanced {
  id: string;
  label: string;
  display?: {
    type: 'text' | 'allOff' | 'allOn' | 'lattice';
    flLines?: string[];
  };
  displayBbox?: Bbox;
  dimmerPercent?: number | null;
  durationSeconds?: number | null;
  durationNote?: string;
  plain?: string;
  plainKind?: Provenanced['kind'];
  next?: { to?: string; uncertain?: boolean; note?: string };
}

export interface DisplayMenu {
  no: number;
  sequence?: Phase[];
  sequenceSummary?: Provenanced & { totalSeconds?: number };
  latticeInset?: { src?: SrcObject };
}

export interface DiagData {
  menus?: DisplayMenu[];
  openDoubts?: { where: string; doubt: string; src?: SrcObject }[];
}

export interface VideoData {
  source?: { url: string; title: string };
  repairs?: {
    id: string;
    cause: string;
    result?: string;
    corroboration?: string;
    confidence?: Provenanced['confidence'];
    timestamps?: { t: number; what: string }[];
  }[];
}

export interface Selection {
  grid: string;
  anode?: string;
}

export const legendAnode = (legend: Legend) => legend.anode.split(' ')[0];
export const legendLabel = (legend: Legend) => legend.beside
  ? `${legend.beside} pointer`
  : legend.which ? `${legend.text} (${legend.which})` : legend.text;

export function gridSource(data: DisplayData, grid: Grid): SrcObject | undefined {
  const source = data.gridAssignment?.src;
  return source && { ...source, bbox: grid.bbox ?? source.bbox };
}

export function driverOutput(schematic: DisplaySchematic | undefined, signal: string) {
  for (const driver of schematic?.ics ?? []) {
    if (!driver.marking) continue;
    const pin = driver.pins?.find((candidate) => candidate.label === signal);
    if (pin) return { driver, pin };
  }
  return undefined;
}
