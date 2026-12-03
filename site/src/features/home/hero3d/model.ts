/*
 * Geometry and hotspot data for the home-page DSP-A1 model. Shared by the SVG poster (main chunk)
 * and the three.js scene (lazy chunk), so keep it free of three imports.
 *
 * Units are millimetres.
 * - Overall size 435 × 191 × 473 mm (W × H × D) for the Black finish; Titanium and Gold are 473 mm
 *   wide because of an extra panel on each side (manual pdf p.5, data/manual/overview.json `finishes`).
 * - Front-panel positions were measured on the front-panel drawing (pdf p.2, bbox 815,880,1485,660):
 *   3.375 page px per mm. Panel coordinates: x from the left edge, y down from the top edge.
 * - Internal positions come from the INTERNAL VIEW drawing (pdf p.8): 1.943 page px per mm.
 *   Coordinates: x from the left side (seen from the front), z back from the front face.
 * - Rear positions come from the R/T rear-panel drawing (pdf p.3): 4.56 page px per mm.
 *   Coordinates: u from the left edge of the drawing (seen from behind), v down from the top.
 */
import { slug } from '../../../lib/links.ts';

export type View = 'front' | 'door' | 'inside' | 'rear';
export type Finish = 'black' | 'titanium' | 'gold';

export const MM = {
  W: 435,
  H: 191,
  D: 473,
  /** Feet height. */
  FOOT: 21,
  /** Front panel height (feet + panel = overall height). */
  PANEL_H: 170,
  /** Front panel thickness (top view: 26 mm). */
  PANEL_T: 26,
  /** How far the two big knobs stand proud of the panel. */
  KNOB: 22,
  /** Front face to the outside of the rear panel. */
  BODY_D: 420,
  /** Extra side panel on Titanium and Gold (473 − 435) / 2. */
  CHEEK: 19,
} as const;

/** z of the front face of the panel (the model is centred on the overall depth). */
export const Z_FRONT = MM.D / 2 - MM.KNOB;
export const PANEL_TOP = MM.FOOT + MM.PANEL_H;
export const Z_REAR = Z_FRONT - MM.BODY_D;

export const FINISHES: { id: Finish; label: string; width: number }[] = [
  { id: 'black', label: 'Black', width: 435 },
  { id: 'titanium', label: 'Titanium', width: 473 },
  { id: 'gold', label: 'Gold', width: 473 },
];

/** Front-panel layout in panel coordinates (mm). */
export const FRONT = {
  /** Engraved lines across the panel. */
  lines: [37.8, 90.6],
  /** Thin line through the middle of the upper band, linking the controls. */
  midLine: 64.4,
  legendY: 15.5,
  standby: { x: 19.6, y: 59.6, w: 24.6, h: 11.8 },
  display: { x: 56.8, y: 45, w: 210.2, h: 39.5 },
  sensor: { x: 59.7, y: 63.6, w: 15.1, h: 16.4 },
  tape2: { x: 277.6, y: 60.7, w: 14.2, h: 6.9 },
  selector: { cx: 325.8, cy: 61.9, r: 22, ring: 24.2 },
  volume: { cx: 388.4, cy: 61.9, r: 22.3, scale: 27.7 },
  knobLabelY: 31.3,
  /** The hinged door over the lower controls. */
  door: { x: 55.4, y: 97, w: 299.2, h: 59 },
  strip: { x: 102.8, y: 99.6, w: 162.6, h: 15.1 },
  buttonY: 111,
  buttons: [
    { id: 'set-minus', cx: 119.7, label: '−' },
    { id: 'set-plus', cx: 135.2, label: '+' },
    { id: 'next', cx: 162.2, label: '' },
    { id: 'prog-down', cx: 190.6, label: '◁' },
    { id: 'prog-up', cx: 207.1, label: '▷' },
    { id: 'effect', cx: 229.8, label: '' },
    { id: 'input-mode', cx: 252.1, label: '' },
  ],
  buttonLegends: [
    { text: '−  SET MENU  +', cx: 127.5 },
    { text: 'NEXT', cx: 162.2 },
    { text: '◁  PROGRAM  ▷', cx: 198.9 },
    { text: 'EFFECT', cx: 229.8 },
    { text: 'INPUT MODE', cx: 252.1 },
  ],
  rowY: 132,
  rowLabelY: 120,
  phones: { cx: 84.5, r: 4.6 },
  bassExt: { cx: 109, w: 8, h: 5 },
  toneKnobs: [
    { id: 'bass', cx: 137.4, label: 'BASS' },
    { id: 'treble', cx: 168, label: 'TREBLE' },
    { id: 'balance', cx: 198.9, label: 'BALANCE' },
  ],
  toneR: 6.3,
  recOut: { cx: 238.4, r: 7 },
  aux: [
    { id: 's-video', cx: 278.7, label: 'S VIDEO', svideo: true },
    { id: 'video', cx: 294.9, label: 'VIDEO' },
    { id: 'aux-l', cx: 307.8, label: 'L' },
    { id: 'aux-r', cx: 322.2, label: 'R' },
  ],
  auxR: 5.4,
} as const;

