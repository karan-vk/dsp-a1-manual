import { boxAround } from '../../lib/provenance.ts';
import { caution, family, sheetSrc, type Connector, type Sheet } from './model.ts';

export function connectorBoard(name?: string): string | undefined {
  if (!name || name.startsWith('(none')) return undefined;
  const cleaned = name.replace(/\s*\((?:see pdfPage|jumper cable).*$/, '')
    .replace(/\bTONE\s*CON\b/i, 'TONE CONTROL').replace(/\s*\((\d+)\)/, ' ($1)').trim();
  if (cleaned === 'FUNCTION (1)') return 'FUNCTION';
  if (/^(?:TRANS\b|power transformer$)/i.test(cleaned)) return 'Power transformer';
  return cleaned;
}

export interface Endpoint {
  id: string;
  board?: string;
  destination?: string;
  sheet: Sheet;
  connector: Connector;
  mateRef?: string;
}

export function endpointList(sheets: Sheet[]): Endpoint[] {
  return sheets.flatMap((sheet) => (sheet.connectors ?? []).filter((item) => item.ref).map((connector) => {
    const region = sheet.regions?.find((item) => item.id === connector.region);
    const board = connectorBoard(connector.board ?? region?.board
      ?? (sheet.sheet.boards?.length === 1 ? sheet.sheet.boards[0] : undefined));
    const destination = connectorBoard(connector.toBoard);
    const mateRef = connector.toRef ?? connector.mate?.ref;
    return { id: `${sheet.sheet.pdfPage}-${board ?? 'board'}-${connector.ref}`, board, sheet, connector, destination, mateRef };
  }));
}

export interface Cable {
  id: string;
  left: Endpoint;
  right?: Endpoint;
  reason?: string;
}

export function cableList(endpoints: Endpoint[]): Cable[] {
  const boardMatches = (expected?: string, actual?: string) =>
    expected === actual || Boolean(expected && actual && !/\(\d+\)/.test(expected) && family(expected) === family(actual));
  const paired = new Map<Endpoint, Endpoint>();
  for (const left of endpoints) {
    if (!left.mateRef || !left.destination || paired.has(left)) continue;
    const candidates = endpoints.filter((right) => right !== left && !paired.has(right) && right.connector.ref === left.mateRef
      && boardMatches(left.destination, right.board) && (!right.mateRef || right.mateRef === left.connector.ref));
    if (candidates.length !== 1) continue;
    const right = candidates[0]!;
    paired.set(left, right);
    paired.set(right, left);
  }
  const seen = new Set<Endpoint>();
  const cables: Cable[] = [];
  for (const left of endpoints) {
    if (seen.has(left)) continue;
    const right = paired.get(left);
    seen.add(left);
    if (right) seen.add(right);
    const reason = caution(left.connector) ?? (right && caution(right.connector))
      ?? (left.destination && !right && left.destination !== 'Power transformer'
        ? 'The destination is recorded on the schematic. The mating connector has not been confirmed in the extracted sheets.'
        : undefined);
    cables.push({ id: left.id, left, right, reason });
  }
  return cables;
}

export const endpointSrc = (point: Endpoint) => sheetSrc(point.sheet, point.connector);
export const endpointBox = (point: Endpoint) => point.connector.bbox ?? (point.connector.at ? boxAround(point.connector.at) : undefined);

export function connectorSheet(sheets: Sheet[], endpoint: Endpoint) {
  const { connector, destination } = endpoint;
  const page = connector.toSheet?.pdfPage ?? Number(connector.mate?.sheet?.match(/pdfPage\s+(\d+)/)?.[1]);
  if (page) return page;
  return sheets.find((sheet) => destination && sheet.sheet.boards?.some((board) => connectorBoard(board) === destination))?.sheet.pdfPage
    ?? ({ FUNCTION: 57, 'DSP (1)': 56, 'DSP (2)': 55, 'DSP (3)': 58, 'DSP (4)': 58, 'DSP (5)': 54, 'DSP (6)': 58 } as Record<string, number>)[destination ?? '']
    ?? ({ 'TONE CONTROL': 59, VIDEO: 60, MAIN: 61 } as Record<string, number>)[family(destination)];
}
