/*
 * Self-contained PBR materials and procedural power-of-two canvas textures for DSP-A1 part packages.
 * All textures use sRGB color space and anisotropy 8 for sharp markings at grazing angles.
 * Every created Material and Texture is registered in a PartResources bag for complete GPU disposal.
 */
import {
  CanvasTexture,
  ClampToEdgeWrapping,
  DoubleSide,
  LinearMipmapLinearFilter,
  MeshPhysicalMaterial,
  MeshStandardMaterial,
  RepeatWrapping,
  SRGBColorSpace,
  type Material,
  type Texture,
} from 'three';
import type { BandColor } from './resistorCode.ts';

export class PartResources {
  readonly materials: Material[] = [];
  readonly textures: Texture[] = [];

  mat<T extends Material>(m: T): T {
    this.materials.push(m);
    return m;
  }

  tex(canvas: HTMLCanvasElement, opts?: { repeat?: boolean; srgb?: boolean; aniso?: number }): CanvasTexture {
    const t = new CanvasTexture(canvas);
    t.colorSpace = opts?.srgb === false ? '' : SRGBColorSpace;
    t.anisotropy = opts?.aniso ?? 8;
    t.minFilter = LinearMipmapLinearFilter;
    t.generateMipmaps = true;
    if (opts?.repeat) {
      t.wrapS = RepeatWrapping;
      t.wrapT = RepeatWrapping;
    } else {
      t.wrapS = ClampToEdgeWrapping;
      t.wrapT = ClampToEdgeWrapping;
    }
    t.needsUpdate = true;
    this.textures.push(t);
    return t;
  }

  dispose(): void {
    for (const t of this.textures) t.dispose();
    for (const m of this.materials) m.dispose();
    this.textures.length = 0;
    this.materials.length = 0;
  }
}

function makeCanvas(w: number, h: number): [HTMLCanvasElement, CanvasRenderingContext2D] {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const ctx = c.getContext('2d')!;
  return [c, ctx];
}

// ---------- Common PBR Material Factories ----------

/** Tinned copper / matte-bright solder-coated wire and IC pins. */
export function tinnedLeadMat(res: PartResources): MeshStandardMaterial {
  return res.mat(
    new MeshStandardMaterial({
      color: 0xd8dde4,
      metalness: 0.92,
      roughness: 0.24,
    }),
  );
}

/** Nickel-plated brass (crystal cans, fuse end caps, TO-220/TO-3P collector tab). */
export function nickelMetalMat(res: PartResources, roughness = 0.26): MeshStandardMaterial {
  return res.mat(
    new MeshStandardMaterial({
      color: 0xd4d9df,
      metalness: 0.94,
      roughness,
    }),
  );
}

/** Brushed aluminium (electrolytic can top deck, potentiometer shaft). */
export function brushedAlumMat(res: PartResources): MeshStandardMaterial {
  const [c, ctx] = makeCanvas(256, 256);
  ctx.fillStyle = '#c8ced6';
  ctx.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 2) {
    const shade = 192 + Math.floor(Math.sin(y * 1.7) * 14 + ((y * 37) % 15) - 7);
    ctx.fillStyle = `rgb(${shade},${shade + 2},${shade + 5})`;
    ctx.fillRect(0, y, 256, 1);
  }
  const map = res.tex(c, { repeat: true });
  return res.mat(
    new MeshStandardMaterial({
      map,
      metalness: 0.88,
      roughness: 0.3,
    }),
  );
}

/** Enamelled magnet wire (copper coils). */
export function enamelledCopperMat(res: PartResources): MeshStandardMaterial {
  return res.mat(
    new MeshStandardMaterial({
      color: 0xc56b32,
      metalness: 0.86,
      roughness: 0.24,
    }),
  );
}

/** Matte black semiconductor epoxy resin (TO-92, TO-220, TO-3P, DIP, SIP, SOP, QFP). */
export function epoxyBlackMat(res: PartResources, roughness = 0.56): MeshStandardMaterial {
  return res.mat(
    new MeshStandardMaterial({
      color: 0x202227,
      metalness: 0.04,
      roughness,
    }),
  );
}

