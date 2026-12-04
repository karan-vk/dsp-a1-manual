/*
 * Printed surfaces of the DSP-A1, drawn on canvases in millimetres (ctx.setTransform(kx, 0, 0, ky)).
 * Legends follow the manual's drawings: position and width measured on p.2 and p.3, letter height from the cap
 * height. No maker logo or wordmark anywhere: where the drawing has one, the space is left blank.
 */
import { glyph } from '../../../ui/flfont.ts';
import { brush, canvas, CONDENSED, orm, rng, SANS, speckle } from '../textures.ts';
import { DIM, FRONT, REAR_BOXES_PX, REAR_PX, rearPx, type Finish, type RearMarket } from './measurements.ts';

export interface FinishLook {
  panel: string;
  print: string;
  light: string;
  dark: string;
  roughness: number;
}

export const LOOKS: Record<Finish, FinishLook> = {
  black: { panel: '#2a2b2e', print: '#ecebe6', light: '#3a3b3f', dark: '#1c1d1f', roughness: 0.34 },
  titanium: { panel: '#9a978f', print: '#141414', light: '#aeaba3', dark: '#86837c', roughness: 0.3 },
  // the gold units carry a dark brown silk-screen
  gold: { panel: '#b8a06a', print: '#1a150b', light: '#c9b27c', dark: '#a28b58', roughness: 0.3 },
};

type C2D = CanvasRenderingContext2D & { letterSpacing?: string };

/**
 * Silk-screen ink spread in mm: legends drawn while it is above 0 get a thin stroke in the fill colour, as
 * printed ink does, so the thin strokes survive mipmapping at small sizes. Set by drawFront only.
 */
let inkSpread = 0;

/** Fonts the unit's canvases use, with the glyphs outside Latin (they live in other font subsets). */
const FONT_FACES = ['500', '600'].map((w) => `${w} 12px "IBM Plex Sans"`);
const FONT_TEXT = 'AZaz09 -+/.:\u03a9';

/**
 * Load the web fonts the textures use and make the browser set each one up once, in separate tasks, so the
 * first real drawing does not pay for font matching in one long task (and draws in the right face).
 */
export async function warmFonts(tick: () => Promise<void>) {
  try {
    await Promise.race([
      Promise.all(FONT_FACES.map((f) => document.fonts.load(f, FONT_TEXT))),
      new Promise((r) => setTimeout(r, 1500)),
    ]);
  } catch {
    // no FontFaceSet: the fallback faces are used
  }
  const { ctx } = canvas(64, 32);
  for (const f of [...FONT_FACES.map((x) => x.replace('"IBM Plex Sans"', SANS)), `600 12px ${CONDENSED}`, `700 12px ${CONDENSED}`, `400 12px ${SANS}`, `700 12px ${SANS}`, `800 12px ${SANS}`]) {
    await tick();
    ctx.font = f;
    ctx.fillText(FONT_TEXT, 0, 20);
    ctx.measureText(FONT_TEXT);
  }
  ctx.getImageData(0, 0, 1, 1);
  await tick();
}

/**
 * Text fitted to a measured box: cap height `cap` mm, centred on (cx, cy), squeezed to `width` mm when given.
 * Works in a mm-scaled context.
 */
export function legend(ctx: CanvasRenderingContext2D, s: string, cx: number, cy: number, cap: number, width?: number,
  weight = 500, align: CanvasTextAlign = 'center', family = SANS) {
  const size = cap / 0.7;
  ctx.save();
  ctx.font = `${weight} ${size}px ${family}`;
  ctx.textAlign = align;
  ctx.textBaseline = 'middle';
  const natural = ctx.measureText(s).width;
  const sx = width && natural > 0 ? width / natural : 1;
  ctx.translate(cx, cy + cap * 0.04);
  ctx.scale(sx, 1);
  ctx.fillText(s, 0, 0);
  if (inkSpread > 0) {
    ctx.strokeStyle = ctx.fillStyle;
    ctx.lineWidth = inkSpread;
    ctx.lineJoin = 'round';
    ctx.strokeText(s, 0, 0);
  }
  ctx.restore();
}

/** A small filled triangle pointing left or right (the PROGRAM keys and the display's input arrows). */
function tri(ctx: CanvasRenderingContext2D, cx: number, cy: number, h: number, dir: 1 | -1, fill = true) {
  const w = h * 0.86;
  ctx.beginPath();
  ctx.moveTo(cx + (dir * w) / 2, cy);
  ctx.lineTo(cx - (dir * w) / 2, cy - h / 2);
  ctx.lineTo(cx - (dir * w) / 2, cy + h / 2);
  ctx.closePath();
  if (fill) ctx.fill();
  else ctx.stroke();
}

/** A canvas whose drawing units are mm. */
function mmCanvas(wmm: number, hmm: number, pxW: number, pxH: number) {
  const { c, ctx } = canvas(pxW, pxH);
  const kx = pxW / wmm;
  const ky = pxH / hmm;
  ctx.setTransform(kx, 0, 0, ky, 0, 0);
  return { c, ctx: ctx as C2D, kx, ky, px: 1 / Math.min(kx, ky) };
}

/* ---------------- front panel ---------------- */

/** The whole front face (435 x 170 mm): colour and roughness/metalness. The holes are cut in geometry. */
export function drawFront(finish: Finish) {
  const color = drawFrontColor(finish);
  return { color, orm: makeOrm(finish, color) };
}

