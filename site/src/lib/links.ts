/*
 * Canonical in-app URLs. Every feature implements the routes for its own section; everything else
 * links through these builders so URLs stay consistent across the app. Query parameters are used so
 * that placeholders keep working before a feature exists.
 *
 * Contract for feature agents (implement these in your feature):
 *   /parts?board=MAIN&ref=R333            parts list focused on a board-scoped designator
 *   /parts?q=UT452470                     parts list filtered by a query
 *   /schematics/:pdfPage?ref=R333&board=MAIN   or  ?focus=x,y,w,h   schematic sheet focused
 *   /boards/:pdfPage?ref=R333&board=MAIN     or  ?focus=x,y,w,h   circuit board page focused
 *   /ics/:id                              IC pinout, e.g. /ics/function-ic1 ; #pin-21 for a pin
 *   /diag/:menuNo                         DIAG menu, e.g. /diag/10 ; ?sub=MAIN%20BYPASS
 *   /protection#<id>                      protection message, id slug of the FL string
 *   /troubleshoot?symptom=<id>            troubleshooter entry
 *   /guides/:id                           repair guide (journey), id from synth/journeys.json
 *   /case                                 the active case file (workbench)
 *   /glossary#<term-id>                   glossary term
 *   /signal-flow?stage=<id> or ?path=<id> signal-flow diagram
 *   /power-tree?rail= · /interconnect?connector=   power tree and board interconnect (signal feature)
 *   /parts/bom                            the shopping list / BOM (parts feature)
 *   /original/:pdfPage?box=x,y,w,h&q=…    original scan (owned by the foundation)
 */
import type { Bbox } from './types.ts';
import { boxParam } from './provenance.ts';

const q = (params: Record<string, string | number | undefined | null>) => {
  const s = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) if (v != null && v !== '') s.set(k, String(v));
  const str = s.toString();
  return str ? `?${str}` : '';
};

export const slug = (s: string) =>
  s.toLowerCase().normalize('NFKD').replace(/[^\w\s-]/g, '').trim().replace(/[\s_]+/g, '-').replace(/-+/g, '-');

export const links = {
  home: () => '/',
  original: (pdfPage?: number, box?: Bbox, query?: string) =>
    pdfPage ? `/original/${pdfPage}${q({ box: box ? boxParam(box) : undefined, q: query })}` : '/original',
  part: (board: string | undefined, ref: string) => `/parts${q({ board, ref })}`,
  partsQuery: (query: string) => `/parts${q({ q: query })}`,
  schematic: (pdfPage?: number, opts: { ref?: string; board?: string; focus?: Bbox } = {}) =>
    pdfPage ? `/schematics/${pdfPage}${q({ ref: opts.ref, board: opts.board, focus: opts.focus ? boxParam(opts.focus) : undefined })}` : '/schematics',
  board: (pdfPage?: number, opts: { ref?: string; board?: string; focus?: Bbox } = {}) =>
    pdfPage ? `/boards/${pdfPage}${q({ ref: opts.ref, board: opts.board, focus: opts.focus ? boxParam(opts.focus) : undefined })}` : '/boards',
  ic: (id: string, pin?: number) => `/ics/${encodeURIComponent(id)}${pin ? `#pin-${pin}` : ''}`,
  diagMenu: (no?: number, sub?: string) => (no ? `/diag/${no}${q({ sub })}` : '/diag'),
  protection: (id?: string) => `/protection${id ? `#${slug(id)}` : ''}`,
  symptom: (id?: string) => `/troubleshoot${q({ symptom: id })}`,
  guide: (id?: string) => (id ? `/guides/${encodeURIComponent(id)}` : '/guides'),
  caseFile: () => '/case',
  glossary: (term?: string) => `/glossary${term ? `#${slug(term)}` : ''}`,
  signalFlow: (opts: { stage?: string; path?: string } = {}) => `/signal-flow${q(opts)}`,
  /** A How-it-works chapter: big-picture, power, microcomputers, analog-inputs, … protection, front-display, board-map. */
  howItWorks: (chapterId?: string) => `/how-it-works${chapterId ? `#${chapterId}` : ''}`,
  /** Power tree, optionally focused on a rail (`/power-tree?rail=%2BB`). */
  powerTree: (opts: { rail?: string } = {}) => `/power-tree${q(opts)}`,
  /** Board interconnect, optionally focused on a connector (`/interconnect?connector=CB901`). */
  interconnect: (opts: { connector?: string } = {}) => `/interconnect${q(opts)}`,
  bom: () => '/parts/bom',
  safety: () => '/safety',
  adjustments: () => '/adjustments',
  disassembly: (n?: number) => `/disassembly${n ? `#procedure-${n}` : ''}`,
  specs: () => '/specs',
  refurbish: () => '/refurbish',
};
