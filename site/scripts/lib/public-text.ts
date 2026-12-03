// Removes internal build paths (data/manual/…json, work/…, data/notes/…md, helper scripts) from the text
// the app shows. The source files under ../data keep them for the extraction agents; only the copies
// written to public/data are rewritten. Keys starting with "_" (documentation) are left alone because
// the app never renders them.

const LABELS: Record<string, string> = {
  adjustments: 'adjustment table',
  'block-diagram': 'block diagram transcription',
  diag: 'DIAG data',
  disassembly: 'disassembly data',
  display: 'display data',
  'dsp-programs': 'DSP program table',
  'internal-view': 'internal-view data',
  mechanical: 'mechanical parts list',
  overview: 'front-matter data',
  'rear-panels': 'rear-panel data',
  semiconductors: 'semiconductor data',
  'set-menu': 'SET MENU data',
  specs: 'specification data',
  unit: 'owner-report research',
  'video-bughunter': 'repair-video summary',
  refurbishment: 'refurbishment research',
  journeys: 'repair guides',
  troubleshooting: 'diagnosis wizard data',
  glossary: 'glossary',
  'how-it-works': 'explainer text',
};

function label(name: string): string {
  const n = name.replace(/\*$/, '');
  if (LABELS[n]) return LABELS[n];
  let m = /^schematic-p(\d+)$/.exec(n);
  if (m) return `schematic transcription (pdf p.${m[1]})`;
  m = /^pcb-[a-z]$/.exec(n);
  if (m) return 'board-drawing data';
  if (/^parts(-[a-d*])?$/.test(n)) return 'parts list';
  if (/^ics(-[ab])?$/.test(n)) return 'IC data';
  return `${n.replace(/-/g, ' ')} data`;
}

/** Keys whose values are local paths only: dropped from the public copy. */
const DROP_KEYS = new Set(['localCopy', '_localCopy', 'inputsUsed']);

export function publicText(s: string): string {
  if (!/(data\/|work\/|\.json\b|\.md\b|\.py\b)/.test(s)) return s;
  let t = s
    // "(see data/notes/T05.md)", "(local copy work/…/x.pdf, page 1)", "(see doubts in data/notes/T13.md)"
    .replace(/\s*\((?:[^()]*?\b)?(?:local copy:?\s*)?work\/[^()]*\)/g, '')
    .replace(/\s*\((?:see\s+(?:doubts in\s+)?)?data\/notes\/[^()]*\)/g, '')
    .replace(/,?\s*(?:see\s+(?:doubts in\s+)?)?data\/notes\/[\w.-]+\.md/g, ' (extraction notes)')
    .replace(/(?:local copy\s+)?work\/[^\s,;)]+/g, 'a local copy')
    // "data/manual/parts-a.json … parts-d.json" → "the parts lists"
    .replace(/data\/manual\/parts-a\.json\s*(?:…|\.\.\.)\s*parts-d\.json/g, 'the parts lists')
    .replace(/data\/manual\/parts-\*\.json/g, 'the parts lists')
    .replace(/(?:data\/(?:manual|research|synth|locator|derived)\/)?([\w*-]+)\.json/g, (_m, n: string) => `the ${label(n)}`)
    .replace(/\(extractions in data\/manual\)/g, '')
    .replace(/\bdata\/(?:manual|research|synth|locator)\/?/g, 'the extracted data')
    .replace(/\b[\w-]+\.py\b/g, 'an overlay check')
    .replace(/\bthe the\b/g, 'the')
    .replace(/\s{2,}/g, ' ')
    .replace(/\s+([,.;)])/g, '$1');
  return t;
}

export function publicCopy<T>(v: T, key?: string): T {
  if (typeof v === 'string') {
    if (key && key.startsWith('_')) return v;
    // A path stored as a link target is not a link: drop it rather than render a broken anchor.
    if (key === 'url' && !/^(https?:|mailto:|#|\/)/.test(v)) return undefined as T;
    return publicText(v) as T;
  }
  if (Array.isArray(v)) return v.map((x) => publicCopy(x, key)) as T;
  if (v && typeof v === 'object') {
    const out: Record<string, unknown> = {};
    for (const [k, x] of Object.entries(v as Record<string, unknown>)) {
      if (DROP_KEYS.has(k)) continue;
      const y = publicCopy(x, k);
      if (y !== undefined) out[k] = y;
    }
    return out as T;
  }
  return v;
}
