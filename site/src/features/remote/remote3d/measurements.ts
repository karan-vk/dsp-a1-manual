/*
 * Measured dimensions and layout for the RAV160 (VZ338400) remote control transmitter.
 *
 * Source scans:
 * - PDF p.86 (manual p.100), 300 dpi (2480 x 3509 px):
 *   - Closed front view: bbox [262, 405, 462, 1570]
 *   - Open front view:   bbox [755, 405, 520, 1600]
 *   - Right side view:   bbox [1300, 410, 150, 1560]
 *   - Numbered key view: bbox [1500, 405, 770, 1640]
 * - PDF p.89 (manual p.103), 300 dpi:
 *   - Exploded view:     bbox [480, 380, 1500, 1730]
 *   - Parts list:        Ref 1..7 (including Ref 7 SCREW M1.7x13.5)
 * - PDF p.84-85 (manual p.98-99):
 *   - Power supply: 1.5 V x 2, LR6 (AA, 14.5 mm dia x 50.5 mm length)
 *
 * Scale note:
 * The service manual prints no outer dimensions for the RAV160. Every proportion below is
 * measured directly from the 300 dpi p.86 drawings (main body 401 x 1519 px, closed depth
 * 128 px, body-only depth 109 px) and scaled at 6.47 px/mm (62.0 mm main body width,
 * 234.8 mm body length, 19.8 mm closed thickness, 16.9 mm body thickness). This scale fits
 * two side-by-side LR6 AA cells inside the rear battery bay and matches the M1.7x13.5 hinge
 * screw length (Ref 7).
 *
 * Coordinate convention (mm, remote-local space, centered on the main body):
 * - +X: right (side holding SW2, thumb scoop, LIGHT key 62, and MACRO SW3)
 * - -X: left (hinge spine holding Brackets A/B, Pin, Guide Pins, and lid pivot)
 * - +Y: up toward the top IR window end
 * - -Y: down toward the bottom battery cover end
 * - +Z: front (key face and lid face)
 * - -Z: rear (battery bay and battery cover)
 */

/** Page pixels per millimetre on the 300 dpi PDF p.86 drawings. */
export const PX_PER_MM = 6.47;

/** Millimetres to three.js scene units (matches hero3d/scene.ts: 1 scene unit = 100 mm). */
export const MM_TO_SCENE = 0.01;

/** Measured Open-view body reference edges on PDF p.86 (page pixels). */
export const P86_OPEN = {
  xLeft: 820,
  xRight: 1221,
  yTop: 432,
  yBottom: 1951,
  innerLeft: 833,
  innerRight: 1208,
  innerTop: 444,
  innerBottom: 1938,
  hingeLeft: 802,
  hingeTop: 508,
  hingeBottom: 1878,
  irLeft: 850,
  irRight: 1024,
  irTop: 417,
} as const;

/** Measured Closed-view lid reference edges on PDF p.86 (page pixels). */
export const P86_CLOSED = {
  xLeft: 288,
  xRight: 696,
  yTop: 434,
  yBottom: 1954,
  channelLeft: 506,
  channelRight: 625,
  channelCenter: 565.5,
  slitX: 500,
} as const;

/** Measured Right-side-view reference coordinates on PDF p.86 (page pixels; left = front +Z). */
export const P86_SIDE = {
  volDomeFront: 1296,
  opDomeFront: 1302,
  lidFront: 1309,
  lidInner: 1318,
  bodyFront: 1328,
  bezelLip: 1335,
  partingLine: 1372,
  backChamferStart: 1415,
  bodyBack: 1437,
  irFront: 1350,
  irBack: 1432,
  sw2YTop: 747,
  sw2YBottom: 881,
  thumbYTop: 1127,
  thumbYBottom: 1249,
  lightYTop: 1296,
  lightYBottom: 1405,
  sw3BayYTop: 1425,
  sw3BayYBottom: 1605,
  sw3SlotYTop: 1506,
  sw3SlotYBottom: 1571,
} as const;

const OPEN_CX = (P86_OPEN.xLeft + P86_OPEN.xRight) / 2;
const OPEN_CY = (P86_OPEN.yTop + P86_OPEN.yBottom) / 2;

/** Convert a PDF p.86 Open-view pixel X coordinate to remote-local mm (+X right). */
export const openXmm = (px: number): number => (px - OPEN_CX) / PX_PER_MM;

/** Convert a PDF p.86 Open-view pixel Y coordinate to remote-local mm (+Y up). */
export const openYmm = (py: number): number => (OPEN_CY - py) / PX_PER_MM;

/** Convert a pixel span on PDF p.86 to mm. */
export const pxToMm = (dpx: number): number => dpx / PX_PER_MM;