/** Dark charcoal ferrite core or rubber capacitor bung. */
export function darkRubberMat(res: PartResources): MeshStandardMaterial {
  return res.mat(
    new MeshStandardMaterial({
      color: 0x1a1c20,
      metalness: 0.02,
      roughness: 0.82,
    }),
  );
}

/** Matte ceramic cement body (power wirewound / dual emitter resistor). */
export function ceramicWhiteMat(res: PartResources): MeshStandardMaterial {
  return res.mat(
    new MeshStandardMaterial({
      color: 0xeae7de,
      metalness: 0.0,
      roughness: 0.78,
    }),
  );
}

/** Clear borosilicate glass tube (5x20 mm fuse). */
export function clearGlassMat(res: PartResources): MeshPhysicalMaterial {
  return res.mat(
    new MeshPhysicalMaterial({
      color: 0xf4f8fc,
      metalness: 0.0,
      roughness: 0.08,
      transmission: 0.82,
      transparent: true,
      opacity: 0.42,
      ior: 1.48,
      thickness: 0.12,
      depthWrite: false,
      side: DoubleSide,
    }),
  );
}

/** Warm amber-orange diode glass (DO-35 1SS133 / MTZJ zeners). */
export function amberGlassMat(res: PartResources): MeshPhysicalMaterial {
  return res.mat(
    new MeshPhysicalMaterial({
      color: 0xe66a22,
      metalness: 0.04,
      roughness: 0.14,
      clearcoat: 0.9,
      clearcoatRoughness: 0.1,
      transparent: true,
      opacity: 0.78,
    }),
  );
}

/** Satin or gloss dipped resin (film / ceramic / mica / resonator). */
export function resinCoatMat(res: PartResources, color: number, roughness = 0.28): MeshStandardMaterial {
  return res.mat(
    new MeshStandardMaterial({
      color,
      metalness: 0.02,
      roughness,
    }),
  );
}

// ---------- Procedural Canvas Textures ----------

/**
 * Axial resistor body texture with exact IEC 60062 colour bands mapped along V (LatheGeometry maps V from 0 to 1 along profile).
 * Lathe profile starts at bottom cap (v=0) and goes to top cap (v=1); after rotating body horizontal along X,
 * v=0 is left (-X) and v=1 is right (+X).
 */
export function resistorBandMat(
  res: PartResources,
  bodyHex: string,
  bands: readonly BandColor[],
  matte = false,
): MeshStandardMaterial {
  const [c, ctx] = makeCanvas(256, 512);
  // Base lacquer coat
  ctx.fillStyle = bodyHex;
  ctx.fillRect(0, 0, 256, 512);

  // Subtle lacquer grain so body reads as real coated ceramic, not flat colour
  ctx.fillStyle = 'rgba(0,0,0,0.035)';
  for (let y = 0; y < 512; y += 4) {
    if ((y * 13) % 7 === 0) ctx.fillRect(0, y, 256, 2);
  }

  // Band positions along V (y=0 is top of canvas = v=1 = +X right; y=512 is bottom = v=0 = -X left).
  // With height-linear V UVs on the dogbone lathe, keep bands neatly inside [0.20, 0.80] so they sit cleanly
  // on the inner shoulders and waist without spilling over the end caps.
  const n = bands.length;
  let centersV: number[];
  let bandW: number;
  if (n === 1) {
    centersV = [0.5];
    bandW = 0.095;
  } else if (n === 5) {
    centersV = [0.22, 0.34, 0.46, 0.58, 0.77];
    bandW = 0.062;
  } else {
    // 4-band standard: first 3 spaced evenly, tolerance band slightly offset right
    centersV = [0.25, 0.39, 0.53, 0.75];
    bandW = 0.074;
  }

  for (let i = 0; i < n; i++) {
    const b = bands[i]!;
    const vCenter = centersV[i] ?? 0.5;
    // Canvas y = (1 - v) * H
    const yTop = Math.round((1 - (vCenter + bandW / 2)) * 512);
    const pxH = Math.round(bandW * 512);
    ctx.fillStyle = b.hex;
    ctx.fillRect(0, yTop, 256, pxH);
    // Thin crisp edge highlight for metallic gold/silver bands
    if (b.metallic) {
      const grad = ctx.createLinearGradient(0, yTop, 256, yTop);
      grad.addColorStop(0, 'rgba(255,255,255,0.18)');
      grad.addColorStop(0.35, 'rgba(255,255,255,0.42)');
      grad.addColorStop(0.7, 'rgba(0,0,0,0.12)');
      grad.addColorStop(1, 'rgba(255,255,255,0.18)');
      ctx.fillStyle = grad;
      ctx.fillRect(0, yTop, 256, pxH);
    }
    // Micro bevel shadow at paint edge
    ctx.fillStyle = 'rgba(0,0,0,0.18)';
    ctx.fillRect(0, yTop, 256, 2);
    ctx.fillRect(0, yTop + pxH - 2, 256, 2);
  }

  const map = res.tex(c);
  return res.mat(
    new MeshStandardMaterial({
      map,
      metalness: 0.04,
      roughness: matte ? 0.62 : 0.34,
    }),
  );
}

