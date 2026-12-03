// Transformer for the `parts` feature (runs inside `npm run data`).
// Writes data/derived/parts-catalogue.json: every electrical parts-list row with all of its fields
// (derived/parts.json keeps only a compact subset), the type-code dictionary with the manual's source boxes,
// the mark legend, the two resistor lookup tables and the mechanical list (when task T20 has delivered it).
import { boardKey } from '../../src/lib/designators.ts';

type J = Record<string, unknown>;
interface Ctx {
  files: Map<string, unknown>;
  readJson: (path: string) => unknown;
  writeJson: (path: string, data: unknown) => void;
}

const isObj = (v: unknown): v is J => typeof v === 'object' && v !== null && !Array.isArray(v);
const arr = (v: unknown): J[] => (Array.isArray(v) ? v.filter(isObj) : []);
const str = (v: unknown) => (typeof v === 'string' && v.trim() !== '' ? v : undefined);

/** Row fields that only describe the printed layout and are not needed by the app. */
const DROP = new Set(['col', 'row', 'pageCol', 'rowInCol']);

export default function partsTransformer(ctx: Ctx) {
  const partFiles = [...ctx.files.keys()].filter((p) => /^manual\/parts-[a-z]$/.test(p)).sort();
  if (partFiles.length === 0) return;

  const rows: J[] = [];
  const types: Record<string, J> = {};
  const legend: J[] = [];
  const notes: J[] = [];
  let resistors: J | undefined;

  const addType = (abbr: string | undefined, info: J) => {
    if (!abbr) return;
    const cur = types[abbr] ?? {};
    // first writer wins per field (parts-a holds the authoritative abbreviation table)
    for (const [k, v] of Object.entries(info)) if (v != null && cur[k] == null) cur[k] = v;
    types[abbr] = cur;
  };

  for (const path of partFiles) {
    const d = ctx.readJson(path);
    if (!isObj(d)) continue;
    const letter = path.slice(-1);
    arr(d.rows).forEach((r, i) => {
      if (typeof r.partNo !== 'string' || typeof r.board !== 'string') return;
      const out: J = { id: `${letter}${i}`, bk: boardKey(r.board as string), file: path };
      for (const [k, v] of Object.entries(r)) if (!DROP.has(k)) out[k] = v;
      rows.push(out);
    });
    for (const a of arr(d.abbreviations)) {
      addType(str(a.abbr), {
        meaning: str(a.meaning), explain: str(a.explain), kind: str(a.explainKind) ?? 'general',
        confidence: str(a.explainConfidence), src: a.src, inTable: true,
      });
    }
    for (const a of arr(d.typesNotInAbbreviationTable)) {
      addType(str(a.abbr), { explain: str(a.explain), kind: str(a.kind) ?? 'general', confidence: str(a.confidence), inTable: false, note: str(a.note) });
    }
    for (const t of arr(d.types)) {
      addType(str(t.type), { meaning: str(t.meaning), explain: str(t.plain), kind: str(t.plainKind) ?? 'general', confidence: str(t.confidence) });
    }
    for (const m of arr(d.markLegend)) legend.push(m);
    for (const n of arr(d.pageNotes)) {
      if (n.pdfPage === 62 && (n.role === 'warning' || n.role === 'note')) notes.push(n);
    }
    if (isObj(d.chipResistors) || isObj(d.carbonResistors)) {
      resistors = { chip: d.chipResistors, carbon: d.carbonResistors, crossRefs: d.crossRefs };
    }
  }
  // types used by rows but never explained anywhere
  for (const r of rows) {
    const t = str(r.type);
    if (t && !types[t]) types[t] = {};
  }

  // mechanical list (task T20) — optional
  let mechanical: J | undefined;
  const mechPaths = [...ctx.files.keys()].filter((p) => /^manual\/mechanical/.test(p)).sort();
  if (mechPaths.length) {
    const mrows: J[] = [];
    const figures: J[] = [];
    const where: Record<string, J[]> = {};
    for (const p of mechPaths) {
      const d = ctx.readJson(p);
      if (!isObj(d)) continue;
      arr(d.rows).forEach((r, i) => mrows.push({ ...r, id: str(r.id) ?? `${p}#${i}`, file: p }));
      for (const f of arr(d.figures)) figures.push({ id: f.id, title: f.title, pdfPage: f.pdfPage, bbox: f.bbox, description: f.description, marketsParsed: f.marketsParsed, finishCodes: f.finishCodes });
      for (const b of arr(d.balloons)) {
        const src = isObj(b.src) ? b.src : undefined;
        for (const id of Array.isArray(b.rowIds) ? b.rowIds : []) {
          if (typeof id !== 'string') continue;
          (where[id] ??= []).push({ figure: b.figure, at: b.at, pdfPage: src?.pdfPage, bbox: src?.bbox });
        }
      }
    }
    mechanical = { files: mechPaths, rows: mrows, figures, where };
  }

  ctx.writeJson('derived/parts-catalogue', {
    _doc: 'Built by site/scripts/data/parts.ts from data/manual/parts-*.json (+ manual/mechanical*.json). rows: every electrical parts-list row with all its fields plus id (file letter + index), bk (board key) and file. types: type-code dictionary (manual meaning from the pdf-62 abbreviation table with its src box, plain explanation with kind/confidence). legend: the *, warning-triangle and # mark legends. notes: the pdf-62 warning and notes. resistors: chip and carbon resistor lookup tables (parts-d). mechanical: rows, figures and balloon positions keyed by row id.',
    files: partFiles,
    rows,
    types,
    legend,
    notes,
    resistors,
    mechanical,
  });
}
