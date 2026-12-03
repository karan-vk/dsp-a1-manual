// Writes the PWA icons into public/icons/ (run once; outputs are committed): node scripts/build-icons.ts
// The mark is the favicon's 5×7-dot motif: amber dots on the bench graphite.
import sharp from 'sharp';
import { mkdirSync, writeFileSync } from 'node:fs';

const out = new URL('../public/icons/', import.meta.url).pathname;
mkdirSync(out, { recursive: true });

/** pad = fraction of the canvas kept clear around the mark (maskable icons need ~20 %). */
function svg(pad: number, round: boolean) {
  const s = 512;
  const inner = s * (1 - 2 * pad);
  const o = s * pad;
  const step = inner / 4;
  const r = step * 0.42;
  // a stylised "A" in a 3×3 grid of dots (same as the favicon)
  const dots = [[1, 1], [2, 1], [3, 1], [1, 2], [1, 3], [2, 3], [3, 3]];
  const c = dots.map(([x, y]) => `<circle cx="${o + x! * step}" cy="${o + y! * step}" r="${r}" fill="#FFB224"/>`).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${s} ${s}"><rect width="${s}" height="${s}" ${round ? 'rx="96"' : ''} fill="#0D0F11"/>${c}</svg>`;
}

const plain = svg(0.12, true);
const mask = svg(0.22, false);
writeFileSync(out + 'icon.svg', plain);
await sharp(Buffer.from(plain)).resize(192).png().toFile(out + 'icon-192.png');
await sharp(Buffer.from(plain)).resize(512).png().toFile(out + 'icon-512.png');
await sharp(Buffer.from(mask)).resize(512).png().toFile(out + 'maskable-512.png');
await sharp(Buffer.from(svg(0.14, false))).resize(180).png().toFile(out + 'apple-touch-icon.png');
console.log('icons written to public/icons/');