/** SMD chip resistor top glaze with sharp white EIA value code (e.g. "103", "4R7", "000"). */
export function chipResistorTopMat(res: PartResources, code: string, precisionBlue = false): MeshStandardMaterial {
  const [c, ctx] = makeCanvas(256, 128);
  ctx.fillStyle = precisionBlue ? '#1b3556' : '#181a1f';
  ctx.fillRect(0, 0, 256, 128);
  // Subtle glassy border
  ctx.strokeStyle = 'rgba(255,255,255,0.08)';
  ctx.lineWidth = 4;
  ctx.strokeRect(4, 4, 248, 120);

  ctx.fillStyle = '#f2f4f8';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  const fontSize = code.length >= 4 ? 64 : 74;
  ctx.font = `700 ${fontSize}px "IBM Plex Mono", ui-monospace, monospace`;
  ctx.fillText(code, 128, 66);

  const map = res.tex(c);
  return res.mat(
    new MeshStandardMaterial({
      map,
      metalness: 0.05,
      roughness: 0.25,
    }),
  );
}

/** Transparent ink decal for white ceramic power resistors ("5W 0.22Ω J" or "5W 0.22Ω×2"). */
export function ceramicPrintMat(res: PartResources, line1: string, line2?: string): MeshStandardMaterial {
  const [c, ctx] = makeCanvas(512, 256);
  ctx.clearRect(0, 0, 512, 256);
  ctx.fillStyle = '#242529';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  if (line2) {
    ctx.font = '700 54px "IBM Plex Mono", ui-monospace, monospace';
    ctx.fillText(line1, 256, 98);
    ctx.font = '600 44px "IBM Plex Mono", ui-monospace, monospace';
    ctx.fillText(line2, 256, 166);
  } else {
    ctx.font = '700 58px "IBM Plex Mono", ui-monospace, monospace';
    ctx.fillText(line1, 256, 128);
  }
  const map = res.tex(c);
  return res.mat(
    new MeshStandardMaterial({
      map,
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -2,
      metalness: 0.0,
      roughness: 0.72,
    }),
  );
}

/**
 * Electrolytic capacitor PVC heat-shrink sleeve wrap texture.
 * Three.js LatheGeometry maps phi = u * 2*PI with (x = r*sin(phi), z = r*cos(phi)):
 * - u = 0.00 / 1.00 -> +Z (front face toward viewer!)
 * - u = 0.25        -> +X (right side, directly above the shorter minus lead!)
 * - u = 0.50        -> -Z (back face)
 * - u = 0.75        -> -X (left side, above the longer plus lead)
 *
 * We place the minus polarity stripe at u = 0.25 (x = 256) and print crisp capacitance/voltage
 * markings at u = 0.03 (front-right, wrapping seamlessly across x=0/1024) and u = 0.58 (back).
 */
