/*
 * Procedural canvas textures for the 3D model. Everything is drawn in code: no image files.
 * Panel textures are drawn in panel millimetres (see model.ts) scaled by `k` pixels per mm.
 */
import { glyph } from '../../../ui/flfont.ts';
import { FRONT, MM, REAR, type Finish } from './model.ts';

export interface FinishLook {
  /** Panel and knob base colour (linear-ish sRGB hex). */
  panel: string;
  /** Silk-screen print colour. */
  print: string;
  /** Brushing streak colours. */
  light: string;
  dark: string;
  roughness: number;
}

export const LOOKS: Record<Finish, FinishLook> = {
  black: { panel: '#2a2b2e', print: '#e2e1dc', light: '#3a3b3f', dark: '#1c1d1f', roughness: 0.34 },
  titanium: { panel: '#9a978f', print: '#1f1f1f', light: '#aeaba3', dark: '#86837c', roughness: 0.3 },
  gold: { panel: '#b8a06a', print: '#2a2416', light: '#c9b27c', dark: '#a28b58', roughness: 0.3 },
};

/** Seeded random, so every build of the panel looks the same. */
export function rng(seed = 7) {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

function canvas(w: number, h: number) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const ctx = c.getContext('2d')!;
  return { c, ctx };
}

const SANS = '"IBM Plex Sans", "Helvetica Neue", Arial, sans-serif';

/** Horizontal brushing: many faint streaks, drawn as lines (fast, no per-pixel loops). */
function brush(ctx: CanvasRenderingContext2D, w: number, h: number, a: string, b: string, n: number, seed: number) {
  const r = rng(seed);
  for (let i = 0; i < n; i++) {
    const y = r() * h;
    const x = r() * w * 0.6 - w * 0.2;
    const len = w * (0.3 + r() * 0.9);
    ctx.globalAlpha = 0.05 + r() * 0.12;
    ctx.strokeStyle = r() > 0.5 ? a : b;
    ctx.lineWidth = 0.5 + r() * 1.4;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + len, y);
    ctx.stroke();
  }
  ctx.globalAlpha = 1;
}

/** Roughness and metalness in one texture: G = roughness, B = metalness (three.js convention). */
const orm = (rough: number, metal: number) =>
  `rgb(255,${Math.round(rough * 255)},${Math.round(metal * 255)})`;

function text(ctx: CanvasRenderingContext2D, s: string, x: number, y: number, size: number, align: CanvasTextAlign = 'center', weight = 500, spacing = 0) {
  ctx.font = `${weight} ${size}px ${SANS}`;
  ctx.textAlign = align;
  ctx.textBaseline = 'middle';
  if (spacing && 'letterSpacing' in ctx) (ctx as CanvasRenderingContext2D & { letterSpacing: string }).letterSpacing = `${spacing}px`;
  ctx.fillText(s, x, y);
  if (spacing && 'letterSpacing' in ctx) (ctx as CanvasRenderingContext2D & { letterSpacing: string }).letterSpacing = '0px';
}

/**
 * Front panel: colour map and roughness/metalness map.
 * The area under the door is drawn as the dark sub-panel with the lower controls' legends.
 */
