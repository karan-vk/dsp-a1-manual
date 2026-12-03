// Transformer for the `remote` feature (runs inside `npm run data`): search documents for the remote's keys,
// troubleshooting symptoms and the main concepts, so the command palette can jump to them.
interface SearchDoc {
  id: string;
  type: string;
  title: string;
  subtitle?: string;
  text?: string;
  keywords?: string;
  url: string;
}
interface Ctx {
  readJson: (path: string) => unknown;
  addSearchDocs: (docs: SearchDoc[]) => void;
}

type J = Record<string, unknown>;
const isObj = (v: unknown): v is J => typeof v === 'object' && v !== null && !Array.isArray(v);
const arr = (v: unknown): J[] => (Array.isArray(v) ? v.filter(isObj) : []);
const str = (v: unknown) => (typeof v === 'string' && v.trim() !== '' ? v : undefined);

export default function remoteTransformer(ctx: Ctx) {
  const d = ctx.readJson('manual/remote');
  if (!isObj(d)) return;
  const docs: SearchDoc[] = [];
  const fixed = new Map(arr(isObj(d.fixedCodes) ? d.fixedCodes.rows : []).map((r) => [r.key, r]));

  for (const k of arr(isObj(d.keyArrangement) ? d.keyArrangement.keys : [])) {
    const no = k.no;
    const name = str(k.name);
    if (typeof no !== 'number' || !name) continue;
    const f = fixed.get(no);
    const codes = isObj(f?.codes) ? [...new Set(Object.values(f.codes).filter((c): c is string => typeof c === 'string' && c !== '—' && c !== '-'))] : [];
    docs.push({
      id: `remote:key:${no}`,
      type: 'other',
      title: `Remote key ${no} · ${name}`,
      subtitle: `Remote control · ${k.underCover ? 'under the lid' : 'on the face'}${codes.length ? ` · ${codes.join(' ')}` : ''}`,
      keywords: `rav160 remote key ${str(k.legendOnRemote) ?? ''} ${codes.join(' ')}`,
      url: `/remote?key=${no}`,
    });
  }

  const sym: [string, string, string][] = [
    ['dead', 'Remote does nothing at all', 'dead remote batteries reset clock'],
    ['some-keys', 'Some remote keys do nothing', 'key matrix contacts dead keys'],
    ['learning', 'Remote will not learn, or forgets learned commands', 'learn learning capacitor backup'],
    ['amp', 'Amplifier ignores a working remote', 'infrared receiver U901 REM'],
    ['weak', 'Remote has short range', 'infrared LED weak range'],
    ['lamps', 'Remote key lamps stay dark', 'backlight lamps LZ light'],
  ];
  for (const [id, title, kw] of sym)
    docs.push({ id: `remote:fix:${id}`, type: 'symptom', title, subtitle: 'Remote control troubleshooting', keywords: `rav160 ${kw}`, url: `/remote?tab=fix&symptom=${id}` });

  docs.push(
    { id: 'remote:how', type: 'section', title: 'How the remote works: lid, banks, learning, macros', subtitle: 'Remote control', keywords: 'rav160 sw1 sw2 sw3 learn macro bank source mode', url: '/remote?tab=how' },
    { id: 'remote:circuit', type: 'section', title: 'Remote control schematic and parts', subtitle: 'Remote control', keywords: 'rav160 IC1 S-1820CF-027 infrared', url: '/remote?tab=circuit' },
    { id: 'remote:parts', type: 'section', title: 'Remote control exploded view and parts', subtitle: 'Remote control', keywords: `rav160 ${str(isObj(d.model) ? d.model.partNo : '') ?? ''}`, url: '/remote?tab=parts' },
  );
  ctx.addSearchDocs(docs);
}
