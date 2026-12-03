// Transformer for the `schematics` feature (runs inside `npm run data`).
// Writes data/derived/schematics.json: a compact index of every transcribed schematic sheet (summary, block
// list, connectors with their pin signals, net names, drawn refs) so /schematics and cross-sheet signal
// following do not need to download every sheet. Also adds a search document per off-board signal.
import { buildSheet, summarize, type SheetSummary } from '../../src/features/schematics/model.ts';
import type { SearchDoc } from '../../src/lib/types.ts';

interface Ctx {
  files: Map<string, unknown>;
  writeJson: (path: string, data: unknown) => void;
  addSearchDocs: (docs: SearchDoc[]) => void;
}

export default function schematics(ctx: Ctx) {
  const sheets: SheetSummary[] = [];
  const docs: SearchDoc[] = [];
  for (const [path, data] of ctx.files) {
    const m = /^manual\/schematic-p(\d+)$/.exec(path);
    if (!m) continue;
    const model = buildSheet(data, Number(m[1]));
    sheets.push(summarize(model));
    for (const n of model.nets) {
      if (!n.exits.length || n.name.length < 2) continue;
      const dest = [...new Set(n.exits.map((e) => e.conn.toBoard).filter(Boolean))].join(', ');
      docs.push({
        id: `net:${model.pdfPage}:${n.name}`,
        type: 'other',
        title: `Signal ${n.name}`,
        subtitle: `${model.short} sheet · ${n.hits.length} place${n.hits.length === 1 ? '' : 's'}${dest ? ` · to ${dest}` : ''}`,
        text: n.meaning,
        keywords: `net signal ${n.name} ${n.exits.map((e) => e.ref).join(' ')}`,
        url: `/schematics/${model.pdfPage}?net=${encodeURIComponent(n.name)}`,
      });
    }
  }
  sheets.sort((a, b) => a.pdfPage - b.pdfPage);
  ctx.writeJson('derived/schematics', {
    _doc: 'Compact index of the transcribed schematic sheets, built by site/scripts/data/schematics.ts from data/manual/schematic-pNN.json.',
    sheets,
  });
  ctx.addSearchDocs(docs);
}