export function drawPanel(finish: Finish, k = 4.7) {
  const look = LOOKS[finish];
  const W = Math.round(MM.W * k);
  const H = Math.round(MM.PANEL_H * k);
  const col = canvas(W, H);
  const rm = canvas(W, H);
  const c = col.ctx;
  const m = rm.ctx;
  const P = (v: number) => v * k;

  // base metal
  c.fillStyle = look.panel;
  c.fillRect(0, 0, W, H);
  brush(c, W, H, look.light, look.dark, 700, 11);
  m.fillStyle = orm(look.roughness, 0.82);
  m.fillRect(0, 0, W, H);
  brush(m, W, H, orm(look.roughness - 0.12, 0.82), orm(look.roughness + 0.16, 0.82), 800, 12);

  // engraved lines: a dark cut with a light lower lip
  const groove = (y: number) => {
    c.fillStyle = 'rgba(0,0,0,0.55)';
    c.fillRect(0, P(y) - 1.5, W, 2);
    c.fillStyle = 'rgba(255,255,255,0.10)';
    c.fillRect(0, P(y) + 0.5, W, 1.2);
    m.fillStyle = orm(0.6, 1);
    m.fillRect(0, P(y) - 1.5, W, 3);
  };
  FRONT.lines.forEach(groove);

  // thin middle line linking the controls (printed)
  c.fillStyle = look.print;
  c.globalAlpha = 0.35;
  c.fillRect(P(44.2), P(FRONT.midLine) - 0.6, P(FRONT.display.x - 44.2), 1.2);
  c.fillRect(P(FRONT.display.x + FRONT.display.w), P(FRONT.midLine) - 0.6, P(FRONT.tape2.x - FRONT.display.x - FRONT.display.w), 1.2);
  c.fillRect(P(FRONT.tape2.x + FRONT.tape2.w), P(FRONT.midLine) - 0.6, P(FRONT.selector.cx - FRONT.selector.ring - FRONT.tape2.x - FRONT.tape2.w), 1.2);
  c.fillRect(P(FRONT.selector.cx + FRONT.selector.ring), P(FRONT.midLine) - 0.6, P(FRONT.volume.cx - FRONT.volume.scale - 3 - FRONT.selector.cx - FRONT.selector.ring), 1.2);
  c.fillRect(P(FRONT.volume.cx + FRONT.volume.scale + 3), P(FRONT.midLine) - 0.6, W - P(FRONT.volume.cx + FRONT.volume.scale + 3), 1.2);
  c.globalAlpha = 1;

  // print (model legend only: no maker name or logos)
  c.fillStyle = look.print;
  const printed: [string, number, number, number, CanvasTextAlign, number?][] = [
    ['AV AMPLIFIER', 30, FRONT.legendY, 3.2, 'left'],
    ['DSP-A1', 64, FRONT.legendY, 3.6, 'left', 600],
    ['DIGITAL SOUND FIELD PROCESSING  ·  7ch', 248, FRONT.legendY, 2.6, 'center'],
    ['INPUT SELECTOR', FRONT.selector.cx, FRONT.knobLabelY, 2.5, 'center'],
    ['VOLUME', FRONT.volume.cx, FRONT.knobLabelY, 2.5, 'center'],
    ['TAPE 2 MON', FRONT.tape2.x + FRONT.tape2.w / 2, 72, 2.2, 'center'],
    ['/EXT. DECODER', FRONT.tape2.x + FRONT.tape2.w / 2, 75.4, 1.6, 'center'],
  ];
  for (const [s, x, y, size, align, weight] of printed) {
    text(c, s, P(x), P(y), P(size), align, weight ?? 500, P(0.25));
    m.fillStyle = orm(0.55, 0);
    m.font = c.font;
    m.textAlign = align;
    m.textBaseline = 'middle';
    m.fillText(s, P(x), P(y));
  }

  // volume scale: dots and dB figures round the knob, 7:30 to 4:30 clockwise
  const v = FRONT.volume;
  const figs = ['60', '40', '28', '20', '16', '12', '8', '4', '2', '0'];
  for (let i = 0; i <= 36; i++) {
    const a = (-135 + (270 * i) / 36) * (Math.PI / 180);
    const r = v.scale - 1.2;
    const x = v.cx + Math.sin(a) * r;
    const y = v.cy - Math.cos(a) * r;
    c.beginPath();
    c.arc(P(x), P(y), P(i % 4 === 0 ? 0.45 : 0.25), 0, Math.PI * 2);
    c.fill();
  }
  figs.forEach((f, i) => {
    const a = (-135 + (270 * i) / 9) * (Math.PI / 180);
    const r = v.scale + 2.4;
    text(c, f, P(v.cx + Math.sin(a) * r), P(v.cy - Math.cos(a) * r), P(1.9));
  });
  text(c, '−dB', P(v.cx), P(v.cy + v.scale + 2.2), P(1.9));
  // selector bezel shadow
  c.strokeStyle = 'rgba(0,0,0,0.5)';
  c.lineWidth = P(1.2);
  c.beginPath();
  c.arc(P(FRONT.selector.cx), P(FRONT.selector.cy), P(FRONT.selector.ring), 0, Math.PI * 2);
  c.stroke();

  // display window: black glass
  const d = FRONT.display;
  c.fillStyle = '#030505';
  c.fillRect(P(d.x), P(d.y), P(d.w), P(d.h));
  m.fillStyle = orm(0.08, 0);
  m.fillRect(P(d.x), P(d.y), P(d.w), P(d.h));

  // sub-panel behind the door (only seen with the door open)
  const dr = FRONT.door;
  c.fillStyle = '#0e0f10';
  c.fillRect(P(dr.x), P(dr.y), P(dr.w), P(dr.h));
  m.fillStyle = orm(0.62, 0);
  m.fillRect(P(dr.x), P(dr.y), P(dr.w), P(dr.h));
  c.strokeStyle = 'rgba(0,0,0,0.8)';
  c.lineWidth = P(0.8);
  c.strokeRect(P(dr.x), P(dr.y), P(dr.w), P(dr.h));
  c.fillStyle = '#cfcfca';
  for (const l of FRONT.buttonLegends) text(c, l.text, P(l.cx), P(FRONT.strip.y + 3.2), P(2), 'center', 500, P(0.15));
  const labels: [string, number][] = [
    ['PHONES', FRONT.phones.cx], ['BASS', FRONT.toneKnobs[0].cx], ['TREBLE', FRONT.toneKnobs[1].cx],
    ['BALANCE', FRONT.toneKnobs[2].cx], ['REC OUT', FRONT.recOut.cx],
  ];
  for (const [s, x] of labels) text(c, s, P(x), P(FRONT.rowLabelY), P(2), 'center', 500, P(0.15));
  text(c, 'BASS', P(FRONT.bassExt.cx), P(FRONT.rowLabelY - 1.3), P(1.8));
  text(c, 'EXTENSION', P(FRONT.bassExt.cx), P(FRONT.rowLabelY + 1.2), P(1.8));
  text(c, 'ON ▪  OFF ▫', P(FRONT.bassExt.cx), P(FRONT.rowY + 6.5), P(1.6));
  text(c, 'VIDEO AUX', P(300.5), P(FRONT.rowLabelY - 1), P(1.9));
  for (const a of FRONT.aux) text(c, a.label, P(a.cx), P(FRONT.rowLabelY + 3.4), P(1.5));
  // tone scales
  for (const t of FRONT.toneKnobs) {
    for (let i = 0; i <= 10; i++) {
      const a = (-135 + 27 * i) * (Math.PI / 180);
      const r = FRONT.toneR + 2.2;
      c.beginPath();
      c.arc(P(t.cx + Math.sin(a) * r), P(FRONT.rowY - Math.cos(a) * r), P(i === 5 ? 0.45 : 0.28), 0, Math.PI * 2);
      c.fill();
    }
    const ends = t.id === 'balance' ? ['L', 'R'] : ['−', '+'];
    text(c, ends[0]!, P(t.cx - 6.5), P(FRONT.rowY + 7.4), P(1.6));
    text(c, ends[1]!, P(t.cx + 6.5), P(FRONT.rowY + 7.4), P(1.6));
  }
  const rec = ['SOURCE', 'CD', 'MD/TAPE 1', 'VIDEO AUX', 'DVD/VCR 3', 'VCR 2', 'VCR 1', 'TV/DBS', 'LD'];
  rec.forEach((s, i) => {
    const a = (-120 + (240 * i) / (rec.length - 1)) * (Math.PI / 180);
    if (i === 0) return text(c, s, P(FRONT.recOut.cx), P(FRONT.rowY - 9.6), P(1.4));
    const r = 10.5;
    text(c, s, P(FRONT.recOut.cx + Math.sin(a) * r + (Math.sin(a) > 0 ? 2.4 : -2.4)), P(FRONT.rowY - Math.cos(a) * r), P(1.25));
  });

  return { color: col.c, orm: rm.c };
}