export function electrolyticSleeveMat(
  res: PartResources,
  opts: {
    value: string;
    volts: string;
    bipolar?: boolean;
    large?: boolean;
  },
): MeshStandardMaterial {
  const [c, ctx] = makeCanvas(1024, 512);
  const bg = opts.bipolar ? '#1a6b44' : opts.large ? '#17191f' : '#1b2c4c';
  const stripeBg = opts.large ? '#dec68c' : '#dde3ec';
  const stripeInk = '#16181e';
  const textColor = opts.bipolar ? '#f2e2a0' : opts.large ? '#edd89f' : '#eaf0fa';

  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, 1024, 512);

  // Subtle metallic PVC sheen
  const sheen = ctx.createLinearGradient(0, 0, 1024, 0);
  sheen.addColorStop(0, 'rgba(255,255,255,0.06)');
  sheen.addColorStop(0.5, 'rgba(255,255,255,0.02)');
  sheen.addColorStop(1, 'rgba(255,255,255,0.06)');
  ctx.fillStyle = sheen;
  ctx.fillRect(0, 0, 1024, 512);

  // Minus polarity stripe at x = 256 (U = 0.25 -> +X right side, directly over the minus lead!)
  if (!opts.bipolar) {
    const sx = 256;
    const sw = 108;
    ctx.fillStyle = stripeBg;
    ctx.fillRect(sx - sw / 2, 0, sw, 512);
    // Bold minus boxes + downward arrows pointing to the minus lead
    ctx.fillStyle = stripeInk;
    for (const cy of [118, 256, 394]) {
      ctx.fillRect(sx - 22, cy - 8, 44, 16);
      ctx.beginPath();
      ctx.moveTo(sx - 18, cy + 22);
      ctx.lineTo(sx + 18, cy + 22);
      ctx.lineTo(sx, cy + 44);
      ctx.closePath();
      ctx.fill();
    }
  } else {
    // Bipolar NP / BP vertical band
    ctx.fillStyle = 'rgba(242, 226, 160, 0.22)';
    ctx.fillRect(216, 0, 80, 512);
    ctx.fillStyle = textColor;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = '800 54px "IBM Plex Sans", sans-serif';
    ctx.fillText('NP', 256, 165);
    ctx.fillText('BP', 256, 345);
  }

  // Helper to draw label block wrapped safely across x = 0 / 1024 seam
  const drawLabelBlock = (cx: number) => {
    ctx.fillStyle = textColor;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    for (const ox of [cx, cx - 1024, cx + 1024]) {
      if (ox < -220 || ox > 1244) continue;
      ctx.font = '700 62px "IBM Plex Sans", sans-serif';
      ctx.fillText(opts.value, ox, 178);
      ctx.font = '700 54px "IBM Plex Mono", monospace';
      ctx.fillText(opts.volts, ox, 260);
      ctx.font = '600 32px "IBM Plex Mono", monospace';
      ctx.globalAlpha = 0.84;
      ctx.fillText(opts.bipolar ? 'NON-POLAR 85°C' : opts.large ? 'AUDIO 85°C (M)' : '85°C (M)', ox, 336);
      ctx.globalAlpha = 1;
    }
  };

  // Front face (u = 0.02 -> x = 20, visible right beside the minus stripe at x = 256!) and back face (x = 640)
  drawLabelBlock(24);
  drawLabelBlock(640);

  const map = res.tex(c, { repeat: true });
  return res.mat(
    new MeshStandardMaterial({
      map,
      metalness: 0.14,
      roughness: 0.28,
    }),
  );
}