/** Core body, lid, hinge, IR window, and battery bay dimensions in mm. */
export const BODY_MM = {
  /** Main body width excluding left hinge spine (401 px / 6.47). */
  width: pxToMm(P86_OPEN.xRight - P86_OPEN.xLeft), // 61.98 mm
  /** Main body height excluding top IR window bump (1519 px / 6.47). */
  height: pxToMm(P86_OPEN.yBottom - P86_OPEN.yTop), // 234.78 mm
  /** Main body thickness without lid (109 px / 6.47). */
  depth: pxToMm(P86_SIDE.bodyBack - P86_SIDE.bodyFront), // 16.85 mm
  /** Lid thickness over main body front face (19 px / 6.47). */
  lidThickness: pxToMm(P86_SIDE.bodyFront - P86_SIDE.lidFront), // 2.94 mm
  /** Total closed thickness (128 px / 6.47). */
  closedDepth: pxToMm(P86_SIDE.bodyBack - P86_SIDE.lidFront), // 19.78 mm
  /** Front shell thickness from bodyFront to partingLine (44 px / 6.47). */
  upperShellDepth: pxToMm(P86_SIDE.partingLine - P86_SIDE.bodyFront), // 6.80 mm
  /** Rear shell thickness from partingLine to bodyBack (65 px / 6.47). */
  lowerShellDepth: pxToMm(P86_SIDE.bodyBack - P86_SIDE.partingLine), // 10.05 mm
  /** Rear perimeter bevel depth (22 px / 6.47). */
  rearBevelDepth: pxToMm(P86_SIDE.bodyBack - P86_SIDE.backChamferStart), // 3.40 mm
  /** Outer corner radius on front plan view (~14 px). */
  cornerRadius: 2.2,
  /** Inner deck inset from outer body edge (~13 px). */
  deckInset: pxToMm(P86_OPEN.innerLeft - P86_OPEN.xLeft), // 2.01 mm
  /** Front surface Z of the main body key deck (body centered in Z on its own depth). */
  zFront: pxToMm(P86_SIDE.bodyBack - P86_SIDE.bodyFront) / 2, // +8.42 mm
  /** Rear surface Z of the main body. */
  zBack: -pxToMm(P86_SIDE.bodyBack - P86_SIDE.bodyFront) / 2, // -8.42 mm
  /** Parting line Z between upper and lower case shells. */
  zParting: pxToMm(P86_SIDE.bodyBack - P86_SIDE.bodyFront) / 2 - pxToMm(P86_SIDE.partingLine - P86_SIDE.bodyFront), // +1.62 mm
  /** Lid front outer Z when closed. */
  zLidFront: pxToMm(P86_SIDE.bodyBack - P86_SIDE.bodyFront) / 2 + pxToMm(P86_SIDE.bodyFront - P86_SIDE.lidFront), // +11.36 mm
} as const;

/** Top infrared transmit/receive window (pdf p.86 Open + Side views). */
export const IR_WINDOW_MM = {
  xCenter: openXmm((P86_OPEN.irLeft + P86_OPEN.irRight) / 2), // ~ -12.9 mm (left of center, behind CLEAR/LEARN/MACRO)
  width: pxToMm(P86_OPEN.irRight - P86_OPEN.irLeft), // 26.9 mm
  protrusion: pxToMm(P86_OPEN.yTop - P86_OPEN.irTop), // 2.32 mm above top edge
  zFront: BODY_MM.zFront - pxToMm(P86_SIDE.irFront - P86_SIDE.bodyFront),
  zBack: BODY_MM.zBack + pxToMm(P86_SIDE.bodyBack - P86_SIDE.irBack),
  depth: pxToMm(P86_SIDE.irBack - P86_SIDE.irFront), // 12.67 mm
} as const;

/** Left-edge hinge assembly (Ref 3 Bracket A, Ref 4 Bracket B, Ref 5 Guide Pins, Ref 6 Pin, Ref 7 Screws; pdf p.86 + p.89). */
export const HINGE_MM = {
  /** Spine protrusion past the left body edge (-X). */
  spineWidth: pxToMm(P86_OPEN.xLeft - P86_OPEN.hingeLeft), // 2.78 mm
  yTop: openYmm(P86_OPEN.hingeTop),
  yBottom: openYmm(P86_OPEN.hingeBottom),
  length: pxToMm(P86_OPEN.hingeBottom - P86_OPEN.hingeTop), // 211.7 mm
  /** Pivot axis X and Z (pin center runs along Y). */
  pivotX: -BODY_MM.width / 2 - 1.35,
  pivotZ: BODY_MM.zFront + 1.05,
  pinRadius: 0.72,
  /** Three knuckle Y intervals on the lid left edge (pdf p.89 Ref 2 & Ref 3). */
  knucklesY: [
    [openYmm(545), openYmm(690)],
    [openYmm(1125), openYmm(1265)],
    [openYmm(1690), openYmm(1840)],
  ] as readonly (readonly [number, number])[],
  /** Six M1.7x13.5 screw Y positions along Bracket B (pdf p.89 Ref 4 & Ref 7). */
  screwYs: [
    openYmm(585),
    openYmm(810),
    openYmm(1055),
    openYmm(1315),
    openYmm(1560),
    openYmm(1795),
  ] as readonly number[],
  /** Screw Ref 7 specification from pdf p.89 parts table: M1.7 x 13.5 mm. */
  screwDia: 1.7,
  screwLength: 13.5,
  screwHeadDia: 3.1,
} as const;

/** Rear battery bay and removable cover (Ref 1 COVER, BATTERY; pdf p.84, p.85, p.89). */
export const BATTERY_MM = {
  /** Cover sits at the lower rear of the remote (pdf p.89). */
  width: 44.5,
  length: 58.0,
  yCenter: openYmm(1755), // lower grip region beneath power/volume area
  yBottom: openYmm(1938),
  yTop: openYmm(1938) + 58.0,
  coverThickness: 1.8,
  bayWidth: 33.5,
  bayLength: 53.5,
  bayDepth: 13.2,
  /** Two LR6 AA cells side by side (14.5 mm dia x 50.5 mm length). */
  cellRadius: 7.1,
  cellLength: 49.8,
  cellSpacingX: 15.2,
} as const;