/** The door face: brushed metal with a fine edge shadow. */
export function drawDoor(finish: Finish, k = 4.7) {
  const look = LOOKS[finish];
  const W = Math.round(FRONT.door.w * k);
  const H = Math.round(FRONT.door.h * k);
  const col = canvas(W, H);
  const rm = canvas(W, H);
  col.ctx.fillStyle = look.panel;
  col.ctx.fillRect(0, 0, W, H);
  brush(col.ctx, W, H, look.light, look.dark, 260, 21);
  col.ctx.strokeStyle = 'rgba(0,0,0,0.6)';
  col.ctx.lineWidth = 3;
  col.ctx.strokeRect(1.5, 1.5, W - 3, H - 3);
  rm.ctx.fillStyle = orm(look.roughness, 0.82);
  rm.ctx.fillRect(0, 0, W, H);
  brush(rm.ctx, W, H, orm(look.roughness - 0.12, 0.82), orm(look.roughness + 0.16, 0.82), 320, 22);
  return { color: col.c, orm: rm.c };
}

/** A small printed label on a transparent ground (button faces). */
export function drawLabel(s: string, wmm: number, hmm: number, color: string, size: number, k = 12) {
  const { c, ctx } = canvas(Math.round(wmm * k), Math.round(hmm * k));
  ctx.fillStyle = color;
  text(ctx, s, c.width / 2, c.height / 2, size * k, 'center', 500, 0.3 * k);
  return c;
}

