// bun run validate [-- --strict]
// Reports shape problems per data file. Missing files are expected while extraction runs and are only
// listed; invalid JSON or problems fail only with --strict.
//
// Em dash guard: the app uses no em dashes (U+2014). After the shape checks, every string in
// public/data/**/*.json (the copy of data/ plus the generated indexes that `bun run data` writes) is
// scanned. Any hit prints the file, JSON path and context and the script exits 1.
//   EMDASH_WARN_ONLY=1 bun scripts/validate.ts   print the hits as warnings and exit 0 (use while a sweep is in progress)
//   EMDASH_INCLUDE_OCR=1                         also scan public/data/ocr/**
// public/data/ocr/** is exempt by default: it is the raw machine reading of the scanned manual pages
// (it contains what the OCR engine saw, including misread dashes), not text we wrote.
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { dirname, join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { detectShape, validateFile } from './lib/rules.ts';

const here = dirname(fileURLToPath(import.meta.url));
const DATA = join(here, '..', '..', 'data');
const strict = process.argv.includes('--strict');

const EXPECTED = [
  'manual/overview', 'manual/rear-panels', 'manual/specs', 'manual/set-menu', 'manual/dsp-programs', 'manual/internal-view',
  'manual/disassembly', 'manual/adjustments', 'manual/diag', 'manual/display', 'manual/semiconductors', 'manual/block-diagram',
  'manual/mechanical', 'manual/remote', ...[54, 55, 56, 57, 58, 59, 60, 61].map((n) => `manual/schematic-p${n}`),
  'research/unit', 'research/semiconductors', 'research/refurbishment',
];

function walk(dir: string): string[] {
  if (!existsSync(dir)) return [];
  return readdirSync(dir, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(join(dir, e.name)) : e.name.endsWith('.json') ? [join(dir, e.name)] : []));
}

let bad = 0;
let warn = 0;
const present = new Set<string>();
for (const f of walk(DATA).sort()) {
  const path = relative(DATA, f).replace(/\\/g, '/').replace(/\.json$/, '');
  present.add(path);
  let d: unknown;
  try {
    d = JSON.parse(readFileSync(f, 'utf8'));
  } catch (e) {
    bad++;
    console.log(`✗ ${path}: invalid JSON: ${(e as Error).message.slice(0, 100)}`);
    continue;
  }
  const shape = detectShape(path, d);
  const { problems, counts } = validateFile(path, d, shape);
  const c = Object.entries(counts).map(([k, v]) => `${k} ${v}`).join(', ');
  if (problems.length) {
    warn++;
    console.log(`△ ${path} [${shape}] ${c}`);
    for (const p of problems.slice(0, 12)) console.log(`    - ${p}`);
    if (problems.length > 12) console.log(`    … ${problems.length - 12} more`);
  } else console.log(`✓ ${path} [${shape}] ${c}`);
}
const missing = EXPECTED.filter((p) => !present.has(p));
if (missing.length) console.log(`\nnot extracted yet (fine while extraction runs): ${missing.join(', ')}`);
// ---- em dash guard over public/data
const EM_DASH = '\u2014';
const PUBLIC_DATA = join(here, '..', 'public', 'data');
const warnOnly = process.env.EMDASH_WARN_ONLY === '1';
const includeOcr = process.env.EMDASH_INCLUDE_OCR === '1';
const isExempt = (rel: string) => !includeOcr && rel.startsWith('ocr/');

function* strings(v: unknown, path = ''): Generator<[string, string]> {
  if (typeof v === 'string') yield [path, v];
  else if (Array.isArray(v)) for (let i = 0; i < v.length; i++) yield* strings(v[i], `${path}[${i}]`);
  else if (v && typeof v === 'object') for (const [k, x] of Object.entries(v)) {
    if (k.includes(EM_DASH)) yield [`${path}/${k} (key)`, k];
    yield* strings(x, `${path}/${k}`);
  }
}

let dashHits = 0;
let dashFiles = 0;
let exemptHits = 0;
if (!existsSync(PUBLIC_DATA)) {
  console.log('\nem dash check skipped: public/data not built (run `bun run data`)');
} else {
  for (const f of walk(PUBLIC_DATA).sort()) {
    const rel = relative(PUBLIC_DATA, f).replace(/\\/g, '/');
    let d: unknown;
    try {
      d = JSON.parse(readFileSync(f, 'utf8'));
    } catch {
      continue; // reported above when it is a data file; generated files are checked by the build
    }
    const hits: string[] = [];
    let n = 0;
    for (const [jp, str] of strings(d)) {
      if (!str.includes(EM_DASH)) continue;
      let at = str.indexOf(EM_DASH);
      while (at >= 0) {
        n++;
        if (hits.length < 5) hits.push(`${jp}: ...${str.slice(Math.max(0, at - 40), at)}[${EM_DASH}]${str.slice(at + 1, at + 41)}...`);
        at = str.indexOf(EM_DASH, at + 1);
      }
    }
    if (!n) continue;
    if (isExempt(rel)) {
      exemptHits += n;
      continue;
    }
    dashHits += n;
    dashFiles++;
    console.log(`${warnOnly ? '△' : '✗'} em dash in public/data/${rel}: ${n} occurrence${n === 1 ? '' : 's'}`);
    for (const h of hits) console.log(`    ${h.replace(/\s+/g, ' ')}`);
    if (n > hits.length) console.log(`    ... ${n - hits.length} more`);
  }
}

console.log(`\n${present.size} files · ${warn} with notes · ${bad} invalid · ${dashHits} em dashes in public/data (${dashFiles} files)${exemptHits ? ` · ${exemptHits} more in ocr/ (raw scan text, exempt)` : ''}`);
if (dashHits && warnOnly) console.log('EMDASH_WARN_ONLY=1: em dashes reported as warnings only');
if ((strict && (bad || warn)) || (dashHits && !warnOnly)) process.exit(1);