/** Right-side thumb catch / lid opening notch (pdf p.86 Open + Side + p.89). */
export const THUMB_CATCH_MM = {
  yTop: openYmm(P86_SIDE.thumbYTop),
  yBottom: openYmm(P86_SIDE.thumbYBottom),
  yCenter: openYmm((P86_SIDE.thumbYTop + P86_SIDE.thumbYBottom) / 2),
  length: pxToMm(P86_SIDE.thumbYBottom - P86_SIDE.thumbYTop), // 18.86 mm
  xDeckCenter: openXmm(1192),
} as const;

/** Circular 4-way and volume ring center coordinates and radii in mm (pdf p.86 Open view). */
export const RINGS_MM = {
  tape: {
    cx: openXmm(937),
    cy: openYmm(661),
    bezelOuterR: pxToMm(88),
    bezelInnerR: pxToMm(80),
    wedgeOuterR: pxToMm(76),
    wedgeInnerR: pxToMm(26),
    pillW: pxToMm(48),
    pillH: pxToMm(18),
    proud: 1.7,
    underCover: true,
  },
  disc: {
    cx: openXmm(937),
    cy: openYmm(908),
    bezelOuterR: pxToMm(88),
    bezelInnerR: pxToMm(80),
    wedgeOuterR: pxToMm(76),
    wedgeInnerR: pxToMm(26),
    pillW: pxToMm(48),
    pillH: pxToMm(18),
    proud: 1.7,
    underCover: true,
  },
  opCtrl: {
    cx: openXmm(1096),
    cy: openYmm(1400),
    bezelOuterR: pxToMm(88),
    bezelInnerR: pxToMm(80),
    wedgeOuterR: pxToMm(76),
    wedgeInnerR: pxToMm(26),
    pillW: pxToMm(48),
    pillH: pxToMm(18),
    /** Projects through lid cutout (side view: 1302 vs bodyFront 1328 = 26 px = 4.0 mm above body). */
    proud: 4.0,
    underCover: false,
  },
  volume: {
    cx: openXmm(1095),
    cy: openYmm(1628),
    bezelOuterR: pxToMm(98),
    bezelInnerR: pxToMm(90),
    arcOuterR: pxToMm(87),
    arcInnerR: pxToMm(45),
    muteCollarR: pxToMm(37),
    muteR: pxToMm(29),
    /** Tallest sculpted dome on face (side view: 1296 vs bodyFront 1328 = 32 px = 4.95 mm above body). */
    proud: 4.9,
    muteProud: 3.9,
    underCover: false,
  },
} as const;

/** Closed-lid vertical channel and cutout geometry (pdf p.86 Closed + p.89 Ref 2). */
export const LID_CHANNEL_MM = {
  /** Channel left/right mapped into Open-view X (same horizontal offset as keys 1..12: 1096 - 566 = +530 px). */
  xLeft: openXmm(P86_CLOSED.channelLeft + 530),
  xRight: openXmm(P86_CLOSED.channelRight + 530),
  xCenter: openXmm(P86_CLOSED.channelCenter + 530),
  /** Narrow vertical light-pipe slits to the left of keys 1-11 on the closed lid. */
  slitX: openXmm(P86_CLOSED.slitX + 530),
  slitW: pxToMm(6),
  slitH: pxToMm(22),
  /** Subtle recessed trough depth of the right-hand vertical channel on the lid. */
  channelRecess: 0.75,
} as const;

/** Transmit / Learn indicator LED window (pdf p.86 Open view). */
export const TRANSMIT_LED_MM = {
  cx: openXmm(1096),
  cy: openYmm(497),
  w: pxToMm(19), // 2.94 mm
  h: pxToMm(36), // 5.56 mm
  proud: 3.1,
} as const;

/* ---------------------------------------------------------------- keys (all 62) */

export type KeyShapeKind =
  | 'rect-tall'
  | 'rect-low'
  | 'square-low'
  | 'pinhole'
  | 'ring-wedge'
  | 'vol-arc'
  | 'mute-circle'
  | 'power-crescent'
  | 'power-trap'
  | 'side-pill';

export type KeyGroupId =
  | 'source'
  | 'power'
  | 'ring'
  | 'volume'
  | 'setup'
  | 'tape'
  | 'disc'
  | 'tuner'
  | 'numbers'
  | 'learn'
  | 'side';

export interface KeySpec {
  /** Key number from data/manual/remote.json (1..60, 62, 64). */
  no: number;
  /** Anchor and hotspot id, e.g. 'key-1'. */
  id: string;
  /** Manual table name from remote.json. */
  name: string;
  group: KeyGroupId;
  shape: KeyShapeKind;
  /** Center X in remote-local mm. */
  x: number;
  /** Center Y in remote-local mm. */
  y: number;
  /** Width in mm (for rectangular/square/pill/trapezoid/pinhole). */
  w: number;
  /** Height in mm. */
  h: number;
  /** Corner radius in mm. */
  r: number;
  /** Height proud of the main body key deck (+Z, or +X for side key 62) in mm. */
  proud: number;
  /** Covered when lid (SW4) is closed. */
  underCover: boolean;
  /** Legend printed directly on the rubber key cap (from PDF p.86). */
  capLegend: string;
  /** Optional secondary line printed on the key cap. */
  capLegend2?: string;
  /** For ring-wedge keys: which ring and direction. */
  ringId?: 'tape' | 'disc' | 'opCtrl';
  wedgeDir?: 'top' | 'right' | 'bottom' | 'left';
  /** For vol-arc / power-crescent / power-trap: side or vertical half. */
  variant?: 'left' | 'right' | 'top' | 'bottom';
  /** Associated key lamp id(s) that backlight this key. */
  lamps?: string[];
}