/** The front face colour map alone (drawFront in two steps, for time-sliced builds: then frontOrm). */
export function drawFrontColor(finish: Finish): HTMLCanvasElement {
  const look = LOOKS[finish];
  const W = DIM.W;
  const H = DIM.PANEL_H;
  const col = mmCanvas(W, H, 2048, 1024);
  const c = col.ctx;

  c.fillStyle = look.panel;
  c.fillRect(0, 0, W, H);
  c.save();
  c.setTransform(1, 0, 0, 1, 0, 0);
  brush(c, 2048, 1024, look.light, look.dark, 900, 11);
  c.restore();

  // printed hairline linking the upper controls
  c.fillStyle = look.print;
  c.globalAlpha = 0.5;
  const lw = 0.32;
  const y = FRONT.midLine;
  const d = FRONT.display;
  const t2 = FRONT.tape2;
  const sel = FRONT.selector;
  const vol = FRONT.volume;
  const seg = (x0: number, x1: number) => c.fillRect(x0, y - lw / 2, x1 - x0, lw);
  seg(0, FRONT.standby.x);
  seg(FRONT.standby.x + FRONT.standby.w, d.x);
  seg(d.x + d.w, t2.x);
  seg(t2.x + t2.w, sel.cx - sel.ring);
  seg(sel.cx + sel.ring, vol.cx - vol.scale);
  seg(vol.cx + vol.scale, W);
  c.globalAlpha = 1;

  // legends, as measured on p.2 (x range, centre y, cap height), with a little ink spread
  inkSpread = 0.12;
  const P = (s: string, x0: number, x1: number, cy: number, cap: number, weight = 500) => legend(c, s, (x0 + x1) / 2, cy, cap, x1 - x0, weight);
  P('AV AMPLIFIER', 88.4, 117.7, 15.5, 3.6);
  P('DSP-A1', 121.7, 137.2, 15.5, 3.8, 600);
  // CINEMA DSP 7ch in its box, the Dolby Digital and dts marks as plain lettering
  c.strokeStyle = look.print;
  c.lineWidth = 0.35;
  c.strokeRect(192.7, 12.8, 35.1, 6.3);
  P('CINEMA DSP', 193.8, 219.5, 15.9, 2.8, 600);
  legend(c, '7ch', 223.6, 16.6, 1.8, 6, 500);
  c.strokeRect(233.6, 13.2, 16.3, 5.6);
  legend(c, 'DOLBY', 241.75, 14.8, 1.4, 12.5, 700);
  legend(c, 'DIGITAL', 241.75, 17.2, 1.4, 13.5, 600);
  legend(c, 'dts', 260.35, 15.8, 3.6, 11.5, 800);
  P('INPUT SELECTOR', 309.0, 337.8, FRONT.knobLabelY, 2.9);
  P('VOLUME', 381.9, 396.2, FRONT.knobLabelY, 2.9);
  P('TAPE 2 MON', 275.3, 294.8, 72.4, 2.7);
  P('/EXT. DECODER', 275.8, 294.3, 75.8, 1.9);

  // escutcheon shadow round the selector
  c.strokeStyle = 'rgba(0,0,0,0.45)';
  c.lineWidth = 1.1;
  c.beginPath();
  c.arc(sel.cx, sel.cy, sel.ring + 0.4, 0, Math.PI * 2);
  c.stroke();

  // volume scale: printed ring, dots, dB figures at their measured angles
  c.fillStyle = look.print;
  c.strokeStyle = look.print;
  c.lineWidth = 0.45;
  c.beginPath();
  c.arc(vol.cx, vol.cy, vol.scale - 0.2, 0, Math.PI * 2);
  c.stroke();
  const at = (deg: number, r: number): [number, number] => {
    const a = (deg * Math.PI) / 180;
    return [vol.cx + Math.sin(a) * r, vol.cy - Math.cos(a) * r];
  };
  for (let i = 0; i <= 36; i++) {
    const deg = -135 + (270 * i) / 36;
    const [x, yy] = at(deg, vol.r + 3.6);
    c.beginPath();
    c.arc(x, yy, i % 4 === 0 ? 0.32 : 0.2, 0, Math.PI * 2);
    c.fill();
  }
  for (const [f, deg] of FRONT.volumeScale) {
    const [x, yy] = at(deg, vol.r + 2.6);
    legend(c, f, x, yy, 1.9, undefined, 600);
  }
  const [sx0, sy0] = at(FRONT.volumeStart, vol.r + 2.4);
  c.beginPath();
  c.arc(sx0, sy0, 0.8, 0, Math.PI * 2);
  c.fill();
  legend(c, '-dB', vol.cx, vol.cy + vol.r + 2.6, 1.9, undefined, 600);
  inkSpread = 0;

  return col.c;
}

/** Roughness/metalness for a colour map from drawFrontColor. */
export const frontOrm = (finish: Finish, color: HTMLCanvasElement) => makeOrm(finish, color);

/**
 * Roughness/metalness from the colour map: printed pixels (far from the panel colour) become rough, non-metal
 * ink, so they stay dark instead of mirroring the studio. Lookup tables keep the per-pixel loop cheap.
 */
