/*
 * Disassembly rig for the DSP-A1 unit (lazy chunk, imports three). Works only through UnitHandles:
 * - splits the front into the Front Panel (face plate), the two knobs and the Sub Chassis behind them (display,
 *   lid, keys, escutcheons) by reparenting the kit's front meshes by material;
 * - replaces the merged side panels by two movable ones, the floor by a vented Bottom Cover, and the inner frames
 *   by the right upper frame, the left side frame, lower rails and a centre frame;
 * - adds every screw of the six procedures (Phillips heads, real lengths where the parts list prints them) and
 *   their holes, plus amber rings for the current step;
 * - animates a step-by-step walkthrough (screws back out, then the part comes off) and an exploded view.
 * Data and sources: './rig-data.ts'.
 */
import {
  BoxGeometry,
  CircleGeometry,
  Color,
  CylinderGeometry,
  EdgesGeometry,
  ExtrudeGeometry,
  Group,
  InstancedMesh,
  LatheGeometry,
  LineBasicMaterial,
  LineSegments,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  Path,
  Quaternion,
  Shape,
  TorusGeometry,
  Vector2,
  Vector3,
  type BufferGeometry,
  type Material,
  type Object3D,
} from 'three';
import { Batcher, latheZ, mergeAll, rbox, roundedRect } from '../geometry.ts';
import type { Stage } from '../stage.ts';
import type { UnitHandles } from './build.ts';
import { DIM, FRONT, PANEL_TOP, Z_FRONT, Z_REAR, finishWidth, rearPx, REAR_PX, type Finish } from './measurements.ts';
import {
  BALLOONS, FLOOR, RIG_PARTS, RIG_PART, RIG_STEPS, SCREWS, SCREW_KINDS, SUB_Z, balloonId, kindFor, xL, zF,
  type RigPartId, type ScrewDef, type ScrewKind, type V3,
} from './rig-data.ts';

const MM = 0.01;
const W2 = DIM.W / 2;
const PT = PANEL_TOP;

export type RigMode = 'walk' | 'explode';

export interface RigAnchor {
  id: string;
  /** World position, updated every frame (scene units). */
  pos: Vector3;
  /** Outward normal (world), or null to show it from every side. */
  normal: Vector3 | null;
  visible: () => boolean;
}

export interface Rig {
  readonly mode: RigMode;
  setMode(m: RigMode): void;
  /** Walkthrough: show step k (index into RIG_STEPS). Steps before it are off, step k plays its removal. */
  setStep(k: number, opts?: { instant?: boolean; replay?: boolean }): void;
  readonly step: number;
  /** Exploded view, 0 assembled .. 1 exploded. */
  setExplode(t: number): void;
  setFinish(f: Finish): void;
  /** X-ray rings for every screw of the step (also the hidden ones). */
  setShowAll(on: boolean): void;
  /** Outline a part (exploded view selection), or none. */
  outline(part: RigPartId | null): void;
  /** Advance animations; true while something moves. Call from stage.onFrame. */
  update(dt: number): boolean;
  /** Points to keep in frame (world). */
  fitPoints(): Vector3[];
  /** Live anchors by id: `s:<screwId>`, `p:<partId>`, `cord`, and balloon ids. */
  anchor(id: string): RigAnchor | null;
  /** Visible part groups to raycast (userData.rigPart = part id). */
  pickables(): Object3D[];
  /** Groups worth compiling in stage.warm(). */
  warmParts(): Object3D[];
  /** Is the step's animation finished? */
  settled(): boolean;
}

interface Node {
  id: RigPartId;
  /** The object we move (outer group or a kit group). */
  obj: Object3D;
  base: Vector3;
  pivot: Vector3;
  offset: Vector3;
  rot: Vector3;
  /** Model-space matrix of the part's current placement (mm). */
  m: Matrix4;
}

const STEP_OF_PART = new Map<RigPartId, number>();
RIG_STEPS.forEach((s, i) => s.removes.forEach((p) => STEP_OF_PART.set(p, i)));
const STEP_OF_MARK = new Map<string, number>();
RIG_STEPS.forEach((s, i) => s.marks.forEach((m) => STEP_OF_MARK.set(m, i)));

/** Timeline of a step, in seconds: screws out, then each part in order. */
function timeline(k: number, finish: Finish) {
  const s = RIG_STEPS[k]!;
  const hasScrews = s.marks.length > 0;
  const outStart = 0.55;
  const outEnd = hasScrews ? 1.55 : 0;
  const parts = new Map<RigPartId, [number, number]>();
  let t = hasScrews ? outEnd + 0.1 : 0.35;
  const wood = finish !== 'black';
  for (const p of s.removes) {
    if ((p === 'cheekL' || p === 'cheekR') && !wood) continue;
    const start = p === 'cover' && wood ? t + 0.75 : t;
    parts.set(p, [start, start + 1.05]);
  }
  let end = outEnd;
  for (const [, [, e]] of parts) end = Math.max(end, e);
  return { outStart, outEnd, parts, end: Math.max(end, 0.6) };
}

const ease = (x: number) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const span = (t: number, a: number, b: number) => (b <= a ? (t >= b ? 1 : 0) : ease((t - a) / (b - a)));

