// After `vite build`:
//  - dist/404.html = index.html (GitHub Pages and most static hosts serve it for unknown paths)
//  - public/_redirects is copied by Vite already (Netlify / Cloudflare Pages SPA fallback)
//  - dist/sw.js from scripts/sw.template.js, with the precache list and versioned cache names
//  - dist/offline-manifest.json: what "Download everything for offline use" fetches, with sizes
//
//  - em dash guard: no .html, .js, .json, .css or .webmanifest file in the build may contain U+2014
//
//   node scripts/postbuild.ts                      (dist/)
//   node scripts/postbuild.ts --outDir .tmp-build  (a private build folder)
//
// Em dash guard. The app uses no em dashes. Every text file in the build output is scanned and any hit prints
// file, line and context and fails the script (exit 1).
//   EMDASH_WARN_ONLY=1   print the hits as warnings and exit 0. Needed while the site/src sweep is still in
//                        progress; remove it from the build command once the sweep is done.
// Allowed, reported but never failing:
//   - third-party vendor chunks (openseadragon, three, react, react-dom, router, lucide, zustand, minisearch):
//     their own code may contain the character;
//   - data/ocr/**: raw machine reading of the scanned manual pages, not text we wrote
//     (EMDASH_INCLUDE_OCR=1 scans it too).
import { copyFileSync, existsSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join, relative, resolve, sep } from 'node:path';

const root = new URL('../', import.meta.url).pathname;
const argv = process.argv.slice(2);
const oi = argv.indexOf('--outDir');
const dist = resolve(root, oi >= 0 && argv[oi + 1] ? argv[oi + 1]! : 'dist');
if (!existsSync(join(dist, 'index.html'))) {
  console.error(`postbuild: ${dist}/index.html not found`);
  process.exit(1);
}
copyFileSync(join(dist, 'index.html'), join(dist, '404.html'));

/** Every file under dir, as posix paths relative to dist. */
function walk(dir: string, out: string[] = []): string[] {
  if (!existsSync(dir)) return out;
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    const p = join(dir, e.name);
    if (e.isDirectory()) walk(p, out);
    else out.push(relative(dist, p).split(sep).join('/'));
  }
  return out;
}
const bytes = (files: string[]) => files.reduce((n, f) => n + statSync(join(dist, f)).size, 0);
const mb = (b: number) => `${(b / 1048576).toFixed(1)} MB`;
const hash = (h: ReturnType<typeof createHash>) => h.digest('hex').slice(0, 10);

// ---- shell: index.html + assets + manifest + icons
const shell = [
  'index.html',
  'manifest.webmanifest',
  'offline-manifest.json',
  ...walk(join(dist, 'icons')),
  ...walk(join(dist, 'assets')),
].filter((f) => f === 'offline-manifest.json' || existsSync(join(dist, f)));
const shellHash = createHash('sha1');
for (const f of shell) if (f !== 'offline-manifest.json') shellHash.update(f).update(readFileSync(join(dist, f)));

// ---- data
const data = walk(join(dist, 'data')).sort();
const dataHash = createHash('sha1');
for (const f of data) dataHash.update(f).update(readFileSync(join(dist, f)));

// ---- page tiles: per page, the tile grid per level (expanded in the browser) + dzi, thumb, mid
interface OfflinePage { pdf: number; bytes: number; files: string[]; levels: [number, number, number][]; extra?: string[] }
const pagesDir = join(dist, 'pages');
const pages: OfflinePage[] = [];
const tilesHash = createHash('sha1');
const common = ['pages/manifest.json'].filter((f) => existsSync(join(dist, f)));
for (const f of common) tilesHash.update(readFileSync(join(dist, f)));
if (existsSync(pagesDir)) {
  for (const e of readdirSync(pagesDir)) {
    const m = /^p-(\d+)_files$/.exec(e);
    if (!m) continue;
    const id = `p-${m[1]}`;
    const pdf = Number(m[1]);
    const levels: [number, number, number][] = [];
    const extra: string[] = [];
    let n = 0;
    for (const lv of readdirSync(join(pagesDir, e))) {
      const tiles = readdirSync(join(pagesDir, e, lv)).filter((t) => /^\d+_\d+\.webp$/.test(t));
      let cols = 0;
      let rows = 0;
      for (const t of tiles) {
        const [c, r] = t.replace('.webp', '').split('_').map(Number) as [number, number];
        cols = Math.max(cols, c + 1);
        rows = Math.max(rows, r + 1);
      }
      if (cols * rows === tiles.length) levels.push([Number(lv), cols, rows]);
      else extra.push(...tiles.map((t) => `pages/${e}/${lv}/${t}`)); // irregular grid: list explicitly
      n += tiles.length;
    }
    levels.sort((a, b) => a[0] - b[0]);
    const files = [`pages/${id}.dzi`, `pages/thumb/${id}.webp`, `pages/mid/${id}.webp`].filter((f) => existsSync(join(dist, f)));
    const all = [...files, ...walk(join(pagesDir, e))];
    const b = bytes(all);
    tilesHash.update(`${id}:${n}:${b}`);
    pages.push({ pdf, bytes: b, files, levels, ...(extra.length ? { extra } : {}) });
  }
}
pages.sort((a, b) => a.pdf - b.pdf);

