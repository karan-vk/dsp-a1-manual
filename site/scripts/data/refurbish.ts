// Transformer for the `refurbish` feature (runs inside `npm run data`).
// Adds search documents so the command palette finds the refurbishment plan, its tiers, the capacitor
// counts per board and the "not worth doing" list. Nothing is invented: titles and text come from
// data/research/refurbishment.json.
type J = Record<string, unknown>;
interface Doc { id: string; type: string; title: string; subtitle?: string; text?: string; url: string; keywords?: string }
interface Ctx {
  readJson: (path: string) => unknown;
  addSearchDocs: (docs: Doc[]) => void;
}

const isObj = (v: unknown): v is J => typeof v === 'object' && v !== null && !Array.isArray(v);
const arr = (v: unknown): J[] => (Array.isArray(v) ? v.filter(isObj) : []);
const str = (v: unknown) => (typeof v === 'string' && v.trim() !== '' ? v.trim() : undefined);

export default function refurbishTransformer(ctx: Ctx) {
  const d = ctx.readJson('research/refurbishment');
  if (!isObj(d)) return;
  const docs: Doc[] = [];
  const base = '/refurbish';

  docs.push({
    id: 'refurbish:plan',
    type: 'procedure',
    title: 'Refurbish: a cost-effective plan for a 28-year-old DSP-A1',
    subtitle: 'Three tiers, shopping list, capacitors per board',
    text: 'Essential, recommended and full refurbishment with sourced prices, tools, time, skill and risk.',
    url: base,
    keywords: 'refurbish recap restore service old capacitors cost cheap budget',
  });

  for (const t of arr(d.tiers)) {
    const id = str(t.id);
    const name = str(t.name);
    if (!id || !name) continue;
    docs.push({
      id: `refurbish:tier:${id}`,
      type: 'procedure',
      title: `Refurbish tier: ${name}`,
      subtitle: 'Refurbish plan',
      text: [str(t.goal), ...(Array.isArray(t.work) ? (t.work as unknown[]).map(str) : [])].filter(Boolean).join(' '),
      url: `${base}#plans`,
      keywords: 'refurbish tier plan cost hours skill risk',
    });
  }

  const census = isObj(d.bomCensus) ? d.bomCensus : undefined;
  for (const b of arr(census?.byBoard)) {
    const board = str(b.board);
    if (!board) continue;
    const refs = arr(b.byValue).flatMap((g) => (Array.isArray(g.refs) ? (g.refs as unknown[]).map(str).filter(Boolean) : []));
    docs.push({
      id: `refurbish:caps:${board}`,
      type: 'procedure',
      title: `Electrolytic capacitors on ${board} (${String(b.total)})`,
      subtitle: 'Refurbish: capacitors by board',
      text: `Counted from the parts list: ${arr(b.byValue).map((g) => `${String(g.count)} × ${String(g.value)} ${String(g.rating)}`).join(', ')}`,
      url: `${base}#capacitors`,
      keywords: `${refs.join(' ')} electrolytic capacitor recap`,
    });
  }

  arr(d.notWorthDoing).forEach((n, i) => {
    const item = str(n.item);
    if (!item) return;
    docs.push({ id: `refurbish:skip:${i}`, type: 'procedure', title: `Not worth doing: ${item}`, subtitle: 'Refurbish', text: str(n.why), url: `${base}#not-worth` });
  });

  ctx.addSearchDocs(docs);
}
