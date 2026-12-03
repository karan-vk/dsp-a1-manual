import { boardKey } from '../../lib/designators.ts';
import { links } from '../../lib/links.ts';
import type { Bbox, Confidence, Levels, Point, Provenanced, RefsFile, Src } from '../../lib/types.ts';

type Fact = Omit<Provenanced, 'uncertain'> & { uncertain?: boolean | string; discrepancy?: boolean | string; sic?: boolean | string };

export interface Block extends Omit<Fact, 'kind'>, Levels {
  id: string;
  label: string;
  labelAsPrinted?: string;
  ic?: string;
  refs?: string[];
  board?: string;
  boardSrc?: Provenanced;
  typeNumber?: string;
  kind?: string;
  domain?: string;
  direction?: string;
  group?: string;
  lane?: string;
  layout?: { region: string; col: number; row: number; rowSpan?: number };
  explain?: Provenanced;
  perChannel?: Record<string, string>;
  pdfPage?: number;
  bbox?: Bbox;
  at?: Point;
}

export interface Edge extends Fact {
  uncertain?: boolean;
  id?: string;
  from: string;
  to: string;
  signal?: string;
  label?: string;
  domain?: string;
  style?: string;
  channels?: string[];
  fromPin?: number;
  fromPinName?: string;
  fromPart?: string;
  toPart?: string;
  toPin?: number;
  toPinName?: string;
  certain?: boolean;
  directionInferred?: boolean;
  mappingInferred?: boolean;
  arrowAsDrawn?: string;
  arrow?: string;
  mechanical?: boolean;
  drawnOnBlockDiagram?: boolean;
  pins?: { pin: number; name: string; function?: string }[];
}

export interface CuratedPath extends Levels {
  id: string;
  name: string;
  mode?: string;
  channel?: string;
  nodes: string[];
  branches?: string[][];
  explain?: Provenanced;
}

export interface BlockFile {
  sheets?: { pdfPage: number; src?: Src }[];
  nodes?: Block[];
  ioTerminals?: Block[];
  edges?: Edge[];
  lanes?: { id: string; name: string }[];
  layoutRegions?: { id: string; name: string; place: { x: number; y: number }; cols: number; rows: number }[];
  paths?: CuratedPath[];
  controlLinks?: Edge[];
  supplyLinks?: Edge[];
  controlStubs?: { node: string; asDrawn?: string; src?: Src }[];
  doubts?: { text: string; nodes?: string[] }[];
}

export interface Voltage extends Fact {
  where: string;
  value: string | number;
  unit?: string;
  at?: Point;
}

export interface ConnectorPin extends Fact {
  pin?: string | number | null;
  row?: number;
  meaning?: string;
  signal?: string;
  label?: string;
  net?: string;
  voltage?: string | number;
  dcV?: string | number;
  printedVoltage?: string | number;
  at?: Point;
}

export interface Connector extends Fact, Levels {
  ref: string;
  board?: string;
  region?: string;
  label?: string;
  cable?: string;
  toBoard?: string;
  toRef?: string;
  mateNote?: string;
  toSheet?: { pdfPage?: number; grid?: string };
  mateGrid?: string;
  mate?: Provenanced & { ref?: string; sheet?: string };
  bbox?: Bbox;
  at?: Point;
  pinCount?: number;
  pins?: ConnectorPin[];
  pinNote?: string;
  pinOrderNote?: string | { text?: string };
}

export interface SchematicRail extends Provenanced {
  name: string;
  printedVoltage?: string;
  winding?: string;
  rectifier?: string;
  regulator?: string;
  path?: string;
  sense?: string;
  downstream?: string;
  voltageLocation?: string;
  destinations?: { board: string; ref?: string; pins?: (string | number)[]; pdfPage?: number; src?: Src }[];
}

export interface Sheet {
  rails?: SchematicRail[];
  transformers?: (Provenanced & { ref: string; secondary?: { destination?: string; printedVoltage?: string; leads?: string[]; voltageSrc?: Src }[] })[];
  powerDetect?: (Provenanced & { signal?: string; path?: string | string[]; printedVoltage?: string; diagRange?: string; cpuPin?: number; note?: string })[];
  mainsPath?: Provenanced & { main?: string[]; standby?: string[] };
  sheet: { pdfPage: number; manualPage?: string | number; boards?: string[] };
  connectors?: Connector[];
  regions?: (Fact & { id: string; board?: string; name: string; bbox?: Bbox; supplies?: string[]; voltages?: Voltage[]; keyComponents?: { ref: string }[] })[];
  ics?: (Fact & { ref: string; region?: string; bbox?: Bbox; pins?: (ConnectorPin & { name?: string })[]; sections?: { role?: string; at?: Point; pins?: string | { out?: number } }[] })[];
}

export interface PinInfo {
  pin: number;
  name?: string;
  function?: string;
  src?: Src;
}
export interface IcFile {
  ics?: { id: string; ref: string; board: string; pins?: PinInfo[] }[];
  signalChain?: Provenanced & { audio?: { ic?: string; text: string }[]; video?: { ic?: string; text: string }[] };
}