const SOURCE_W = pxToMm(91); // 14.06 mm
const SOURCE_H = pxToMm(26); // 4.02 mm
const SOURCE_PROUD = 3.65; // pokes cleanly through the 2.94 mm lid

const SQ_W = pxToMm(37); // 5.72 mm
const SQ_H = pxToMm(30); // 4.64 mm
const NUM_W = pxToMm(48); // 7.42 mm
const NUM_H = pxToMm(27); // 4.17 mm
const LOW_PROUD = 1.65; // clears closed lid comfortably

const RECT_TALL = (
  no: number,
  name: string,
  ox: number,
  oy: number,
  capLegend: string,
  lamp: string,
): KeySpec => ({
  no,
  id: `key-${no}`,
  name,
  group: 'source',
  shape: 'rect-tall',
  x: openXmm(ox),
  y: openYmm(oy),
  w: SOURCE_W,
  h: SOURCE_H,
  r: 0.75,
  proud: SOURCE_PROUD,
  underCover: false,
  capLegend,
  lamps: [lamp],
});

const SQ_LOW = (
  no: number,
  name: string,
  group: KeyGroupId,
  ox: number,
  oy: number,
  capLegend = '',
  w = SQ_W,
  h = SQ_H,
  lamps?: string[],
): KeySpec => ({
  no,
  id: `key-${no}`,
  name,
  group,
  shape: 'square-low',
  x: openXmm(ox),
  y: openYmm(oy),
  w,
  h,
  r: 0.7,
  proud: LOW_PROUD,
  underCover: true,
  capLegend,
  lamps,
});

const NUM_LOW = (
  no: number,
  name: string,
  ox: number,
  oy: number,
  capLegend: string,
  w = NUM_W,
): KeySpec => ({
  no,
  id: `key-${no}`,
  name,
  group: 'numbers',
  shape: 'rect-low',
  x: openXmm(ox),
  y: openYmm(oy),
  w,
  h: NUM_H,
  r: 0.65,
  proud: LOW_PROUD,
  underCover: true,
  capLegend,
});