/* ---------- fluorescent display ---------- */

export const VFD = { lit: '#8ff4ff', glow: 'rgba(80, 225, 255, 0.85)', dim: 'rgba(70, 190, 220, 0.13)', bg: '#020607' };

export interface FLState {
  line1: string;
  line2: string;
  /** Index into the right-hand input legends that is lit. */
  input: number;
  decoder: 'DIGITAL' | 'PRO LOGIC' | 'DSP';
}

const INPUTS = [
  ['TV/DBS', 'LD'], ['VCR 1', 'MD/TAPE 1'], ['VCR 2', 'TUNER'], ['DVD/VCR 3', 'CD'], ['V-AUX', 'PHONO'],
];

/**
 * Draw the display window (210 × 39.5 mm). Layout from the front-panel drawing: remote sensor at the
 * far left, decoder lamps, two 16-character dot-matrix lines, then the input legends on the right.
 */
export function drawFL(cv: HTMLCanvasElement, st: FLState) {
  const ctx = cv.getContext('2d')!;
  const W = cv.width;
  const H = cv.height;
  ctx.fillStyle = VFD.bg;
  ctx.fillRect(0, 0, W, H);

  // faint grid of the filament mesh
  ctx.strokeStyle = 'rgba(90, 200, 230, 0.035)';
  ctx.lineWidth = 1;
  for (let x = 0; x < W; x += 6) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, H);
    ctx.stroke();
  }

  // remote sensor window: dark red-black square
  ctx.fillStyle = '#0b0405';
  ctx.fillRect(W * 0.016, H * 0.33, W * 0.068, H * 0.6);
  ctx.strokeStyle = 'rgba(255,255,255,0.08)';
  ctx.strokeRect(W * 0.016, H * 0.33, W * 0.068, H * 0.6);

  const glowText = (s: string, x: number, y: number, size: number, lit: boolean, align: CanvasTextAlign = 'left') => {
    ctx.font = `600 ${size}px ${SANS}`;
    ctx.textAlign = align;
    ctx.textBaseline = 'middle';
    if (lit) {
      ctx.shadowColor = VFD.glow;
      ctx.shadowBlur = size * 0.6;
      ctx.fillStyle = VFD.lit;
    } else {
      ctx.shadowBlur = 0;
      ctx.fillStyle = VFD.dim;
    }
    ctx.fillText(s, x, y);
    ctx.shadowBlur = 0;
  };
  const box = (s: string, x: number, y: number, w: number, h: number, lit: boolean) => {
    ctx.strokeStyle = lit ? VFD.lit : VFD.dim;
    ctx.lineWidth = 2;
    if (lit) {
      ctx.shadowColor = VFD.glow;
      ctx.shadowBlur = 6;
    }
    ctx.strokeRect(x, y, w, h);
    ctx.shadowBlur = 0;
    glowText(s, x + w / 2, y + h / 2 + 1, h * 0.62, lit, 'center');
  };

  // decoder lamps
  const lx = W * 0.17;
  const lw = W * 0.095;
  glowText('dts', lx + 4, H * 0.18, H * 0.11, false);
  box('DIGITAL', lx, H * 0.26, lw, H * 0.13, st.decoder === 'DIGITAL');
  box('PRO LOGIC', lx, H * 0.43, lw, H * 0.13, st.decoder === 'PRO LOGIC');
  box('DSP', lx, H * 0.6, lw, H * 0.13, true);
  glowText('DIGITAL SOURCE', lx + lw / 2, H * 0.81, H * 0.07, false, 'center');
  glowText('AC-3   DTS   PCM', lx + lw / 2, H * 0.9, H * 0.07, st.decoder === 'DIGITAL', 'center');

  // 5×7 dot matrix, 16 columns × 2 lines
  const cols = 16;
  const x0 = W * 0.285;
  const x1 = W * 0.72;
  const cell = (x1 - x0) / cols;
  const dot = cell / 6.2;
  const rowsY = [H * 0.16, H * 0.56];
  const lines = [st.line1.padEnd(cols).slice(0, cols), st.line2.padEnd(cols).slice(0, cols)];
  for (let pass = 0; pass < 2; pass++) {
    // pass 0: unlit dots; pass 1: lit dots with glow
    if (pass === 1) {
      ctx.shadowColor = VFD.glow;
      ctx.shadowBlur = dot * 2.2;
      ctx.fillStyle = VFD.lit;
    } else {
      ctx.shadowBlur = 0;
      ctx.fillStyle = VFD.dim;
    }
    lines.forEach((line, r) => {
      for (let i = 0; i < cols; i++) {
        const g = glyph(line[i]!) ?? [0, 0, 0, 0, 0];
        for (let cx = 0; cx < 5; cx++) {
          for (let cy = 0; cy < 7; cy++) {
            const on = ((g[cx] ?? 0) >> cy) & 1;
            if ((pass === 1) !== Boolean(on)) continue;
            ctx.fillRect(x0 + i * cell + cx * dot * 1.12, rowsY[r]! + cy * dot * 1.12, dot, dot);
          }
        }
      }
    });
  }
  ctx.shadowBlur = 0;

  // input legends
  const rx = W * 0.79;
  INPUTS.forEach(([a, b], i) => {
    const y = H * (0.14 + i * 0.145);
    glowText(`${a} ◂`, rx, y, H * 0.085, st.input === i * 2, 'right');
    glowText(`▸ ${b}`, rx + 6, y, H * 0.085, st.input === i * 2 + 1, 'left');
  });
  glowText('SLEEP', rx, H * 0.87, H * 0.085, false, 'right');
  glowText('TAPE 2 MON', rx + 6, H * 0.87, H * 0.085, false, 'left');
}

