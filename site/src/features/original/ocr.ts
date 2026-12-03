import { loadData } from '../../lib/data.ts';
import type { Bbox } from '../../lib/types.ts';

/** Compact OCR row: [text, x, y, w, h, words?] with words = [text, x, y, w, h][] */
export type OcrRow = [string, number, number, number, number, [string, number, number, number, number][]?];
export interface OcrPage { page: number; width: number; height: number; lines: OcrRow[] }

export const loadOcrPage = (n: number) => loadData<OcrPage>(`ocr/p-${String(n).padStart(2, '0')}`);

const norm = (s: string) => s.toLowerCase().normalize('NFKD').replace(/[̀-ͯ]/g, '');

/** Boxes of the matches of `q` on a page: word boxes where possible, else the line box. */
export function findOnPage(page: OcrPage, q: string): { line: number; box: Bbox; text: string }[] {
  const nq = norm(q.trim());
  if (nq.length < 2) return [];
  const tokens = nq.split(/\s+/).filter(Boolean);
  const out: { line: number; box: Bbox; text: string }[] = [];
  page.lines.forEach((l, i) => {
    if (!norm(l[0]).includes(nq)) return;
    out.push({ line: i, box: lineBox(l, tokens), text: l[0] });
  });
  return out;
}

export function lineBox(l: OcrRow, tokens: string[] = []): Bbox {
  const words = l[5];
  if (words && tokens.length) {
    const hit = words.filter((w) => tokens.some((t) => norm(w[0]).includes(t) || t.includes(norm(w[0]))));
    if (hit.length && hit.length < words.length) {
      const x0 = Math.min(...hit.map((w) => w[1]));
      const y0 = Math.min(...hit.map((w) => w[2]));
      const x1 = Math.max(...hit.map((w) => w[1] + w[3]));
      const y1 = Math.max(...hit.map((w) => w[2] + w[4]));
      return [x0, y0, x1 - x0, y1 - y0];
    }
  }
  return [l[1], l[2], l[3], l[4]];
}