/** All 62 keys measured from PDF p.86 Open view and matched to remote.json key numbers. */
export const KEY_SPECS: readonly KeySpec[] = [
  // Right column: Source & Effect keys (1..12), exposed through lid cutouts
  RECT_TALL(1, 'TAPE', 1096, 567, 'MD/TAPE 1', 'Z1'),
  RECT_TALL(2, 'CD', 1096, 628, 'CD', 'Z2'),
  RECT_TALL(3, 'TUNER', 1096, 690, 'TUNER', 'Z3'),
  RECT_TALL(4, 'VCR 1', 1096, 754, 'VCR 1', 'Z4'),
  RECT_TALL(5, 'LD', 1096, 815, 'LD', 'Z5'),
  RECT_TALL(6, 'TV/DBS', 1096, 876, 'TV/DBS', 'Z6'),
  RECT_TALL(7, 'VCR 2', 1096, 939, 'VCR 2', 'Z7'),
  RECT_TALL(8, 'DVD/VCR 3', 1096, 1000, 'DVD/VCR 3', 'Z8'),
  RECT_TALL(9, 'V-AUX', 1096, 1062, 'V-AUX', 'Z9'),
  RECT_TALL(10, 'TAPE 2 MON/EXTDEC', 1096, 1131, 'TAPE 2 MON', 'Z10'),
  RECT_TALL(11, 'PHONO', 1096, 1189, 'PHONO', 'Z11'),
  RECT_TALL(12, 'EFFECT', 1096, 1249, 'EFFECT', 'Z12'),

  // Bottom-left Power keys (13..16), exposed through lid cutouts
  {
    no: 13,
    id: 'key-13',
    name: 'SYSTEM POWER',
    group: 'power',
    shape: 'power-crescent',
    variant: 'top',
    x: openXmm(957),
    y: openYmm(1588),
    w: pxToMm(52),
    h: pxToMm(74),
    r: 1.0,
    proud: 3.7,
    underCover: false,
    capLegend: '',
  },
  {
    no: 14,
    id: 'key-14',
    name: 'POWER OFF',
    group: 'power',
    shape: 'power-crescent',
    variant: 'bottom',
    x: openXmm(957),
    y: openYmm(1668),
    w: pxToMm(52),
    h: pxToMm(74),
    r: 1.0,
    proud: 3.7,
    underCover: false,
    capLegend: '',
  },
  {
    no: 15,
    id: 'key-15',
    name: 'TV POWER',
    group: 'power',
    shape: 'power-trap',
    variant: 'top',
    x: openXmm(888),
    y: openYmm(1590),
    w: pxToMm(43),
    h: pxToMm(42),
    r: 0.9,
    proud: 3.6,
    underCover: false,
    capLegend: '',
  },
  {
    no: 16,
    id: 'key-16',
    name: 'VCR POWER',
    group: 'power',
    shape: 'power-trap',
    variant: 'bottom',
    x: openXmm(888),
    y: openYmm(1666),
    w: pxToMm(43),
    h: pxToMm(42),
    r: 0.9,
    proud: 3.6,
    underCover: false,
    capLegend: '',
  },

  // Operation Control 4-way ring (17..20), exposed through lid circular cutout
  {
    no: 17,
    id: 'key-17',
    name: '∧ PLAY ∧',
    group: 'ring',
    shape: 'ring-wedge',
    ringId: 'opCtrl',
    wedgeDir: 'top',
    x: openXmm(1096),
    y: openYmm(1350),
    w: pxToMm(80),
    h: pxToMm(48),
    r: 0.8,
    proud: RINGS_MM.opCtrl.proud,
    underCover: false,
    capLegend: '▷',
    capLegend2: '∧',
    lamps: ['Z13'],
  },
  {
    no: 18,
    id: 'key-18',
    name: '+ ▷▷| +',
    group: 'ring',
    shape: 'ring-wedge',
    ringId: 'opCtrl',
    wedgeDir: 'right',
    x: openXmm(1149),
    y: openYmm(1400),
    w: pxToMm(48),
    h: pxToMm(80),
    r: 0.8,
    proud: RINGS_MM.opCtrl.proud,
    underCover: false,
    capLegend: '▷▷|',
    capLegend2: '+',
    lamps: ['Z14'],
  },
  {
    no: 19,
    id: 'key-19',
    name: '− |◁◁ −',
    group: 'ring',
    shape: 'ring-wedge',
    ringId: 'opCtrl',
    wedgeDir: 'left',
    x: openXmm(1045),
    y: openYmm(1400),
    w: pxToMm(48),
    h: pxToMm(80),
    r: 0.8,
    proud: RINGS_MM.opCtrl.proud,
    underCover: false,
    capLegend: '|◁◁',
    capLegend2: '−',
    lamps: ['Z16'],
  },
  {
    no: 20,
    id: 'key-20',
    name: '∨ PAUSE/STOP ∨',
    group: 'ring',
    shape: 'ring-wedge',
    ringId: 'opCtrl',
    wedgeDir: 'bottom',
    x: openXmm(1096),
    y: openYmm(1450),
    w: pxToMm(80),
    h: pxToMm(48),
    r: 0.8,
    proud: RINGS_MM.opCtrl.proud,
    underCover: false,
    capLegend: '▯▯/□',
    lamps: ['Z15'],
  },

  // Master Volume ring (21..23), exposed through lid circular cutout
  {
    no: 21,
    id: 'key-21',
    name: 'VOLUME +',
    group: 'volume',
    shape: 'vol-arc',
    variant: 'right',
    x: openXmm(1164),
    y: openYmm(1628),
    w: pxToMm(44),
    h: pxToMm(160),
    r: 1.0,
    proud: RINGS_MM.volume.proud,
    underCover: false,
    capLegend: '∧',
  },
  {
    no: 22,
    id: 'key-22',
    name: 'VOLUME −',
    group: 'volume',
    shape: 'vol-arc',
    variant: 'left',
    x: openXmm(1025),
    y: openYmm(1628),
    w: pxToMm(44),
    h: pxToMm(160),
    r: 1.0,
    proud: RINGS_MM.volume.proud,
    underCover: false,
    capLegend: '∨',
  },
  {
    no: 23,
    id: 'key-23',
    name: 'MUTE',
    group: 'volume',
    shape: 'mute-circle',
    x: openXmm(1095),
    y: openYmm(1628),
    w: RINGS_MM.volume.muteR * 2,
    h: RINGS_MM.volume.muteR * 2,
    r: RINGS_MM.volume.muteR,
    proud: RINGS_MM.volume.muteProud,
    underCover: false,
    capLegend: 'MUTE',
  },

  // Setup column (24..27), under lid
  SQ_LOW(24, 'LEVEL', 'setup', 871, 1370, '', pxToMm(36), pxToMm(28)),
  SQ_LOW(25, 'TEST', 'setup', 871, 1426, '', pxToMm(36), pxToMm(28)),
  SQ_LOW(26, 'SLEEP', 'setup', 871, 1482, '', pxToMm(36), pxToMm(28)),
  SQ_LOW(27, 'ON SCREEN', 'setup', 936, 1482, '', pxToMm(36), pxToMm(28)),

  // Tape section (28..35), under lid (backlit by Z17)
  {
    no: 28,
    id: 'key-28',
    name: 'PLAY',
    group: 'tape',
    shape: 'ring-wedge',
    ringId: 'tape',
    wedgeDir: 'top',
    x: openXmm(937),
    y: openYmm(613),
    w: pxToMm(80),
    h: pxToMm(48),
    r: 0.7,
    proud: RINGS_MM.tape.proud,
    underCover: true,
    capLegend: '▷',
    lamps: ['Z17'],
  },
  {
    no: 29,
    id: 'key-29',
    name: '▷▷',
    group: 'tape',
    shape: 'ring-wedge',
    ringId: 'tape',
    wedgeDir: 'right',
    x: openXmm(990),
    y: openYmm(661),
    w: pxToMm(48),
    h: pxToMm(80),
    r: 0.7,
    proud: RINGS_MM.tape.proud,
    underCover: true,
    capLegend: '▷▷',
    lamps: ['Z17'],
  },
  {
    no: 30,
    id: 'key-30',
    name: '◁◁',
    group: 'tape',
    shape: 'ring-wedge',
    ringId: 'tape',
    wedgeDir: 'left',
    x: openXmm(884),
    y: openYmm(661),
    w: pxToMm(48),
    h: pxToMm(80),
    r: 0.7,
    proud: RINGS_MM.tape.proud,
    underCover: true,
    capLegend: '◁◁',
    lamps: ['Z17'],
  },
  {
    no: 31,
    id: 'key-31',
    name: 'STOP',
    group: 'tape',
    shape: 'ring-wedge',
    ringId: 'tape',
    wedgeDir: 'bottom',
    x: openXmm(937),
    y: openYmm(709),
    w: pxToMm(80),
    h: pxToMm(48),
    r: 0.7,
    proud: RINGS_MM.tape.proud,
    underCover: true,
    capLegend: '□',
    lamps: ['Z17'],
  },
  SQ_LOW(32, 'A/B', 'tape', 1008, 567, '', SQ_W, SQ_H, ['Z17']),
  SQ_LOW(33, 'REC/PAUSE', 'tape', 866, 567, '', SQ_W, SQ_H, ['Z17']),
  SQ_LOW(34, 'DIR A', 'tape', 866, 752, '', SQ_W, SQ_H, ['Z17']),
  SQ_LOW(35, 'DIR B', 'tape', 1008, 752, '', SQ_W, SQ_H, ['Z17']),

  // Disc section (36..43), under lid (backlit by Z18)
  {
    no: 36,
    id: 'key-36',
    name: 'PLAY',
    group: 'disc',
    shape: 'ring-wedge',
    ringId: 'disc',
    wedgeDir: 'top',
    x: openXmm(937),
    y: openYmm(860),
    w: pxToMm(80),
    h: pxToMm(48),
    r: 0.7,
    proud: RINGS_MM.disc.proud,
    underCover: true,
    capLegend: '▷',
    lamps: ['Z18'],
  },
  {
    no: 37,
    id: 'key-37',
    name: '▷▷|',
    group: 'disc',
    shape: 'ring-wedge',
    ringId: 'disc',
    wedgeDir: 'right',
    x: openXmm(990),
    y: openYmm(908),
    w: pxToMm(48),
    h: pxToMm(80),
    r: 0.7,
    proud: RINGS_MM.disc.proud,
    underCover: true,
    capLegend: '▷▷|',
    lamps: ['Z18'],
  },
  {
    no: 38,
    id: 'key-38',
    name: '|◁◁',
    group: 'disc',
    shape: 'ring-wedge',
    ringId: 'disc',
    wedgeDir: 'left',
    x: openXmm(884),
    y: openYmm(908),
    w: pxToMm(48),
    h: pxToMm(80),
    r: 0.7,
    proud: RINGS_MM.disc.proud,
    underCover: true,
    capLegend: '|◁◁',
    lamps: ['Z18'],
  },
  {
    no: 39,
    id: 'key-39',
    name: 'PAUSE/STOP',
    group: 'disc',
    shape: 'ring-wedge',
    ringId: 'disc',
    wedgeDir: 'bottom',
    x: openXmm(937),
    y: openYmm(956),
    w: pxToMm(80),
    h: pxToMm(48),
    r: 0.7,
    proud: RINGS_MM.disc.proud,
    underCover: true,
    capLegend: '▯▯/□',
    lamps: ['Z18'],
  },
  SQ_LOW(40, 'DISC', 'disc', 1008, 815, '', SQ_W, SQ_H, ['Z18']),
  SQ_LOW(41, 'STOP', 'disc', 866, 815, '', SQ_W, SQ_H, ['Z18']),
  SQ_LOW(42, '▷▷', 'disc', 1008, 1000, '', SQ_W, SQ_H, ['Z18']),
  SQ_LOW(43, '◁◁', 'disc', 866, 1000, '', SQ_W, SQ_H, ['Z18']),

  // Tuner preset row (44..46), under lid (backlit by Z19)
  SQ_LOW(44, 'A/B/C/D/E', 'tuner', 1007, 1062, '∧', pxToMm(36), pxToMm(27), ['Z19']),
  SQ_LOW(45, 'PRESET +', 'tuner', 936, 1062, '+', pxToMm(48), pxToMm(27), ['Z19']),
  SQ_LOW(46, 'PRESET −', 'tuner', 871, 1062, '−', pxToMm(48), pxToMm(27), ['Z19']),

  // Sound-field number grid (47..58), under lid
  NUM_LOW(47, '1', 871, 1131, '1'),
  NUM_LOW(48, '2', 936, 1131, '2'),
  NUM_LOW(49, '3', 1001, 1131, '3'),
  NUM_LOW(50, '4', 871, 1190, '4'),
  NUM_LOW(51, '5', 936, 1190, '5'),
  NUM_LOW(52, '6', 1001, 1190, '6'),
  NUM_LOW(53, '7', 871, 1249, '7'),
  NUM_LOW(54, '8', 936, 1249, '8'),
  NUM_LOW(55, '9', 1001, 1249, '9'),
  NUM_LOW(56, '10', 871, 1309, '10'),
  NUM_LOW(57, '11', 936, 1309, '11'),
  NUM_LOW(58, '12', 1006, 1309, '12', pxToMm(36)),

  // Top recessed pinhole keys (59, 60, 64), under lid
  {
    no: 59,
    id: 'key-59',
    name: 'MACRO',
    group: 'learn',
    shape: 'pinhole',
    x: openXmm(1004),
    y: openYmm(506),
    w: pxToMm(28),
    h: pxToMm(28),
    r: pxToMm(14),
    proud: 0.45,
    underCover: true,
    capLegend: '',
  },
  {
    no: 60,
    id: 'key-60',
    name: 'LEARN',
    group: 'learn',
    shape: 'pinhole',
    x: openXmm(937),
    y: openYmm(506),
    w: pxToMm(28),
    h: pxToMm(28),
    r: pxToMm(14),
    proud: 0.45,
    underCover: true,
    capLegend: '',
  },
  {
    no: 64,
    id: 'key-64',
    name: 'CLEAR',
    group: 'learn',
    shape: 'pinhole',
    x: openXmm(870),
    y: openYmm(506),
    w: pxToMm(28),
    h: pxToMm(28),
    r: pxToMm(14),
    proud: 0.45,
    underCover: true,
    capLegend: '',
  },

  // Side LIGHT key (62) on the right edge (pdf p.86 Side view y=1296..1405)
  {
    no: 62,
    id: 'key-62',
    name: 'LIGHT',
    group: 'side',
    shape: 'side-pill',
    x: BODY_MM.width / 2,
    y: openYmm((P86_SIDE.lightYTop + P86_SIDE.lightYBottom) / 2),
    w: pxToMm(22), // depth along Z (~3.4 mm)
    h: pxToMm(P86_SIDE.lightYBottom - P86_SIDE.lightYTop), // 16.85 mm tall
    r: 1.4,
    proud: 2.1, // protrudes along +X from right sidewall
    underCover: false,
    capLegend: 'LIGHT',
  },
];

