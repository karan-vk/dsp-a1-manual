/*
 * Disassembly rig data (no three.js): where every screw of the six DISASSEMBLY PROCEDURES sits, which part it
 * holds, which way it comes out, and how each part moves in the walkthrough and in the exploded view.
 * The three.js side is './rig.ts'; the React side and the SVG posters use this file directly.
 *
 * Coordinates are the unit's model space in mm (see build.ts): x to the right seen from the front (0 = centre),
 * y up from the floor, z towards the viewer (front face at Z_FRONT = 214, back of the cabinet at Z_REAR = -215).
 *
 * Sources (300 dpi page px):
 *   p.8  Fig. 1 (Ti/Gold) and Fig. 1 Black model: screws ① to ⑤, side panels, top and bottom covers, front panel.
 *        Read in the iso drawing by interpolating along the drawn edges of each part (verticals keep their scale):
 *        ① cover side holes at 9.5 % and 85 % of the cover depth, 20 mm above the bottom edge; side-panel holes at
 *          17 % and 88 % of its length, 40 mm and 150 mm below its top edge. Modelled at z 70 and 372 mm back from the
 *          front face, y 18 mm above the cabinet bottom and 30 mm below its top (4 per side, 8 in all).
 *        ② two screws on the top: on the centre line (49.9 % and 47.3 % across), 24 mm behind the cover's front edge
 *          and 16 mm in front of its rear edge.
 *        ③ rear edge: the p.3 rear drawing shows the two screws at u 23.2 / v 7.2 and u 409.4 / v 6.1 mm (page px
 *          328,2229 and 2095,2224), inside the cover's 8 mm rear flange.
 *        ④ Fig. 1 draws four of the twelve along the front edge of the bottom cover at 0, 25, 53 and 100 % of the edge
 *          (p.79 shows the same edge with screws 132); the rear four mirror them and two go along each side (our
 *          estimate: the drawings do not show those holes).
 *        ⑤ one into the top lip 8 % from the left end (page 1418,2617) and one into the bottom edge at 53 % (page
 *          1513,2933); the other two are our estimate (mirrored along the same edges).
 *   p.9  Fig. 2 (⑥ 5 of 14 drawn), Fig. 3 (⑦ 3 of 5, ⑧ 1 of 1), Fig. 4 (⑨ 3 of 7, ⑩ 1 of 2): the drawn markers set
 *        the edges; the undrawn screws are spread along those same edges (estimate).
 *   p.79/80 exploded views and p.81-84 parts list: screw types matched by position. ① is ref 131 (Black, p.80) and,
 *        through the side panels and spacers, ref 124 FLAT FILLISTER HEAD SCREW 4x27 (Ti/Gold, p.79); ② ref 149
 *        4x8-10; ③ ref 135 3x8; ④ ⑤ ⑥ ⑦ ref 132 3x8 (balloons beside the bottom cover 61, front panel 1-11 and
 *        frames 55, 54). ⑧ is drawn with a larger washer head: ref 138 3x8-8 is our guess. ⑨ ⑩: not matched.
 * Frame and sub-chassis shapes: the manual shows them only in perspective (p.9, p.79); sizes are estimates sized to
 * the p.8 internal view.
 */
import { DIM, FRONT, INSIDE, PANEL_TOP, Z_FRONT, Z_REAR, type Finish } from './measurements.ts';

const W = DIM.W;
const W2 = W / 2;
/** x from the left edge seen from the front (mm) to model x. */
export const xL = (x: number) => x - W2;
/** z back from the front face (mm) to model z. */
export const zF = (z: number) => Z_FRONT - z;
/** Inner floor level (board bottoms), as build.ts. */
export const FLOOR = DIM.FOOT + 1.6;
const PT = PANEL_TOP;
const CHEEK_X = W2 + DIM.CHEEK;
const COVER_X = W2 + 0.2;
/** Front panel body depth (kit): the sub chassis face sits right behind it. */
export const SUB_Z = Z_FRONT - DIM.PANEL_T;

export type V3 = [number, number, number];

/* ---------------- parts the rig can move ---------------- */

