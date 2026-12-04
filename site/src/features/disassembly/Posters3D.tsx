/*
 * Static SVG posters for the disassembly 3D views (main chunk, no three.js). They are drawn from the same rig
 * data as the model, in an orthographic projection at the same camera angle, so the hotspots sit in the same
 * places on the poster as on the live model. They stay for reduced motion, saveData, no WebGL and low-end devices.
 */
import { DIM, INSIDE, PANEL_TOP, Z_FRONT, Z_REAR, type Finish } from '../../lib/three3d/unit/measurements.ts';
import { BALLOONS, FLOOR, RIG_PART, RIG_PARTS, RIG_STEPS, screwsFor, xL, zF, type RigPartId, type V3 } from '../../lib/three3d/unit/rig-data.ts';
import s from './Dis3D.module.css';

type Box = [number, number, number, number, number, number];
interface Drawn { box: Box; tone: 'solid' | 'part' | 'ghost' | 'inside' | 'sink' }

export interface Projection {
  /** Model mm to % of the poster frame. */
  pct: (p: V3) => { left: number; top: number };
  aspect: number;
  viewBox: string;
  pt: (p: V3) => [number, number];
}

function makeProjection(yaw: number, pitch: number, pts: V3[]): Projection {
  const r: V3 = [Math.cos(yaw), 0, -Math.sin(yaw)];
  const u: V3 = [-Math.sin(pitch) * Math.sin(yaw), Math.cos(pitch), -Math.sin(pitch) * Math.cos(yaw)];
  const pt = (p: V3): [number, number] => [p[0] * r[0] + p[1] * r[1] + p[2] * r[2], -(p[0] * u[0] + p[1] * u[1] + p[2] * u[2])];
  let x0 = Infinity;
  let y0 = Infinity;
  let x1 = -Infinity;
  let y1 = -Infinity;
  for (const p of pts) {
    const [x, y] = pt(p);
    x0 = Math.min(x0, x);
    y0 = Math.min(y0, y);
    x1 = Math.max(x1, x);
    y1 = Math.max(y1, y);
  }
  const m = 0.06 * Math.max(x1 - x0, y1 - y0);
  x0 -= m;
  y0 -= m;
  x1 += m;
  y1 += m;
  const w = x1 - x0;
  const h = y1 - y0;
  return {
    pt,
    aspect: w / h,
    viewBox: `${x0.toFixed(1)} ${y0.toFixed(1)} ${w.toFixed(1)} ${h.toFixed(1)}`,
    pct: (p) => {
      const [x, y] = pt(p);
      return { left: ((x - x0) / w) * 100, top: ((y - y0) / h) * 100 };
    },
  };
}

const corners = (b: Box): V3[] => {
  const out: V3[] = [];
  for (const x of [b[0], b[3]]) for (const y of [b[1], b[4]]) for (const z of [b[2], b[5]]) out.push([x, y, z]);
  return out;
};
const shift = (b: Box, o: V3, k = 1): Box => [b[0] + o[0] * k, b[1] + o[1] * k, b[2] + o[2] * k, b[3] + o[0] * k, b[4] + o[1] * k, b[5] + o[2] * k];

function BoxFaces({ b, proj, yaw, pitch, cls }: { b: Box; proj: Projection; yaw: number; pitch: number; cls?: string }) {
  const d: V3 = [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)];
  const [x0, y0, z0, x1, y1, z1] = b;
  const faces: { n: V3; q: V3[] }[] = [
    { n: [0, 0, 1], q: [[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]] },
    { n: [0, 0, -1], q: [[x0, y0, z0], [x0, y1, z0], [x1, y1, z0], [x1, y0, z0]] },
    { n: [1, 0, 0], q: [[x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1]] },
    { n: [-1, 0, 0], q: [[x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]] },
    { n: [0, 1, 0], q: [[x0, y1, z0], [x0, y1, z1], [x1, y1, z1], [x1, y1, z0]] },
    { n: [0, -1, 0], q: [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]] },
  ];
  return (
    <g className={cls}>
      {faces.filter((f) => f.n[0] * d[0] + f.n[1] * d[1] + f.n[2] * d[2] > 1e-3).map((f, i) => (
        <polygon key={i} data-face={f.n[1] !== 0 ? 'top' : 'side'} points={f.q.map((p) => proj.pt(p).map((v) => v.toFixed(1)).join(',')).join(' ')} />
      ))}
    </g>
  );
}

function depthOf(b: Box, yaw: number, pitch: number) {
  const d: V3 = [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)];
  return ((b[0] + b[3]) / 2) * d[0] + ((b[1] + b[4]) / 2) * d[1] + ((b[2] + b[5]) / 2) * d[2];
}

const CORE: Box = [-DIM.W / 2, DIM.FOOT, Z_REAR, DIM.W / 2, PANEL_TOP, Z_FRONT];
const TRAY: Box = [-DIM.W / 2 + 2, DIM.FOOT, Z_REAR, DIM.W / 2 - 2, FLOOR + 30, Z_FRONT - DIM.PANEL_T];
const insideBox = (id: string): Box => {
  const p = INSIDE.find((q) => q.id === id)!;
  return [xL(p.x0), FLOOR + p.y0, zF(p.z1), xL(p.x1), FLOOR + p.y1, zF(p.z0)];
};
const INSIDE_SHOWN = ['xfmr', 'fan', 'hs-l', 'hs-r', 'video6', 'main1', 'main3', 'video3', 'function', 'main2', 'dsp1', 'dsp2', 'video1', 'dsp5'];
const REAR_BOX = RIG_PART.rear.box as Box;