/* ---------------------------------------------------------------- lamps (Z1..Z19) */

export interface LampSpec {
  id: string;
  x: number;
  y: number;
  /** Optional slit on closed lid that also passes light from this lamp. */
  hasLidSlit?: boolean;
  /** True for Z11 which is listed on p.85/p.88 but unlabelled on the p.86 drawing. */
  uncertainOnP86?: boolean;
  note?: string;
}

/**
 * Key illumination LED points Z1..Z19 (pdf p.86 numbered view mapped to Open view).
 * Note: Z10 is drawn between keys 10 and 11 on p.86 while Z11 is unlabelled on p.86
 * (p.88 assigns Z10 to key 10 and Z11 to key 11). Both are modelled here so lighting
 * table lookups illuminate the expected position.
 */
export const LAMP_SPECS: readonly LampSpec[] = [
  { id: 'Z1', x: openXmm(1096), y: openYmm(541), hasLidSlit: true },
  { id: 'Z2', x: openXmm(1096), y: openYmm(601), hasLidSlit: true },
  { id: 'Z3', x: openXmm(1096), y: openYmm(664), hasLidSlit: true },
  { id: 'Z4', x: openXmm(1096), y: openYmm(725), hasLidSlit: true },
  { id: 'Z5', x: openXmm(1096), y: openYmm(787), hasLidSlit: true },
  { id: 'Z6', x: openXmm(1096), y: openYmm(848), hasLidSlit: true },
  { id: 'Z7', x: openXmm(1096), y: openYmm(910), hasLidSlit: true },
  { id: 'Z8', x: openXmm(1096), y: openYmm(972), hasLidSlit: true },
  { id: 'Z9', x: openXmm(1096), y: openYmm(1033), hasLidSlit: true },
  { id: 'Z10', x: openXmm(1096), y: openYmm(1156), hasLidSlit: true },
  {
    id: 'Z11',
    x: openXmm(1096),
    y: openYmm(1162),
    hasLidSlit: true,
    uncertainOnP86: true,
    note: 'Listed on PDF p.85 and p.88 for key 11 (PHONO); unlabelled on p.86 drawing.',
  },
  { id: 'Z12', x: openXmm(1096), y: openYmm(1221) },
  { id: 'Z13', x: openXmm(1096), y: openYmm(1298) },
  { id: 'Z14', x: openXmm(1184), y: openYmm(1400) },
  { id: 'Z15', x: openXmm(1096), y: openYmm(1498) },
  { id: 'Z16', x: openXmm(998), y: openYmm(1400) },
  { id: 'Z17', x: openXmm(937), y: openYmm(558) },
  { id: 'Z18', x: openXmm(937), y: openYmm(806) },
  { id: 'Z19', x: openXmm(937), y: openYmm(1032) },
];

