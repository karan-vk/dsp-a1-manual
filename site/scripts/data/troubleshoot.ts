// Transformer for the `troubleshoot` feature (runs inside `npm run data`): one search document per wizard
// entry point (synth/troubleshooting.json + synth/symptoms.json), so "it won't turn on" etc. open the wizard.
interface SearchDoc { id: string; type: string; title: string; subtitle?: string; text?: string; keywords?: string; url: string }
interface Ctx { readJson: (path: string) => unknown; addSearchDocs: (docs: SearchDoc[]) => void }

type J = Record<string, unknown>;
const isObj = (v: unknown): v is J => typeof v === 'object' && v !== null && !Array.isArray(v);
const str = (v: unknown) => (typeof v === 'string' && v.trim() !== '' ? v : undefined);
const arr = (v: unknown): J[] => (Array.isArray(v) ? v.filter(isObj) : []);

export default function troubleshootTransformer(ctx: Ctx) {
  const t = ctx.readJson('synth/troubleshooting');
  const s = ctx.readJson('synth/symptoms');
  if (!isObj(t)) return;
  const symByEntry = new Map<string, string>();
  if (isObj(s)) for (const x of [...arr(s.existing), ...arr(s.new)]) if (str(x.entryPoint) && str(x.id) && !symByEntry.has(x.entryPoint as string)) symByEntry.set(x.entryPoint as string, x.id as string);
  const docs: SearchDoc[] = [];
  for (const e of arr(t.entryPoints)) {
    const id = str(e.id);
    const label = str(e.label);
    if (!id || !label) continue;
    const sym = symByEntry.get(id);
    docs.push({
      id: `wizard:${id}`,
      type: 'symptom',
      title: label,
      subtitle: 'Diagnosis wizard · simple questions',
      keywords: `troubleshoot diagnose wizard ${str(e.display) ?? ''} ${str(e.group) ?? ''}`.trim(),
      url: `/troubleshoot?${sym ? `symptom=${encodeURIComponent(sym)}` : `node=${encodeURIComponent(str(e.node) ?? '')}`}`,
    });
  }
  ctx.addSearchDocs(docs);
}