function makeOrm(finish: Finish, color: HTMLCanvasElement) {
  const look = LOOKS[finish];
  const S = 512;
  const { c, ctx } = canvas(S * 2, S);
  ctx.drawImage(color, 0, 0, S * 2, S);
  const img = ctx.getImageData(0, 0, S * 2, S);
  const base = hex(look.panel);
  const pr = hex(look.print);
  const span2 = Math.max(1, (base[0] - pr[0]) ** 2 + (base[1] - pr[1]) ** 2 + (base[2] - pr[2]) ** 2);
  // t from the squared colour distance, in 1024 steps
  const STEPS = 1024;
  const roughLut = new Uint8Array(STEPS + 1);
  const metalLut = new Uint8Array(STEPS + 1);
  for (let k = 0; k <= STEPS; k++) {
    const t = Math.min(1, Math.sqrt(k / STEPS) * 2.2);
    roughLut[k] = Math.round((look.roughness + (0.78 - look.roughness) * t) * 255);
    metalLut[k] = Math.round((0.85 - 0.85 * t) * 255);
  }
  const scale = STEPS / span2;
  const d = img.data;
  const b0 = base[0];
  const b1 = base[1];
  const b2 = base[2];
  for (let i = 0; i < d.length; i += 4) {
    const r = d[i]! - b0;
    const g = d[i + 1]! - b1;
    const bl = d[i + 2]! - b2;
    const k = Math.min(STEPS, ((r * r + g * g + bl * bl) * scale) | 0);
    d[i] = 255;
    d[i + 1] = roughLut[k]! + (((i * 2654435761) >>> 0) % 13) * 0.64;
    d[i + 2] = metalLut[k]!;
    d[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  return c;
}

const hex = (h: string): [number, number, number] => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];

/** The door face: brushed metal, no print (as on the p.7 front view). */
export function drawDoor(finish: Finish) {
  const look = LOOKS[finish];
  const col = canvas(1024, 256);
  col.ctx.fillStyle = look.panel;
  col.ctx.fillRect(0, 0, 1024, 256);
  brush(col.ctx, 1024, 256, look.light, look.dark, 320, 21);
  const rm = canvas(512, 128);
  rm.ctx.fillStyle = orm(look.roughness, 0.85);
  rm.ctx.fillRect(0, 0, 512, 128);
  brush(rm.ctx, 512, 128, orm(look.roughness - 0.12, 0.85), orm(look.roughness + 0.16, 0.85), 200, 22);
  return { color: col.c, orm: rm.c };
}

/**
 * The dark sub-panel behind the door (opening 299 x 57 mm, x 55..354, y 98.2..155.2 in panel mm):
 * row legends, tone scales, the REC OUT legends and VIDEO AUX, measured on p.2.
 */
export function drawSubPanel() {
  const dr = FRONT.door;
  const { c, ctx } = mmCanvas(dr.w, dr.h, 2048, 512);
  ctx.translate(-dr.x, -dr.y);
  ctx.fillStyle = '#121314';
  ctx.fillRect(dr.x, dr.y, dr.w, dr.h);
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  speckle(ctx, 2048, 512, '#2a2b2d', 2500, 5, 2);
  ctx.restore();
  ctx.fillStyle = '#d6d5cf';
  ctx.strokeStyle = '#d6d5cf';
  const P = (s: string, x0: number, x1: number, cy: number, cap = 2.4, weight = 500) => legend(ctx, s, (x0 + x1) / 2, cy, cap, x1 - x0, weight);
  const ry = FRONT.rowLabelY;
  P('PHONES', 77.3, 90.9, ry);
  P('BASS', 104.6, 113.6, ry - 1.6, 2.2);
  P('EXTENSION', 100.7, 119.1, ry + 1.5, 2.2);
  P('BASS', 133.2, 141.3, ry);
  P('TREBLE', 161.3, 173.9, ry);
  P('BALANCE', 191.6, 206.7, ry);
  P('REC OUT', 231.2, 245.4, ry);
  P('VIDEO AUX', 291.7, 309.5, ry - 0.2);
  ctx.lineWidth = 0.3;
  ctx.beginPath();
  ctx.moveTo(273.5, ry - 0.2);
  ctx.lineTo(289.8, ry - 0.2);
  ctx.moveTo(311.4, ry - 0.2);
  ctx.lineTo(327.5, ry - 0.2);
  ctx.stroke();
  P('S VIDEO', 273.9, 284.3, 124.3, 1.6);
  P('VIDEO', 290.6, 298.8, 124.3, 1.6);
  P('L', 307.4, 309.2, 124.3, 1.6);
  P('AUDIO', 312.0, 318.3, 124.3, 1.5);
  P('R', 321.2, 323.0, 124.3, 1.6);
  // BASS EXTENSION switch legend
  P('ON', 100.3, 104.6, 140.1, 1.9);
  ctx.fillRect(105.6, 139.8, 3.4, 0.7);
  P('OFF', 110.0, 116.0, 140.1, 1.9);
  ctx.strokeRect(116.9, 139.2, 1.6, 1.6);
  // tone scales: 11 dots from 7:30 to 4:30, numbers 5..0..5
  for (const t of FRONT.tone) {
    for (let i = 0; i <= 10; i++) {
      const a = ((-135 + 27 * i) * Math.PI) / 180;
      const r = FRONT.toneR + 2.1;
      ctx.beginPath();
      ctx.arc(t.cx + Math.sin(a) * r, FRONT.rowY - Math.cos(a) * r, i === 5 ? 0.42 : 0.26, 0, Math.PI * 2);
      ctx.fill();
      if (i % 2 === 1 || i === 5) continue;
      const n = String(Math.abs(i - 5));
      const rr = FRONT.toneR + 4.1;
      legend(ctx, n, t.cx + Math.sin(a) * rr, FRONT.rowY - Math.cos(a) * rr, 1.3, undefined, 600);
    }
    legend(ctx, '0', t.cx, FRONT.rowY - FRONT.toneR - 4.1, 1.3, undefined, 600);
    const ends = t.id === 'balance' ? ['L', 'R'] : ['-', '+'];
    legend(ctx, ends[0]!, t.cx - 7.6, FRONT.rowY + 7.8, 1.4, undefined, 600);
    legend(ctx, ends[1]!, t.cx + 7.6, FRONT.rowY + 7.8, 1.4, undefined, 600);
  }
  // REC OUT legends and the bracket that groups the video sources (p.2)
  const L = (s: string, x0: number, x1: number, cy: number) => P(s, x0, x1, cy, 1.5);
  L('VCR 1', 212.4, 219.1, 127.0);
  L('TV/DBS', 221.8, 229.5, 127.0);
  L('VCR 2', 222.1, 226.9, 131.5);
  L('DVD/VCR 3', 217.4, 230.3, 136.0);
  L('VIDEO AUX', 219.9, 233.2, 139.7);
  L('LD', 230.6, 233.6, 124.0);
  L('SOURCE', 233.6, 243.3, 121.8);
  L('CD', 244.0, 247.0, 124.0);
  L('MD/TAPE 1', 248.4, 258.8, 122.1);
  ctx.lineWidth = 0.28;
  ctx.beginPath();
  ctx.moveTo(233.4, 121.6);
  ctx.lineTo(211.2, 121.6);
  ctx.lineTo(211.2, 139.7);
  ctx.lineTo(219.2, 139.7);
  ctx.moveTo(243.6, 121.9);
  ctx.lineTo(247.9, 121.9);
  ctx.moveTo(259.4, 122.1);
  ctx.lineTo(261.2, 122.1);
  ctx.lineTo(261.2, 124.2);
  ctx.stroke();
  return c;
}

/** Key legends printed on the raised key housing (163 x 16.6 mm). */
export function drawKeyStrip() {
  const st = FRONT.strip;
  const { c, ctx } = mmCanvas(st.w, st.h, 1024, 128);
  ctx.translate(-st.x, -st.y);
  ctx.fillStyle = '#0b0b0c';
  ctx.fillRect(st.x, st.y, st.w, st.h);
  ctx.fillStyle = '#d8d7d1';
  ctx.strokeStyle = '#d8d7d1';
  const y = FRONT.keyLegendY;
  legend(ctx, 'SET MENU', 128, y, 2.4, 16.2);
  legend(ctx, '-', 113.8, y, 2.4);
  legend(ctx, '+', 141.5, y, 2.4, undefined, 600);
  ctx.lineWidth = 0.25;
  ctx.beginPath();
  ctx.moveTo(143.4, y);
  ctx.lineTo(156.4, y);
  ctx.stroke();
  legend(ctx, 'NEXT', 161.1, y, 2.4, 7.8);
  // the outline triangles either side of PROGRAM, drawn as paths (the glyphs need a slow font fallback)
  ctx.lineWidth = 0.22;
  tri(ctx, 186.5, y, 2.1, -1, false);
  legend(ctx, 'PROGRAM', 198.15, y, 2.4, 16.3);
  tri(ctx, 211.3, y, 2.1, 1, false);
  legend(ctx, 'EFFECT', 228.3, y, 2.4, 12.6);
  legend(ctx, 'INPUT MODE', 249.35, y, 2.4, 20.7);
  return c;
}

/* ---------------- fluorescent display ---------------- */

export const VFD = { lit: '#8ff4ff', dim: 'rgba(70, 190, 220, 0.12)', bg: '#020607' };

export interface FLState {
  line1: string;
  line2: string;
  /** Index into the input legends that is lit (0..9). */
  input: number;
  decoder: 'DIGITAL' | 'PRO LOGIC' | 'DSP';
}

const INPUTS = [['TV/DBS', 'LD'], ['VCR 1', 'MD/TAPE 1'], ['VCR 2', 'TUNER'], ['DVD/VCR 3', 'CD'], ['V-AUX', 'PHONO']];

/* The display window (211 x 39.5 mm), zones from p.2: sensor at the far left, decoder lamps, two 16-character
 * 5 x 7 dot-matrix lines, then the input legends. */
let litLayer: HTMLCanvasElement | null = null;
let baseLayer: HTMLCanvasElement | null = null;

/**
 * Draws the display. Everything unlit (background, the dim segments of every legend, lamp and dot) is painted
 * once into a cached base; each call then copies the base and adds only the lit parts, composited twice
 * (blurred glow, then sharp), so a redraw stays cheap even on slow phones.
 */
export function drawFL(cv: HTMLCanvasElement, st: FLState) {
  const ctx = cv.getContext('2d')!;
  const W = cv.width;
  const H = cv.height;
  if (!baseLayer || baseLayer.width !== W || baseLayer.height !== H) {
    baseLayer = canvas(W, H).c;
    paintFL(baseLayer.getContext('2d')!, W, H, st, 'base');
  }
  if (!litLayer || litLayer.width !== W || litLayer.height !== H) litLayer = canvas(W, H).c;
  const lc = litLayer.getContext('2d')!;
  lc.setTransform(1, 0, 0, 1, 0, 0);
  lc.clearRect(0, 0, W, H);
  const dot = paintFL(lc, W, H, st, 'lit');
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.drawImage(baseLayer, 0, 0);
  ctx.save();
  ctx.filter = `blur(${Math.max(2, Math.round(dot * 1.6))}px)`;
  ctx.globalAlpha = 0.95;
  ctx.drawImage(litLayer, 0, 0);
  ctx.restore();
  ctx.drawImage(litLayer, 0, 0);
}

/** 'base' paints the background and every element unlit; 'lit' paints only what `st` lights. Returns the dot size. */
function paintFL(ctx: CanvasRenderingContext2D, W: number, H: number, st: FLState, mode: 'base' | 'lit'): number {
  const base = mode === 'base';
  const dw = FRONT.display.w;
  const X = (mm: number) => ((mm - FRONT.display.x) / dw) * W;
  if (base) {
    ctx.fillStyle = VFD.bg;
    ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = 'rgba(90, 200, 230, 0.035)';
    ctx.lineWidth = 1;
    for (let x = 0; x < W; x += 6) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, H);
      ctx.stroke();
    }
    // remote sensor window: dark red filter
    const sn = FRONT.sensor;
    const sy = (mm: number) => ((mm - FRONT.display.y) / FRONT.display.h) * H;
    ctx.fillStyle = '#0d0304';
    ctx.fillRect(X(sn.x), sy(sn.y), X(sn.x + sn.w) - X(sn.x), sy(sn.y + sn.h) - sy(sn.y));
    ctx.strokeStyle = 'rgba(255,255,255,0.06)';
    ctx.strokeRect(X(sn.x), sy(sn.y), X(sn.x + sn.w) - X(sn.x), sy(sn.y + sn.h) - sy(sn.y));
  }
  // 'base' draws every element dim; 'lit' only the lit ones, bright
  const glow = (s: string, x: number, y: number, size: number, lit: boolean, align: CanvasTextAlign = 'left') => {
    if (!base && !lit) return;
    ctx.font = `600 ${size}px ${SANS}`;
    ctx.textAlign = align;
    ctx.textBaseline = 'middle';
    ctx.fillStyle = base ? VFD.dim : VFD.lit;
    ctx.fillText(s, x, y);
  };
  const lamp = (s: string, x: number, y: number, w: number, h: number, lit: boolean) => {
    if (!base && !lit) return;
    ctx.strokeStyle = base ? VFD.dim : VFD.lit;
    ctx.lineWidth = 2;
    ctx.strokeRect(x, y, w, h);
    glow(s, x + w / 2, y + h / 2 + 1, h * 0.62, lit, 'center');
  };
  const [l0, l1] = FRONT.displayZones.lamps;
  const lx = X(l0);
  const lw = X(l1) - X(l0);
  glow('dts', lx + 4, H * 0.18, H * 0.11, false);
  lamp('DIGITAL', lx, H * 0.26, lw, H * 0.13, st.decoder === 'DIGITAL');
  lamp('PRO LOGIC', lx, H * 0.43, lw, H * 0.13, st.decoder === 'PRO LOGIC');
  lamp('DSP', lx, H * 0.6, lw, H * 0.13, true);
  glow('DIGITAL SOURCE', lx + lw / 2, H * 0.81, H * 0.07, false, 'center');
  glow('AC-3   DTS   PCM', lx + lw / 2, H * 0.9, H * 0.07, st.decoder === 'DIGITAL', 'center');

  const cols = 16;
  const [t0, t1] = FRONT.displayZones.text;
  const x0 = X(t0);
  const cell = (X(t1) - x0) / cols;
  const dot = cell / 6.2;
  const rowsY = [H * 0.16, H * 0.56];
  const lines = [st.line1.padEnd(cols).slice(0, cols), st.line2.padEnd(cols).slice(0, cols)];
  ctx.fillStyle = base ? VFD.dim : VFD.lit;
  lines.forEach((line, r) => {
    for (let i = 0; i < cols; i++) {
      const g = glyph(line[i]!) ?? [0, 0, 0, 0, 0];
      for (let cx = 0; cx < 5; cx++) {
        for (let cy = 0; cy < 7; cy++) {
          if (!base && !(((g[cx] ?? 0) >> cy) & 1)) continue;
          ctx.fillRect(x0 + i * cell + cx * dot * 1.12, rowsY[r]! + cy * dot * 1.12, dot, dot);
        }
      }
    }
  });
  const [i0, i1] = FRONT.displayZones.inputs;
  const rx = (X(i0) + X(i1)) / 2;
  const arrow = (x: number, y: number, dir: 1 | -1, lit: boolean) => {
    if (!base && !lit) return;
    ctx.fillStyle = base ? VFD.dim : VFD.lit;
    tri(ctx, x, y, H * 0.05, dir);
  };
  INPUTS.forEach(([a, b], i) => {
    const y = H * (0.14 + i * 0.145);
    const la = st.input === i * 2;
    const lb = st.input === i * 2 + 1;
    glow(a!, rx - 9, y, H * 0.085, la, 'right');
    arrow(rx - 4.5, y, -1, la);
    arrow(rx + 4.5, y, 1, lb);
    glow(b!, rx + 9, y, H * 0.085, lb, 'left');
  });
  glow('SLEEP', rx - 3, H * 0.87, H * 0.085, false, 'right');
  glow('TAPE 2 MON', rx + 3, H * 0.87, H * 0.085, false, 'left');
  return dot;
}

