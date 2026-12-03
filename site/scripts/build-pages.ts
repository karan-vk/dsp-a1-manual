// bun run pages [-- --force] [-- --only 61,48]
// Builds Deep Zoom pyramids (512 px WebP-lossless tiles), thumbnails, mid-size images and manifest.json
// from work/pages/full/p-NN.png into site/public/pages/. Incremental: skips pages already built.
//
// Tile format was chosen by measurement (see README): on the 1-bit scans, lossless WebP is ~27% smaller
// than PNG on every page type (schematic p61: 6.3 MB PNG vs 4.6 MB WebP-LL; PCB p48: 1.8 vs 1.3 MB) and
// lossy WebP q85 is *larger* (ringing on hard edges) as well as blurrier. So: lossless WebP.
import { existsSync, mkdirSync, readFileSync, rmSync, statSync, readdirSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';
import { FIRST_PAGE, LAST_PAGE, pad2, pageInfo, SECTIONS } from './page-map.ts';

const here = dirname(fileURLToPath(import.meta.url));
const ROOT = join(here, '..', '..');
const SRC = join(ROOT, 'work', 'pages', 'full');
const OUT = join(here, '..', 'public', 'pages');
const args = process.argv.slice(2);
const force = args.includes('--force');
const onlyIdx = args.indexOf('--only');
const only = onlyIdx >= 0 ? new Set(args[onlyIdx + 1]!.split(',').map(Number)) : null;

sharp.concurrency(0);
for (const d of ['', 'thumb', 'mid']) mkdirSync(join(OUT, d), { recursive: true });

const TILE = 512;
const THUMB_W = 400;
const MID = 1600;

function dirBytes(dir: string): number {
  let total = 0;
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    const p = join(dir, e.name);
    total += e.isDirectory() ? dirBytes(p) : statSync(p).size;
  }
  return total;
}

interface ManifestPage {
  pdfPage: number; manualPage: string | null; title: string; section: string;
  width: number; height: number; thumb: [number, number]; mid: [number, number]; bytes: number;
}

const manifestPath = join(OUT, 'manifest.json');
const previous: Record<number, ManifestPage> = {};
if (existsSync(manifestPath)) {
  try {
    for (const p of JSON.parse(readFileSync(manifestPath, 'utf8')).pages as ManifestPage[]) previous[p.pdfPage] = p;
  } catch { /* rebuild */ }
}

const pages: ManifestPage[] = [];
const t0 = Date.now();
for (let n = FIRST_PAGE; n <= LAST_PAGE; n++) {
  const id = `p-${pad2(n)}`;
  const src = join(SRC, `${id}.png`);
  if (!existsSync(src)) { console.warn(`missing ${src}`); continue; }
  const info = pageInfo(n);
  const built = existsSync(join(OUT, `${id}.dzi`)) && existsSync(join(OUT, 'thumb', `${id}.webp`)) && existsSync(join(OUT, 'mid', `${id}.webp`));
  const wanted = !only || only.has(n);
  if (!wanted || (built && previous[n] && !force)) {
    if (previous[n]) pages.push({ ...previous[n]!, ...info });
    continue;
  }
  const t = Date.now();
  const meta = await sharp(src, { limitInputPixels: false }).metadata();
  const width = meta.width!, height = meta.height!;
  rmSync(join(OUT, `${id}_files`), { recursive: true, force: true });
  await sharp(src, { limitInputPixels: false }).grayscale()
    .webp({ lossless: true, effort: 4 })
    .tile({ size: TILE, overlap: 1, layout: 'dz' })
    .toFile(join(OUT, `${id}.dz`));
  rmSync(join(OUT, `${id}_files`, 'vips-properties.xml'), { force: true });
  const th = await sharp(src, { limitInputPixels: false }).grayscale().resize({ width: THUMB_W })
    .webp({ quality: 82 }).toFile(join(OUT, 'thumb', `${id}.webp`));
  const md = await sharp(src, { limitInputPixels: false }).grayscale()
    .resize({ width: MID, height: MID, fit: 'inside' })
    .webp({ quality: 90 }).toFile(join(OUT, 'mid', `${id}.webp`));
  const bytes = dirBytes(join(OUT, `${id}_files`));
  pages.push({ ...info, width, height, thumb: [th.width, th.height], mid: [md.width, md.height], bytes });
  console.log(`${id}  ${width}×${height}  tiles ${(bytes / 1e6).toFixed(2)} MB  ${Date.now() - t} ms`);
}

pages.sort((a, b) => a.pdfPage - b.pdfPage);
const manifest = {
  generated: new Date().toISOString(),
  tileSize: TILE, overlap: 1, format: 'webp', thumbWidth: THUMB_W, midSize: MID,
  sections: SECTIONS,
  pages,
};
writeFileSync(manifestPath, JSON.stringify(manifest));
const total = dirBytes(OUT);
console.log(`\n${pages.length} pages in manifest · public/pages total ${(total / 1e6).toFixed(1)} MB · ${((Date.now() - t0) / 1000).toFixed(0)} s`);