/** Stamped aluminium top deck of an electrolytic capacitor with realistic K-vent or X-vent score lines. */
export function electrolyticVentTopMat(res: PartResources, style: 'K' | 'X' = 'K'): MeshStandardMaterial {
  const [c, ctx] = makeCanvas(512, 512);
  const cx = 256;
  const cy = 256;
  // Radial brushed aluminium sheen
  const grad = ctx.createRadialGradient(cx - 40, cy - 40, 20, cx, cy, 256);
  grad.addColorStop(0, '#e3e8ee');
  grad.addColorStop(0.55, '#c4cbd4');
  grad.addColorStop(1, '#9ea6b2');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 512, 512);

  // Subtle concentric lathe spinning rings
  ctx.strokeStyle = 'rgba(255,255,255,0.16)';
  ctx.lineWidth = 2;
  for (let r = 24; r < 240; r += 10) {
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.stroke();
  }

  // Scored safety vent grooves (dark crease + bright bevel edge)
  const drawScore = (x1: number, y1: number, x2: number, y2: number) => {
    ctx.strokeStyle = 'rgba(40,45,54,0.72)';
    ctx.lineWidth = 10;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();

    ctx.strokeStyle = 'rgba(255,255,255,0.55)';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(x1 + 3, y1 + 3);
    ctx.lineTo(x2 + 3, y2 + 3);
    ctx.stroke();
  };

  if (style === 'X') {
    drawScore(110, 110, 402, 402);
    drawScore(402, 110, 110, 402);
  } else {
    // Classic Japanese K-vent (vertical spine + two diagonal arms)
    drawScore(220, 86, 220, 426);
    drawScore(220, 256, 388, 120);
    drawScore(220, 256, 388, 392);
  }

  const map = res.tex(c);
  return res.mat(
    new MeshStandardMaterial({
      map,
      metalness: 0.88,
      roughness: 0.28,
    }),
  );
}

/** Coin backup supercapacitor top face (C21: 5.5V 0.047F + / -). */
export function coinBackupTopMat(res: PartResources, marking: string): MeshStandardMaterial {
  const [c, ctx] = makeCanvas(512, 512);
  ctx.fillStyle = '#1b2d26';
  ctx.fillRect(0, 0, 512, 512);
  // Inner brushed metal cap ring
  const grad = ctx.createRadialGradient(236, 236, 10, 256, 256, 200);
  grad.addColorStop(0, '#dde2e8');
  grad.addColorStop(1, '#a9b2bc');
  ctx.fillStyle = grad;
  ctx.beginPath();
  ctx.arc(256, 256, 198, 0, Math.PI * 2);
  ctx.fill();

  ctx.strokeStyle = '#33403b';
  ctx.lineWidth = 10;
  ctx.stroke();

  ctx.fillStyle = '#1d2228';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = '700 44px "IBM Plex Mono", monospace';
  ctx.fillText(marking, 256, 215);
  ctx.font = '600 32px "IBM Plex Sans", sans-serif';
  ctx.fillText('BACKUP CAP', 256, 278);

  // Polarity signs on left (-) and right (+)
  ctx.font = '800 54px "IBM Plex Sans", sans-serif';
  ctx.fillStyle = '#9e2620';
  ctx.fillText('+', 130, 345);
  ctx.fillStyle = '#1d2228';
  ctx.fillText('−', 382, 345);

  const map = res.tex(c);
  return res.mat(
    new MeshStandardMaterial({
      map,
      metalness: 0.65,
      roughness: 0.34,
    }),
  );
}

/** Non-polar capacitor (film box, dipped film, ceramic disc, silver mica) transparent ink decal. */
export function capPrintMat(
  res: PartResources,
  _bgHex: string,
  inkHex: string,
  line1: string,
  line2?: string,
  roughness = 0.32,
): MeshStandardMaterial {
  const [c, ctx] = makeCanvas(512, 512);
  ctx.clearRect(0, 0, 512, 512);
  ctx.fillStyle = inkHex;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = '700 92px "IBM Plex Mono", monospace';
  ctx.fillText(line1, 256, line2 ? 210 : 256);
  if (line2) {
    ctx.font = '700 58px "IBM Plex Mono", monospace';
    ctx.fillText(line2, 256, 314);
  }
  const map = res.tex(c);
  return res.mat(
    new MeshStandardMaterial({
      map,
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -2,
      metalness: 0.02,
      roughness,
    }),
  );
}