export type RigPartId =
  | 'cover' | 'cheekL' | 'cheekR' | 'bottom' | 'feet' | 'knobs' | 'frontPanel' | 'door' | 'subChassis'
  | 'frameRU' | 'frameLS' | 'rear' | 'xfmr' | 'fan' | 'hsL' | 'hsR';

export interface RigPartDef {
  id: RigPartId;
  /** Name in the manual's words (disassembly text or parts list). */
  name: string;
  /** Rough rest bounds [x0, y0, z0, x1, y1, z1] in mm: framing and the SVG posters. */
  box: [number, number, number, number, number, number];
  /** Rotation pivot (mm). */
  pivot?: V3;
  /** Walkthrough: where it parks once removed (offset mm, rotation rad). */
  park?: { at: V3; rot?: V3 };
  /** Exploded view offset at full explode (mm), laid out like the p.79 drawing. */
  explode: V3;
  /** Only on these finishes. */
  finishes?: Finish[];
}

const sel = FRONT.selector;
const vol = FRONT.volume;
const dr = FRONT.door;
const knobX = (cx: number) => xL(cx);
const knobY = (cy: number) => PT - cy;
const ins = (id: string) => INSIDE.find((p) => p.id === id)!;
const insideBox = (id: string): RigPartDef['box'] => {
  const p = ins(id);
  return [xL(p.x0), FLOOR + p.y0, zF(p.z1), xL(p.x1), FLOOR + p.y1, zF(p.z0)];
};

export const RIG_PARTS: RigPartDef[] = [
  { id: 'cover', name: 'Top Cover', box: [-COVER_X, DIM.FOOT, Z_REAR - 1.2, COVER_X, PT + 0.6, SUB_Z], park: { at: [0, 235, -50] }, explode: [0, 250, -30] },
  { id: 'cheekL', name: 'Side Panel (left)', box: [-CHEEK_X, DIM.FOOT, Z_REAR, -W2, PT, Z_FRONT], park: { at: [-110, 0, 0] }, explode: [-150, 250, -30], finishes: ['titanium', 'gold'] },
  { id: 'cheekR', name: 'Side Panel (right)', box: [W2, DIM.FOOT, Z_REAR, CHEEK_X, PT, Z_FRONT], park: { at: [110, 0, 0] }, explode: [150, 250, -30], finishes: ['titanium', 'gold'] },
  { id: 'bottom', name: 'Bottom Cover', box: [-W2, DIM.FOOT, Z_REAR, W2, DIM.FOOT + 1.2, SUB_Z], park: { at: [0, -95, 0] }, explode: [70, -150, -40] },
  { id: 'feet', name: 'Legs', box: [xL(FRONT.feet[0]!.x), 0, Z_REAR + 30, xL(FRONT.feet[1]!.x + FRONT.feet[1]!.w), DIM.FOOT, Z_FRONT - 34], park: { at: [0, -95, 0] }, explode: [70, -230, -40] },
  {
    id: 'knobs', name: 'Knobs', box: [knobX(sel.cx) - sel.r, knobY(vol.cy) - vol.r, Z_FRONT, knobX(vol.cx) + vol.r, knobY(sel.cy) + sel.r, Z_FRONT + DIM.KNOB],
    park: { at: [0, 0, 70] }, explode: [-30, -10, 330],
  },
  { id: 'frontPanel', name: 'Front Panel', box: [-W2, DIM.FOOT, SUB_Z, W2, PT, Z_FRONT], park: { at: [0, 0, 150] }, explode: [-30, 20, 240] },
  { id: 'door', name: 'Lid (door)', box: [xL(dr.x), PT - dr.y - dr.h, Z_FRONT - 5, xL(dr.x + dr.w), PT - dr.y, Z_FRONT], explode: [0, -70, 60] },
  {
    id: 'subChassis', name: 'Sub Chassis', box: [-W2 + 4, FLOOR, SUB_Z - 1.6, W2 - 4, PT - 6, Z_FRONT],
    pivot: [0, PT - 8, SUB_Z - 1], park: { at: [0, 70, 40], rot: [-0.5, 0, 0] }, explode: [0, -40, 130],
  },
  { id: 'frameRU', name: 'Right upper frame', box: [xL(398), FLOOR + 40, Z_REAR + 4, W2 - 2.4, PT - 8.4, zF(30)], park: { at: [95, 25, 0] }, explode: [190, 20, 0] },
  { id: 'frameLS', name: 'Left side frame', box: [-W2 + 2.4, PT - 49, Z_REAR + 4, xL(23), PT - 8.4, zF(28)], park: { at: [-80, 55, 0] }, explode: [-150, 110, 0] },
  { id: 'rear', name: 'Rear Panel', box: [-W2, DIM.FOOT, Z_REAR - DIM.REAR_PROUD, W2, PT, Z_REAR + 1.6], explode: [70, 150, -330] },
  { id: 'xfmr', name: 'Power transformer', box: insideBox('xfmr'), explode: [-250, 40, 70] },
  { id: 'fan', name: 'Fan', box: insideBox('fan'), explode: [-250, 150, 190] },
  { id: 'hsL', name: 'Heat sink (left)', box: insideBox('hs-l'), explode: [-40, 120, 0] },
  { id: 'hsR', name: 'Heat sink (right)', box: insideBox('hs-r'), explode: [40, 120, 0] },
];
export const RIG_PART: Record<RigPartId, RigPartDef> = Object.fromEntries(RIG_PARTS.map((p) => [p.id, p])) as Record<RigPartId, RigPartDef>;

