/*
 * Procedural canvas textures for the RAV160 3D remote model.
 * Self-contained and power-of-two so they can be swapped for shared three3d helpers later.
 * All silk-screen legends follow PDF p.86 verbatim, excluding any maker logo or wordmark.
 */
import {
  BODY_MM,
  KEY_SPECS,
  LID_CHANNEL_MM,
  P86_CLOSED,
  P86_OPEN,
  P86_SIDE,
  PX_PER_MM,
  openXmm,
  openYmm,
  type KeySpec,
} from './measurements.ts';

const SANS = '"IBM Plex Sans", "Helvetica Neue", Arial, sans-serif';

function makeCanvas(w: number, h: number) {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d')!;
  return { canvas, ctx };
}

/** Deterministic PRNG for repeatable surface micro-grain. */
function mulberry32(seed: number) {
  let a = seed >>> 0;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function drawText(
  ctx: CanvasRenderingContext2D,
  text: string,
  x: number,
  y: number,
  pxSize: number,
  align: CanvasTextAlign = 'center',
  weight = 600,
) {
  ctx.font = `${weight} ${pxSize}px ${SANS}`;
  ctx.textAlign = align;
  ctx.textBaseline = 'middle';
  ctx.fillText(text, x, y);
}

/** Draw the tape-reel icon (o_o) seen above Tape ring and keys 1, 4, 7. */
function drawTapeIcon(ctx: CanvasRenderingContext2D, cx: number, cy: number, s: number, color: string) {
  ctx.save();
  ctx.strokeStyle = color;
  ctx.lineWidth = s * 0.22;
  const r = s * 0.34;
  const dx = s * 0.56;
  ctx.beginPath();
  ctx.arc(cx - dx, cy, r, 0, Math.PI * 2);
  ctx.stroke();
  ctx.beginPath();
  ctx.arc(cx + dx, cy, r, 0, Math.PI * 2);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(cx - dx, cy + r);
  ctx.lineTo(cx + dx, cy + r);
  ctx.stroke();
  ctx.restore();
}

/** Draw the optical disc icon seen above Disc ring and keys 2, 5, 8. */
function drawDiscIcon(ctx: CanvasRenderingContext2D, cx: number, cy: number, s: number, color: string) {
  ctx.save();
  ctx.strokeStyle = color;
  ctx.lineWidth = s * 0.2;
  ctx.beginPath();
  ctx.ellipse(cx, cy, s * 0.9, s * 0.38, 0, 0, Math.PI * 2);
  ctx.stroke();
  ctx.beginPath();
  ctx.ellipse(cx, cy, s * 0.26, s * 0.12, 0, 0, Math.PI * 2);
  ctx.stroke();
  ctx.restore();
}

/** Draw the tuner carrier wave icon (zigzag) seen above Tuner row and keys 3, 6, 9. */
function drawTunerIcon(ctx: CanvasRenderingContext2D, cx: number, cy: number, s: number, color: string) {
  ctx.save();
  ctx.strokeStyle = color;
  ctx.lineWidth = s * 0.22;
  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';
  const w = s * 1.5;
  const h = s * 0.36;
  const pts = [-0.5, -0.3, -0.1, 0.1, 0.3, 0.5];
  ctx.beginPath();
  pts.forEach((p, i) => {
    const x = cx + p * w;
    const y = cy + (i % 2 === 0 ? -h : h);
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();
  ctx.restore();
}

/** Fine satin ABS micro-grain bump/roughness tile (256x256, power-of-two). */
export function drawPlasticGrainTexture(): HTMLCanvasElement {
  const S = 256;
  const { canvas, ctx } = makeCanvas(S, S);
  const img = ctx.createImageData(S, S);
  const r = mulberry32(160);
  for (let i = 0; i < S * S; i++) {
    const v = Math.round(112 + (r() - 0.5) * 34);
    const o = i * 4;
    img.data[o] = v;
    img.data[o + 1] = v;
    img.data[o + 2] = v;
    img.data[o + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  return canvas;
}

/**
 * Open front deck texture (1024 x 4096, power-of-two).
 * Mapped directly onto the main body front face [width x height].
 * Every box, icon, and label position comes directly from PDF p.86 Open view.
 */
export function drawOpenDeckTexture(): HTMLCanvasElement {
  const W = 1024;
  const H = 4096;
  const { canvas, ctx } = makeCanvas(W, H);

  // Convert Open-view p.86 pixels to canvas pixels
  const ux = (ox: number) => ((openXmm(ox) + BODY_MM.width / 2) / BODY_MM.width) * W;
  const uy = (oy: number) => ((BODY_MM.height / 2 - openYmm(oy)) / BODY_MM.height) * H;
  const sw = (dpx: number) => (dpx / (P86_OPEN.xRight - P86_OPEN.xLeft)) * W;
  const sh = (dpx: number) => (dpx / (P86_OPEN.yBottom - P86_OPEN.yTop)) * H;

  // Matte dark charcoal satin deck base
  ctx.fillStyle = '#1b1d21';
  ctx.fillRect(0, 0, W, H);

  // Subtle molded inner recess shading
  const rIn = {
    x: ux(P86_OPEN.innerLeft),
    y: uy(P86_OPEN.innerTop),
    w: ux(P86_OPEN.innerRight) - ux(P86_OPEN.innerLeft),
    h: uy(P86_OPEN.innerBottom) - uy(P86_OPEN.innerTop),
  };
  ctx.fillStyle = '#17191d';
  ctx.beginPath();
  ctx.roundRect(rIn.x, rIn.y, rIn.w, rIn.h, 14);
  ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.06)';
  ctx.lineWidth = 3;
  ctx.stroke();

  const INK = '#d7dadf';
  const SUB = '#a8adb6';
  const BOX = 'rgba(205, 210, 218, 0.72)';

  const sectionBox = (x0: number, y0: number, x1: number, y1: number) => {
    ctx.strokeStyle = BOX;
    ctx.lineWidth = 3.5;
    ctx.beginPath();
    ctx.roundRect(ux(x0), uy(y0), ux(x1) - ux(x0), uy(y1) - uy(y0), 12);
    ctx.stroke();
  };

  // Printed section border boxes (p.86 Open view)
  sectionBox(838, 528, 1033, 772); // Tape section
  sectionBox(838, 779, 1033, 1018); // Disc section
  sectionBox(838, 1025, 1033, 1086); // Tuner presets
  sectionBox(838, 1093, 1033, 1331); // DSP sound-field 1..12

  sectionBox(1041, 528, 1150, 714); // Bank A (keys 1-3)
  sectionBox(1041, 721, 1150, 900); // Bank B (keys 4-6)
  sectionBox(1041, 907, 1150, 1086); // Bank C (keys 7-9)
  sectionBox(1041, 1093, 1150, 1212); // TAPE 2 MON / PHONO

  // Bank A / B / C bracket graphics on the right side of the source groups
  const drawBankBracket = (label: 'A' | 'B' | 'C', yTop: number, yMid: number, yBot: number) => {
    ctx.strokeStyle = BOX;
    ctx.lineWidth = 3.2;
    const xL = ux(1154);
    const xM = ux(1176);
    ctx.beginPath();
    ctx.moveTo(xL, uy(yTop));
    ctx.lineTo(xM, uy(yTop));
    ctx.lineTo(xM, uy(yMid - 34));
    ctx.moveTo(xM, uy(yMid + 34));
    ctx.lineTo(xM, uy(yBot));
    ctx.lineTo(xL, uy(yBot));
    ctx.stroke();

    // Label pill A / B / C
    ctx.strokeStyle = INK;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.roundRect(ux(1158), uy(yMid - 32), sw(36), sh(22), 6);
    ctx.stroke();
    ctx.fillStyle = INK;
    drawText(ctx, label, ux(1176), uy(yMid - 21), sh(16), 'center', 700);
  };
  drawBankBracket('A', 540, 623, 708);
  drawBankBracket('B', 727, 814, 894);
  drawBankBracket('C', 913, 998, 1080);

  // Horizontal divider rules
  ctx.strokeStyle = BOX;
  ctx.lineWidth = 3.2;
  ctx.beginPath();
  ctx.moveTo(ux(1048), uy(1285));
  ctx.lineTo(ux(1142), uy(1285));
  ctx.moveTo(ux(838), uy(1510));
  ctx.lineTo(ux(1202), uy(1510));
  ctx.moveTo(ux(838), uy(1756));
  ctx.lineTo(ux(1202), uy(1756));
  ctx.stroke();

  // Top labels: CLEAR, LEARN, MACRO, TRANSMIT / LEARN
  ctx.fillStyle = INK;
  drawText(ctx, 'CLEAR', ux(870), uy(478), sh(13.5), 'center', 600);
  drawText(ctx, 'LEARN', ux(937), uy(478), sh(13.5), 'center', 600);
  drawText(ctx, 'MACRO', ux(1004), uy(478), sh(13.5), 'center', 600);
  drawText(ctx, 'TRANSMIT', ux(1096), uy(451), sh(11.0), 'center', 600);
  drawText(ctx, '/LEARN', ux(1096), uy(463), sh(11.0), 'center', 600);

  // Tape section legends + icon
  drawText(ctx, 'REC/PAUSE', ux(873), uy(542), sh(11.2), 'center', 600);
  drawText(ctx, 'A/B', ux(1008), uy(542), sh(12.5), 'center', 600);
  drawTapeIcon(ctx, ux(937), uy(558), sw(24), INK);
  drawText(ctx, 'A', ux(896), uy(754), sh(13), 'center', 600);
  drawText(ctx, 'DIR', ux(937), uy(754), sh(13), 'center', 600);
  drawText(ctx, 'B', ux(978), uy(754), sh(13), 'center', 600);

  // Disc section legends + icon
  drawText(ctx, 'STOP', ux(866), uy(792), sh(14), 'center', 600);
  drawText(ctx, 'DISC', ux(1008), uy(792), sh(14), 'center', 600);
  drawDiscIcon(ctx, ux(937), uy(804), sw(24), INK);
  drawText(ctx, '◁◁', ux(910), uy(1002), sh(13), 'center', 600);
  drawText(ctx, '▷▷', ux(964), uy(1002), sh(13), 'center', 600);

  // Tuner section legends + icon
  drawText(ctx, 'PRESET', ux(871), uy(1041), sh(13), 'center', 600);
  drawTunerIcon(ctx, ux(937), uy(1038), sw(24), INK);
  drawText(ctx, 'A/B/C/D/E', ux(1007), uy(1041), sh(11), 'center', 600);
  ctx.strokeStyle = INK;
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(ux(895), uy(1062));
  ctx.lineTo(ux(912), uy(1062));
  ctx.stroke();

  // Source column icons (above keys 1..9) + /EXT. DECODER + ON/OFF
  drawTapeIcon(ctx, ux(1096), uy(544), sw(16), INK);
  drawDiscIcon(ctx, ux(1096), uy(605), sw(16), INK);
  drawTunerIcon(ctx, ux(1096), uy(667), sw(15), INK);

  drawTapeIcon(ctx, ux(1096), uy(730), sw(16), INK);
  drawDiscIcon(ctx, ux(1096), uy(792), sw(16), INK);
  drawTunerIcon(ctx, ux(1096), uy(853), sw(15), INK);

  drawTapeIcon(ctx, ux(1096), uy(916), sw(16), INK);
  drawDiscIcon(ctx, ux(1096), uy(977), sw(16), INK);
  drawTunerIcon(ctx, ux(1096), uy(1038), sw(15), INK);

  drawText(ctx, '/EXT. DECODER', ux(1096), uy(1106), sh(12.5), 'center', 600);
  drawText(ctx, 'ON/OFF', ux(1096), uy(1273), sh(13), 'center', 600);

  // Sound-field DSP labels above number keys 1..12 (p.86 Open view)
  const dspLabels: [number, number, string, string?][] = [
    [871, 1109, 'HALL 1'],
    [936, 1109, 'HALL 2'],
    [1001, 1109, 'CHURCH'],
    [871, 1164, 'JAZZ', 'CLUB'],
    [936, 1164, 'ROCK', 'CONCERT'],
    [1001, 1164, 'ENTER-', 'TAINMENT'],
    [871, 1222, 'CONCERT', 'VIDEO 1'],
    [936, 1222, 'CONCERT', 'VIDEO 2'],
    [1001, 1222, 'TV', 'THEATER'],
    [871, 1283, 'MOVIE', 'THEATER 1'],
    [936, 1283, 'MOVIE', 'THEATER 2'],
    [1001, 1283, 'DD/DTS', 'SURROUND'],
  ];
  for (const [ox, oy, line1, line2] of dspLabels) {
    if (line2) {
      drawText(ctx, line1, ux(ox), uy(oy - 5), sh(10.5), 'center', 600);
      drawText(ctx, line2, ux(ox), uy(oy + 6), sh(10.5), 'center', 600);
    } else {
      drawText(ctx, line1, ux(ox), uy(oy), sh(11.5), 'center', 600);
    }
  }

  // Setup & SW 1 labels
  drawText(ctx, 'LEVEL', ux(871), uy(1347), sh(11.5), 'center', 600);
  drawText(ctx, 'TEST', ux(871), uy(1404), sh(11.5), 'center', 600);
  drawText(ctx, 'SLEEP', ux(871), uy(1460), sh(11.5), 'center', 600);
  drawText(ctx, 'ON SCREEN', ux(940), uy(1460), sh(10.8), 'center', 600);
  drawText(ctx, 'PARAMETER', ux(942), uy(1352), sh(11.2), 'center', 600);
  drawText(ctx, 'SET MENU', ux(942), uy(1435), sh(11.2), 'center', 600);

  // SW 1 pointer brackets (p.86 Open view)
  ctx.strokeStyle = INK;
  ctx.lineWidth = 2.8;
  ctx.beginPath();
  ctx.moveTo(ux(908), uy(1364));
  ctx.lineTo(ux(908), uy(1381));
  ctx.lineTo(ux(918), uy(1381));
  ctx.moveTo(ux(956), uy(1408));
  ctx.lineTo(ux(966), uy(1408));
  ctx.lineTo(ux(966), uy(1424));
  ctx.stroke();

  // Operation Control directional symbols around ring
  drawText(ctx, '∧', ux(1096), uy(1299), sh(18), 'center', 700);
  drawText(ctx, '∨', ux(1096), uy(1498), sh(18), 'center', 700);
  drawText(ctx, '−', ux(996), uy(1400), sh(20), 'center', 700);
  drawText(ctx, '+', ux(1194), uy(1400), sh(20), 'center', 700);

  // Power & Master Volume legends
  drawText(ctx, 'TV', ux(880), uy(1544), sh(13.5), 'center', 600);
  drawText(ctx, 'VCR', ux(880), uy(1718), sh(13.5), 'center', 600);
  drawText(ctx, 'SYSTEM', ux(957), uy(1523), sh(11.8), 'center', 600);
  drawText(ctx, 'POWER ON', ux(957), uy(1537), sh(11.8), 'center', 600);
  drawText(ctx, 'STANDBY', ux(957), uy(1722), sh(12.5), 'center', 600);
  drawText(ctx, 'MASTER VOLUME', ux(1095), uy(1523), sh(13), 'center', 600);

  // Lower deck model identification (no maker wordmark or logo)
  ctx.fillStyle = SUB;
  drawText(ctx, 'RAV160', ux(860), uy(1838), sh(21), 'left', 700);
  drawText(ctx, 'REMOTE CONTROL', ux(860), uy(1866), sh(14), 'left', 500);
  drawText(ctx, 'TRANSMITTER', ux(860), uy(1884), sh(14), 'left', 500);

  return canvas;
}

/**
 * Closed lid front face texture (512 x 2048, power-of-two).
 * Mapped onto the sculpted lid outer face [width x height].
 * Matches PDF p.86 Closed view verbatim, omitting any maker logo/wordmark.
 */
export function drawLidFrontTexture(): HTMLCanvasElement {
  const W = 512;
  const H = 2048;
  const { canvas, ctx } = makeCanvas(W, H);

  // Map Open-view X/Y into lid UV (same width & height as body)
  const ux = (ox: number) => ((openXmm(ox) + BODY_MM.width / 2) / BODY_MM.width) * W;
  const uy = (oy: number) => ((BODY_MM.height / 2 - openYmm(oy)) / BODY_MM.height) * H;
  const sw = (dpx: number) => (dpx / (P86_OPEN.xRight - P86_OPEN.xLeft)) * W;
  const sh = (dpx: number) => (dpx / (P86_OPEN.yBottom - P86_OPEN.yTop)) * H;

  // Satin charcoal ABS lid base
  ctx.fillStyle = '#282b30';
  ctx.fillRect(0, 0, W, H);

  // Vertical recessed channel shading along the right column (keys 1..12, Op Ctrl, Volume)
  const chLeft = ((LID_CHANNEL_MM.xLeft + BODY_MM.width / 2) / BODY_MM.width) * W;
  const chRight = ((LID_CHANNEL_MM.xRight + BODY_MM.width / 2) / BODY_MM.width) * W;
  const chGrad = ctx.createLinearGradient(chLeft, 0, chRight, 0);
  chGrad.addColorStop(0, '#1c1e22');
  chGrad.addColorStop(0.08, '#22252a');
  chGrad.addColorStop(0.92, '#22252a');
  chGrad.addColorStop(1, '#1a1c20');
  ctx.fillStyle = chGrad;
  ctx.fillRect(chLeft, 0, chRight - chLeft, H);

  // Crisp bevel lines along the vertical channel walls
  ctx.strokeStyle = 'rgba(255,255,255,0.12)';
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(chLeft, 0);
  ctx.lineTo(chLeft, H);
  ctx.moveTo(chRight, 0);
  ctx.lineTo(chRight, H);
  ctx.stroke();

  const INK = '#dcdfe4';
  const SUB = '#b4b9c2';

  // Top-left generic label (no maker logo or wordmark)
  ctx.fillStyle = INK;
  drawText(ctx, 'RAV160', ux(855), uy(494), sh(20), 'left', 700);
  ctx.fillStyle = SUB;
  drawText(ctx, 'REMOTE CONTROL', ux(855), uy(520), sh(13), 'left', 500);
  drawText(ctx, 'TRANSMITTER', ux(855), uy(536), sh(13), 'left', 500);

  // Top-right TRANSMIT label
  ctx.fillStyle = INK;
  drawText(ctx, 'TRANSMIT', ux(1096), uy(464), sh(13), 'center', 600);

  // Small bank/zone square glyphs to the right of keys 1..9 (pdf p.86 Closed view)
  // Pattern: 3 squares (Tape/VCR), 2 squares (CD/LD/DVD), 1 square (Tuner/TV/V-AUX)
  const sqCounts = [3, 2, 1, 3, 2, 1, 3, 2, 1];
  const keyYs = [567, 628, 690, 754, 815, 876, 939, 1000, 1062];
  ctx.strokeStyle = INK;
  ctx.lineWidth = 1.6;
  const sqX0 = ux(P86_CLOSED.channelRight + 530 + 10);
  const sqSz = sw(9.5);
  const sqGap = sw(3.5);
  sqCounts.forEach((cnt, idx) => {
    const cy = uy(keyYs[idx]!);
    for (let j = 0; j < cnt; j++) {
      ctx.strokeRect(sqX0 + j * (sqSz + sqGap), cy - sqSz / 2, sqSz, sqSz);
    }
  });

  // Closed-lid legends
  drawText(ctx, '/EXT. DEC.', ux(1096), uy(1106), sh(12.5), 'center', 600);
  drawText(ctx, 'OPERATION', ux(1096), uy(1284), sh(12.5), 'center', 600);
  drawText(ctx, 'CONTROL', ux(1096), uy(1298), sh(12.5), 'center', 600);
  drawText(ctx, 'MASTER', ux(1095), uy(1504), sh(13), 'center', 600);
  drawText(ctx, 'VOLUME', ux(1095), uy(1518), sh(13), 'center', 600);

  // Power key legends on lid
  drawText(ctx, 'TV', ux(880), uy(1544), sh(13.5), 'center', 600);
  drawText(ctx, 'VCR', ux(880), uy(1718), sh(13.5), 'center', 600);
  drawText(ctx, 'SYSTEM', ux(957), uy(1523), sh(11.8), 'center', 600);
  drawText(ctx, 'POWER ON', ux(957), uy(1537), sh(11.8), 'center', 600);
  drawText(ctx, 'STANDBY', ux(957), uy(1722), sh(12.5), 'center', 600);

  // Small embossed bar between SYSTEM POWER ON and STANDBY on closed lid
  ctx.strokeStyle = INK;
  ctx.lineWidth = 1.8;
  ctx.strokeRect(ux(945), uy(1624), sw(24), sh(9));

  return canvas;
}

/**
 * Right sidewall texture (256 x 2048, power-of-two).
 * Mapped onto the right sidewall (+X face, Z horizontal front->back, Y vertical top->bottom).
 * Includes the SW 2 tick marks and MACRO SW 3 (OFF / QUICK / SLOW) legends from PDF p.86 Side view.
 */
export function drawRightSideTexture(): HTMLCanvasElement {
  const W = 256;
  const H = 2048;
  const { canvas, ctx } = makeCanvas(W, H);

  // Z axis across W: left (u=0) = front (+Z, bodyFront), right (u=1) = back (-Z, bodyBack)
  const uz = (sideX: number) => ((sideX - P86_SIDE.bodyFront) / (P86_SIDE.bodyBack - P86_SIDE.bodyFront)) * W;
  const uy = (oy: number) => ((BODY_MM.height / 2 - openYmm(oy)) / BODY_MM.height) * H;
  const sh = (dpx: number) => (dpx / (P86_OPEN.yBottom - P86_OPEN.yTop)) * H;

  ctx.fillStyle = '#23262b';
  ctx.fillRect(0, 0, W, H);

  // Parting line groove between upper and lower shell
  const partX = uz(P86_SIDE.partingLine);
  ctx.fillStyle = '#0e1013';
  ctx.fillRect(partX - 3, 0, 6, H);
  ctx.fillStyle = 'rgba(255,255,255,0.08)';
  ctx.fillRect(partX + 3, 0, 2, H);

  // SW 2 three position ticks (A / B / C) on the upper-shell side of the parting line
  ctx.strokeStyle = '#d4d8df';
  ctx.lineWidth = 3;
  for (const ty of [794, 811, 828]) {
    ctx.strokeRect(partX - 28, uy(ty) - 4, 20, 8);
  }

  // MACRO SW 3 recessed silk-screen panel (y=1425..1605, front side of parting line)
  const bayX = uz(P86_SIDE.bezelLip);
  const bayW = partX - bayX - 4;
  ctx.fillStyle = '#181a1e';
  ctx.fillRect(bayX, uy(P86_SIDE.sw3BayYTop), bayW, uy(P86_SIDE.sw3BayYBottom) - uy(P86_SIDE.sw3BayYTop));
  ctx.strokeStyle = 'rgba(210,215,222,0.5)';
  ctx.lineWidth = 2;
  ctx.strokeRect(bayX, uy(P86_SIDE.sw3BayYTop), bayW, uy(P86_SIDE.sw3BayYBottom) - uy(P86_SIDE.sw3BayYTop));

  // Sideways text MACRO / OFF / QUICK / SLOW (rotated -90 deg just like p.86 Side view)
  ctx.save();
  ctx.fillStyle = '#dcdfe4';
  const drawSideLabel = (txt: string, x: number, y: number, sz: number) => {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(-Math.PI / 2);
    drawText(ctx, txt, 0, 0, sz, 'center', 700);
    ctx.restore();
  };
  drawSideLabel('MACRO', bayX + bayW * 0.44, uy(1456), sh(15.5));
  drawSideLabel('OFF', bayX + bayW * 0.44, uy(1505), sh(11.5));
  drawSideLabel('QUICK', bayX + bayW * 0.44, uy(1541), sh(11.0));
  drawSideLabel('SLOW', bayX + bayW * 0.44, uy(1580), sh(11.5));

  // Three position tick bars beside SW 3
  ctx.strokeStyle = '#d4d8df';
  ctx.lineWidth = 2.5;
  for (const ty of [1521, 1538, 1554]) {
    ctx.strokeRect(partX - 26, uy(ty) - 3.5, 18, 7);
  }
  ctx.restore();

  return canvas;
}

/**
 * Rear battery bay interior floor texture (512 x 512, power-of-two).
 * Shows polarity diagrams (+ / -) and battery type LR6 (AA) 1.5V x 2 (pdf p.84-85).
 */
export function drawBatteryBayTexture(): HTMLCanvasElement {
  const S = 512;
  const { canvas, ctx } = makeCanvas(S, S);
  ctx.fillStyle = '#17191d';
  ctx.fillRect(0, 0, S, S);

  ctx.strokeStyle = 'rgba(180, 186, 196, 0.45)';
  ctx.fillStyle = 'rgba(195, 200, 210, 0.65)';
  ctx.lineWidth = 4;

  // Center divider rib shading
  ctx.fillStyle = '#121417';
  ctx.fillRect(S * 0.48, 24, S * 0.04, S - 48);

  // Left AA cell silhouette (+ at top, - spring at bottom)
  ctx.strokeRect(S * 0.14, S * 0.14, S * 0.28, S * 0.72);
  ctx.fillStyle = 'rgba(205, 210, 220, 0.75)';
  drawText(ctx, '+', S * 0.28, S * 0.22, 34, 'center', 700);
  drawText(ctx, '−', S * 0.28, S * 0.78, 34, 'center', 700);
  drawText(ctx, 'AA / LR6', S * 0.28, S * 0.5, 22, 'center', 600);

  // Right AA cell silhouette (- spring at top, + at bottom)
  ctx.strokeRect(S * 0.58, S * 0.14, S * 0.28, S * 0.72);
  drawText(ctx, '−', S * 0.72, S * 0.22, 34, 'center', 700);
  drawText(ctx, '+', S * 0.72, S * 0.78, 34, 'center', 700);
  drawText(ctx, '1.5V', S * 0.72, S * 0.5, 22, 'center', 600);

  return canvas;
}

/**
 * Rear body face texture (512 x 2048, power-of-two).
 * Molded model label and subtle seam lines, no maker wordmark/logo.
 */
export function drawRearCaseTexture(): HTMLCanvasElement {
  const W = 512;
  const H = 2048;
  const { canvas, ctx } = makeCanvas(W, H);
  ctx.fillStyle = '#222429';
  ctx.fillRect(0, 0, W, H);

  // Molded label recess in upper-middle rear
  ctx.fillStyle = '#1b1d21';
  ctx.beginPath();
  ctx.roundRect(W * 0.16, H * 0.18, W * 0.68, H * 0.12, 14);
  ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.07)';
  ctx.lineWidth = 3;
  ctx.stroke();

  ctx.fillStyle = 'rgba(205, 210, 218, 0.68)';
  drawText(ctx, 'REMOTE CONTROL TRANSMITTER', W * 0.5, H * 0.215, 22, 'center', 600);
  drawText(ctx, 'TYPE RAV160  ·  VZ338400', W * 0.5, H * 0.245, 24, 'center', 700);
  drawText(ctx, 'DC 3V (LR6 / AA  1.5V x 2)', W * 0.5, H * 0.275, 20, 'center', 500);

  return canvas;
}

/* ---------------------------------------------------------------- crisp key cap legend atlas */

export interface KeyCapUvRect {
  u0: number;
  v0: number;
  u1: number;
  v1: number;
}

export interface KeyLegendAtlas {
  canvas: HTMLCanvasElement;
  uvs: Map<number, KeyCapUvRect>;
}

/** Draw clean crisp vector transport / directional symbols onto a key cap cell. */
function drawKeySymbolOrText(
  ctx: CanvasRenderingContext2D,
  spec: KeySpec,
  cx: number,
  cy: number,
  cw: number,
  ch: number,
) {
  const fg = '#f0f2f5';
  ctx.fillStyle = fg;
  ctx.strokeStyle = fg;

  const drawPlayTri = (x: number, y: number, w: number, h: number, dir = 1) => {
    ctx.beginPath();
    ctx.moveTo(x - (w / 2) * dir, y - h / 2);
    ctx.lineTo(x + (w / 2) * dir, y);
    ctx.lineTo(x - (w / 2) * dir, y + h / 2);
    ctx.closePath();
    ctx.fill();
  };

  const drawStopSq = (x: number, y: number, s: number) => {
    ctx.fillRect(x - s / 2, y - s / 2, s, s);
  };

  const drawPauseBars = (x: number, y: number, w: number, h: number) => {
    ctx.fillRect(x - w * 0.42, y - h / 2, w * 0.3, h);
    ctx.fillRect(x + w * 0.12, y - h / 2, w * 0.3, h);
  };

  const drawChevron = (x: number, y: number, w: number, h: number, dir: 'up' | 'down') => {
    ctx.lineWidth = Math.max(3, Math.min(cw, ch) * 0.09);
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.beginPath();
    if (dir === 'up') {
      ctx.moveTo(x - w / 2, y + h / 2);
      ctx.lineTo(x, y - h / 2);
      ctx.lineTo(x + w / 2, y + h / 2);
    } else {
      ctx.moveTo(x - w / 2, y - h / 2);
      ctx.lineTo(x, y + h / 2);
      ctx.lineTo(x + w / 2, y - h / 2);
    }
    ctx.stroke();
  };

  const leg = spec.capLegend;
  if (!leg) return;

  // Special combined ring symbols (Operation Control 17-20, Tape 28-31, Disc 36-39)
  if (leg === '▷' && spec.capLegend2 === '∧') {
    drawPlayTri(cx, cy - ch * 0.16, cw * 0.28, ch * 0.24, 1);
    drawChevron(cx, cy + ch * 0.18, cw * 0.24, ch * 0.18, 'up');
    return;
  }
  if (leg === '▷▷|' && spec.capLegend2 === '+') {
    drawPlayTri(cx - cw * 0.14, cy - ch * 0.13, cw * 0.16, ch * 0.18, 1);
    drawPlayTri(cx + cw * 0.04, cy - ch * 0.13, cw * 0.16, ch * 0.18, 1);
    ctx.fillRect(cx + cw * 0.15, cy - ch * 0.22, cw * 0.055, ch * 0.18);
    drawText(ctx, '+', cx, cy + ch * 0.19, ch * 0.34, 'center', 700);
    return;
  }
  if (leg === '|◁◁' && spec.capLegend2 === '−') {
    ctx.fillRect(cx - cw * 0.21, cy - ch * 0.22, cw * 0.055, ch * 0.18);
    drawPlayTri(cx - cw * 0.04, cy - ch * 0.13, cw * 0.16, ch * 0.18, -1);
    drawPlayTri(cx + cw * 0.14, cy - ch * 0.13, cw * 0.16, ch * 0.18, -1);
    drawText(ctx, '−', cx, cy + ch * 0.19, ch * 0.34, 'center', 700);
    return;
  }
  if (leg === '▷') {
    drawPlayTri(cx, cy, cw * 0.32, ch * 0.32, 1);
    return;
  }
  if (leg === '▷▷') {
    drawPlayTri(cx - cw * 0.12, cy, cw * 0.22, ch * 0.26, 1);
    drawPlayTri(cx + cw * 0.12, cy, cw * 0.22, ch * 0.26, 1);
    return;
  }
  if (leg === '◁◁') {
    drawPlayTri(cx - cw * 0.12, cy, cw * 0.22, ch * 0.26, -1);
    drawPlayTri(cx + cw * 0.12, cy, cw * 0.22, ch * 0.26, -1);
    return;
  }
  if (leg === '▷▷|') {
    drawPlayTri(cx - cw * 0.16, cy, cw * 0.18, ch * 0.24, 1);
    drawPlayTri(cx + cw * 0.04, cy, cw * 0.18, ch * 0.24, 1);
    ctx.fillRect(cx + cw * 0.16, cy - ch * 0.12, cw * 0.055, ch * 0.24);
    return;
  }
  if (leg === '|◁◁') {
    ctx.fillRect(cx - cw * 0.21, cy - ch * 0.12, cw * 0.055, ch * 0.24);
    drawPlayTri(cx - cw * 0.04, cy, cw * 0.18, ch * 0.24, -1);
    drawPlayTri(cx + cw * 0.16, cy, cw * 0.18, ch * 0.24, -1);
    return;
  }
  if (leg === '□') {
    drawStopSq(cx, cy, Math.min(cw, ch) * 0.32);
    return;
  }
  if (leg === '▯▯/□') {
    const s = Math.min(cw, ch) * 0.26;
    drawPauseBars(cx - cw * 0.18, cy, s * 0.85, s);
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(cx - cw * 0.04, cy + s * 0.52);
    ctx.lineTo(cx + cw * 0.04, cy - s * 0.52);
    ctx.stroke();
    drawStopSq(cx + cw * 0.18, cy, s);
    return;
  }
  if (leg === '∧') {
    drawChevron(cx, cy, cw * 0.34, ch * 0.3, 'up');
    return;
  }
  if (leg === '∨') {
    drawChevron(cx, cy, cw * 0.34, ch * 0.3, 'down');
    return;
  }

  // Standard crisp text legend on rubber cap
  let fontSize = ch * 0.46;
  if (spec.shape === 'rect-tall') {
    fontSize = leg.length > 7 ? ch * 0.34 : ch * 0.42;
  } else if (spec.shape === 'mute-circle') {
    fontSize = ch * 0.28;
  } else if (spec.shape === 'side-pill') {
    fontSize = ch * 0.56;
  } else if (leg.length >= 2) {
    fontSize = ch * 0.46;
  }
  drawText(ctx, leg, cx, cy + 1, fontSize, 'center', 700);
}

/**
 * Single 1024 x 1024 alpha-mask key-legend atlas for all labelled rubber keys.
 * Drawn as crisp white legends on transparent ground so each key's own material color and
 * backlight glow show through cleanly while sharing one GPU texture.
 */
export function drawKeyLegendAtlas(): KeyLegendAtlas {
  const S = 1024;
  const { canvas, ctx } = makeCanvas(S, S);
  const uvs = new Map<number, KeyCapUvRect>();

  const labelled = KEY_SPECS.filter((k) => k.capLegend.length > 0);
  // 8 x 8 grid = 64 cells of 128 x 128 px
  const cols = 8;
  const rows = 8;
  const cellW = S / cols;
  const cellH = S / rows;

  labelled.forEach((spec, idx) => {
    const col = idx % cols;
    const row = Math.floor(idx / cols);
    const x0 = col * cellW;
    const y0 = row * cellH;
    // Aspect-aware inset inside the cell so text is never stretched on wide keys
    const rawW = spec.shape === 'side-pill' ? spec.h : spec.w;
    const rawH = spec.shape === 'side-pill' ? spec.w : spec.h;
    const aspect = Math.max(0.45, Math.min(3.8, rawW / Math.max(0.5, rawH)));
    let drawW = cellW - 12;
    let drawH = drawW / aspect;
    if (drawH > cellH - 12) {
      drawH = cellH - 12;
      drawW = drawH * aspect;
    }
    const cx = x0 + cellW / 2;
    const cy = y0 + cellH / 2;
    drawKeySymbolOrText(ctx, spec, cx, cy, drawW, drawH);

    // Canvas Y=0 is top; Three.js CanvasTexture flipY=true maps top to v=1
    const u0 = (cx - drawW / 2) / S;
    const u1 = (cx + drawW / 2) / S;
    const v1 = 1 - (cy - drawH / 2) / S;
    const v0 = 1 - (cy + drawH / 2) / S;
    uvs.set(spec.no, { u0, v0, u1, v1 });
  });

  return { canvas, uvs };
}

/** Quick helper to verify our scale constants remain referenced cleanly. */
export const TEXTURE_SCALE_PX_PER_MM = PX_PER_MM;