/** Transparent laser-etched / white-inked semiconductor epoxy face decal (zero seam against bevelled epoxy). */
export function semiLegendMat(
  res: PartResources,
  opts: {
    line1: string;
    line2?: string;
    pin1Dot?: boolean;
    /** Optional bottom legend (e.g. "+  ~  ~  -" on SIP bridge rectifier). */
    bottomLegend?: string;
    /** Orientation: 'tall' for upright transistors/SIP, 'wide' for DIP/SOP, 'square' for QFP. */
    aspect?: 'tall' | 'wide' | 'square';
  },
): MeshStandardMaterial {
  const w = 512;
  const h = opts.aspect === 'wide' ? 256 : 512;
  const [c, ctx] = makeCanvas(w, h);
  ctx.clearRect(0, 0, w, h);

  // Optional recessed pin-1 dot in bottom-left
  if (opts.pin1Dot) {
    const dotX = opts.aspect === 'wide' ? 68 : 88;
    const dotY = opts.aspect === 'wide' ? h - 54 : h - 88;
    ctx.fillStyle = 'rgba(10, 12, 16, 0.72)';
    ctx.beginPath();
    ctx.arc(dotX, dotY, 22, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = 'rgba(220,226,236,0.7)';
    ctx.lineWidth = 4;
    ctx.stroke();
  }

  // Crisp light-grey laser/silk marking
  ctx.fillStyle = '#d4dae4';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  const maxChars = Math.max(opts.line1.length, 4);
  const baseSize = opts.aspect === 'wide' ? 68 : 82;
  const fontSize = Math.max(32, Math.min(baseSize, Math.floor((w * 0.82) / (maxChars * 0.6))));
  ctx.font = `700 ${fontSize}px "IBM Plex Mono", monospace`;
  const cy = opts.line2 ? h * 0.42 : opts.bottomLegend ? h * 0.44 : h * 0.5;
  ctx.fillText(opts.line1, w / 2, cy);

  if (opts.line2) {
    ctx.fillStyle = '#aeb6c4';
    ctx.font = `600 ${Math.round(fontSize * 0.6)}px "IBM Plex Mono", monospace`;
    ctx.fillText(opts.line2, w / 2, h * 0.64);
  }

  if (opts.bottomLegend) {
    ctx.fillStyle = '#e2e8f2';
    ctx.font = '700 48px "IBM Plex Mono", monospace';
    ctx.fillText(opts.bottomLegend, w / 2, h * 0.84);
  }

  const map = res.tex(c);
  return res.mat(
    new MeshStandardMaterial({
      map,
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -2,
      metalness: 0.04,
      roughness: 0.48,
    }),
  );
}

/** Axial diode cylindrical body with crisp cathode band near the +X (right) end. */
export function diodeBandMat(
  res: PartResources,
  opts: { bodyHex: string; bandHex: string; transparent?: boolean; opacity?: number; marking?: string },
): MeshStandardMaterial {
  const [c, ctx] = makeCanvas(256, 512);
  ctx.fillStyle = opts.bodyHex;
  ctx.fillRect(0, 0, 256, 512);
  // Cathode band near v=0.80 (+X right end -> y near 0.20*512)
  const yBand = Math.round(512 * 0.14);
  const hBand = Math.round(512 * 0.16);
  ctx.fillStyle = opts.bandHex;
  ctx.fillRect(0, yBand, 256, hBand);

  if (opts.marking) {
    ctx.save();
    ctx.translate(128, 330);
    ctx.rotate(-Math.PI / 2);
    ctx.fillStyle = opts.bandHex;
    ctx.globalAlpha = 0.72;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = '700 32px "IBM Plex Mono", monospace';
    ctx.fillText(opts.marking.slice(0, 10), 0, 0);
    ctx.restore();
  }

  const map = res.tex(c);
  return res.mat(
    new MeshStandardMaterial({
      map,
      metalness: 0.08,
      roughness: opts.transparent ? 0.16 : 0.44,
      transparent: opts.transparent ?? false,
      opacity: opts.opacity ?? 1,
    }),
  );
}

/** PCB relay top transparent silk-screen legend with model number, coil rating, and contact schematic. */
export function relayTopMat(res: PartResources, model: string, subLabel: string): MeshStandardMaterial {
  const [c, ctx] = makeCanvas(512, 256);
  ctx.clearRect(0, 0, 512, 256);
  ctx.strokeStyle = 'rgba(226,230,238,0.22)';
  ctx.lineWidth = 3;
  ctx.strokeRect(12, 12, 488, 232);

  ctx.fillStyle = '#e8ecf4';
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  ctx.font = '700 42px "IBM Plex Mono", monospace';
  ctx.fillText(model.slice(0, 14), 32, 68);
  ctx.fillStyle = '#bcc4d2';
  ctx.font = '600 30px "IBM Plex Mono", monospace';
  ctx.fillText(`${subLabel}  5A 250V~`, 32, 118);

  // Coil + DPDT contact schematic diagram
  ctx.strokeStyle = '#d4dae4';
  ctx.lineWidth = 4;
  ctx.strokeRect(36, 162, 54, 42);
  ctx.beginPath();
  ctx.moveTo(36, 204);
  ctx.lineTo(90, 162);
  ctx.stroke();
  ctx.setLineDash([6, 6]);
  ctx.beginPath();
  ctx.moveTo(96, 183);
  ctx.lineTo(154, 183);
  ctx.stroke();
  ctx.setLineDash([]);
  for (const ox of [164, 290]) {
    ctx.beginPath();
    ctx.moveTo(ox, 183);
    ctx.lineTo(ox + 26, 183);
    ctx.lineTo(ox + 68, 162);
    ctx.moveTo(ox + 72, 174);
    ctx.lineTo(ox + 96, 174);
    ctx.stroke();
  }

  const map = res.tex(c);
  return res.mat(
    new MeshStandardMaterial({
      map,
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -2,
      metalness: 0.05,
      roughness: 0.34,
    }),
  );
}

/** Transparent laser-stamped crystal frequency decal for top of HC-49/S metal can. */
export function crystalTopMat(res: PartResources, freq: string): MeshStandardMaterial {
  const [c, ctx] = makeCanvas(512, 256);
  ctx.clearRect(0, 0, 512, 256);
  ctx.fillStyle = '#20242c';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = '700 62px "IBM Plex Mono", monospace';
  ctx.fillText(freq.slice(0, 12), 256, 128);

  const map = res.tex(c);
  return res.mat(
    new MeshStandardMaterial({
      map,
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -2,
      metalness: 0.2,
      roughness: 0.45,
    }),
  );
}

/** Fuse end-cap metal with stamped amperage rating. */
export function fuseCapMat(res: PartResources, rating: string): MeshStandardMaterial {
  const [c, ctx] = makeCanvas(512, 256);
  const grad = ctx.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0, '#c8cfd8');
  grad.addColorStop(0.5, '#e6ebf2');
  grad.addColorStop(1, '#b8c0ca');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 512, 256);

  ctx.fillStyle = '#363c46';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = '700 44px "IBM Plex Mono", monospace';
  ctx.fillText(rating.slice(0, 12), 256, 128);

  const map = res.tex(c);
  return res.mat(
    new MeshStandardMaterial({
      map,
      metalness: 0.92,
      roughness: 0.22,
    }),
  );
}

