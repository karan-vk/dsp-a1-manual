/** Pure designator helpers, shared by the app (lib/refs.ts) and scripts/build-data.ts. */

/** Normalise a printed board name to its key: "MAIN (1)" -> "MAIN", "P.C.B. tone con (5)" -> "TONE CON". */
const BOARD_ALIASES: Record<string, string> = { 'TONE CON': 'TONE CONTROL', 'TONE CONT': 'TONE CONTROL' };

export function boardKey(board: string | null | undefined): string {
  if (!board) return '';
  const k = board
    .toUpperCase()
    .replace(/^P\.?\s*C\.?\s*B\.?\s*/, '')
    .replace(/\s*\(\s*[0-9A-Z]{1,3}\s*\)\s*$/, '')
    .replace(/\s*-\s*\d+$/, '')
    .replace(/\s+/g, ' ')
    .trim();
  return BOARD_ALIASES[k] ?? k;
}

/** Normalise a designator: " r 333 " -> "R333". */
export function normRef(ref: string): string {
  return ref.toUpperCase().replace(/\s+/g, '');
}

export const refKey = (ref: string, board: string | null | undefined) => `${boardKey(board)}:${normRef(ref)}`;

/** Leading letters of a designator: "IC301" -> "IC", "VR304" -> "VR". */
export const refKind = (ref: string) => /^[A-Z]+/.exec(normRef(ref))?.[0] ?? '';

/** Matches a reference designator token such as R333, IC301, Q382C, VR304, CB901. */
export const DESIGNATOR_RE = /\b(?:IC|VR|CB|CN|RY|SW|TH|PJ|JK|LED|XL|[RCLQDFTXWJVK])\d{1,4}[A-Z]?\b/;
export const DESIGNATOR_FULL_RE = /^(?:IC|VR|CB|CN|RY|SW|TH|PJ|JK|LED|XL|[RCLQDFTXWJVK])\d{1,4}[A-Z]?$/;