/* ---------- knurl and brushing maps ---------- */

/** Normal map with vertical ridges, wrapped round a knob's side. */
export function drawKnurl(ridges = 90) {
  const W = 1024;
  const { c, ctx } = canvas(W, 8);
  const img = ctx.createImageData(W, 8);
  for (let x = 0; x < W; x++) {
    const ph = ((x * ridges) / W) % 1;
    // triangular ridge profile → slope
    const slope = ph < 0.5 ? 1 : -1;
    const nx = slope * 0.55;
    const nz = Math.sqrt(1 - nx * nx);
    for (let y = 0; y < 8; y++) {
      const o = (y * W + x) * 4;
      img.data[o] = Math.round((nx * 0.5 + 0.5) * 255);
      img.data[o + 1] = 128;
      img.data[o + 2] = Math.round((nz * 0.5 + 0.5) * 255);
      img.data[o + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
  return c;
}

/** Anisotropy direction map for a concentrically brushed knob face (RG = direction, B = strength). */
export function drawRadialAniso(size = 128) {
  const { c, ctx } = canvas(size, size);
  const img = ctx.createImageData(size, size);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const dx = x - size / 2 + 0.5;
      const dy = size / 2 - y - 0.5;
      const a = Math.atan2(dy, dx);
      const o = (y * size + x) * 4;
      img.data[o] = Math.round((-Math.sin(a) * 0.5 + 0.5) * 255);
      img.data[o + 1] = Math.round((Math.cos(a) * 0.5 + 0.5) * 255);
      img.data[o + 2] = 255;
      img.data[o + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
  return c;
}

/* ---------- lid, rear panel, floor shadow, studio ---------- */

/** Top cover: paint with two fields of ventilation slots over the heat sinks. */
export function drawLid() {
  const W = 1024;
  const H = Math.round((W * (MM.BODY_D - MM.PANEL_T)) / MM.W);
  const col = canvas(W, H);
  const c = col.ctx;
  c.fillStyle = '#151618';
  c.fillRect(0, 0, W, H);
  brush(c, W, H, '#1b1c1f', '#101112', 200, 31);
  const k = W / MM.W;
  c.fillStyle = '#030303';
  // slots: rows across the width above each heat sink; texture v runs front → rear
  for (const [x0, x1] of [[118, 182], [302, 364]] as const) {
    for (let z = 95; z < 360; z += 7) {
      c.beginPath();
      c.roundRect(x0 * k, H - (z - MM.PANEL_T) * k, (x1 - x0) * k, 2.6 * k, 1.3 * k);
      c.fill();
    }
  }
  return col.c;
}

/**
 * Lacquered wood for the side panels of the Titanium and Gold models (owners describe them as wood; the manual
 * shows a separate Side Panel on each side, pdf p.5). Grain runs front to back: texture u follows the depth.
 */
export function drawWood(W = 1024, H = 512) {
  const col = canvas(W, H);
  const c = col.ctx;
  const r = rng(53);
  const base = c.createLinearGradient(0, 0, 0, H);
  base.addColorStop(0, '#5a2f17');
  base.addColorStop(0.5, '#6b3a1d');
  base.addColorStop(1, '#552c15');
  c.fillStyle = base;
  c.fillRect(0, 0, W, H);
  // growth rings: long, gently wandering bands of darker and lighter wood
  for (let i = 0; i < 70; i++) {
    const y0 = r() * H;
    const amp = 2 + r() * 10;
    const freq = (0.5 + r() * 2.2) * (Math.PI * 2) / W;
    const phase = r() * Math.PI * 2;
    const dark = r() < 0.6;
    c.strokeStyle = dark ? `rgba(38,16,6,${0.1 + r() * 0.25})` : `rgba(150,86,44,${0.06 + r() * 0.16})`;
    c.lineWidth = 0.8 + r() * (dark ? 3.5 : 6);
    c.beginPath();
    for (let x = 0; x <= W; x += 8) {
      const y = y0 + Math.sin(x * freq + phase) * amp + Math.sin(x * freq * 3.1 + phase * 2) * amp * 0.25;
      if (x === 0) c.moveTo(x, y);
      else c.lineTo(x, y);
    }
    c.stroke();
  }
  // pores: short dark dashes along the grain
  for (let i = 0; i < 2600; i++) {
    const x = r() * W;
    const y = r() * H;
    c.fillStyle = `rgba(30,12,4,${0.15 + r() * 0.3})`;
    c.fillRect(x, y, 3 + r() * 14, 0.8 + r() * 0.8);
  }
  // soft lengthwise sheen variation
  for (let i = 0; i < 6; i++) {
    const y = r() * H;
    const g = c.createLinearGradient(0, y - 40, 0, y + 40);
    g.addColorStop(0, 'rgba(255,200,150,0)');
    g.addColorStop(0.5, `rgba(255,190,130,${0.04 + r() * 0.05})`);
    g.addColorStop(1, 'rgba(255,200,150,0)');
    c.fillStyle = g;
    c.fillRect(0, y - 40, W, 80);
  }
  return col.c;
}

/** The rear panel print, after the R/T drawing (pdf p.3). No maker name. */
export function drawRear(k = 4.7) {
  const W = Math.round(MM.W * k);
  const H = Math.round(MM.PANEL_H * k);
  const { c, ctx } = canvas(W, H);
  const P = (v: number) => v * k;
  ctx.fillStyle = '#17181a';
  ctx.fillRect(0, 0, W, H);
  brush(ctx, W, H, '#1d1e21', '#121314', 300, 41);
  ctx.strokeStyle = '#bdbdb7';
  ctx.fillStyle = '#d4d3cd';
  ctx.lineWidth = P(0.3);
  for (const b of REAR.boxes) {
    const [u0, v0, u1, v1] = b.box;
    ctx.strokeRect(P(u0!), P(v0!), P(u1! - u0!), P(v1! - v0!));
    ctx.fillStyle = '#17181a';
    ctx.font = `600 ${P(2)}px ${SANS}`;
    const tw = ctx.measureText(b.label).width + P(2);
    ctx.fillRect(P((u0! + u1!) / 2) - tw / 2, P(v0!) - P(1.3), tw, P(2.6));
    ctx.fillStyle = '#d4d3cd';
    text(ctx, b.label, P((u0! + u1!) / 2), P(v0!), P(2), 'center', 600, P(0.12));
  }
  // jack print rings
  for (const [u, v] of [...REAR.rca, ...REAR.svideo, ...REAR.optical]) {
    ctx.beginPath();
    ctx.arc(P(u), P(v), P(5.3), 0, Math.PI * 2);
    ctx.stroke();
  }
  const inputs = ['PHONO', 'CD', 'TUNER', 'PLAY', 'REC', 'PLAY', 'REC'];
  const rows = [25.1, 38.7, 53.7, 67.4, 81.0, 96.0, 109.6];
  inputs.forEach((s, i) => text(ctx, s, P(59), P(rows[i]!), P(1.6), 'center'));
  ['LD', 'TV/DBS', 'VCR 1 IN', 'VCR 1 OUT', 'VCR 2 IN', 'VCR 2 OUT', 'DVD IN', 'DVD OUT', 'MONITOR'].forEach((s, i) =>
    text(ctx, s, P(125.3), P([25.1, 38.7, 53.7, 67.4, 81.0, 96.0, 109.6, 123.8, 139.6][i]!), P(1.5), 'center'));
  ['RF LD', 'CD', 'TV/DBS', 'DVD', 'CD', 'MD PLAY', 'MD REC', 'LD', 'TV/DBS', 'DVD'].forEach((s, i) =>
    text(ctx, s, P(40), P([25.1, 38.7, 53.7, 67.4, 82.4, 96.0, 109.6, 123.8, 138.3, 151.9][i]!), P(1.5), 'center'));
  // speaker area legends
  text(ctx, 'MAIN', P(193.6), P(17), P(2.2), 'center', 600);
  text(ctx, 'CENTER  A · B', P(264.6), P(17), P(2.2), 'center', 600);
  text(ctx, 'FRONT', P(193.6), P(66), P(2.2), 'center', 600);
  text(ctx, 'REAR (SURROUND)', P(264.6), P(66), P(2.2), 'center', 600);
  text(ctx, 'CAUTION: SEE INSTRUCTION MANUAL FOR CORRECT SETTING.', P(242), P(99.5), P(1.5));
  for (const u of [180.7, 251.6]) for (const v of [31.9, 75.5]) text(ctx, '+', P(u - 8), P(v), P(2.4), 'center', 600);
  for (const u of [180.7, 251.6]) for (const v of [53.7, 91.9]) text(ctx, '−', P(u - 8), P(v), P(2.4), 'center', 600);
  ['PRE OUT', 'MAIN IN', 'CENTER', 'SUBWOOFER', '', 'FRONT', 'REAR'].forEach((s, i) =>
    text(ctx, s, P([218.9, 233.9, 248.9, 262.6, 277.6, 291.2, 303.5][i]!), P(113.5), P(1.4)));
  // impedance table
  ctx.strokeRect(P(377), P(16), P(38), P(16));
  for (let i = 1; i < 4; i++) ctx.strokeRect(P(377), P(34 + i * 6), P(38), P(0.01));
  text(ctx, 'SET BEFORE POWER ON', P(396.2), P(14), P(1.6), 'center', 600);
  // rating plate (model only)
  const [r0, r1, r2, r3] = REAR.rating;
  ctx.strokeRect(P(r0), P(r1), P(r2 - r0), P(r3 - r1));
  text(ctx, 'MODEL NO. DSP-A1', P((r0 + r2) / 2), P(r1 + 5), P(2.2), 'center', 600);
  text(ctx, '110/120/220/240 V  50/60Hz', P((r0 + r2) / 2), P(r1 + 10), P(1.7));
  text(ctx, 'VOLTAGE SELECTOR', P(REAR.voltage[0]), P(REAR.voltage[1] - 13), P(1.6), 'center', 600);
  text(ctx, 'SWITCHED', P(379.9), P(REAR.outletV - 13), P(1.6), 'center', 600);
  text(ctx, '100W MAX. TOTAL', P(379.9), P(REAR.outletV + 13), P(1.5));
  text(ctx, 'UNSWITCHED', P(408.5), P(REAR.outletV - 13), P(1.6), 'center', 600);
  text(ctx, '200W MAX.', P(408.5), P(REAR.outletV + 13), P(1.5));
  text(ctx, 'PAL / NTSC', P(176), P(141), P(1.5));
  // screws
  ctx.fillStyle = '#5c5d5f';
  for (const [u, v] of [[6, 6], [217, 6], [429, 6], [6, 164], [429, 164], [165, 164], [318, 88], [432, 88]] as const) {
    ctx.beginPath();
    ctx.arc(P(u), P(v), P(2.2), 0, Math.PI * 2);
    ctx.fill();
  }
  return c;
}

/** Soft contact shadow: a blurred rounded rectangle, drawn with canvas shadows (works everywhere). */
export function drawShadow() {
  // used as an alphaMap, which reads the green channel: white = shadow
  const S = 256;
  const { c, ctx } = canvas(S, S);
  ctx.fillStyle = '#000';
  ctx.fillRect(0, 0, S, S);
  ctx.shadowColor = '#fff';
  ctx.shadowBlur = 30;
  ctx.shadowOffsetX = S * 4;
  ctx.fillStyle = '#fff';
  ctx.beginPath();
  ctx.roundRect(S * 0.18 - S * 4, S * 0.19, S * 0.64, S * 0.62, 14);
  ctx.fill();
  return c;
}

/**
 * A small studio environment (equirectangular): dark room, a big soft key box front-left, a
 * strip light behind-right for the rim, a broad overhead panel and a faint floor bounce.
 */
export function drawStudio() {
  const W = 512;
  const H = 256;
  const { c, ctx } = canvas(W, H);
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, '#2a2c30');
  g.addColorStop(0.5, '#141518');
  g.addColorStop(0.62, '#0c0c0d');
  g.addColorStop(1, '#060606');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
  const soft = (x: number, y: number, w: number, h: number, color: string, blur: number) => {
    ctx.save();
    ctx.shadowColor = color;
    ctx.shadowBlur = blur;
    ctx.fillStyle = color;
    ctx.fillRect(x, y, w, h);
    ctx.restore();
  };
  // three's equirect: +z (towards the viewer) is u = 0.75, −z is u = 0.25, +x is u = 0.5; v = 0 is straight up
  soft(W * 0.6, H * 0.16, W * 0.22, H * 0.26, '#fffaf2', 30); // big key softbox, in front, above, a little left
  soft(W * 0.86, H * 0.22, W * 0.06, H * 0.2, '#e6ecf5', 16); // narrow front-left fill strip
  soft(W * 0.36, H * 0.18, W * 0.05, H * 0.32, '#dfe9ff', 14); // rim strip, behind right
  soft(W * 0.0, H * 0.0, W, H * 0.08, '#9a9ca0', 30); // overhead
  soft(W * 0.0, H * 0.66, W, H * 0.06, '#242424', 30); // floor bounce
  // a large bounce card low in front: what the faceplate reflects when seen from slightly above
  soft(W * 0.56, H * 0.53, W * 0.34, H * 0.1, '#85878b', 40);
  soft(W * 0.64, H * 0.55, W * 0.16, H * 0.05, '#d4d6d8', 24);
  return c;
}
