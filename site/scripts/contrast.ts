// WCAG contrast check of the token pairs that carry text, in both themes.
// Parses src/styles/tokens.css; exits 1 when a text pair is < 4.5:1 or a control boundary is < 3:1.
//   node scripts/contrast.ts
import { readFileSync } from 'node:fs';

const css = readFileSync(new URL('../src/styles/tokens.css', import.meta.url), 'utf8');
function block(sel: string): Record<string, string> {
  const i = css.indexOf(sel);
  const body = css.slice(css.indexOf('{', i) + 1, css.indexOf('}', i));
  const out: Record<string, string> = {};
  for (const m of body.matchAll(/--([\w-]+):\s*(#[0-9a-fA-F]{6})\b/g)) out[m[1]!] = m[2]!;
  return out;
}
const lum = (hex: string) => {
  const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  return 0.2126 * c[0]! + 0.7152 * c[1]! + 0.0722 * c[2]!;
};
const ratio = (a: string, b: string) => {
  const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p);
  return (x! + 0.05) / (y! + 0.05);
};

const grounds = ['bg', 'surface', 'surface-2'];
const TEXT: [string, string[]][] = [
  ['text', grounds], ['text-2', grounds], ['text-3', grounds], ['text-4', grounds], ['nav-text', grounds],
  ['accent', [...grounds, 'accent-surface']], ['signal', [...grounds, 'signal-surface']], ['danger', grounds], ['ok', grounds],
  ['warn-text', ['warn-surface']], ['text', ['accent-surface', 'signal-surface', 'warn-surface']],
];
const PAIRS_FILL: [string, string][] = [['accent-ink', 'accent-fill']];
const CONTROL: [string, string[]][] = [['control-line', grounds]];

let fail = 0;
for (const [name, sel] of [['dark', ":root,\n:root[data-theme='dark']"], ['light', ":root[data-theme='light']"], ['amber (high contrast)', ":root[data-hc='amber']"]] as const) {
  const t = block(sel);
  const rows: string[] = [];
  const check = (fg: string, bg: string, min: number) => {
    if (!t[fg] || !t[bg]) return;
    const r = ratio(t[fg]!, t[bg]!);
    const ok = r >= min;
    if (!ok) fail++;
    rows.push(`${ok ? ' ' : '✗'} ${fg.padEnd(13)} on ${bg.padEnd(15)} ${r.toFixed(2).padStart(5)}:1${ok ? '' : `  (needs ${min})`}`);
  };
  for (const [fg, bgs] of TEXT) for (const bg of bgs) check(fg, bg, 4.5);
  for (const [fg, bg] of PAIRS_FILL) check(fg, bg, 4.5);
  for (const [fg, bgs] of CONTROL) for (const bg of bgs) check(fg, bg, 3);
  console.log(`\n${name}\n${rows.join('\n')}`);
}
console.log(fail ? `\n${fail} pair(s) below the minimum` : '\nall pairs pass');
process.exit(fail ? 1 : 0);