const caches = {
  shell: `dsp-a1-shell-${hash(shellHash)}`,
  data: `dsp-a1-data-${hash(dataHash)}`,
  tiles: `dsp-a1-tiles-${hash(tilesHash)}`,
};
const shellBytes = bytes(shell.filter((f) => f !== 'offline-manifest.json'));
const dataBytes = bytes(data);
const pagesBytes = pages.reduce((n, p) => n + p.bytes, 0) + bytes(common);

const offline = {
  version: hash(createHash('sha1').update(Object.values(caches).join())),
  built: new Date().toISOString(),
  caches,
  shell: { files: shell.length, bytes: shellBytes },
  data: { files: data, bytes: dataBytes },
  pages: { common, bytes: pagesBytes, list: pages },
};
writeFileSync(join(dist, 'offline-manifest.json'), JSON.stringify(offline));

const template = readFileSync(join(root, 'scripts', 'sw.template.js'), 'utf8');
const swConfig = {
  version: offline.version,
  caches,
  shell,
  shellSet: shell,
  data,
  // small scan files every index page uses: warmed into the tiles cache on install (best effort)
  warmTiles: [...common, ...walk(join(dist, 'pages', 'thumb'))],
};
if (!template.includes('const CONFIG = __SW_CONFIG__;')) throw new Error('postbuild: sw.template.js lost its CONFIG line');
writeFileSync(join(dist, 'sw.js'), template.replace('const CONFIG = __SW_CONFIG__;', `const CONFIG = ${JSON.stringify(swConfig)};`));

console.log(
  `postbuild: 404.html, sw.js (${caches.shell}), offline-manifest.json written · app ${mb(shellBytes)} · data ${mb(dataBytes)} (${data.length} files) · page scans ${mb(pagesBytes)} (${pages.length} pages)`,
);
if (!existsSync(join(dist, 'pages', 'manifest.json'))) console.warn('postbuild: pages/manifest.json missing, run `bun run pages` before building.');
if (!existsSync(join(dist, 'data', 'index.json'))) console.warn('postbuild: data/index.json missing, run `bun run data` before building.');

// ---- em dash guard
const EM_DASH = '\u2014';
const warnOnly = process.env.EMDASH_WARN_ONLY === '1';
const includeOcr = process.env.EMDASH_INCLUDE_OCR === '1';
const VENDOR = /^assets\/(openseadragon|three|react|react-dom|react-router|router|vendor|lucide|createLucideIcon|zustand|minisearch)[-._]/i;
const TEXT_FILE = /\.(html|js|json|css|webmanifest)$/i;
let ownHits = 0;
let ownFiles = 0;
let vendorHits = 0;
let ocrHits = 0;
const vendorFiles: string[] = [];
for (const f of walk(dist).sort()) {
  if (!TEXT_FILE.test(f)) continue;
  const text = readFileSync(join(dist, f), 'utf8');
  let at = text.indexOf(EM_DASH);
  if (at < 0) continue;
  const lines = text.split('\n');
  const hits: string[] = [];
  let n = 0;
  for (let ln = 0; ln < lines.length; ln++) {
    const line = lines[ln]!;
    let i = line.indexOf(EM_DASH);
    while (i >= 0) {
      n++;
      if (hits.length < 5) hits.push(`line ${ln + 1}: ...${line.slice(Math.max(0, i - 40), i)}[${EM_DASH}]${line.slice(i + 1, i + 41)}...`);
      i = line.indexOf(EM_DASH, i + 1);
    }
  }
  if (VENDOR.test(f)) {
    vendorHits += n;
    vendorFiles.push(`${f} (${n})`);
    continue;
  }
  if (!includeOcr && f.startsWith('data/ocr/')) {
    ocrHits += n;
    continue;
  }
  ownHits += n;
  ownFiles++;
  console.log(`${warnOnly ? 'postbuild: warning:' : 'postbuild: ERROR:'} em dash in ${f}: ${n} occurrence${n === 1 ? '' : 's'}`);
  for (const h of hits) console.log(`    ${h.replace(/\s+/g, ' ')}`);
  if (n > hits.length) console.log(`    ... ${n - hits.length} more`);
}
if (vendorHits) console.log(`postbuild: em dashes inside vendor chunks (allowed): ${vendorFiles.join(', ')}`);
if (ocrHits) console.log(`postbuild: em dashes in data/ocr/** (raw scan text, allowed): ${ocrHits}`);
console.log(`postbuild: em dash check: ${ownHits} in our own files (${ownFiles} files)${warnOnly && ownHits ? ', EMDASH_WARN_ONLY=1 so not failing' : ''}`);
if (ownHits && !warnOnly) {
  console.error('postbuild: build output contains em dashes. Fix the text, or set EMDASH_WARN_ONLY=1 while the site/src sweep is in progress.');
  process.exit(1);
}