/* ---------- hotspots ---------- */

export interface Hotspot {
  id: string;
  /** The name printed on the unit (or a plain name where nothing is printed). */
  label: string;
  /** Shorter name for the always-visible chips inside the case. */
  short?: string;
  /** One plain sentence: what it does. */
  what: string;
  /** Where clicking goes. */
  to?: string;
  /** An action instead of a link. */
  action?: 'door' | 'inside' | 'rear';
  /** Show a safety marker. */
  danger?: boolean;
  views: View[];
  /** Front: panel coordinates plus how far the anchor stands proud of the panel. */
  front?: [x: number, y: number, dz: number];
  /** Inside: x from the left, z back from the front face, h above the chassis floor. */
  inside?: [x: number, z: number, h: number];
  /** Rear: drawing coordinates. */
  rear?: [u: number, v: number];
}

/** /specs/front deep link. The control ids there are slug(label) of the overview drawing labels. */
const front = (printed: string) => `/specs/front?control=${slug(printed)}`;
const rear = (id: string) => `/specs/rear?market=RT&jack=${id}`;
const UPPER: View[] = ['front', 'door'];
const LOWER: View[] = ['door'];

export const HOTSPOTS: Hotspot[] = [
  { id: 'standby', label: 'STANDBY/ON', what: 'The power button. Standby is not fully off: the standby supply stays live so the remote can wake the amp.',
    to: front('STANDBY/ON'), views: UPPER, front: [31.9, 65.5, 2] },
  { id: 'sensor', label: 'Remote sensor', what: 'The window for the remote-control receiver, at the left end of the display.',
    to: front('(remote sensor window)'), views: UPPER, front: [67.2, 71.8, 1] },
  { id: 'display', label: 'Front display', what: 'The fluorescent display: sound program, input and decoder lamps. In DIAG mode it shows why the amp protected itself.',
    to: front('Display: MOVIE THEATER 1 / DGTL Spectacle'), views: UPPER, front: [258, 49, 1] },
  { id: 'tape2', label: 'TAPE 2 MON / EXT. DECODER', what: 'Switches listening to the TAPE 2 jacks or to the six-channel external decoder input.',
    to: front('TAPE 2 MON / EXT. DECODER'), views: UPPER, front: [284.7, 64.2, 2] },
  { id: 'selector', label: 'INPUT SELECTOR', what: 'Chooses which connected source you hear and see.',
    to: front('INPUT SELECTOR'), views: UPPER, front: [325.8, 61.9, MM.KNOB] },
  { id: 'volume', label: 'VOLUME', what: 'Main loudness. The scale is decibels below full volume: 0 is loudest.',
    to: front('VOLUME'), views: UPPER, front: [388.4, 61.9, MM.KNOB] },
  { id: 'door', label: 'Front door', what: 'A hinged door over the SET MENU, PROGRAM and tone controls. Open it to see them.',
    action: 'door', views: ['front'], front: [205, 140, 4] },
  { id: 'set-menu', label: 'SET MENU − / +', what: 'Steps through and changes the SET MENU settings.',
    to: front('– SET MENU +'), views: LOWER, front: [127.5, 111, 3] },
  { id: 'next', label: 'NEXT', what: 'Moves to the next item while you are in the SET MENU.',
    to: front('NEXT'), views: LOWER, front: [162.2, 111, 3] },
  { id: 'program', label: 'PROGRAM ◁ / ▷', what: 'Steps backwards or forwards through the sound-field (DSP) programs.',
    to: front('◁ PROGRAM ▷'), views: LOWER, front: [198.9, 111, 3] },
  { id: 'effect', label: 'EFFECT', what: 'Turns the surround (DSP) effect on or off.',
    to: front('EFFECT'), views: LOWER, front: [229.8, 111, 3] },
  { id: 'input-mode', label: 'INPUT MODE', what: 'Chooses how the amp picks the signal on inputs that have digital jacks.',
    to: front('INPUT MODE'), views: LOWER, front: [252.1, 111, 3] },
  { id: 'phones', label: 'PHONES', what: 'Headphone jack.', to: front('PHONES'), views: LOWER, front: [84.5, 132, 1] },
  { id: 'bass-ext', label: 'BASS EXTENSION', what: 'Lifts the lowest notes of the main speakers.',
    to: front('BASS EXTENSION  ON / OFF'), views: LOWER, front: [109, 132, 2] },
  { id: 'bass', label: 'BASS', what: 'Turns the low notes of the main speakers up or down.', to: front('BASS'), views: LOWER, front: [137.4, 132, 8] },
  { id: 'treble', label: 'TREBLE', what: 'Turns the high notes of the main speakers up or down.', to: front('TREBLE'), views: LOWER, front: [168, 132, 8] },
  { id: 'balance', label: 'BALANCE', what: 'Shifts the sound towards the left or right main speaker.', to: front('BALANCE'), views: LOWER, front: [198.9, 132, 8] },
  { id: 'rec-out', label: 'REC OUT', what: 'Chooses which source goes to the recording outputs, separately from what you hear.',
    to: front('REC OUT'), views: LOWER, front: [238.4, 132, 8] },
  { id: 'video-aux', label: 'VIDEO AUX', what: 'Front input for a camcorder or console: S-video or composite video plus stereo sound.',
    to: front('VIDEO AUX: S VIDEO / VIDEO / L AUDIO R'), views: LOWER, front: [300.5, 132, 2] },

  /* inside: board slabs, internal view pdf p.8 */
  { id: 'b-video6', label: 'VIDEO (6)', what: 'Mains entry board: power cord, fuses and power relay. Live at full mains voltage whenever plugged in.',
    to: '/boards/52', danger: true, views: ['inside'], inside: [63, 386, 14] },
  { id: 'b-transformer', label: 'Power transformer', short: 'Transformer', what: 'The heaviest part: turns mains into the lower voltages the circuits use.',
    to: '/specs/inside', danger: true, views: ['inside'], inside: [63, 276, 112] },
  { id: 'b-fan', label: 'Fan', what: 'Cooling fan in front of the transformer. A dead fan lets the amp overheat and protect itself.',
    to: '/specs/inside?board=8', views: ['inside'], inside: [67, 145, 34] },
  { id: 'b-main3', label: 'MAIN (3)', what: 'Main power supply: makes the high DC voltages for the power amps and stores that charge.',
    to: '/boards/49', danger: true, views: ['inside'], inside: [17, 118, 112] },
  { id: 'b-heatsink-l', label: 'Heat sink (left)', short: 'Heat sink', what: 'Finned block that carries heat away from the power transistors. Hot in use.',
    to: '/specs/inside', views: ['inside'], inside: [150, 300, 106] },
  { id: 'b-heatsink-r', label: 'Heat sink (right)', short: 'Heat sink', what: 'The matching heat sink for the transistors on the other edge of the main amp board.',
    to: '/specs/inside', views: ['inside'], inside: [333, 300, 106] },
  { id: 'b-main1', label: 'MAIN (1)', what: 'Main power amplifier board for the main, centre and rear speakers.',
    to: '/boards/48', views: ['inside'], inside: [270, 215, 12] },
  { id: 'b-video5', label: 'VIDEO (5)', what: 'Power amplifier for the two front effect speakers.',
    to: '/boards/51', views: ['inside'], inside: [207, 213, 44] },
  { id: 'b-video3', label: 'VIDEO (3)', what: 'Low-voltage supply: the small steady voltages for the digital and video circuits.',
    to: '/boards/51', views: ['inside'], inside: [241, 78, 52] },
  { id: 'b-function', label: 'FUNCTION', what: 'Analog control board: input selection, volume and the system microcomputer.',
    to: '/boards/45', views: ['inside'], inside: [366, 140, 102] },
  { id: 'b-main2', label: 'MAIN (2)', what: 'Speaker terminal board. A cracked joint here silences one speaker.',
    to: '/boards/50', views: ['inside'], inside: [192, 409, 62] },
  { id: 'b-video1', label: 'VIDEO (1)', what: 'Video socket and switching board behind the rear video jacks.',
    to: '/boards/50', views: ['inside'], inside: [266, 340, 72] },
  { id: 'b-dsp5', label: 'DSP (5)', what: 'Analog audio socket board: the rear RCA inputs for PHONO, CD, TUNER and tapes.',
    to: '/boards/43', views: ['inside'], inside: [322, 407, 57] },
  { id: 'b-dsp1', label: 'DSP (1)', what: 'Main digital board: digital inputs, decoders and the sound-field processor.',
    to: '/boards/44', views: ['inside'], inside: [406, 340, 122] },
  { id: 'b-dsp2', label: 'DSP (2)', what: 'Plug-in DTS decoder board on the outside of DSP (1).',
    to: '/boards/43', views: ['inside'], inside: [425, 315, 92] },

  /* rear, R/T drawing pdf p.3 */
  { id: 'r-speakers', label: 'Speaker terminals', what: 'MAIN, CENTER A/B, FRONT and REAR speaker outputs. Switch off before touching the wires.',
    to: rear('spk-main'), views: ['rear'], rear: [229, 62] },
  { id: 'r-impedance', label: 'IMPEDANCE SELECTOR', what: 'Set it for your speakers before power on. A wrong setting can overload the amp.',
    to: rear('impedance-selector'), views: ['rear'], rear: [396, 37] },
  { id: 'r-digital', label: 'Digital inputs', what: 'Coaxial and optical digital inputs, plus the AC-3 RF input for laserdisc.',
    to: rear('coax-cd'), views: ['rear'], rear: [25, 96] },
  { id: 'r-audio', label: 'Audio inputs', what: 'PHONO, CD, TUNER and tape RCA jacks, plus the six-channel external decoder input.',
    to: rear('cd'), views: ['rear'], rear: [75, 67] },
  { id: 'r-video', label: 'Video jacks', what: 'Audio, composite and S-video for LD, TV/DBS, VCRs and DVD, plus MONITOR OUT.',
    to: rear('av-ld'), views: ['rear'], rear: [125, 67] },
  { id: 'r-coupler', label: 'Pre outs and main ins', what: 'Line-level couplers: PRE OUT / MAIN IN, centre, subwoofer, front and rear pre outs.',
    to: rear('pre-main'), views: ['rear'], rear: [261, 130] },
  { id: 'r-cord', label: 'Power cord', what: 'Mains lead entry. Unplug here before you open the amp.',
    to: rear('power-cord'), danger: true, views: ['rear'], rear: [339, 18] },
  { id: 'r-voltage', label: 'VOLTAGE SELECTOR', what: 'R and T models only: sets 110, 120, 220 or 240 V mains. Wrong setting can destroy the amp.',
    to: rear('voltage-selector'), danger: true, views: ['rear'], rear: [337.6, 112] },
  { id: 'r-switched', label: 'AC outlets, switched', what: 'Follow the power relay: live only while the amp is on.',
    to: rear('outlets-switched'), views: ['rear'], rear: [380, 115] },
  { id: 'r-unswitched', label: 'AC outlet, unswitched', what: 'Always live while the amp is plugged in, even in standby. Unplug before you touch it.',
    to: rear('outlet-unswitched'), danger: true, views: ['rear'], rear: [408.5, 115] },
];