/* ---------------- screws ---------------- */

export type HeadKind = 'washer' | 'fillister' | 'bind';
export type ScrewColor = 'black' | 'bronze' | 'nickel';

export interface ScrewKind {
  id: string;
  head: HeadKind;
  /** Head radius, head height, washer-flange radius (mm). */
  r: number;
  h: number;
  washer?: number;
  /** Thread diameter and length under the head (mm). */
  d: number;
  len: number;
  /** Plating, from the part list's finish codes (-BL black, -BR bronze, MFNI nickel). */
  color: ScrewColor;
  /** Our match in the mechanical parts list (p.84), and the printed size. */
  ref?: string;
  size?: string;
  desc?: string;
  /** How sure the match is. */
  match: 'drawing' | 'guess' | 'none';
}

export const SCREW_KINDS: Record<string, ScrewKind> = {
  k131: { id: 'k131', head: 'washer', r: 3.5, h: 2.4, washer: 5, d: 4, len: 8, color: 'black', ref: '131', size: '4 x 8', desc: 'PW HEAD S-TITE SCREW 4x8-10', match: 'drawing' },
  k124: { id: 'k124', head: 'fillister', r: 3.6, h: 2.8, d: 4, len: 27, color: 'bronze', ref: '124', size: '4 x 27', desc: 'FLAT FILLISTER HEAD SCREW 4x27', match: 'drawing' },
  k149: { id: 'k149', head: 'washer', r: 3.4, h: 2.4, washer: 5, d: 4, len: 8, color: 'black', ref: '149', size: '4 x 8', desc: 'SPECIAL SCREW S-TITE 4x8-10', match: 'drawing' },
  k149g: { id: 'k149g', head: 'washer', r: 3.4, h: 2.4, washer: 5, d: 4, len: 8, color: 'nickel', ref: '149', size: '4 x 8', desc: 'DECORATED SCREW S-TIGHT 4x8-10', match: 'drawing' },
  k135: { id: 'k135', head: 'bind', r: 2.9, h: 1.6, d: 3, len: 8, color: 'black', ref: '135', size: '3 x 8', desc: 'BIND HEAD B-TITE SCREW 3x8', match: 'drawing' },
  k132: { id: 'k132', head: 'bind', r: 2.9, h: 1.6, d: 3, len: 8, color: 'black', ref: '132', size: '3 x 8', desc: 'BIND HEAD BONDING B-T. SCREW 3x8', match: 'drawing' },
  k138: { id: 'k138', head: 'washer', r: 2.7, h: 2, washer: 4, d: 3, len: 8, color: 'black', ref: '138', size: '3 x 8', desc: 'PW HEAD B-TITE SCREW 3x8-8', match: 'guess' },
  kSub: { id: 'kSub', head: 'bind', r: 2.9, h: 1.6, d: 3, len: 8, color: 'black', match: 'none' },
};

