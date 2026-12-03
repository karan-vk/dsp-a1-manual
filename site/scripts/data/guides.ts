// Transformer for the `guides` feature (runs inside `npm run data`): one search document per repair guide
// (synth/journeys.json), so the command palette can open /guides/<id>.
interface SearchDoc { id: string; type: string; title: string; subtitle?: string; text?: string; keywords?: string; url: string }
interface Ctx { readJson: (path: string) => unknown; addSearchDocs: (docs: SearchDoc[]) => void }

type J = Record<string, unknown>;
const isObj = (v: unknown): v is J => typeof v === 'object' && v !== null && !Array.isArray(v);
const str = (v: unknown) => (typeof v === 'string' && v.trim() !== '' ? v : undefined);

export default function guidesTransformer(ctx: Ctx) {
  const d = ctx.readJson('synth/journeys');
  if (!isObj(d) || !Array.isArray(d.journeys)) return;
  const docs: SearchDoc[] = [];
  for (const j of d.journeys) {
    if (!isObj(j) || !str(j.id) || !str(j.title)) continue;
    const sum = isObj(j.summary) ? j.summary : {};
    const boards = Array.isArray(sum.boards) ? sum.boards.filter((b): b is string => typeof b === 'string') : [];
    const parts = Array.isArray(j.parts) ? j.parts.filter(isObj).map((p) => `${str(p.ref) ?? ''} ${str(p.partNo) ?? ''}`).join(' ') : '';
    docs.push({
      id: `guide:${j.id as string}`,
      type: 'procedure',
      title: j.title as string,
      subtitle: `Repair guide · ${[str(sum.skill), boards.join(', ')].filter(Boolean).join(' · ')}`,
      text: str(sum.plain),
      keywords: `repair guide fix how to ${boards.join(' ')} ${parts}`.trim(),
      url: `/guides/${encodeURIComponent(j.id as string)}`,
    });
  }
  ctx.addSearchDocs(docs);
}