/* ---------------- rear panel ---------------- */

const RATING: Record<RearMarket, string[]> = {
  RT: ['MODEL NO. DSP-A1', '110/120/220/240 VOLTS', '450 WATTS   50/60Hz', 'MADE IN JAPAN'],
  U: ['MODEL NO. DSP-A1', '120 VOLTS  60Hz', '500 WATTS', 'MADE IN JAPAN'],
  C: ['MODEL NO. DSP-A1', '120 VOLTS  60Hz', '500 WATTS  650 VA', 'MADE IN JAPAN'],
  A: ['MODEL NO. DSP-A1', '240 VOLTS  50Hz', '', 'MADE IN JAPAN'],
  B: ['MODEL NO. DSP-A1', '230 VOLTS  50Hz', '', 'MADE IN JAPAN'],
  G: ['MODEL NO. DSP-A1', '230 VOLTS  50Hz', '', 'MADE IN JAPAN'],
};

/** The rear print (435 x 170 mm, seen from behind, u to the right), after the R/T drawing with market changes. */
export function drawRear(market: RearMarket): HTMLCanvasElement {
  const steps = rearSteps(market);
  let r = steps.next();
  while (!r.done) r = steps.next();
  return r.value;
}

/** drawRear in a few tasks: `await step()` (e.g. a yield to the main thread) between the parts of the print. */
export async function drawRearSliced(market: RearMarket, step: () => Promise<void>): Promise<HTMLCanvasElement> {
  const steps = rearSteps(market);
  let r = steps.next();
  while (!r.done) {
    await step();
    r = steps.next();
  }
  return r.value;
}