/** Which screw kind a mark uses on a finish. */
export function kindFor(mark: string, finish: Finish): ScrewKind {
  const wood = finish !== 'black';
  switch (mark) {
    case '①': return wood ? SCREW_KINDS.k124! : SCREW_KINDS.k131!;
    case '②': return finish === 'gold' ? SCREW_KINDS.k149g! : SCREW_KINDS.k149!;
    case '③': return SCREW_KINDS.k135!;
    case '⑧': return SCREW_KINDS.k138!;
    case '⑨':
    case '⑩': return SCREW_KINDS.kSub!;
    default: return SCREW_KINDS.k132!;
  }
}

export interface ScrewDef {
  id: string;
  mark: string;
  pos: V3;
  /** Outward normal: the screw comes out along it. */
  nrm: V3;
  /** The part it holds (it travels with it in the exploded view). */
  part: RigPartId;
  /** Only on Black ('black') or only with side panels ('wood'). */
  only?: 'black' | 'wood';
  /** Drawn in the manual's figure (the others are counted in the text). */
  drawn?: boolean;
}

const X: V3 = [1, 0, 0];
const NX: V3 = [-1, 0, 0];
const Y: V3 = [0, 1, 0];
const NY: V3 = [0, -1, 0];
const Z: V3 = [0, 0, 1];
const NZ: V3 = [0, 0, -1];