/** 24 mm reference coin top face for optional 1:1 scale comparison. */
export function coinFaceMat(res: PartResources): MeshStandardMaterial {
  const [c, ctx] = makeCanvas(512, 512);
  const grad = ctx.createRadialGradient(220, 220, 24, 256, 256, 250);
  grad.addColorStop(0, '#e3e7ed');
  grad.addColorStop(0.75, '#c2c8d2');
  grad.addColorStop(1, '#9ea5b0');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 512, 512);

  // Raised rim
  ctx.strokeStyle = '#8b929e';
  ctx.lineWidth = 18;
  ctx.beginPath();
  ctx.arc(256, 256, 232, 0, Math.PI * 2);
  ctx.stroke();

  // Subtle dashed millimetre ticks around rim
  ctx.strokeStyle = 'rgba(50,55,65,0.45)';
  ctx.lineWidth = 4;
  ctx.setLineDash([8, 12]);
  ctx.beginPath();
  ctx.arc(256, 256, 206, 0, Math.PI * 2);
  ctx.stroke();
  ctx.setLineDash([]);

  ctx.fillStyle = '#3b414c';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = '700 66px "IBM Plex Mono", monospace';
  ctx.fillText('24 mm', 256, 226);
  ctx.font = '600 34px "IBM Plex Sans", sans-serif';
  ctx.fillText('SCALE COIN', 256, 294);

  const map = res.tex(c);
  return res.mat(
    new MeshStandardMaterial({
      map,
      metalness: 0.85,
      roughness: 0.3,
    }),
  );
}