function sceneBoxes(list: Drawn[], yaw: number, pitch: number) {
  return [...list].sort((a, b) => depthOf(a.box, yaw, pitch) - depthOf(b.box, yaw, pitch));
}

const toneClass = (t: Drawn['tone']): string | undefined => (t === 'solid' ? s.pSolid : t === 'part' ? s.pPart : t === 'ghost' ? s.pGhost : t === 'sink' ? s.pSink : s.pInside);

/* ---------------- walkthrough ---------------- */

export function walkProjection(k: number, finish: Finish): { proj: Projection; drawn: Drawn[] } {
  const st = RIG_STEPS[k]!;
  const wood = finish !== 'black';
  const drawn: Drawn[] = [];
  const stepOf = (id: RigPartId) => RIG_STEPS.findIndex((x) => x.removes.includes(id));
  const coverOn = k < 1;
  if (coverOn) drawn.push({ box: CORE, tone: 'solid' });
  else {
    drawn.push({ box: TRAY, tone: 'inside' });
    drawn.push({ box: REAR_BOX, tone: 'solid' });
    for (const id of INSIDE_SHOWN) drawn.push({ box: insideBox(id), tone: id.startsWith('hs') ? 'sink' : 'inside' });
  }
  for (const def of RIG_PARTS) {
    if (def.id === 'rear' || def.id === 'xfmr' || def.id === 'fan' || def.id === 'hsL' || def.id === 'hsR' || def.id === 'door') continue;
    if (def.finishes && !def.finishes.includes(finish)) continue;
    const j = stepOf(def.id);
    if (j < 0 || j < k) continue;
    if (def.id === 'cover' && coverOn) continue;
    if (!wood && (def.id === 'cheekL' || def.id === 'cheekR')) continue;
    const b = def.box as Box;
    if (j === k && def.park) drawn.push({ box: shift(b, def.park.at), tone: 'ghost' });
    else if (def.id !== 'feet' && def.id !== 'bottom') drawn.push({ box: b, tone: def.id === 'cover' ? 'solid' : 'part' });
  }
  const pts: V3[] = drawn.flatMap((d) => corners(d.box));
  pts.push(...corners([-DIM.W / 2 - DIM.CHEEK, 0, -DIM.D / 2, DIM.W / 2 + DIM.CHEEK, DIM.H, DIM.D / 2]));
  return { proj: makeProjection(st.pose.yaw, st.pose.pitch, pts), drawn: sceneBoxes(drawn, st.pose.yaw, st.pose.pitch) };
}

export function WalkPoster({ k, finish }: { k: number; finish: Finish }) {
  const st = RIG_STEPS[k]!;
  const { proj, drawn } = walkProjection(k, finish);
  const screws = screwsFor(finish).filter((x) => st.marks.includes(x.mark));
  return (
    <svg className={s.posterSvg} viewBox={proj.viewBox} aria-hidden="true" focusable="false">
      {drawn.map((d, i) => <BoxFaces key={i} b={d.box} proj={proj} yaw={st.pose.yaw} pitch={st.pose.pitch} cls={toneClass(d.tone)} />)}
      {screws.map((x) => {
        const [cx, cy] = proj.pt(x.pos);
        return <circle key={x.id} className={s.pScrew} cx={cx} cy={cy} r={4.5} />;
      })}
    </svg>
  );
}

/* ---------------- exploded view ---------------- */

const EX_POSE = { yaw: 0.72, pitch: 0.46 };

export function explodedProjection(finish: Finish) {
  const drawn: Drawn[] = [{ box: TRAY, tone: 'inside' }];
  for (const id of ['video6', 'main1', 'main3', 'video3', 'function', 'main2', 'dsp1', 'dsp2', 'video1', 'dsp5']) drawn.push({ box: insideBox(id), tone: 'inside' });
  for (const def of RIG_PARTS) {
    if (def.finishes && !def.finishes.includes(finish)) continue;
    let off: V3 = def.explode;
    if (def.id === 'door') off = [off[0] + RIG_PART.subChassis.explode[0], off[1] + RIG_PART.subChassis.explode[1], off[2] + RIG_PART.subChassis.explode[2]];
    drawn.push({ box: shift(def.box as Box, off), tone: def.id === 'hsL' || def.id === 'hsR' ? 'sink' : def.id === 'cover' || def.id === 'rear' || def.id === 'bottom' ? 'solid' : 'part' });
  }
  const pts = drawn.flatMap((d) => corners(d.box));
  return { proj: makeProjection(EX_POSE.yaw, EX_POSE.pitch, pts), drawn: sceneBoxes(drawn, EX_POSE.yaw, EX_POSE.pitch) };
}

export function balloonRest(i: number): V3 | null {
  const b = BALLOONS[i]!;
  if (typeof b.at === 'string') return null;
  return b.at;
}

export function ExplodedPoster({ finish }: { finish: Finish }) {
  const { proj, drawn } = explodedProjection(finish);
  return (
    <svg className={s.posterSvg} viewBox={proj.viewBox} aria-hidden="true" focusable="false">
      {drawn.map((d, i) => <BoxFaces key={i} b={d.box} proj={proj} yaw={EX_POSE.yaw} pitch={EX_POSE.pitch} cls={toneClass(d.tone)} />)}
    </svg>
  );
}