function build(): ScrewDef[] {
  const out: ScrewDef[] = [];
  const add = (mark: string, pos: V3, nrm: V3, part: RigPartId, extra: Partial<ScrewDef> = {}) =>
    out.push({ id: `${mark}${out.filter((s) => s.mark === mark && s.only === extra.only).length + 1}${extra.only ? `-${extra.only}` : ''}`, mark, pos, nrm, part, ...extra });
  // ① 4 per side: Black into the cover sides, Ti/Gold through the side panels (same holes)
  for (const s of [-1, 1]) for (const y of [DIM.FOOT + 18, PT - 30]) for (const z of [zF(70), zF(372)]) {
    const drawnB = (s === 1 && y < 100 && z > 0) || (s === -1 && y > 100 && z < 0);
    const drawnW = (s === 1 && y < 100 && z > 0) || (s === -1 && y > 100 && z > 0);
    add('①', [s * COVER_X, y, z], s > 0 ? X : NX, 'cover', { only: 'black', drawn: drawnB });
    add('①', [s * CHEEK_X, y, z], s > 0 ? X : NX, s > 0 ? 'cheekR' : 'cheekL', { only: 'wood', drawn: drawnW });
  }
  // ② top, on the centre line
  add('②', [0, PT + 0.6, zF(DIM.PANEL_T + 24)], Y, 'cover', { drawn: true });
  add('②', [0, PT + 0.6, Z_REAR + 16], Y, 'cover');
  // ③ rear flange (p.3 positions)
  add('③', [W2 - 23.2, PT - 7.2, Z_REAR - 1.2], NZ, 'cover', { drawn: true });
  add('③', [W2 - 409.4, PT - 6.1, Z_REAR - 1.2], NZ, 'cover');
  // ④ bottom: front edge as drawn, rear edge mirrored, two along each side
  const bx = [xL(6), xL(0.27 * W), xL(0.52 * W), xL(W - 6)];
  bx.forEach((x) => add('④', [x, DIM.FOOT, SUB_Z - 7], NY, 'bottom', { drawn: true }));
  bx.forEach((x) => add('④', [x, DIM.FOOT, Z_REAR + 7], NY, 'bottom'));
  for (const s of [-1, 1]) for (const z of [zF(160), zF(294)]) add('④', [s * (W2 - 6), DIM.FOOT, z], NY, 'bottom');
  // ⑤ front panel: top lip and bottom edge
  add('⑤', [xL(0.08 * W), PT + 0.4, Z_FRONT - 13], Y, 'frontPanel', { drawn: true });
  add('⑤', [xL(0.92 * W), PT + 0.4, Z_FRONT - 13], Y, 'frontPanel');
  add('⑤', [xL(0.53 * W), DIM.FOOT - 0.4, Z_FRONT - 13], NY, 'frontPanel', { drawn: true });
  add('⑤', [xL(0.12 * W), DIM.FOOT - 0.4, Z_FRONT - 13], NY, 'frontPanel');
  // ⑥ right upper frame: 4 down through the top flange, 6 along the lower edge, 2 at each end
  const ruX = W2 - 2.4;
  const ruTop = PT - 8.4;
  [60, 160, 260, 360].forEach((z, i) => add('⑥', [xL(415), ruTop, zF(z)], Y, 'frameRU', { drawn: i === 3 }));
  [44, 112, 180, 248, 316, 384].forEach((z, i) => add('⑥', [ruX, FLOOR + 46, zF(z)], X, 'frameRU', { drawn: i === 0 || i === 1 }));
  for (const y of [FLOOR + 92, FLOOR + 140]) add('⑥', [ruX, y, zF(36)], X, 'frameRU', { drawn: y < 120 });
  for (const y of [FLOOR + 92, FLOOR + 140]) add('⑥', [ruX, y, Z_REAR + 10], X, 'frameRU', { drawn: y > 120 });
  // ⑦ left side frame: 2 at the front end, 2 at the rear end, 1 in the middle; ⑧ down through the flange at the front
  for (const y of [PT - 22, PT - 40]) add('⑦', [-ruX, y, zF(34)], NX, 'frameLS', { drawn: true });
  for (const y of [PT - 22, PT - 40]) add('⑦', [-ruX, y, Z_REAR + 10], NX, 'frameLS', { drawn: y > PT - 30 });
  add('⑦', [-ruX, PT - 30, zF(214)], NX, 'frameLS');
  add('⑧', [xL(12), ruTop, zF(52)], Y, 'frameLS', { drawn: true });
  // ⑨ ⑩ into the face of the sub chassis, behind the front panel
  const sz = SUB_Z + 0.2;
  add('⑨', [-W2 + 9, PT - 22, sz], Z, 'subChassis', { drawn: true });
  add('⑨', [-W2 + 9, DIM.FOOT + 16, sz], Z, 'subChassis');
  add('⑨', [W2 - 9, PT - 22, sz], Z, 'subChassis');
  add('⑨', [W2 - 9, DIM.FOOT + 16, sz], Z, 'subChassis', { drawn: true });
  add('⑨', [W2 - 9, DIM.FOOT + 62, sz], Z, 'subChassis', { drawn: true });
  add('⑨', [xL(150), DIM.FOOT + 7, sz], Z, 'subChassis');
  add('⑨', [xL(290), DIM.FOOT + 7, sz], Z, 'subChassis');
  add('⑩', [xL(360), DIM.FOOT + 66, sz], Z, 'subChassis', { drawn: true });
  add('⑩', [xL(412), DIM.FOOT + 66, sz], Z, 'subChassis');
  return out;
}
export const SCREWS: ScrewDef[] = build();

/** Screws in use on a finish. */
export const screwsFor = (finish: Finish) => SCREWS.filter((s) => !s.only || (s.only === 'black') === (finish === 'black'));

/* ---------------- walkthrough steps ---------------- */

export interface RigStep {
  id: string;
  /** Manual procedure and step letter, or null for the safety step. */
  proc: number | null;
  step: string | null;
  marks: string[];
  /** Parts that come off, in order (side panels before the cover). */
  removes: RigPartId[];
  /** Inside parts to highlight once it is off (ids from measurements.ts INSIDE). */
  reveal?: string[];
  pose: { yaw: number; pitch: number; zoom?: number; tx?: number; ty?: number; tz?: number };
}