function* rearSteps(market: RearMarket): Generator<void, HTMLCanvasElement> {
  const W = DIM.W;
  const H = DIM.PANEL_H;
  const { c, ctx } = mmCanvas(W, H, 2048, 1024);
  ctx.fillStyle = '#18191b';
  ctx.fillRect(0, 0, W, H);
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  brush(ctx, 2048, 1024, '#1e1f22', '#121314', 400, 41);
  ctx.restore();
  const ink = '#d5d4ce';
  ctx.fillStyle = ink;
  ctx.strokeStyle = ink;
  const R = (x: number, y: number) => rearPx(x, y);
  const T = (s: string, x: number, y: number, cap: number, width?: number, weight = 600) => {
    const [u, v] = R(x, y);
    legend(ctx, s, u, v, cap, width, weight, 'center', CONDENSED);
  };
  const single = market === 'A' || market === 'B' || market === 'G';

  ctx.lineWidth = 0.32;
  for (const b of REAR_BOXES_PX) {
    if (single && (b.label === 'VOLTAGE SELECTOR')) continue;
    if (market !== 'RT' && b.label === 'VOLTAGE SELECTOR') continue;
    const [u0, v0] = R(b.box[0], b.box[1]);
    const [u1, v1] = R(b.box[2], b.box[3]);
    ctx.strokeRect(u0, v0, u1 - u0, v1 - v0);
    const bottom = b.label === 'DIGITAL SIGNAL' || b.label === 'EXTERNAL DECODER INPUT';
    const label = single && b.label === 'AC OUTLETS' ? 'AC OUTLET' : b.label;
    const lu = b.lx ? R(b.lx[0]!, 0)[0] : (u0 + u1) / 2;
    const lv = bottom ? v1 : v0;
    ctx.font = `600 ${2.4}px ${CONDENSED}`;
    const tw = ctx.measureText(label).width + 1.6;
    ctx.fillStyle = '#18191b';
    ctx.fillRect(lu - tw / 2, lv - 1.4, tw, 2.8);
    ctx.fillStyle = ink;
    legend(ctx, label, lu, lv, 1.9, undefined, 700, 'center', CONDENSED);
  }

  // jack legends (p.3)
  const rows = [2321, 2385, 2450, 2514, 2577, 2642, 2706];
  T('GND', 439, 2290, 1.6);
  ['PHONO', 'CD', 'TUNER', 'PLAY', 'REC', 'PLAY', 'REC'].forEach((s, i) => T(s, 482, rows[i]! + (i ? 18 : 0), 1.4));
  ['1', '2', '3', '4', '3', '4'].forEach((s, i) => {
    const [u, v] = R(482, rows[i + 1]! - 12);
    ctx.strokeRect(u - 1.5, v - 1.7, 3, 3.4);
    legend(ctx, s, u, v, 2.2, undefined, 700);
  });
  T('MD/TAPE 1', 482, 2545, 1.3);
  T('TAPE 2', 482, 2672, 1.3);
  T('R', 541, 2280, 1.8, undefined, 700);
  T('L', 605, 2280, 1.8, undefined, 700);
  T('R', 680, 2280, 1.8, undefined, 700);
  T('L', 742, 2280, 1.8, undefined, 700);
  T('VIDEO', 859, 2280, 1.5);
  T('S VIDEO', 937, 2280, 1.5);
  ['LD', 'TV/DBS', 'IN', 'OUT', 'IN', 'OUT', 'IN', 'OUT', 'MONITOR OUT'].forEach((s, i) =>
    T(s, 800, [2321, 2385, 2450, 2514, 2577, 2642, 2706, 2771, 2835][i]!, 1.4));
  T('VCR 1', 800, 2482, 1.3);
  T('VCR 2', 800, 2610, 1.3);
  T('DVD/VCR 3', 800, 2740, 1.3);
  ['LD', 'CD', 'TV/DBS', 'DVD/', 'CD', 'PLAY', 'REC', 'LD', 'TV/DBS', 'DVD/'].forEach((s, i) =>
    T(s, 395, [2321, 2386, 2450, 2505, 2579, 2643, 2707, 2772, 2836, 2891][i]!, 1.3));
  T('VCR 3', 395, 2524, 1.3);
  T('VCR 3', 395, 2910, 1.3);
  T('COAXIAL', 357, 2540, 1.3);
  T('OPTICAL', 357, 2556, 1.3);
  T('MD/TAPE 1', 395, 2675, 1.2);
  T('MAIN', 495, 2771, 1.5);
  T('SUB WOOFER', 495, 2835, 1.3);
  T('CENTER', 660, 2835, 1.3);
  T('SURROUND', 495, 2899, 1.3);
  T('R', 542, 2950, 1.8, undefined, 700);
  T('L', 607, 2950, 1.8, undefined, 700);
  yield;
  // speakers
  T('CAUTION', 1190, 2286, 2.4, 16, 800);
  T(market === 'C' ? 'SEE INSTRUCTION MANUAL FOR CORRECT SETTING. / ATTENTION: VOIR LE MODE D\'EMPLOI.' : 'SEE INSTRUCTION MANUAL FOR CORRECT SETTING.', market === 'C' ? 1430 : 1380, 2286, 1.2, market === 'C' ? 92 : 60);
  T('MAIN', 1117, 2320, 2, 9);
  T('CENTER', 1435, 2320, 2, 13);
  T('A', 1377, 2320, 2);
  T('B', 1492, 2320, 2);
  T('FRONT', 1117, 2510, 2, 11);
  T('REAR', 1435, 2510, 2, 9);
  T('SURROUND', 1435, 2668, 1.3);
  for (const x of [1060, 1377]) for (const y of [2366, 2541]) T('+', x - 45, y, 2.2, undefined, 700);
  for (const x of [1060, 1377]) for (const y of [2455, 2629]) T('-', x - 45, y, 2.2, undefined, 700);
  T('R', 1033, 2510, 1.8, undefined, 700);
  T('L', 1262, 2510, 1.8, undefined, 700);
  T('A+B', 1612, 2350, 1.4);
  T('A OR B', 1612, 2380, 1.4);
  // coupler
  T('MAIN CH', 1262, 2706, 1.4);
  T('PRE OUT', 1231, 2726, 1.3);
  T('MAIN IN', 1294, 2726, 1.3);
  T('CENTER', 1389, 2706, 1.4);
  T('OUT', 1357, 2726, 1.3);
  T('OUT', 1357, 2868, 1.3);
  T('IN', 1421, 2868, 1.3);
  T('SUBWOOFER', 1453, 2706, 1.4);
  T('MONO', 1421, 2726, 1.3);
  T('SPLIT', 1485, 2726, 1.3);
  T('FRONT', 1550, 2706, 1.4);
  T('REAR', 1615, 2706, 1.4);
  T('(SURROUND)', 1615, 2719, 1.1);
  T('L', 1190, 2764, 1.8, undefined, 700);
  T('R', 1190, 2829, 1.8, undefined, 700);
  yield;
  // printed note boxes
  {
    const [a, b2, c2, d2] = REAR_PX.noteVcr3;
    const [u0, v0] = R(a, b2);
    const [u1, v1] = R(c2, d2);
    ctx.strokeRect(u0, v0, u1 - u0, v1 - v0);
    ['DVD / VCR 3 OUT', 'CAN BE USED AS A SECOND', 'MONITOR OUT, IF SELECTED', 'BY SET MENU.'].forEach((s, i) =>
      legend(ctx, s, (u0 + u1) / 2, v0 + 2 + i * 3.1, 1.15, u1 - u0 - 2, 700, 'center', CONDENSED));
  }
  T('PAL', 1012, 2840, 1.3);
  T('NTSC', 1046, 2840, 1.3);
  // licence blocks: fine print lines
  const fine = (x0: number, y0: number, w: number, lines: string[]) => {
    const [u, v] = R(x0, y0);
    lines.forEach((s, i) => legend(ctx, s, u, v + i * 2.05, 1.05, w / 4.575, 600, 'left', CONDENSED));
  };
  fine(718, 2898, 385, ['MANUFACTURED UNDER LICENSE FROM DTS TECHNOLOGY LLC.', 'ADDITIONALLY LICENSED UNDER THE FOLLOWING U.S. PATENT', '5,451,942 AND NATIONAL PATENT APPLICATIONS DERIVED FROM', 'PCT/US95/00959. ADDITIONAL U.S. AND FOREIGN PATENTS', 'PENDING. "DTS" LOGOS ARE TRADEMARKS OF DTS TECHNOLOGY', 'LLC. ALL RIGHTS RESERVED.']);
  fine(1146, 2898, 420, ['MANUFACTURED UNDER LICENSE FROM DOLBY LABORATORIES', 'LICENSING CORPORATION.', '"DOLBY", "AC-3", "PRO LOGIC", AND THE DOUBLE-D SYMBOL ARE', 'TRADEMARKS OF DOLBY LABORATORIES LICENSING CORPORATION.', 'CONFIDENTIAL UNPUBLISHED WORKS. ALL RIGHTS RESERVED.']);

  yield;
  // impedance selector plate and tables (p.3)
  T('SET BEFORE POWER ON', 2035, 2276, 1.5, 38);
  {
    const [u0, v0] = R(1937, 2337);
    const [u1, v1] = R(2105, 2406);
    ctx.strokeRect(u0, v0, u1 - u0, v1 - v0);
    const [u2, v2] = R(1964, 2419);
    const [u3, v3] = R(2133, 2488);
    ctx.strokeRect(u2, v2, u3 - u2, v3 - v2);
    const rowsA = ['MAIN       : 4Ω MIN. /SPEAKER', 'CENTER A+B : 4Ω MIN. /SPEAKER', '       A OR B : 4Ω MIN. /SPEAKER', 'REAR        : 4Ω MIN. /SPEAKER', 'FRONT EFFECT : 6Ω MIN. /SPEAKER'];
    const rowsB = ['MAIN       : 8Ω MIN. /SPEAKER', 'CENTER A+B : 4Ω MIN. /SPEAKER', '       A OR B : 8Ω MIN. /SPEAKER', 'REAR        : 8Ω MIN. /SPEAKER', 'FRONT EFFECT : 8Ω MIN. /SPEAKER'];
    rowsA.forEach((s, i) => legend(ctx, s, u0 + 1, v0 + 2 + i * 2.95, 1.0, u1 - u0 - 2, 700, 'left', CONDENSED));
    rowsB.forEach((s, i) => legend(ctx, s, u2 + 1, v2 + 2 + i * 2.95, 1.0, u3 - u2 - 2, 700, 'left', CONDENSED));
    if (market === 'C') T('SELECTEUR D\'IMPEDANCE', 2035, 2515, 1.4, 40);
  }

  // rating plate (model, mains): no maker name
  {
    const [a, b2, c2, d2] = REAR_PX.ratingPlate;
    const [u0, v0] = R(a, b2);
    const [u1] = R(c2, d2);
    const lines = RATING[market];
    lines.forEach((s, i) => s && legend(ctx, s, u0 + 1, v0 + 3 + i * 4.6, i === 0 ? 2.4 : 2.1, undefined, 700, 'left', CONDENSED));
    if (single) {
      // double-insulation symbol: two nested squares
      ctx.lineWidth = 0.35;
      ctx.strokeRect(u1 - 9, v0 + 6, 5, 5);
      ctx.strokeRect(u1 - 7.9, v0 + 7.1, 2.8, 2.8);
    } else if (market === 'RT') {
      ctx.lineWidth = 0.35;
      ctx.strokeRect(u1 - 8, v0 + 9, 4.4, 4.4);
      ctx.strokeRect(u1 - 7, v0 + 10, 2.4, 2.4);
    }
  }
  // serial number plate: hatched
  {
    const [a, b2, c2, d2] = REAR_PX.serialPlate;
    const [u0, v0] = R(a, b2);
    const [u1, v1] = R(c2, d2);
    ctx.save();
    ctx.beginPath();
    ctx.rect(u0, v0, u1 - u0, v1 - v0);
    ctx.clip();
    ctx.lineWidth = 0.3;
    for (let x = u0 - 10; x < u1 + 10; x += 1.6) {
      ctx.beginPath();
      ctx.moveTo(x, v1);
      ctx.lineTo(x + (v1 - v0), v0);
      ctx.stroke();
    }
    ctx.restore();
    ctx.strokeRect(u0, v0, u1 - u0, v1 - v0);
  }

  yield;
  // mains area per market
  if (market === 'RT') {
    T('SWITCHED', 1956, 2652, 1.6, 20);
    T('UNSWITCHED', 2095, 2652, 1.6, 17);
    T('100W MAX. TOTAL', 1956, 2840, 1.6, 26);
    T('200W MAX.', 2095, 2840, 1.6, 15);
    const [u, v] = R(1774, 2700);
    legend(ctx, '240', u, v, 1.3, undefined, 700, 'center', CONDENSED);
  } else if (market === 'U' || market === 'C') {
    T('120V 60Hz', 1956, 2820, 1.5, 18);
    T('SWITCHED', 1956, 2652, 1.6, 20);
    T('UNSWITCHED', 2095, 2652, 1.6, 17);
    T(market === 'U' ? '120W MAX. TOTAL' : '100W MAX. TOTAL', 1956, 2840, 1.6, 26);
    T('180W MAX.', 2095, 2840, 1.6, 15);
    // shock caution under the cord: triangles and text
    const tri = (x: number, y: number) => {
      const [u, v] = R(x, y);
      ctx.beginPath();
      ctx.moveTo(u, v - 2.4);
      ctx.lineTo(u + 2.6, v + 2);
      ctx.lineTo(u - 2.6, v + 2);
      ctx.closePath();
      ctx.stroke();
    };
    tri(1752, 2390);
    tri(1800, 2390);
    T('CAUTION', 1776, 2420, 1.6, 16, 800);
    T('RISK OF ELECTRIC SHOCK', 1776, 2436, 1.2, 20);
    T('DO NOT OPEN', 1776, 2450, 1.2, 12);
    ['ATTENTION: RISQUE DE CHOC', 'ELECTRIQUE, NE PAS OUVRIR', '', 'WARNING: TO REDUCE THE RISK', 'OF FIRE OR ELECTRIC SHOCK,', 'DO NOT EXPOSE THIS APPLIANCE', 'TO RAIN OR MOISTURE.'].forEach((s, i) => s && T(s, 1760, 2680 + i * 22, 1.1, 32));
    const notice = market === 'U'
      ? ['THIS DEVICE COMPLIES WITH PART 15 OF THE FCC RULES.', 'OPERATION IS SUBJECT TO THE FOLLOWING TWO CONDITIONS:']
      : ['THIS CLASS B DIGITAL APPARATUS MEETS ALL REQUIREMENTS OF THE', 'CANADIAN INTERFERENCE-CAUSING EQUIPMENT REGULATIONS.'];
    notice.forEach((s, i) => T(s, 1996, 2900 + i * 16, 1.0, 58));
  } else {
    T('MAINS', 1775, 2420, 1.8, 12, 700);
    T('SWITCHED', 2040, 2652, 1.6, 20);
    T('100W MAX.', 2040, 2850, 1.6, 15);
    if (market === 'A') {
      T('N89', 1745, 2830, 1.6, 8, 700);
      const [u, v] = R(1715, 2830);
      ctx.beginPath();
      ctx.arc(u, v, 2.4, 0, Math.PI * 2);
      ctx.stroke();
    }
    if (market === 'G') {
      const [u0, v0] = R(1700, 2534);
      const [u1, v1] = R(1918, 2619);
      ctx.save();
      ctx.beginPath();
      ctx.rect(u0, v0, u1 - u0, v1 - v0);
      ctx.clip();
      ctx.lineWidth = 0.3;
      for (let x = u0 - 20; x < u1 + 20; x += 1.4) {
        ctx.beginPath();
        ctx.moveTo(x, v1);
        ctx.lineTo(x + (v1 - v0), v0);
        ctx.stroke();
      }
      ctx.restore();
    }
    // round approval mark(s)
    for (const [x, y] of market === 'G' ? [[1840, 2700], [1840, 2760], [1840, 2820]] : [[1840, 2760]]) {
      const [u, v] = R(x!, y!);
      ctx.beginPath();
      ctx.arc(u, v, 2.6, 0, Math.PI * 2);
      ctx.stroke();
    }
  }
  return c;
}