export function caution(fact: Omit<Fact, 'kind'> | Edge): string | undefined {
  if (typeof fact.uncertain === 'string') return fact.uncertain;
  if (fact.discrepancy) return typeof fact.discrepancy === 'string' ? fact.discrepancy : fact.note || 'The extraction records a discrepancy. Verify the printed source.';
  if (typeof fact.sic === 'string') return fact.sic;
  if ('from' in fact) {
    if (fact.certain === false || fact.directionInferred || fact.mappingInferred || fact.arrowAsDrawn || fact.confidence === 'low') {
      return fact.note || fact.basis || (fact.mappingInferred
        ? 'The channel or switch assignment was inferred from the surrounding wiring.'
        : 'The signal direction was inferred from the surrounding wiring.');
    }
  }
  if (fact.uncertain || fact.sic || fact.confidence === 'low') return fact.note || fact.basis || 'Check the extraction against the manual.';
  return undefined;
}

export const boardName = (name?: string) => name?.replace(/^P\.C\.B\. /, '').replace(/ \((?:schematic sheet|display\/key part).*\)$/, '');
export const family = (name?: string) => boardKey(boardName(name)?.replace(/TONECON/i, 'TONE CON'));

export function blockName(node: Block): string {
  if (node.id === 'ac-plug') return 'Mains plug';
  if (node.id === 'main-transformer') return 'Main transformer';
  if (node.id === 'rect-low') return 'Low-voltage rectifiers and regulators';
  if (node.id === 'rect-b') return 'Power-amplifier rectifiers';
  if (node.id === 'standby-transformer') return 'Standby transformer';
  if (node.id === 'standby-rectifier') return 'Standby rectifier';
  if (node.id === 'power-relay-contact') return 'Mains relay contact';
  if (node.id === 'reg-vp') return '−VP regulator';
  if (node.id === 'fuse') return 'Mains fuse';
  if (node.id === 'ac-outlet-unswitched') return 'Unswitched AC outlet (live in standby)';
  if (node.id === 'ac-outlet-switched') return 'Switched AC outlets';
  if (node.id === 'speaker-relay') return 'Speaker relay';
  if (node.id === 'master-volume') return 'Master volume';
  if (node.kind === 'power-amp') return node.label.split('(')[0]?.trim() || node.label;
  return node.label;
}

export function indexGraph(data: BlockFile) {
  const blocks = new Map([...(data.nodes ?? []), ...(data.ioTerminals ?? [])].map((n) => [n.id, n]));
  const outgoing = new Map<string, Edge[]>();
  const incoming = new Map<string, Edge[]>();
  for (const edge of data.edges ?? []) {
    if (!blocks.has(edge.from) || !blocks.has(edge.to)) continue;
    outgoing.set(edge.from, [...(outgoing.get(edge.from) ?? []), edge]);
    incoming.set(edge.to, [...(incoming.get(edge.to) ?? []), edge]);
  }
  return { blocks, outgoing, incoming };
}
export type Graph = ReturnType<typeof indexGraph>;

export function schematicPage(node: Block) {
  if (node.board?.includes('DSP-1')) return 56;
  if (node.board?.includes('DSP-2')) return 55;
  if (node.board?.includes('DSP-5')) return 54;
  if (node.board?.includes('display/key')) return 58;
  if (node.id.startsWith('pa-front-') || node.domain === 'video') return 60;
  if (node.direction) {
    if (/^(?:sp-|out-pre-|out-sw-|in-main-in-|in-center-main-in)/.test(node.id)) return 61;
    if (node.id === 'out-phones') return 59;
    if (node.domain === 'digital-audio') return 56;
    if (node.group === 'ANALOG') return 54;
  }
  if (node.kind === 'power-amp') return 61;
  if (node.domain === 'power') {
    return /^(?:rail-b[12]|rail-vp|rail-fl|reg-vp|rect-b|fan)/.test(node.id) ? 61 : 60;
  }
  return ({ FUNCTION: 57, 'TONE CONTROL': 59, VIDEO: 60, MAIN: 61 } as Record<string, number>)[family(node.board)];
}

export function blockTarget(block: Block, refs: RefsFile | undefined, preferredRef?: string) {
  const raw = preferredRef || block.refs?.[0];
  const ref = raw?.match(/^[A-Z]+[0-9]+[A-Z]?/)?.[0];
  const key = block.id.startsWith('pa-front-') ? 'VIDEO' : family(block.board);
  const entry = ref && key && !block.uncertain ? refs?.refs[`${key}:${ref}`] : undefined;
  const page = schematicPage(block);
  const location = entry?.sch?.find((loc) => loc.pdfPage === page) ?? (page ? undefined : entry?.sch?.[0]);
  return {
    ic: entry?.ic,
    page: location?.pdfPage ?? page,
    bbox: location?.bbox,
    ref,
    board: key || undefined,
  };
}

export function blockHref(block: Block, refs: RefsFile | undefined) {
  const target = blockTarget(block, refs);
  if (target.ic) return links.ic(target.ic);
  if (target.page) return links.schematic(target.page, { ref: target.ref, board: target.board, focus: target.bbox });
  return links.original(block.pdfPage, block.bbox);
}

export function sheetSrc(sheet: Sheet, detail?: { src?: Src; bbox?: Bbox; at?: Point }): Src {
  return detail?.src ?? { pdfPage: sheet.sheet.pdfPage, manualPage: sheet.sheet.manualPage, bbox: detail?.bbox, at: detail?.at };
}

export function nominal(value?: string | number) {
  const printed = String(value ?? '').trim().replace('−', '-');
  return /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(printed) ? Number(printed) : undefined;
}

export const pathBasis = 'The Yamaha block diagram, following the selected channel and the switches for the chosen program.';
export const derived = { kind: 'derived' as const, basis: pathBasis, confidence: 'medium' as Confidence };