export const RIG_STEPS: RigStep[] = [
  { id: 'safety', proc: null, step: null, marks: [], removes: [], pose: { yaw: Math.PI - 0.55, pitch: 0.28 } },
  // Fig. 1 is drawn from the front right, above
  { id: '1a', proc: 1, step: 'a', marks: ['①', '②', '③'], removes: ['cheekL', 'cheekR', 'cover'], pose: { yaw: 0.78, pitch: 0.5, zoom: 0.98 } },
  { id: '2a', proc: 2, step: 'a', marks: ['④'], removes: ['bottom', 'feet'], pose: { yaw: 0.7, pitch: -0.42, zoom: 0.96 } },
  { id: '3a', proc: 3, step: 'a', marks: [], removes: ['knobs'], pose: { yaw: 0.5, pitch: 0.22, zoom: 0.78, tx: 0.7, ty: -0.05 } },
  { id: '3b', proc: 3, step: 'b', marks: ['⑤'], removes: ['frontPanel'], pose: { yaw: 0.66, pitch: 0.42, zoom: 0.98 } },
  // Fig. 2 front right, Fig. 3 and Fig. 4 front left
  { id: '4a', proc: 4, step: 'a', marks: ['⑥'], removes: ['frameRU'], reveal: ['dsp1', 'dsp2'], pose: { yaw: 0.92, pitch: 0.52 } },
  { id: '5a', proc: 5, step: 'a', marks: ['⑦', '⑧'], removes: ['frameLS'], reveal: ['main3'], pose: { yaw: -0.9, pitch: 0.55 } },
  { id: '6a', proc: 6, step: 'a', marks: ['⑨', '⑩'], removes: ['subChassis'], reveal: ['video3'], pose: { yaw: -0.68, pitch: 0.42 } },
];

/* ---------------- exploded view balloons (p.79) ---------------- */

export interface Balloon {
  /** Ref number printed in the balloon. */
  ref: string;
  part: RigPartId | 'screw';
  /** Anchor at rest (mm); for screws, the screw id it sits on. */
  at: V3 | string;
  finishes?: Finish[];
}

export const BALLOONS: Balloon[] = [
  { ref: '51', part: 'cover', at: [-90, PT + 1, -60] },
  { ref: '121', part: 'cheekR', at: [CHEEK_X, PT - 60, -40], finishes: ['titanium', 'gold'] },
  { ref: '1-11', part: 'frontPanel', at: [xL(40), PT - 20, Z_FRONT + 0.5] },
  { ref: '82', part: 'knobs', at: [knobX(sel.cx), knobY(sel.cy), Z_FRONT + DIM.KNOB] },
  { ref: '81', part: 'knobs', at: [knobX(vol.cx), knobY(vol.cy), Z_FRONT + DIM.KNOB] },
  { ref: '2-11', part: 'door', at: [xL(dr.x + dr.w * 0.3), PT - dr.y - dr.h * 0.5, Z_FRONT] },
  { ref: '14', part: 'xfmr', at: [xL(63), FLOOR + 112, zF(278)] },
  { ref: '18', part: 'fan', at: [xL(62), FLOOR + 30, zF(130)] },
  { ref: '3-1', part: 'hsL', at: [xL(150), FLOOR + 112, zF(230)] },
  { ref: '3-1', part: 'hsR', at: [xL(330), FLOOR + 112, zF(230)] },
  { ref: '55', part: 'frameRU', at: [W2 - 2.4, FLOOR + 110, zF(200)] },
  { ref: '54', part: 'frameLS', at: [-W2 + 2.4, PT - 30, zF(150)] },
  { ref: '64', part: 'rear', at: [0, PT - 20, Z_REAR - 2] },
  { ref: '61', part: 'bottom', at: [60, DIM.FOOT, -40] },
  { ref: '91', part: 'feet', at: [xL(FRONT.feet[1]!.x + FRONT.feet[1]!.w / 2), 4, Z_REAR + 56] },
  { ref: '124', part: 'screw', at: '①5-wood', finishes: ['titanium', 'gold'] },
  { ref: '131', part: 'screw', at: '①5-black', finishes: ['black'] },
  { ref: '149', part: 'screw', at: '②1' },
  { ref: '135', part: 'screw', at: '③1' },
  { ref: '132', part: 'screw', at: '④3' },
];
export const balloonId = (b: Balloon, i: number) => `b${i}-${b.ref}`;