/* ---------------------------------------------------------------- switches (SW1..SW4) */

export const SWITCHES_MM = {
  /** SW 1: PARAMETER (top) / SET MENU (bottom), recessed vertical slider under lid (pdf p.86 Open). */
  sw1: {
    cx: openXmm(936),
    cy: openYmm(1395),
    slotW: pxToMm(34),
    slotH: pxToMm(55),
    knobW: pxToMm(28),
    knobH: pxToMm(22),
    travelY: pxToMm(26),
  },
  /** SW 2: Bank A / B / C, 3-position right-side slide switch (pdf p.86 Open + Side). */
  sw2: {
    x: BODY_MM.width / 2,
    cy: openYmm((P86_SIDE.sw2YTop + P86_SIDE.sw2YBottom) / 2), // ~y=814
    z: BODY_MM.zParting - 1.3,
    slotH: pxToMm(P86_SIDE.sw2YBottom - P86_SIDE.sw2YTop), // 20.7 mm
    slotD: pxToMm(24), // 3.7 mm
    knobH: pxToMm(70), // 10.8 mm long 3-rib slider
    knobD: pxToMm(18),
    protrusion: 2.0,
    travelY: pxToMm(46), // 3 positions A (top), B (mid), C (bottom)
    /** Front-face A/B/C visual indicator boxes beside keys 2, 5, 8 (pdf p.86 Open). */
    frontMarkerX: openXmm(1176),
    frontMarkerYs: {
      A: openYmm(623),
      B: openYmm(814),
      C: openYmm(998),
    },
  },
  /** SW 3: MACRO OFF / QUICK / SLOW, 3-position recessed right-side slide switch (pdf p.86 Side). */
  sw3: {
    x: BODY_MM.width / 2,
    cy: openYmm((P86_SIDE.sw3SlotYTop + P86_SIDE.sw3SlotYBottom) / 2), // ~y=1538
    z: BODY_MM.zParting - 1.3,
    bayYTop: openYmm(P86_SIDE.sw3BayYTop),
    bayYBottom: openYmm(P86_SIDE.sw3BayYBottom),
    slotH: pxToMm(P86_SIDE.sw3SlotYBottom - P86_SIDE.sw3SlotYTop), // 10.0 mm
    slotD: pxToMm(24),
    knobH: pxToMm(26), // 4.0 mm
    knobD: pxToMm(16),
    protrusion: 1.9,
    travelY: pxToMm(36),
  },
  /** SW 4: Cover open/close plunger microswitch at bottom-left bezel notch (pdf p.86 Open + Numbered). */
  sw4: {
    cx: openXmm(835),
    cy: openYmm(1703),
    pinRadius: 1.15,
    proudOpen: 2.1,
    proudClosed: 0.35,
  },
} as const;