/* ---------- inside: boards and big parts ---------- */

export interface Part {
  id: string;
  /** Text printed on the slab. */
  name: string;
  kind: 'pcb' | 'transformer' | 'heatsink' | 'fan';
  /** Hotspot that opens it. */
  spot: string;
  x0: number; x1: number;
  z0: number; z1: number;
  y0: number; y1: number;
}

/** Positions from the leader lines and outlines on the INTERNAL VIEW drawing (pdf p.8). */
export const PARTS: Part[] = [
  { id: 'main1', name: 'MAIN (1)', kind: 'pcb', spot: 'b-main1', x0: 122, x1: 360, z0: 90, z1: 370, y0: 4, y1: 9 },
  { id: 'hs-l', name: '', kind: 'heatsink', spot: 'b-heatsink-l', x0: 122, x1: 178, z0: 87, z1: 364, y0: 11, y1: 104 },
  { id: 'hs-r', name: '', kind: 'heatsink', spot: 'b-heatsink-r', x0: 306, x1: 360, z0: 87, z1: 364, y0: 11, y1: 104 },
  { id: 'video5', name: 'VIDEO (5)', kind: 'pcb', spot: 'b-video5', x0: 180, x1: 236, z0: 150, z1: 276, y0: 38, y1: 43 },
  { id: 'xfmr', name: 'TRANSFORMER', kind: 'transformer', spot: 'b-transformer', x0: 12, x1: 114, z0: 196, z1: 355, y0: 0, y1: 112 },
  { id: 'fan', name: 'FAN', kind: 'fan', spot: 'b-fan', x0: 36, x1: 99, z0: 112, z1: 178, y0: 0, y1: 33 },
  { id: 'video6', name: 'VIDEO (6)', kind: 'pcb', spot: 'b-video6', x0: 12, x1: 114, z0: 360, z1: 412, y0: 8, y1: 13 },
  { id: 'main3', name: 'MAIN (3)', kind: 'pcb', spot: 'b-main3', x0: 14, x1: 20, z0: 40, z1: 192, y0: 4, y1: 112 },
  { id: 'video3', name: 'VIDEO (3)', kind: 'pcb', spot: 'b-video3', x0: 121, x1: 361, z0: 74, z1: 80, y0: 4, y1: 52 },
  { id: 'function', name: 'FUNCTION', kind: 'pcb', spot: 'b-function', x0: 364, x1: 369, z0: 30, z1: 250, y0: 4, y1: 102 },
  { id: 'main2', name: 'MAIN (2)', kind: 'pcb', spot: 'b-main2', x0: 122, x1: 261, z0: 404, z1: 409, y0: 4, y1: 62 },
  { id: 'video1', name: 'VIDEO (1)', kind: 'pcb', spot: 'b-video1', x0: 263, x1: 268, z0: 268, z1: 412, y0: 4, y1: 72 },
  { id: 'dsp5', name: 'DSP (5)', kind: 'pcb', spot: 'b-dsp5', x0: 275, x1: 370, z0: 400, z1: 405, y0: 4, y1: 57 },
  { id: 'dsp1', name: 'DSP (1)', kind: 'pcb', spot: 'b-dsp1', x0: 404, x1: 409, z0: 262, z1: 412, y0: 4, y1: 122 },
  { id: 'dsp2', name: 'DSP (2)', kind: 'pcb', spot: 'b-dsp2', x0: 421, x1: 425, z0: 250, z1: 380, y0: 20, y1: 92 },
];