export async function createRig(stage: Stage, unit: UnitHandles, o: { finish: Finish; mode: RigMode }): Promise<Rig> {
  const A = unit.assemblies;
  const M = unit.materials;
  const root = unit.root;
  let finish = o.finish;
  let mode: RigMode = o.mode;
  const owned: BufferGeometry[] = [];
  const own = <T extends BufferGeometry>(g: T) => (owned.push(g), g);
  const mats: Material[] = [];
  const mat = <T extends Material>(m: T) => (mats.push(m), m);
  stage.track({ dispose: () => { owned.forEach((g) => g.dispose()); mats.forEach((m) => m.dispose()); } });

  const frameMat = mat(new MeshStandardMaterial({ color: 0x9a9ea3, roughness: 0.46, metalness: 0.8 }));
  const coverMat = mat(new MeshStandardMaterial({ color: 0x1d1e21, roughness: 0.66, metalness: 0.25 }));
  const holeMat = mat(new MeshStandardMaterial({ color: 0x050505, roughness: 0.9 }));
  const housing = mat(new MeshStandardMaterial({ color: 0x18191b, roughness: 0.55, metalness: 0.1 }));
  const screwMat = mat(new MeshStandardMaterial({ color: 0xffffff, roughness: 0.34, metalness: 0.85 }));
  const crossMat = mat(new MeshStandardMaterial({ color: 0x0c0c0c, roughness: 0.7, metalness: 0.3 }));
  const ringMat = mat(new MeshBasicMaterial({ color: 0xf5a524, toneMapped: false }));
  const ringGhost = mat(new MeshBasicMaterial({ color: 0xf5a524, toneMapped: false, transparent: true, opacity: 0.55, depthTest: false, depthWrite: false }));
  const outlineMat = mat(new LineBasicMaterial({ color: 0xf5a524, toneMapped: false }));

  // ---------- nodes ----------
  const nodes = {} as Record<RigPartId, Node>;
  const inner = {} as Partial<Record<RigPartId, Group>>;
  const makeNode = (id: RigPartId, obj: Object3D, pivot = new Vector3()) => {
    nodes[id] = { id, obj, base: obj.position.clone(), pivot, offset: new Vector3(), rot: new Vector3(), m: new Matrix4() };
    obj.userData.rigPart = id;
  };
  /** A movable group of our own, rotating round `pivot` (mm). */
  const own3 = (id: RigPartId, parent: Object3D = root) => {
    const def = RIG_PART[id];
    const pv = new Vector3(...(def.pivot ?? [0, 0, 0]));
    const outer = new Group();
    outer.name = `rig-${id}`;
    outer.position.copy(pv);
    const g = new Group();
    g.position.copy(pv).multiplyScalar(-1);
    outer.add(g);
    parent.add(outer);
    inner[id] = g;
    makeNode(id, outer, pv);
    nodes[id].base.set(0, 0, 0);
    return g;
  };

  const cover = A.lid;
  makeNode('cover', cover);
  makeNode('feet', A.feet);
  {
    // 91 is "LEG D60/H21" in the mechanical parts list: round, 60 mm across and 21 mm tall. The kit draws them square,
    // so ours replace them here (same centres: the measured foot widths and insets).
    for (const ch of A.feet.children) ch.visible = false;
    const prof = ([[0, 0], [26.5, 0], [27.5, 2.4], [28.6, 3.2], [30, 4.4], [30, 19.4], [29.2, 21], [0, 21]] as const).map(([r, y]) => new Vector2(r, y));
    const fb = new Batcher();
    const body = fb.own(new LatheGeometry(prof.slice(2), 36));
    const pad = fb.own(new LatheGeometry(prof.slice(0, 3), 36));
    for (const ft of FRONT.feet) {
      const x = xL(ft.x + ft.w / 2);
      for (const z of [Z_FRONT - FRONT.footInset.front - FRONT.footDepth / 2, Z_REAR + FRONT.footInset.rear + FRONT.footDepth / 2]) {
        fb.add(body, M.plastic, { x, z });
        fb.add(pad, M.rubber, { x, z });
      }
    }
    fb.build(A.feet, 'round-feet');
  }
  makeNode('rear', A.rear);
  makeNode('xfmr', unit.parts.xfmr!);
  makeNode('fan', unit.parts.fan!);
  makeNode('hsL', unit.parts['hs-l']!);
  makeNode('hsR', unit.parts['hs-r']!);
  // the kit's lid side screws: ours replace them (4 per side, at the measured holes)
  for (const ch of cover.children) if (!(ch instanceof Mesh)) ch.visible = false;
  // the cover's paint and print are shared only by the lid; keep them opaque
  cover.position.set(0, 0, 0);

  // ---------- front: face plate, knobs, sub chassis ----------
  const gPanel = own3('frontPanel');
  const gKnobs = own3('knobs');
  const gSub = own3('subChassis');
  {
    const knobMats = new Set<Material>([M.knobSide, M.knobCap, M.hole]);
    const keep = new Set<Material>([M.face, M.gloss, M.edge]);
    for (const ch of [...A.front.children]) {
      const m = ch instanceof Mesh ? (ch.material as Material) : null;
      // the kit's solid block behind the face: the real panel is a shell (face, top and bottom returns, side trims)
      if (m === M.plastic) ch.visible = false;
      else if (m === M.face) gPanel.attach(ch);
      else if (m && ch.name === 'front' && (knobMats.has(m) || !keep.has(m))) gKnobs.attach(ch);
      else gSub.attach(ch);
    }
    makeNode('door', A.door);
  }
  await yieldTask();

  // ---------- side panels (Titanium and Gold): two movable panels instead of the merged pair ----------
  for (const ch of [...A.cheeks.children]) {
    A.cheeks.remove(ch);
    (ch as Mesh).geometry?.dispose();
  }
  for (const [id, s] of [['cheekL', -1], ['cheekR', 1]] as const) {
    const g = own3(id, A.cheeks);
    const b = new Batcher();
    b.add(b.own(rbox(DIM.CHEEK, DIM.PANEL_H + 0.5, DIM.BODY_D, 3, 3)), M.wood, { x: s * (W2 + DIM.CHEEK / 2), y: DIM.FOOT + (DIM.PANEL_H + 0.5) / 2, z: Z_FRONT - DIM.BODY_D / 2 });
    b.build(g, id);
  }

  // ---------- bottom cover, frames ----------
  A.chassis.visible = false;
  A.frames.visible = false;
  const zBack = Z_REAR;
  const zFront = SUB_Z;
  {
    const g = own3('bottom');
    const s = new Shape();
    const w = W2 - 0.5;
    s.moveTo(-w, -zFront);
    s.lineTo(w, -zFront);
    s.lineTo(w, -zBack);
    s.lineTo(-w, -zBack);
    s.closePath();
    // vent slots in staggered groups of three (illustrative layout after Fig. 1 and p.79)
    const holes: Path[] = [];
    const rows = [zF(150), zF(230), zF(310)];
    rows.forEach((z, ri) => {
      for (const cx of ri % 2 ? [-150, -50, 50, 150] : [-100, 0, 100]) {
        for (let k = -1; k <= 1; k++) {
          const p = new Path(roundedRect(34, 3.2, 1.6).getPoints(3).map((pt) => new Vector2(pt.x + cx, pt.y - (z + k * 7))));
          holes.push(p);
        }
      }
    });
    s.holes = holes;
    const geo = own(new ExtrudeGeometry(s, { depth: 1.2, bevelEnabled: false, curveSegments: 3 }));
    geo.rotateX(-Math.PI / 2);
    geo.translate(0, DIM.FOOT, 0);
    const mesh = new Mesh(geo, coverMat);
    mesh.name = 'bottom-cover';
    g.add(mesh);
  }
  const statics = new Group();
  statics.name = 'rig-statics';
  root.add(statics);
  {
    const b = new Batcher();
    // centre frame (57) under the boards: a perimeter with one cross bar
    const ty = DIM.FOOT + 1.6;
    const zc = (zFront + zBack) / 2;
    const dz = zFront - zBack - 6;
    for (const s of [-1, 1]) b.add(b.own(new BoxGeometry(14, 0.8, dz)), frameMat, { x: s * (W2 - 9), y: ty, z: zc });
    for (const z of [zFront - 10, zBack + 10, zF(240)]) b.add(b.own(new BoxGeometry(DIM.W - 6, 0.8, 14)), frameMat, { y: ty, z });
    // lower rails: right (56) and left
    const rz = (zF(28) + zBack + 4) / 2;
    const rd = zF(28) - zBack - 4;
    b.add(b.own(new BoxGeometry(1.2, 40, rd)), frameMat, { x: W2 - 3, y: FLOOR + 20, z: rz });
    b.add(b.own(new BoxGeometry(10, 1.2, rd)), frameMat, { x: W2 - 8, y: FLOOR + 0.6, z: rz });
    b.add(b.own(new BoxGeometry(1.2, 30, rd)), frameMat, { x: -W2 + 3, y: FLOOR + 15, z: rz });
    b.build(statics, 'rig-statics');
  }
  {
    // right upper frame (55): side plate, top flange (the dashed area over DSP (1) and (2) on p.8), lip, front tab
    const g = own3('frameRU');
    const b = new Batcher();
    const z0 = zF(30);
    const z1 = zBack + 4;
    const zc = (z0 + z1) / 2;
    const d = z0 - z1;
    const y0 = FLOOR + 40;
    const y1 = PT - 8.4;
    b.add(b.own(rbox(1.2, y1 - y0, d, 0.4)), frameMat, { x: W2 - 3, y: (y0 + y1) / 2, z: zc });
    b.add(b.own(rbox(W2 - 2.4 - xL(398), 1.2, d, 0.4)), frameMat, { x: (W2 - 2.4 + xL(398)) / 2, y: y1 - 0.6, z: zc });
    b.add(b.own(rbox(1.2, 14, d, 0.4)), frameMat, { x: xL(398) + 0.6, y: y1 - 7, z: zc });
    b.add(b.own(rbox(15, y1 - y0, 1.2, 0.4)), frameMat, { x: W2 - 10, y: (y0 + y1) / 2, z: z0 });
    // a few round and slotted openings, as drawn in Fig. 2
    for (const [z, y, r] of [[zF(70), FLOOR + 120, 4.5], [zF(330), FLOOR + 120, 4.5], [zF(200), FLOOR + 80, 6]] as const) {
      const c = b.own(new CircleGeometry(r, 18));
      c.rotateY(Math.PI / 2);
      b.add(c, holeMat, { x: W2 - 2.35, y, z });
    }
    b.build(g, 'frameRU');
  }
  {
    // left side frame (54): an angle along the top left edge
    const g = own3('frameLS');
    const b = new Batcher();
    const z0 = zF(28);
    const z1 = zBack + 4;
    const zc = (z0 + z1) / 2;
    const d = z0 - z1;
    const y1 = PT - 8.4;
    b.add(b.own(rbox(1.2, 41, d, 0.4)), frameMat, { x: -W2 + 3, y: y1 - 20.5, z: zc });
    b.add(b.own(rbox(xL(23) + W2 - 2.4, 1.2, d, 0.4)), frameMat, { x: (xL(23) - W2 + 2.4) / 2, y: y1 - 0.6, z: zc });
    b.add(b.own(rbox(14, 41, 1.2, 0.4)), frameMat, { x: -W2 + 9, y: y1 - 20.5, z: z0 });
    b.build(g, 'frameLS');
  }
  {
    // sub chassis: plate behind the front panel, housings behind the display and the lid, escutcheons, knob shafts
    const b = new Batcher();
    const y0 = FLOOR;
    const y1 = PT - 6;
    b.add(b.own(rbox(DIM.W - 8, y1 - y0, 1.6, 0.4)), frameMat, { y: (y0 + y1) / 2, z: SUB_Z - 0.8 });
    const box = (x0: number, x1: number, ya: number, yb: number, za: number, zb: number) =>
      b.add(b.own(rbox(x1 - x0, yb - ya, zb - za, 0.8)), housing, { x: (x0 + x1) / 2, y: (ya + yb) / 2, z: (za + zb) / 2 });
    const d = FRONT.display;
    box(xL(d.x) + 1, xL(d.x + d.w) - 1, PT - d.y - d.h + 1, PT - d.y - 1, SUB_Z, Z_FRONT - 4.9);
    const dr = FRONT.door;
    box(xL(dr.x) + 0.6, xL(dr.x + dr.w) - 0.6, PT - dr.y - dr.h + 0.6, PT - dr.y - 0.6, SUB_Z, Z_FRONT - 12.2);
    const sb = FRONT.standby;
    box(xL(sb.x), xL(sb.x + sb.w), PT - sb.y - sb.h, PT - sb.y, SUB_Z, Z_FRONT - 2.6);
    const sel = FRONT.selector;
    const vol = FRONT.volume;
    for (const k of [sel, vol]) {
      const cx = xL(k.cx);
      const cy = PT - k.cy;
      const boss = b.own(new CylinderGeometry(k.r - 1, k.r - 1, Z_FRONT - 1 - SUB_Z, 28));
      boss.rotateX(Math.PI / 2);
      b.add(boss, housing, { x: cx, y: cy, z: (SUB_Z + Z_FRONT - 1) / 2 });
      const shaft = b.own(new CylinderGeometry(3, 3, Z_FRONT + 9 - SUB_Z, 16));
      shaft.rotateX(Math.PI / 2);
      b.add(shaft, frameMat, { x: cx, y: cy, z: (SUB_Z + Z_FRONT + 9) / 2 });
    }
    // volume escutcheon (106); the selector's (108) is the kit's ring
    b.add(b.own(latheZ([[vol.r + 0.4, 0], [vol.scale - 0.6, 0], [vol.scale - 0.6, 1.2], [vol.scale - 1.6, 2], [vol.r + 0.6, 2]], 72)), M.edge, { x: xL(vol.cx), y: PT - vol.cy, z: Z_FRONT - 2.2 });
    b.build(gSub, 'subChassis');
    // dark holes in the face plate where the shafts pass, and the panel's returns and side trims (1-13, 1-15)
    const pb = new Batcher();
    const rd = DIM.PANEL_T - 5.2;
    const rz = SUB_Z + rd / 2;
    pb.add(pb.own(rbox(DIM.W - 1, 1.6, rd, 0.5)), M.edge, { y: PT - 0.8, z: rz });
    pb.add(pb.own(rbox(DIM.W - 1, 1.6, rd, 0.5)), M.edge, { y: DIM.FOOT + 0.8, z: rz });
    for (const sx of [-1, 1]) pb.add(pb.own(rbox(2.2, DIM.PANEL_H - 0.8, rd, 0.6)), M.edge, { x: sx * (W2 - 1.1), y: DIM.FOOT + DIM.PANEL_H / 2, z: rz });
    for (const k of [sel, vol]) pb.add(pb.own(new CircleGeometry(3.6, 18)), holeMat, { x: xL(k.cx), y: PT - k.cy, z: Z_FRONT + 0.08 });
    pb.build(gPanel, 'shaft-holes');
  }
  await yieldTask();

  // ---------- the kit's two rear screws that are really ③ (cover flange): fold them away, ours replace them ----------
  {
    const spots = [rearPx(328, 2229), rearPx(2095, 2224)].map(([u, v]) => [W2 - u, PT - v] as const);
    for (const ch of A.rear.children) {
      if (!(ch instanceof Mesh) || (ch.material !== M.screw && ch.material !== M.screwCross)) continue;
      const pos = ch.geometry.attributes.position!;
      let hit = false;
      for (let i = 0; i < pos.count; i++) {
        const x = pos.getX(i);
        const y = pos.getY(i);
        const z = pos.getZ(i);
        if (z > Z_REAR + 0.6 || z < Z_REAR - 4) continue;
        for (const [sx, sy] of spots) if (Math.hypot(x - sx, y - sy) < 3.2) {
          pos.setXYZ(i, sx, sy, Z_REAR + 0.5);
          hit = true;
        }
      }
      if (hit) pos.needsUpdate = true;
    }
  }

  // ---------- pivots and pick targets ----------
  for (const n of Object.values(nodes)) n.obj.userData.rigPart = n.id;
  const pickables: Object3D[] = RIG_PARTS.map((p) => nodes[p.id]?.obj).filter((x): x is Object3D => Boolean(x));

  // ---------- screws ----------
  const tmpM = new Matrix4();
  const tmpQ = new Quaternion();
  const tmpV = new Vector3();
  const zAxis = new Vector3(0, 0, 1);
  const align = (n: V3) => new Quaternion().setFromUnitVectors(zAxis, new Vector3(...n));
  const kindGeo = new Map<string, { body: BufferGeometry; cross: BufferGeometry }>();
  const geoFor = (k: ScrewKind) => {
    let g = kindGeo.get(k.id);
    if (g) return g;
    const r = k.r;
    const h = k.h;
    const prof: [number, number][] =
      k.head === 'fillister' ? [[0, 0], [r, 0], [r, h * 0.82], [r * 0.9, h], [0, h]]
      : k.head === 'bind' ? [[0, 0], [r, 0], [r, h * 0.32], [r * 0.82, h * 0.78], [r * 0.46, h * 0.97], [0, h]]
      : [[0, 0], [k.washer ?? r, 0], [k.washer ?? r, 0.5], [r, 0.65], [r, h * 0.45], [r * 0.84, h * 0.8], [r * 0.5, h * 0.97], [0, h]];
    const head = latheZ(prof, 24);
    // thread: a zigzag profile (pitch drawn a little coarse so it reads), tapping point on the last 1.6 mm
    const rMaj = k.d / 2;
    const rMin = rMaj * 0.76;
    const pitch = k.d >= 4 ? 1.3 : 1.05;
    const sh: [number, number][] = [[0, -k.len]];
    for (let z = -k.len + 0.2, i = 0; z < -0.2; z += pitch / 2, i++) {
      const tip = Math.min(1, (z + k.len) / 1.6);
      sh.push([(i % 2 ? rMaj : rMin) * (0.45 + 0.55 * tip), z]);
    }
    sh.push([rMin, 0], [0, 0.01]);
    const shank = latheZ(sh, 10);
    const body = mergeAll([head, shank], true)!;
    head.dispose();
    shank.dispose();
    const a = new BoxGeometry(r * 1.12, r * 0.22, h * 0.5);
    const c = new BoxGeometry(r * 0.22, r * 1.12, h * 0.5);
    const cross = mergeAll([a, c], true)!;
    a.dispose();
    c.dispose();
    cross.translate(0, 0, h * 0.84);
    g = { body: own(body), cross: own(cross) };
    kindGeo.set(k.id, g);
    return g;
  };
  const COLORS: Record<ScrewKind['color'], Color> = { black: new Color(0x34363a), bronze: new Color(0x7a5c3a), nickel: new Color(0xd2d5d8) };
  const applies = (s: ScrewDef, f: Finish) => !s.only || (s.only === 'black') === (f === 'black');
  interface Inst { s: ScrewDef; base: Matrix4; nrm: Vector3; kinds: string[]; step: number; out: number; spin: number }
  const insts: Inst[] = SCREWS.map((s) => {
    const kinds = new Set<string>();
    for (const f of ['black', 'titanium', 'gold'] as Finish[]) if (applies(s, f)) kinds.add(kindFor(s.mark, f).id);
    return {
      s,
      base: new Matrix4().compose(new Vector3(...s.pos), align(s.nrm), new Vector3(1, 1, 1)),
      nrm: new Vector3(...s.nrm),
      kinds: [...kinds],
      step: STEP_OF_MARK.get(s.mark) ?? -1,
      out: 0,
      spin: 0,
    };
  });
  const screwGroup = new Group();
  screwGroup.name = 'rig-screws';
  root.add(screwGroup);
  const kindMeshes = new Map<string, { body: InstancedMesh; cross: InstancedMesh; list: Inst[] }>();
  for (const k of Object.values(SCREW_KINDS)) {
    const list = insts.filter((i) => i.kinds.includes(k.id));
    if (!list.length) continue;
    const g = geoFor(k);
    const body = new InstancedMesh(g.body, screwMat, list.length);
    const cross = new InstancedMesh(g.cross, crossMat, list.length);
    list.forEach((_, i) => body.setColorAt(i, COLORS[k.color]));
    body.frustumCulled = cross.frustumCulled = false;
    screwGroup.add(body, cross);
    kindMeshes.set(k.id, { body, cross, list });
  }
  const ringGeo = own(new TorusGeometry(1, 0.17, 8, 40));
  const rings = new InstancedMesh(ringGeo, ringMat, insts.length);
  const ghosts = new InstancedMesh(ringGeo, ringGhost, insts.length);
  rings.frustumCulled = ghosts.frustumCulled = false;
  ghosts.renderOrder = 3;
  ghosts.visible = false;
  screwGroup.add(rings, ghosts);

  // holes under every screw, on the part they hold (they travel with it)
  {
    const byPart = new Map<RigPartId, Inst[]>();
    for (const i of insts) byPart.set(i.s.part, [...(byPart.get(i.s.part) ?? []), i]);
    for (const [part, list] of byPart) {
      const parent = inner[part] ?? nodes[part].obj;
      const k0 = kindFor(list[0]!.s.mark, 'black');
      const disc = own(new CircleGeometry(k0.d / 2 + 0.5, 14));
      const m = new InstancedMesh(disc, holeMat, list.length);
      list.forEach((i, n) => {
        tmpM.copy(i.base);
        tmpV.copy(i.nrm).multiplyScalar(0.06);
        tmpM.premultiply(new Matrix4().makeTranslation(tmpV.x, tmpV.y, tmpV.z));
        // parts we did not wrap sit at their own position: holes are in model space, so undo it
        if (!inner[part]) tmpM.premultiply(new Matrix4().makeTranslation(-nodes[part].base.x, -nodes[part].base.y, -nodes[part].base.z));
        m.setMatrixAt(n, tmpM);
      });
      m.instanceMatrix.needsUpdate = true;
      m.computeBoundingSphere();
      parent.add(m);
    }
  }
  await yieldTask();

  // ---------- outline for the exploded selection ----------
  const outlineBox = new LineSegments(own(new EdgesGeometry(own(new BoxGeometry(1, 1, 1)))), outlineMat);
  outlineBox.visible = false;
  outlineBox.renderOrder = 4;
  root.add(outlineBox);
  let outlined: RigPartId | null = null;

  // ---------- state ----------
  const progress = RIG_STEPS.map(() => 0);
  const target = RIG_STEPS.map(() => 0);
  let current = 0;
  let explode = 0;
  let explodeGoal = 0;
  let showAll = false;
  let dirty = true;
  const reduced = stage.reducedMotion;

  const nodeVisible = (id: RigPartId) => {
    const def = RIG_PART[id];
    if (def.finishes && !def.finishes.includes(finish)) return false;
    if (mode === 'explode') return true;
    const k = STEP_OF_PART.get(id);
    if (k === undefined) return true;
    if (k < current) return progress[k] !== target[k];
    return true;
  };

  const ONE = new Vector3(1, 1, 1);
  const placeNode = (n: Node, off: Vector3, rot: Vector3) => {
    n.offset.copy(off);
    n.rot.copy(rot);
    if (inner[n.id]) {
      n.obj.position.copy(n.pivot).add(off);
      n.obj.rotation.set(rot.x, rot.y, rot.z);
      // displacement from rest, in model mm: T(pivot + off) R T(-pivot)
      tmpQ.setFromEuler(n.obj.rotation);
      n.m.compose(tmpV.copy(n.pivot).add(off), tmpQ, ONE).multiply(new Matrix4().makeTranslation(-n.pivot.x, -n.pivot.y, -n.pivot.z));
    } else {
      n.obj.position.copy(n.base).add(off);
      n.m.makeTranslation(off.x, off.y, off.z);
    }
    n.obj.visible = nodeVisible(n.id);
  };
  /** Visible including every ancestor up to the root. */
  const shown = (ob: Object3D) => {
    for (let x: Object3D | null = ob; x && x !== root; x = x.parent) if (!x.visible) return false;
    return true;
  };

  const offsets = () => {
    const off = new Vector3();
    const rot = new Vector3();
    for (const def of RIG_PARTS) {
      const n = nodes[def.id];
      if (!n) continue;
      off.set(0, 0, 0);
      rot.set(0, 0, 0);
      if (mode === 'explode') {
        off.set(...def.explode).multiplyScalar(explode);
      } else {
        const k = STEP_OF_PART.get(def.id);
        if (k !== undefined && def.park) {
          const tl = timeline(k, finish);
          const win = tl.parts.get(def.id);
          const a = win ? span(progress[k]! * tl.end, win[0], win[1]) : 0;
          off.set(...def.park.at).multiplyScalar(a);
          if (def.park.rot) rot.set(...def.park.rot).multiplyScalar(a);
          // feet ride on the bottom cover
          if (def.id === 'feet') {
            const wb = tl.parts.get('bottom');
            const ab = wb ? span(progress[k]! * tl.end, wb[0], wb[1]) : 0;
            off.set(...RIG_PART.bottom.park!.at).multiplyScalar(ab);
          }
        }
      }
      placeNode(n, off, rot);
    }
    // the door hangs on the sub chassis: its displacement includes the sub chassis's
    nodes.door.m.premultiply(nodes.subChassis.m);
  };

  const screwState = () => {
    const scale0 = new Matrix4().makeScale(0, 0, 0);
    const counts = new Map<string, number>();
    let anyRing = false;
    let ri = 0;
    for (const i of insts) {
      const k = kindFor(i.s.mark, finish);
      const on = applies(i.s, finish);
      let visible = on;
      let ring = false;
      let out = 0;
      let spin = 0;
      if (mode === 'explode') {
        out = explode * (k.len + 26);
      } else if (i.step >= 0) {
        if (i.step < current && progress[i.step] === target[i.step]) visible = false;
        const tl = timeline(i.step, finish);
        const t = progress[i.step]! * tl.end;
        const e = span(t, tl.outStart, tl.outEnd);
        out = e * (k.len + 12);
        spin = e * Math.min(4, k.len / 1.4) * Math.PI * 2;
        ring = visible && i.step === current;
      }
      i.out = out;
      i.spin = spin;
      // placement: part matrix (exploded or parked) x base x axial out x spin
      tmpM.copy(nodes[i.s.part].m).multiply(i.base);
      tmpM.multiply(new Matrix4().makeTranslation(0, 0, out));
      if (spin) tmpM.multiply(new Matrix4().makeRotationZ(spin));
      for (const [kid, km] of kindMeshes) {
        const idx = km.list.indexOf(i);
        if (idx < 0) continue;
        const show = visible && kid === k.id;
        km.body.setMatrixAt(idx, show ? tmpM : scale0);
        km.cross.setMatrixAt(idx, show ? tmpM : scale0);
        if (show) counts.set(kid, (counts.get(kid) ?? 0) + 1);
      }
      const rr = (k.washer ?? k.r) + 1.8;
      const rm = ring ? new Matrix4().copy(tmpM).multiply(new Matrix4().makeTranslation(0, 0, k.h * 0.5)).multiply(new Matrix4().makeScale(rr, rr, rr)) : scale0;
      rings.setMatrixAt(ri, rm);
      ghosts.setMatrixAt(ri, rm);
      if (ring) anyRing = true;
      ri++;
    }
    for (const [kid, km] of kindMeshes) {
      km.body.instanceMatrix.needsUpdate = true;
      km.cross.instanceMatrix.needsUpdate = true;
      if (km.body.instanceColor) km.body.instanceColor.needsUpdate = true;
      km.body.visible = km.cross.visible = (counts.get(kid) ?? 0) > 0;
    }
    rings.instanceMatrix.needsUpdate = true;
    ghosts.instanceMatrix.needsUpdate = true;
    rings.visible = anyRing;
    ghosts.visible = anyRing && showAll;
  };

  // lift everything so nothing goes below the floor (exploded legs, the dropped bottom cover)
  let lift = 0;
  const computeLift = () => {
    let minY = 0;
    for (const def of RIG_PARTS) {
      const n = nodes[def.id];
      if (!n || !n.obj.visible) continue;
      minY = Math.min(minY, def.box[1] + n.offset.y);
    }
    lift = -minY;
    root.position.y = lift * MM;
  };

  let lastHl = '';
  let lastMark = false;
  const insideVisible = () => mode === 'explode' || current >= 1 || progress[1]! > 0;

  const apply = () => {
    offsets();
    screwState();
    computeLift();
    const iv = insideVisible();
    A.inside.visible = iv;
    statics.visible = iv;
    // reveal highlights once the step's part is off
    const st = RIG_STEPS[current]!;
    const hl = mode === 'walk' && st.reveal && progress[current] === 1 ? st.reveal.join() : '';
    if (hl !== lastHl) {
      lastHl = hl;
      unit.highlight(hl ? hl.split(',') : null);
    }
    const mark = mode === 'walk' && current === 0;
    if (mark !== lastMark) {
      lastMark = mark;
      const [u, v] = rearPx(...REAR_PX.cord);
      unit.markRear(mark ? [{ u, v, w: 26, h: 30, tone: 'danger' }] : null);
    }
    if (outlined) {
      const def = RIG_PART[outlined];
      const n = nodes[outlined];
      const [x0, y0, z0, x1, y1, z1] = def.box;
      outlineBox.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2).add(n.offset);
      outlineBox.scale.set(x1 - x0 + 6, y1 - y0 + 6, z1 - z0 + 6);
      outlineBox.visible = shown(n.obj);
    } else outlineBox.visible = false;
    updateAnchors();
  };

  // ---------- anchors ----------
  const anchors = new Map<string, RigAnchor & { calc: () => void }>();
  const toWorld = (v: Vector3) => v.multiplyScalar(MM).add(root.position);
  const partAnchorAt: Record<RigPartId, V3> = {
    cover: [60, PT + 1, -20],
    cheekL: [-W2 - DIM.CHEEK, PT - 70, 0],
    cheekR: [W2 + DIM.CHEEK, PT - 70, 0],
    bottom: [0, DIM.FOOT - 0.5, 0],
    feet: [xL(FRONT.feet[1]!.x + 30), 1, Z_FRONT - 60],
    knobs: [xL(FRONT.volume.cx), PT - FRONT.volume.cy, Z_FRONT + DIM.KNOB],
    frontPanel: [xL(30), PT - 22, Z_FRONT + 0.5],
    door: [xL(FRONT.door.x + 40), PT - FRONT.door.y - 20, Z_FRONT],
    subChassis: [xL(300), PT - 12, SUB_Z + 1],
    frameRU: [W2 - 2.4, FLOOR + 110, zF(200)],
    frameLS: [-W2 + 2.4, PT - 25, zF(200)],
    rear: [0, PT - 20, Z_REAR - 2],
    xfmr: [xL(63), FLOOR + 112, zF(278)],
    fan: [xL(62), FLOOR + 30, zF(130)],
    hsL: [xL(150), FLOOR + 112, zF(230)],
    hsR: [xL(330), FLOOR + 112, zF(230)],
  };
  const partNormal: Partial<Record<RigPartId, V3>> = { cheekL: [-1, 0, 0], cheekR: [1, 0, 0], frameRU: [1, 0, 0], frameLS: [-1, 0, 0], bottom: [0, -1, 0], frontPanel: [0, 0, 1], knobs: [0, 0, 1] };
  const partAnchor = (id: string, part: RigPartId, at: V3, useNormal: boolean) => {
    const a = {
      id,
      pos: new Vector3(),
      normal: useNormal && partNormal[part] ? new Vector3(...partNormal[part]!) : null,
      visible: () => shown(nodes[part].obj),
      calc: () => toWorld(a.pos.set(...at).applyMatrix4(nodes[part].m)),
    };
    return a;
  };
  const screwAnchor = (id: string, inst: Inst) => {
    const a = {
      id,
      pos: new Vector3(),
      normal: new Vector3() as Vector3 | null,
      visible: () => applies(inst.s, finish) && !(mode === 'walk' && inst.step < current) && shown(nodes[inst.s.part].obj),
      calc: () => {
        const k = kindFor(inst.s.mark, finish);
        const pm = nodes[inst.s.part].m;
        tmpM.copy(pm).multiply(inst.base).multiply(new Matrix4().makeTranslation(0, 0, inst.out + k.h));
        toWorld(a.pos.setFromMatrixPosition(tmpM));
        if (showAll || mode === 'explode') a.normal = null;
        else a.normal = (a.normal ?? new Vector3()).copy(inst.nrm).applyQuaternion(tmpQ.setFromRotationMatrix(pm));
      },
    };
    return a as RigAnchor & { calc: () => void };
  };
  for (const i of insts) {
    anchors.set(`s:${i.s.id}`, screwAnchor(`s:${i.s.id}`, i));
    // the step's label chip: always shown while the screw is, even when the screw faces away (the ③ screws face the rear)
    const r = screwAnchor(`r:${i.s.id}`, i);
    const calc = r.calc;
    r.calc = () => { calc(); r.normal = null; };
    anchors.set(`r:${i.s.id}`, r);
  }
  for (const def of RIG_PARTS) anchors.set(`p:${def.id}`, partAnchor(`p:${def.id}`, def.id, partAnchorAt[def.id], true));
  {
    const [u, v] = rearPx(...REAR_PX.cord);
    const at = new Vector3(W2 - u, PT - v, Z_REAR - 12);
    const a = { id: 'cord', pos: new Vector3(), normal: new Vector3(0, 0, -1), visible: () => mode === 'walk', calc: () => toWorld(a.pos.copy(at).applyMatrix4(nodes.rear.m)) };
    anchors.set('cord', a);
  }
  BALLOONS.forEach((b, i) => {
    const id = balloonId(b, i);
    if (b.part === 'screw') {
      const inst = insts.find((x) => x.s.id === b.at)!;
      const sa = screwAnchor(id, inst);
      const vis = sa.visible;
      sa.visible = () => vis() && (!b.finishes || b.finishes.includes(finish));
      anchors.set(id, sa);
    } else {
      const pa = partAnchor(id, b.part, b.at as V3, false);
      const vis = pa.visible;
      pa.visible = () => vis() && (!b.finishes || b.finishes.includes(finish));
      anchors.set(id, pa);
    }
  });
  function updateAnchors() {
    for (const a of anchors.values()) a.calc();
  }

  // ---------- framing ----------
  const fitPoints = () => {
    const mm: Vector3[] = [];
    const w2 = finishWidth(finish) / 2;
    const add = (x: number, y: number, z: number) => mm.push(new Vector3(x, y, z));
    for (const x of [-w2, w2]) for (const y of [0, DIM.H]) for (const z of [-DIM.D / 2, DIM.D / 2]) add(x, y, z);
    const consider = (id: RigPartId, off: Vector3) => {
      const def = RIG_PART[id];
      if (def.finishes && !def.finishes.includes(finish)) return;
      const [x0, y0, z0, x1, y1, z1] = def.box;
      for (const x of [x0, x1]) for (const y of [y0, y1]) for (const z of [z0, z1]) add(x + off.x, y + off.y, z + off.z);
    };
    if (mode === 'explode') {
      for (const def of RIG_PARTS) consider(def.id, new Vector3(...def.explode).multiplyScalar(explodeGoal));
    } else {
      for (const id of RIG_STEPS[current]!.removes) {
        const def = RIG_PART[id];
        if (def.park) consider(id, new Vector3(...def.park.at).multiplyScalar(target[current]!));
      }
    }
    // the same lift the scene will have once the motion ends
    const goalLift = Math.max(0, -Math.min(...mm.map((v) => v.y)));
    return mm.map((v) => v.setY(v.y + goalLift).multiplyScalar(MM));
  };

  const rig: Rig = {
    get mode() {
      return mode;
    },
    setMode(m) {
      mode = m;
      dirty = true;
      stage.kick();
    },
    get step() {
      return current;
    },
    setStep(k, opts = {}) {
      k = Math.max(0, Math.min(RIG_STEPS.length - 1, k));
      const instant = opts.instant || reduced;
      current = k;
      RIG_STEPS.forEach((_, j) => {
        target[j] = j <= k ? 1 : 0;
        // steps already behind us snap; the current one plays; later ones play back in
        if (j < k) progress[j] = 1;
        if (j > k + 1) progress[j] = 0;
        if (instant) progress[j] = target[j]!;
      });
      if (opts.replay && !instant) progress[k] = 0;
      dirty = true;
      stage.kick();
    },
    setExplode(t) {
      explodeGoal = Math.max(0, Math.min(1, t));
      if (reduced) explode = explodeGoal;
      dirty = true;
      stage.kick();
    },
    setFinish(f) {
      if (f === finish) return;
      finish = f;
      unit.setFinish(f);
      dirty = true;
      stage.kick();
    },
    setShowAll(on) {
      showAll = on;
      dirty = true;
      stage.kick();
    },
    outline(p) {
      outlined = p;
      dirty = true;
      stage.kick();
    },
    update(dt) {
      let moving = false;
      if (mode === 'walk') {
        RIG_STEPS.forEach((_, j) => {
          if (progress[j] === target[j]) return;
          const tl = timeline(j, finish);
          const d = dt / tl.end;
          progress[j] = target[j]! > progress[j]! ? Math.min(target[j]!, progress[j]! + d) : Math.max(target[j]!, progress[j]! - d * 1.6);
          moving = true;
        });
      } else if (explode !== explodeGoal) {
        explode += (explodeGoal - explode) * (1 - Math.exp(-dt * 9));
        if (Math.abs(explode - explodeGoal) < 0.001) explode = explodeGoal;
        moving = true;
      }
      if (moving || dirty) {
        dirty = false;
        apply();
      }
      return moving;
    },
    fitPoints,
    anchor: (id) => anchors.get(id) ?? null,
    pickables: () => pickables.filter(shown),
    warmParts: () => [A.lid, A.cheeks, A.rear, A.feet, statics, screwGroup, ...RIG_PARTS.map((p) => inner[p.id]).filter((g): g is Group => Boolean(g)), ...A.inside.children],
    settled: () => progress.every((p, j) => p === target[j]) && explode === explodeGoal,
  };
  apply();
  return rig;
}

const yieldTask = () => new Promise<void>((r) => setTimeout(r, 0));