/* ---------------- lid, boards ---------------- */

/** Top cover paint with the vent slot fields over the heat sinks (u across, v front to back). */
export function drawLid(lidDepth: number) {
  const W = DIM.W;
  const { c, ctx } = mmCanvas(W, lidDepth, 1024, 1024);
  ctx.fillStyle = '#151618';
  ctx.fillRect(0, 0, W, lidDepth);
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  speckle(ctx, 1024, 1024, '#2a2b2e', 5000, 31, 1.5);
  ctx.restore();
  ctx.fillStyle = '#020202';
  // slots across each heat sink (x 124..176 and 304..356), one per fin pitch, v from the front edge
  for (const [x0, x1] of [[121, 180], [300, 360]] as const) {
    for (let z = 100; z < 372; z += 9.7) {
      ctx.beginPath();
      ctx.roundRect(x0, z - DIM.PANEL_T, x1 - x0, 3, 1.5);
      ctx.fill();
    }
  }
  return c;
}

/** A tiling solder-mask texture with traces and pads (green FR-1 style). */
export function drawPcb() {
  const S = 512;
  const { c, ctx } = canvas(S, S);
  ctx.fillStyle = '#2f4f36';
  ctx.fillRect(0, 0, S, S);
  const r = rng(91);
  ctx.strokeStyle = 'rgba(120,170,110,0.35)';
  ctx.lineCap = 'round';
  for (let i = 0; i < 90; i++) {
    let x = r() * S;
    let y = r() * S;
    ctx.lineWidth = 1.5 + r() * 4;
    ctx.beginPath();
    ctx.moveTo(x, y);
    for (let k = 0; k < 4; k++) {
      if (r() < 0.5) x += (r() - 0.5) * 200;
      else y += (r() - 0.5) * 200;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
  ctx.fillStyle = 'rgba(200,190,150,0.55)';
  for (let i = 0; i < 260; i++) {
    ctx.beginPath();
    ctx.arc(r() * S, r() * S, 2 + r() * 2.5, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.fillStyle = 'rgba(235,235,225,0.4)';
  for (let i = 0; i < 40; i++) ctx.fillRect(r() * S, r() * S, 10 + r() * 30, 1.2);
  return c;
}

/** Board name in white silk screen on a transparent ground. */
export function drawSilk(name: string) {
  const { c, ctx } = canvas(512, 128);
  ctx.fillStyle = 'rgba(240,240,232,0.92)';
  ctx.font = `700 64px ${SANS}`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(name, 256, 66);
  return c;
}

/** Transformer core laminations seen from the side: fine horizontal lines. */
export function drawLaminations() {
  const { c, ctx } = canvas(256, 256);
  ctx.fillStyle = '#5a5e63';
  ctx.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 3) {
    ctx.fillStyle = y % 6 ? 'rgba(20,22,24,0.35)' : 'rgba(200,205,210,0.15)';
    ctx.fillRect(0, y, 256, 1);
  }
  return c;
}