/* ---------- rear: R/T drawing ---------- */

export const REAR = {
  /** Section boxes printed on the panel, [u0, v0, u1, v1]. */
  boxes: [
    { label: 'DIGITAL SIGNAL', box: [7.5, 10, 50, 160] },
    { label: 'AUDIO SIGNAL', box: [40.3, 10, 90.7, 116] },
    { label: 'EXTERNAL DECODER INPUT', box: [40.3, 116, 90.7, 160] },
    { label: 'VIDEO SIGNAL', box: [92.1, 10, 163, 150] },
    { label: 'SPEAKERS', box: [168.5, 10, 315.7, 102.8] },
    { label: 'COUPLER', box: [202.5, 104.2, 315.7, 149.2] },
    { label: 'IMPEDANCE SELECTOR', box: [373, 10.1, 419.4, 64.6] },
    { label: 'AC OUTLETS', box: [318.5, 90.5, 433, 149.2] },
  ],
  rca: [
    // digital coaxial + AC-3 RF
    ...[25.1, 38.7, 53.7, 67.4].map((v) => [25.3, v] as const),
    // audio pairs
    ...[25.1, 38.7, 53.7, 67.4, 81.0, 96.0, 109.6].flatMap((v) => [[68.9, v], [81.2, v]] as const),
    // external decoder input
    ...[123.3, 136.9, 151.9].flatMap((v) => [[68.9, v], [81.2, v]] as const),
    // A/V audio pairs
    ...[25.1, 38.7, 53.7, 67.4, 81.0, 96.0, 109.6, 123.8].flatMap((v) => [[98.9, v], [111.7, v]] as const),
    // composite video
    ...[25.1, 38.7, 53.7, 67.4, 81.0, 96.0, 109.6, 123.8, 139.6].map((v) => [139.0, v] as const),
    // coupler
    ...[218.9, 233.9, 248.9, 262.6, 277.6, 291.2, 303.5].flatMap((u) => [[u, 123.3], [u, 136.9]] as const),
  ] as (readonly [number, number])[],
  svideo: [25.1, 38.7, 53.7, 67.4, 81.0, 96.0, 109.6, 123.8, 139.6].map((v) => [150.7, v] as const),
  optical: [82.4, 96.0, 109.6, 123.8, 138.3, 151.9].map((v) => [25.3, v] as const),
  posts: [180.7, 206.6, 251.6, 277.6].flatMap((u) => [31.9, 53.7, 75.5, 91.9].map((v) => [u, v] as const)),
  outlets: [{ u: 368.9, label: 'SWITCHED' }, { u: 390.8, label: 'SWITCHED' }, { u: 408.5, label: 'UNSWITCHED', live: true }],
  outletV: 115.1,
  voltage: [337.6, 112.4] as const,
  cord: [338.9, 18.3] as const,
  rating: [317.1, 66, 381.2, 85.1] as const,
};

/* ---------- display ---------- */

/** Fallback program names when the parameter table has not loaded (pdf p.6). */
export const FALLBACK_PROGRAMS: [string, string][] = [
  ['MOVIE THEATER 1', 'DGTL Spectacle'],
  ['CONCERT HALL 1', 'Hall A in Europe'],
  ['JAZZ CLUB', 'Village Gate'],
  ['CHURCH', 'Freiburg'],
  ['MOVIE THEATER 2', 'DGTL Adventure'],
];

/** Shorten a printed group or program name to the 16 characters of the display. */
export function flLine(text: string): string {
  const t = text
    .replace(/^70mm\/DGTL\/DTS /, 'DGTL ')
    .replace(/THEATER(\d)/, 'THEATER $1')
    .replace(/VIDEO(\d)/, 'VIDEO $1');
  return t.length > 16 ? t.slice(0, 16) : t;
}

export interface Projected {
  id: string;
  x: number;
  y: number;
  shown: boolean;
}