/* ---------------------------------------------------------------- exploded view (pdf p.89) */

export type RemotePartId =
  | 'part-1'
  | 'part-2'
  | 'part-3'
  | 'part-4'
  | 'part-5-top'
  | 'part-5-bottom'
  | 'part-6'
  | 'part-7';

export interface ExplodePartSpec {
  id: RemotePartId;
  /** Balloon reference number from data/manual/remote.json (`explodedView`, pdf p.89). */
  ref: string;
  partNo: string;
  desc: string;
  /** Translation offset at explode = 1 in remote-local mm [dx, dy, dz]. */
  explodeOffsetMm: readonly [number, number, number];
  /** Optional local rotation at explode = 1 in radians [rx, ry, rz]. */
  explodeRotationRad?: readonly [number, number, number];
  /** Local anchor point on the part for its balloon hotspot (mm relative to part origin). */
  balloonAnchorLocalMm: readonly [number, number, number];
}

/**
 * Exploded-view parts and separation vectors taken from data/manual/remote.json (`explodedView` & `parts`, pdf p.89).
 * Ref 5 (GUIDE PIN) appears twice on the drawing, one at each end of the hinge pin Ref 6.
 * Ref 7 (SCREW M1.7x13.5) is instanced at all six screw holes of Bracket B (Ref 4).
 */
export const EXPLODE_PARTS: readonly ExplodePartSpec[] = [
  {
    id: 'part-1',
    ref: '1',
    partNo: 'CX680040',
    desc: 'COVER, BATTERY',
    explodeOffsetMm: [0, -34, -44],
    balloonAnchorLocalMm: [-18, -14, -4],
  },
  {
    id: 'part-2',
    ref: '2',
    partNo: 'CX680610',
    desc: 'LID',
    explodeOffsetMm: [-28, 16, 122],
    balloonAnchorLocalMm: [14, 18, 4],
  },
  {
    id: 'part-3',
    ref: '3',
    partNo: 'CX680060',
    desc: 'BRACKET A',
    explodeOffsetMm: [-72, 2, 16],
    balloonAnchorLocalMm: [-4, 32, 4],
  },
  {
    id: 'part-4',
    ref: '4',
    partNo: 'CX680070',
    desc: 'BRACKET B',
    explodeOffsetMm: [-34, 0, 4],
    balloonAnchorLocalMm: [0, 26, -6],
  },
  {
    id: 'part-5-top',
    ref: '5',
    partNo: 'CX680080',
    desc: 'GUIDE PIN (top)',
    explodeOffsetMm: [-53, 28, 10],
    balloonAnchorLocalMm: [0, 6, 4],
  },
  {
    id: 'part-5-bottom',
    ref: '5',
    partNo: 'CX680080',
    desc: 'GUIDE PIN (bottom)',
    explodeOffsetMm: [-53, -28, 10],
    balloonAnchorLocalMm: [0, -6, 4],
  },
  {
    id: 'part-6',
    ref: '6',
    partNo: 'CX680090',
    desc: 'PIN',
    explodeOffsetMm: [-53, 1, 10],
    balloonAnchorLocalMm: [0, 52, 4],
  },
  {
    id: 'part-7',
    ref: '7',
    partNo: 'EX603910',
    desc: 'SCREW M1.7x13.5',
    explodeOffsetMm: [-17, 0, -2],
    balloonAnchorLocalMm: [2, openYmm(1795), 0],
  },
];

export const MEASUREMENTS = {
  PX_PER_MM,
  MM_TO_SCENE,
  P86_OPEN,
  P86_CLOSED,
  P86_SIDE,
  BODY_MM,
  IR_WINDOW_MM,
  HINGE_MM,
  BATTERY_MM,
  THUMB_CATCH_MM,
  RINGS_MM,
  LID_CHANNEL_MM,
  TRANSMIT_LED_MM,
  SWITCHES_MM,
} as const;
