/*
 * Procedural canvas helpers for 3D views. Everything is drawn in code: no image files.
 * No three.js imports, so a poster or a worker could reuse them. Wrap the canvases with `stage.texture()`.
 */

/** Seeded random in [0, 1), so every build looks the same. */
export function rng(seed = 7) {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

/** A canvas and its 2D context. Use power-of-two sizes for textures that repeat or mipmap well. */
export function canvas(w: number, h: number) {
  const c = document.createElement('canvas');
  c.width = Math.max(1, Math.round(w));
  c.height = Math.max(1, Math.round(h));
  const ctx = c.getContext('2d')!;
  return { c, ctx };
}

export const SANS = '"IBM Plex Sans", "Helvetica Neue", Arial, sans-serif';
export const CONDENSED = '"Arial Narrow", "IBM Plex Sans Condensed", "Helvetica Neue", Arial, sans-serif';

/** Roughness and metalness in one colour: G = roughness, B = metalness (three.js convention). */
export const orm = (rough: number, metal: number) =>
  `rgb(255,${Math.round(Math.min(1, Math.max(0, rough)) * 255)},${Math.round(Math.min(1, Math.max(0, metal)) * 255)})`;

type Ctx = CanvasRenderingContext2D & { letterSpacing?: string };

/** Silk-screen style text, centred vertically on y. `spacing` is letter spacing in canvas px. */
export function text(ctx: CanvasRenderingContext2D, s: string, x: number, y: number, size: number,
  align: CanvasTextAlign = 'center', weight = 500, spacing = 0, family = SANS) {
  const c = ctx as Ctx;
  c.font = `${weight} ${size}px ${family}`;
  c.textAlign = align;
  c.textBaseline = 'middle';
  if (spacing && 'letterSpacing' in c) c.letterSpacing = `${spacing}px`;
  c.fillText(s, x, y);
  if (spacing && 'letterSpacing' in c) c.letterSpacing = '0px';
}

/** Horizontal brushing: many faint streaks, drawn as lines (fast, no per-pixel loops). */
export function brush(ctx: CanvasRenderingContext2D, w: number, h: number, a: string, b: string, n: number, seed: number) {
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

/** Fine speckle for paint and plastics (cheap: rectangles, not pixels). */
export function speckle(ctx: CanvasRenderingContext2D, w: number, h: number, color: string, n: number, seed: number, size = 1.2) {
  const r = rng(seed);
  ctx.fillStyle = color;
  for (let i = 0; i < n; i++) {
    ctx.globalAlpha = 0.05 + r() * 0.12;
    ctx.fillRect(r() * w, r() * h, size, size);
  }
  ctx.globalAlpha = 1;
}

/** A printed label on a transparent ground. Sizes in mm, `k` canvas px per mm. */
export function drawLabel(s: string, wmm: number, hmm: number, color: string, sizeMm: number, k = 12, weight = 500) {
  const { c, ctx } = canvas(wmm * k, hmm * k);
  ctx.fillStyle = color;
  text(ctx, s, c.width / 2, c.height / 2, sizeMm * k, 'center', weight, 0.3 * k);
  return c;
}

/** Normal map with vertical ridges, to wrap round a knob's side (repeat it in u). */
export function drawKnurl(ridges = 90, depth = 0.55) {
  const W = 1024;
  const { c, ctx } = canvas(W, 8);
  const img = ctx.createImageData(W, 8);
  for (let x = 0; x < W; x++) {
    const ph = ((x * ridges) / W) % 1;
    const slope = ph < 0.5 ? 1 : -1;
    const nx = slope * depth;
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

/** Anisotropy direction map for a concentrically brushed disc (RG = direction, B = strength). */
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

/** Lacquered wood, grain along u. */
export function drawWood(W = 1024, H = 512, seed = 53) {
  const col = canvas(W, H);
  const c = col.ctx;
  const r = rng(seed);
  c.fillStyle = '#62341a';
  c.fillRect(0, 0, W, H);
  for (let i = 0; i < 70; i++) {
    const y0 = r() * H;
    const amp = 2 + r() * 10;
    const freq = ((0.5 + r() * 2.2) * (Math.PI * 2)) / W;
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
  for (let i = 0; i < 2600; i++) {
    c.fillStyle = `rgba(30,12,4,${0.15 + r() * 0.3})`;
    c.fillRect(r() * W, r() * H, 3 + r() * 14, 0.8 + r() * 0.8);
  }
  for (let i = 0; i < 6; i++) {
    const y = r() * H;
    c.fillStyle = `rgba(255,190,130,${0.03 + r() * 0.04})`;
    c.fillRect(0, y - 30, W, 60);
  }
  return col.c;
}

/** Soft contact shadow, used as an alphaMap (white = shadow). `inset` is the margin around the footprint. */
export function drawShadow(size = 256, inset = 0.18) {
  const { c, ctx } = canvas(size, size);
  ctx.fillStyle = '#000';
  ctx.fillRect(0, 0, size, size);
  ctx.shadowColor = '#fff';
  ctx.shadowBlur = size * 0.12;
  ctx.shadowOffsetX = size * 4;
  ctx.fillStyle = '#fff';
  ctx.beginPath();
  ctx.roundRect(size * inset - size * 4, size * (inset + 0.01), size * (1 - 2 * inset), size * (1 - 2 * inset - 0.02), size * 0.055);
  ctx.fill();
  return c;
}

/**
 * A small studio environment (equirectangular): dark room, a big soft key box front-left, a strip light
 * behind-right for the rim, an overhead panel and a faint floor bounce.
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
  // three's equirect: +z (towards the viewer) is u = 0.75, -z is u = 0.25, +x is u = 0.5; v = 0 is straight up
  soft(W * 0.6, H * 0.16, W * 0.22, H * 0.26, '#fffaf2', 30);
  soft(W * 0.86, H * 0.22, W * 0.06, H * 0.2, '#e6ecf5', 16);
  soft(W * 0.36, H * 0.18, W * 0.05, H * 0.32, '#dfe9ff', 14);
  soft(W * 0.1, H * 0.2, W * 0.12, H * 0.2, '#b8bcc4', 26);
  soft(0, 0, W, H * 0.08, '#9a9ca0', 30);
  soft(0, H * 0.66, W, H * 0.06, '#242424', 30);
  soft(W * 0.56, H * 0.53, W * 0.34, H * 0.1, '#85878b', 40);
  soft(W * 0.64, H * 0.55, W * 0.16, H * 0.05, '#d4d6d8', 24);
  return c;
}
