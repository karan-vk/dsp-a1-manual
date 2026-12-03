/*
 * The interactive DSP-A1, built procedurally with plain three.js. Loaded lazily in its own chunk.
 *
 * Rendering is on demand: a frame is drawn only while something moves (drag, inertia, view tween,
 * idle sway) or when the display text changes. The loop stops when the canvas is off-screen or the
 * tab is hidden. Everything is disposed in `dispose()`.
 */
import {
  ACESFilmicToneMapping,
  BoxGeometry,
  BufferGeometry,
  CanvasTexture,
  CatmullRomCurve3,
  CircleGeometry,
  Color,
  CylinderGeometry,
  DirectionalLight,
  Group,
  HemisphereLight,
  InstancedMesh,
  LatheGeometry,
  LinearFilter,
  Material,
  Mesh,
  MeshBasicMaterial,
  MeshPhysicalMaterial,
  MeshStandardMaterial,
  Object3D,
  PerspectiveCamera,
  PlaneGeometry,
  PMREMGenerator,
  Raycaster,
  RepeatWrapping,
  Scene,
  SRGBColorSpace,
  Texture,
  TorusGeometry,
  TubeGeometry,
  Vector2,
  Vector3,
  WebGLRenderer,
  EquirectangularReflectionMapping,
} from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { FRONT, HOTSPOTS, MM, PANEL_TOP, PARTS, REAR, Z_FRONT, Z_REAR, type Finish, type Projected, type View } from './model.ts';
import {
  LOOKS, drawDoor, drawFL, drawWood, drawKnurl, drawLabel, drawLid, drawPanel, drawRadialAniso, drawRear, drawShadow, drawStudio, rng,
  type FLState,
} from './textures.ts';

/** Millimetres to scene units. */
const S = 0.01;

export interface HeroOptions {
  canvas: HTMLCanvasElement;
  reducedMotion: boolean;
  /** [line 1, line 2] pairs for the display. */
  programs: [string, string][];
  finish: Finish;
  view: View;
  onProject: (spots: Projected[]) => void;
  onPick: (spotId: string) => void;
  onHover: (spotId: string | null) => void;
  onLost: () => void;
}

export interface HeroApi {
  setView(view: View): void;
  setFinish(finish: Finish): void;
  setActive(spotId: string | null): void;
  /** Keyboard orbit, radians. */
  nudge(yaw: number, pitch: number): void;
  setPrograms(programs: [string, string][]): void;
  dispose(): void;
}

/** Camera presets per view: yaw (0 = straight on the front), pitch (up), zoom factor and target height. */
const PRESETS: Record<View, { yaw: number; pitch: number; zoom: number; ty: number }> = {
  front: { yaw: -0.36, pitch: 0.17, zoom: 1, ty: 0 },
  door: { yaw: -0.2, pitch: 0.1, zoom: 1, ty: -0.08 },
  inside: { yaw: -0.18, pitch: 0.98, zoom: 0.94, ty: -0.1 },
  rear: { yaw: Math.PI - 0.34, pitch: 0.16, zoom: 1, ty: 0 },
};
const YAW_RANGE = 0.85;
const PITCH_MIN = -0.06;
const PITCH_MAX = 1.15;

const yieldToMain = () => new Promise<void>((r) => setTimeout(r, 0));

export async function createHero(o: HeroOptions): Promise<HeroApi> {
  const disposables: { dispose(): void }[] = [];
  const track = <T extends { dispose(): void }>(x: T) => (disposables.push(x), x);
  const tex = (c: HTMLCanvasElement, color = true) => {
    const t = track(new CanvasTexture(c));
    if (color) t.colorSpace = SRGBColorSpace;
    t.anisotropy = 8;
    return t;
  };

  const renderer = new WebGLRenderer({ canvas: o.canvas, antialias: true, alpha: true, powerPreference: 'default' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.toneMapping = ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.setClearColor(0x000000, 0);

  const scene = new Scene();
  const camera = new PerspectiveCamera(24, 1, 0.1, 60);
  await yieldToMain();

  // ---------- environment and lights ----------
  const pmrem = new PMREMGenerator(renderer);
  const studio = new CanvasTexture(drawStudio());
  studio.mapping = EquirectangularReflectionMapping;
  studio.colorSpace = SRGBColorSpace;
  const envRT = pmrem.fromEquirectangular(studio);
  studio.dispose();
  pmrem.dispose();
  scene.environment = envRT.texture;
  scene.environmentIntensity = 1.15;
  disposables.push(envRT);

  const key = new DirectionalLight(0xfff6ea, 2.2);
  key.position.set(-3, 5, 5);
  const rim = new DirectionalLight(0xdce8ff, 2.4);
  rim.position.set(4, 3.5, -5);
  const fill = new HemisphereLight(0xe8ecf2, 0x101010, 0.35);
  scene.add(key, rim, fill);

  await yieldToMain();

  // ---------- materials ----------
  let look = LOOKS[o.finish];
  const knurl = tex(drawKnurl(), false);
  knurl.wrapS = RepeatWrapping;
  const radial = tex(drawRadialAniso(), false);

  const panelTex = { color: new CanvasTexture(document.createElement('canvas')), orm: new CanvasTexture(document.createElement('canvas')) };
  const doorTex = { color: new CanvasTexture(document.createElement('canvas')), orm: new CanvasTexture(document.createElement('canvas')) };
  const panelMat = track(new MeshPhysicalMaterial({ metalness: 1, roughness: 1, anisotropy: 0.7, envMapIntensity: 1.1 }));
  const doorMat = track(new MeshPhysicalMaterial({ metalness: 1, roughness: 1, anisotropy: 0.7, envMapIntensity: 1.1 }));
  const edgeMat = track(new MeshPhysicalMaterial({ metalness: 1, roughness: 0.4 }));
  const woodMap = tex(drawWood());
  const woodMat = track(new MeshPhysicalMaterial({ map: woodMap, metalness: 0, roughness: 0.42, clearcoat: 0.7, clearcoatRoughness: 0.22, envMapIntensity: 0.8 }));
  const knobSideMat = track(new MeshPhysicalMaterial({ metalness: 1, roughness: 0.34, normalMap: knurl, normalScale: new Vector2(0.9, 0.9) }));
  const knobCapMat = track(new MeshPhysicalMaterial({ metalness: 1, roughness: 0.26, anisotropy: 1, anisotropyMap: radial }));
  const plastic = track(new MeshStandardMaterial({ color: 0x0d0e0f, roughness: 0.5, metalness: 0 }));
  const plasticGrey = track(new MeshStandardMaterial({ color: 0x2a2b2d, roughness: 0.45, metalness: 0 }));
  const rubber = track(new MeshStandardMaterial({ color: 0x0a0a0a, roughness: 0.85, metalness: 0 }));
  const gold = track(new MeshStandardMaterial({ color: 0xd1ab5f, roughness: 0.22, metalness: 1 }));
  const chrome = track(new MeshStandardMaterial({ color: 0xcfd2d6, roughness: 0.18, metalness: 1 }));
  const white = track(new MeshStandardMaterial({ color: 0xe8e8e2, roughness: 0.5, metalness: 0 }));
  const zinc = track(new MeshStandardMaterial({ color: 0x7b7f84, roughness: 0.42, metalness: 0.85 }));
  const paint = track(new MeshStandardMaterial({ color: 0x1a1b1e, roughness: 0.48, metalness: 0.25, transparent: true }));
  const anod = track(new MeshStandardMaterial({ color: 0x202124, roughness: 0.42, metalness: 0.7 }));
  const core = track(new MeshStandardMaterial({ color: 0x4b4e53, roughness: 0.5, metalness: 0.75 }));
  const winding = track(new MeshStandardMaterial({ color: 0x7a4d24, roughness: 0.45, metalness: 0.4 }));
  const tape = track(new MeshStandardMaterial({ color: 0xc9b26a, roughness: 0.7, metalness: 0 }));
  const capMat = track(new MeshStandardMaterial({ color: 0x1f2a44, roughness: 0.4, metalness: 0.2 }));
  const icMat = track(new MeshStandardMaterial({ color: 0x111111, roughness: 0.5, metalness: 0.1 }));
  const red = track(new MeshStandardMaterial({ color: 0xa8231c, roughness: 0.35, metalness: 0.1 }));
  const glass = track(new MeshPhysicalMaterial({
    color: 0x0b1416, roughness: 0.03, metalness: 0, transparent: true, opacity: 0.16, envMapIntensity: 2.2, depthWrite: false,
  }));

  const applyFinish = (opts: { skipPanel?: boolean } = {}) => {
    if (!opts.skipPanel) swap(panelTex, drawPanel(currentFinish), panelMat);
    const d = drawDoor(currentFinish);
    swap(doorTex, d, doorMat);
    const c = new Color(look.panel);
    edgeMat.color.copy(c);
    knobSideMat.color.copy(c).multiplyScalar(0.92);
    knobCapMat.color.copy(c).offsetHSL(0, 0, 0.04);
    edgeMat.roughness = look.roughness + 0.08;
    cheeks.visible = currentFinish !== 'black';
    labelMats.forEach((m) => m.color.set(look.print));
  };
  const swap = (slot: { color: Texture; orm: Texture }, c: { color: HTMLCanvasElement; orm: HTMLCanvasElement }, mat: MeshPhysicalMaterial) => {
    slot.color.dispose();
    slot.orm.dispose();
    slot.color = new CanvasTexture(c.color);
    slot.color.colorSpace = SRGBColorSpace;
    slot.color.anisotropy = 8;
    slot.orm = new CanvasTexture(c.orm);
    slot.orm.anisotropy = 8;
    mat.map = slot.color;
    mat.roughnessMap = slot.orm;
    mat.metalnessMap = slot.orm;
    mat.needsUpdate = true;
  };
  let currentFinish = o.finish;

  // ---------- geometry helpers ----------
  const geos: BufferGeometry[] = [];
  const g = <T extends BufferGeometry>(x: T) => (geos.push(x), x);
  const box = (w: number, h: number, d: number, r = 0) =>
    g(r > 0 ? new RoundedBoxGeometry(w * S, h * S, d * S, 2, r * S) : new BoxGeometry(w * S, h * S, d * S));
  const mesh = (geo: BufferGeometry, mat: Material, x = 0, y = 0, z = 0, parent?: Object3D) => {
    const m = new Mesh(geo, mat);
    m.position.set(x * S, y * S, z * S);
    (parent ?? unit).add(m);
    return m;
  };
  /** Panel coordinates (x right from the left edge, y down from the top) to scene mm. */
  const px = (x: number) => x - MM.W / 2;
  const py = (y: number) => PANEL_TOP - y;

  const unit = new Group();
  scene.add(unit);

  // ---------- feet, chassis, lid, cheeks ----------
  const footGeo = box(81, MM.FOOT, 62, 3);
  for (const x of [60.5, 374]) for (const z of [Z_FRONT - 40, Z_REAR + 46]) mesh(footGeo, rubber, px(x), MM.FOOT / 2, z);
  const depth = MM.BODY_D - MM.PANEL_T;
  const zMid = (Z_FRONT - MM.PANEL_T + Z_REAR) / 2;
  mesh(box(MM.W - 4, 2, depth), zinc, 0, MM.FOOT + 1, zMid);

  const lid = new Group();
  unit.add(lid);
  const lidTop = mesh(box(MM.W, 1.4, depth - 1), paint, 0, PANEL_TOP - 0.7, zMid - 0.5, lid);
  const lidTex = tex(drawLid());
  const lidPrint = new Mesh(g(new PlaneGeometry(MM.W * S, (depth - 1) * S)), track(new MeshStandardMaterial({
    map: lidTex, roughness: 0.55, metalness: 0.3, transparent: true,
  })));
  lidPrint.rotation.x = -Math.PI / 2;
  lidPrint.position.set(0, (PANEL_TOP + 0.05) * S, (zMid - 0.5) * S);
  lid.add(lidPrint);
  void lidTop;
  for (const sx of [-1, 1]) mesh(box(1.4, MM.PANEL_H - 1.5, depth - 1), paint, sx * (MM.W / 2 - 0.7), MM.FOOT + (MM.PANEL_H - 1.5) / 2, zMid - 0.5, lid);
  const lidMats = [paint, lidPrint.material as MeshStandardMaterial];

  const cheeks = new Group();
  unit.add(cheeks);
  for (const sx of [-1, 1]) {
    const c = mesh(box(MM.CHEEK, MM.PANEL_H, MM.BODY_D, 3), woodMat, sx * (MM.W / 2 + MM.CHEEK / 2), MM.FOOT + MM.PANEL_H / 2, Z_FRONT - MM.BODY_D / 2, cheeks);
    c.userData.cheek = true;
  }

  // ---------- front panel ----------
  const front = new Group();
  unit.add(front);
  mesh(box(MM.W, MM.PANEL_H, MM.PANEL_T, 1.6), edgeMat, 0, MM.FOOT + MM.PANEL_H / 2, Z_FRONT - MM.PANEL_T / 2, front);
  const face = mesh(g(new PlaneGeometry((MM.W - 1.2) * S, (MM.PANEL_H - 1.2) * S)), panelMat, 0, MM.FOOT + MM.PANEL_H / 2, Z_FRONT + 0.05, front);
  void face;

  // display: VFD plane behind a glass sheet and a black bezel
  const d = FRONT.display;
  const flCanvas = document.createElement('canvas');
  flCanvas.width = 1024;
  flCanvas.height = 192;
  const flTex = tex(flCanvas);
  flTex.minFilter = LinearFilter;
  flTex.generateMipmaps = false;
  const flMat = track(new MeshBasicMaterial({ map: flTex, toneMapped: false }));
  const dcx = px(d.x + d.w / 2);
  const dcy = py(d.y + d.h / 2);
  mesh(g(new PlaneGeometry((d.w - 3) * S, (d.h - 3) * S)), flMat, dcx, dcy, Z_FRONT + 0.2, front);
  mesh(g(new PlaneGeometry(d.w * S, d.h * S)), glass, dcx, dcy, Z_FRONT + 0.9, front);
  for (const [w, h, x, y] of [
    [d.w + 2, 1.6, dcx, dcy + d.h / 2 + 0.3], [d.w + 2, 1.6, dcx, dcy - d.h / 2 - 0.3],
    [1.6, d.h + 2, dcx - d.w / 2 - 0.3, dcy], [1.6, d.h + 2, dcx + d.w / 2 + 0.3, dcy],
  ] as const) mesh(box(w, h, 2.4), plastic, x, y, Z_FRONT + 0.1, front);

  // STANDBY/ON and TAPE 2 MON buttons
  const labelMats: MeshBasicMaterial[] = [];
  const button = (r: { x: number; y: number; w: number; h: number }, depthMm: number, label?: string) => {
    const b = mesh(box(r.w, r.h, depthMm, 0.8), edgeMat, px(r.x + r.w / 2), py(r.y + r.h / 2), Z_FRONT + depthMm / 2, front);
    if (label) {
      const t = tex(drawLabel(label, r.w, r.h, '#ffffff', 2.1));
      const m = track(new MeshBasicMaterial({ map: t, transparent: true, color: look.print, toneMapped: false }));
      m.color.multiplyScalar(0.8);
      labelMats.push(m);
      mesh(g(new PlaneGeometry(r.w * S, r.h * S)), m, px(r.x + r.w / 2), py(r.y + r.h / 2), Z_FRONT + depthMm + 0.05, front);
    }
    return b;
  };
  button(FRONT.standby, 4, 'STANDBY/ON');
  button(FRONT.tape2, 3.4);

  // big knobs: knurled side (lathe) + concentrically brushed face
  const knob = (cx: number, cy: number, r: number, depthMm: number, mats: { side: Material; cap: Material }, parent: Object3D) => {
    const pts = [
      new Vector2(r * 0.96 * S, 0), new Vector2(r * S, 0.6 * S), new Vector2(r * S, (depthMm - 2.2) * S),
      new Vector2((r - 0.5) * S, (depthMm - 0.8) * S), new Vector2((r - 1.6) * S, depthMm * S), new Vector2((r - 1.7) * S, depthMm * S),
    ];
    const lathe = g(new LatheGeometry(pts, 96));
    lathe.rotateX(Math.PI / 2);
    const grp = new Group();
    grp.position.set(px(cx) * S, py(cy) * S, Z_FRONT * S);
    parent.add(grp);
    grp.add(new Mesh(lathe, mats.side));
    const cap = new Mesh(g(new CircleGeometry((r - 1.65) * S, 72)), mats.cap);
    cap.position.z = (depthMm - 0.25) * S;
    grp.add(cap);
    return grp;
  };
  knob(FRONT.selector.cx, FRONT.selector.cy, FRONT.selector.r, MM.KNOB, { side: knobSideMat, cap: knobCapMat }, front);
  const vol = knob(FRONT.volume.cx, FRONT.volume.cy, FRONT.volume.r, MM.KNOB, { side: knobSideMat, cap: knobCapMat }, front);
  const dot = new Mesh(g(new CircleGeometry(1.1 * S, 20)), white);
  dot.position.set(0, FRONT.volume.r * 0.66 * S, (MM.KNOB - 0.2) * S);
  vol.add(dot);
  const ring = new Mesh(g(new TorusGeometry(FRONT.selector.ring * S, 0.45 * S, 8, 96)), plastic);
  ring.position.set(px(FRONT.selector.cx) * S, py(FRONT.selector.cy) * S, (Z_FRONT + 0.2) * S);
  front.add(ring);

  // the hinged door (pivot on its bottom edge)
  const dr = FRONT.door;
  const doorPivot = new Group();
  doorPivot.position.set(px(dr.x + dr.w / 2) * S, py(dr.y + dr.h) * S, (Z_FRONT + 0.3) * S);
  front.add(doorPivot);
  const doorBody = mesh(box(dr.w, dr.h, 3, 0.8), edgeMat, 0, dr.h / 2, 1.5, doorPivot);
  void doorBody;
  mesh(g(new PlaneGeometry((dr.w - 0.6) * S, (dr.h - 0.6) * S)), doorMat, 0, dr.h / 2, 3.05, doorPivot);

  // lower controls (only drawn while the door is open)
  const lower = new Group();
  lower.visible = false;
  front.add(lower);
  const st = FRONT.strip;
  mesh(box(st.w, st.h, 1.6, 0.6), plastic, px(st.x + st.w / 2), py(st.y + st.h / 2), Z_FRONT + 0.8, lower);
  const btnGeo = box(12.2, 4.6, 2.6, 0.7);
  for (const b of FRONT.buttons) mesh(btnGeo, plasticGrey, px(b.cx), py(FRONT.buttonY), Z_FRONT + 2.4, lower);
  const smallKnob = (cx: number, r: number) => {
    const k = knob(cx, FRONT.rowY, r, 8, { side: plasticGrey, cap: plastic }, lower);
    const mark = new Mesh(box(0.7, r * 0.8, 0.3), white);
    mark.position.set(0, r * 0.45 * S, 8.05 * S);
    k.add(mark);
    return k;
  };
  for (const t of FRONT.toneKnobs) smallKnob(t.cx, FRONT.toneR);
  const rec = smallKnob(FRONT.recOut.cx, FRONT.recOut.r);
  const bar = new Mesh(box(2.6, FRONT.recOut.r * 2 - 1, 2.4, 0.6), plasticGrey);
  bar.position.z = 9 * S;
  rec.add(bar);
  // phones: chrome ring and dark hole
  const jack = (cx: number, r: number, ringMat: Material, holeR: number) => {
    const t = new Mesh(g(new TorusGeometry(r * S, 0.9 * S, 10, 40)), ringMat);
    t.position.set(px(cx) * S, py(FRONT.rowY) * S, (Z_FRONT + 0.9) * S);
    lower.add(t);
    const h = new Mesh(g(new CircleGeometry(holeR * S, 24)), plastic);
    h.position.set(px(cx) * S, py(FRONT.rowY) * S, (Z_FRONT + 0.3) * S);
    lower.add(h);
  };
  jack(FRONT.phones.cx, FRONT.phones.r, chrome, 2.2);
  for (const a of FRONT.aux) jack(a.cx, FRONT.auxR - 1, 'svideo' in a ? plasticGrey : gold, 'svideo' in a ? 3.8 : 1.6);
  mesh(box(FRONT.bassExt.w, FRONT.bassExt.h, 3, 0.5), plasticGrey, px(FRONT.bassExt.cx), py(FRONT.rowY), Z_FRONT + 1.5, lower);

  await yieldToMain();

  // ---------- inside ----------
  const inside = new Group();
  inside.visible = false;
  unit.add(inside);
  const floorY = MM.FOOT + 2;
  const pcbMats = new Map<string, MeshStandardMaterial>();
  const pickables: Object3D[] = [];
  const ix = (x: number) => x - MM.W / 2;
  const iz = (z: number) => Z_FRONT - z;
  for (const p of PARTS) {
    const w = p.x1 - p.x0;
    const h = p.y1 - p.y0;
    const dd = p.z1 - p.z0;
    const cx = ix((p.x0 + p.x1) / 2);
    const cy = floorY + (p.y0 + p.y1) / 2;
    const cz = iz((p.z0 + p.z1) / 2);
    const grp = new Group();
    grp.userData.spot = p.spot;
    inside.add(grp);
    pickables.push(grp);
    if (p.kind === 'pcb') {
      const m = track(new MeshStandardMaterial({ color: 0x2c5a42, roughness: 0.55, metalness: 0.05, emissive: 0x000000 }));
      pcbMats.set(p.spot, m);
      mesh(box(w, h, dd, 0.6), m, cx, cy, cz, grp);
    } else if (p.kind === 'heatsink') {
      const m = track(anod.clone());
      pcbMats.set(p.spot, m);
      const left = p.id === 'hs-l';
      // spine on the inner side, fins outwards, as drawn
      mesh(box(5, h, dd), m, ix(left ? p.x1 - 2.5 : p.x0 + 2.5), cy, cz, grp);
      const n = Math.floor(dd / 7.7);
      const fins = new InstancedMesh(box(w - 5, h - 6, 1.6), m, n);
      const o3 = new Object3D();
      for (let i = 0; i < n; i++) {
        o3.position.set(ix(left ? p.x0 + (w - 5) / 2 : p.x1 - (w - 5) / 2) * S, cy * S, iz(p.z0 + 4 + i * 7.7) * S);
        o3.updateMatrix();
        fins.setMatrixAt(i, o3.matrix);
      }
      grp.add(fins);
    } else if (p.kind === 'transformer') {
      const m = track(core.clone());
      pcbMats.set(p.spot, m);
      mesh(box(w, h, dd * 0.62, 1), m, cx, cy, cz, grp);
      mesh(box(w + 8, h * 0.8, dd * 0.4, 3), winding, cx, cy, cz, grp);
      mesh(box(w + 8.4, h * 0.3, dd * 0.405, 2), tape, cx, cy, cz, grp);
    } else {
      const m = track(plastic.clone());
      pcbMats.set(p.spot, m);
      mesh(box(w, h, dd, 2), m, cx, cy, cz, grp);
      const t = new Mesh(g(new TorusGeometry(24 * S, 1.2 * S, 8, 40)), zinc);
      t.rotation.x = Math.PI / 2;
      t.position.set(cx * S, (floorY + h + 0.6) * S, cz * S);
      grp.add(t);
      const hub = new Mesh(g(new CylinderGeometry(9 * S, 9 * S, 1.5 * S, 24)), zinc);
      hub.position.set(cx * S, (floorY + h + 0.4) * S, cz * S);
      grp.add(hub);
    }
  }
  // components on the flat boards: electrolytics and ICs, seeded so they never move
  {
    const r = rng(3);
    const caps: [number, number, number, number][] = [];
    const ics: [number, number, number][] = [];
    for (const p of PARTS.filter((q) => q.kind === 'pcb' && q.y1 - q.y0 < 8)) {
      const n = Math.round(((p.x1 - p.x0) * (p.z1 - p.z0)) / 1400);
      for (let i = 0; i < n; i++) {
        const x = p.x0 + 6 + r() * (p.x1 - p.x0 - 12);
        const z = p.z0 + 6 + r() * (p.z1 - p.z0 - 12);
        if (p.id === 'main1' && ((x > 118 && x < 182) || (x > 302 && x < 364))) continue; // under the heat sinks
        if (p.id === 'main1' && x > 176 && x < 240 && z > 146 && z < 280) continue; // under VIDEO (5)
        if (r() < 0.6) caps.push([x, z, p.y1, 3 + r() * 5]);
        else ics.push([x, z, p.y1]);
      }
    }
    const capI = new InstancedMesh(g(new CylinderGeometry(S, S, S, 14)), capMat, caps.length);
    const icI = new InstancedMesh(box(14, 3, 6), icMat, ics.length);
    const o3 = new Object3D();
    caps.forEach(([x, z, y, rad], i) => {
      const hgt = rad * 2.6;
      o3.position.set(ix(x) * S, (floorY + y + hgt / 2) * S, iz(z) * S);
      o3.scale.set(rad, hgt, rad);
      o3.updateMatrix();
      capI.setMatrixAt(i, o3.matrix);
    });
    o3.scale.set(1, 1, 1);
    ics.forEach(([x, z, y], i) => {
      o3.position.set(ix(x) * S, (floorY + y + 1.5) * S, iz(z) * S);
      o3.rotation.y = i % 2 ? Math.PI / 2 : 0;
      o3.updateMatrix();
      icI.setMatrixAt(i, o3.matrix);
    });
    inside.add(capI, icI);
  }

  await yieldToMain();

  // ---------- rear panel ----------
  const rear = new Group();
  unit.add(rear);
  mesh(box(MM.W, MM.PANEL_H, 1.6), plastic, 0, MM.FOOT + MM.PANEL_H / 2, Z_REAR + 0.8, rear);
  const rearTex = tex(drawRear());
  const rearFace = mesh(g(new PlaneGeometry(MM.W * S, MM.PANEL_H * S)), track(new MeshStandardMaterial({ map: rearTex, roughness: 0.6, metalness: 0.3 })),
    0, MM.FOOT + MM.PANEL_H / 2, Z_REAR - 0.05, rear);
  rearFace.rotation.y = Math.PI;
  const rearDetail = new Group();
  rearDetail.visible = false;
  rear.add(rearDetail);
  /** Rear drawing coordinates (u from the left seen from behind, v down) to scene mm. */
  const ru = (u: number) => MM.W / 2 - u;
  const rv = (v: number) => PANEL_TOP - v;
  const placeAll = (inst: InstancedMesh, pts: readonly (readonly [number, number])[], len: number, rotX = true) => {
    const o3 = new Object3D();
    pts.forEach(([u, v], i) => {
      o3.position.set(ru(u) * S, rv(v) * S, (Z_REAR - len / 2) * S);
      if (rotX) o3.rotation.x = Math.PI / 2;
      o3.updateMatrix();
      inst.setMatrixAt(i, o3.matrix);
    });
    rearDetail.add(inst);
  };
  placeAll(new InstancedMesh(g(new CylinderGeometry(4.1 * S, 4.1 * S, 9 * S, 20, 1, true)), gold, REAR.rca.length), REAR.rca, 9);
  placeAll(new InstancedMesh(g(new CylinderGeometry(1.6 * S, 1.6 * S, 9.2 * S, 10)), plastic, REAR.rca.length), REAR.rca, 9.2);
  placeAll(new InstancedMesh(g(new CylinderGeometry(4.6 * S, 4.6 * S, 6 * S, 20)), plastic, REAR.svideo.length), REAR.svideo, 6);
  placeAll(new InstancedMesh(box(8, 8, 6, 1), plastic, REAR.optical.length), REAR.optical, 6, false);
  {
    const posts = new InstancedMesh(g(new CylinderGeometry(5.2 * S, 5.6 * S, 20 * S, 24)), red, REAR.posts.length);
    const o3 = new Object3D();
    const black = new Color(0x161616);
    const redC = new Color(0xa8231c);
    REAR.posts.forEach(([u, v], i) => {
      o3.position.set(ru(u) * S, rv(v) * S, (Z_REAR - 10) * S);
      o3.rotation.x = Math.PI / 2;
      o3.updateMatrix();
      posts.setMatrixAt(i, o3.matrix);
      posts.setColorAt(i, v === 31.9 || v === 75.5 ? redC : black);
    });
    rearDetail.add(posts);
  }
  for (const out of REAR.outlets) {
    mesh(box(8.2, 16.4, 3, 1), white, ru(out.u), rv(REAR.outletV), Z_REAR - 1.5, rearDetail);
    for (const dv of [-4, 4]) mesh(box(4, 1.2, 0.4), plastic, ru(out.u), rv(REAR.outletV + dv), Z_REAR - 3.1, rearDetail);
  }
  mesh(g(new CylinderGeometry(6 * S, 6 * S, 4 * S, 24)), plasticGrey, ru(REAR.voltage[0]), rv(REAR.voltage[1]), Z_REAR - 2, rearDetail).rotation.x = Math.PI / 2;
  mesh(box(8, 4, 3, 0.8), plasticGrey, ru(396), rv(22), Z_REAR - 1.5, rearDetail);
  {
    // power cord: strain relief, then the lead drops to the floor and away
    const [cu, cv] = REAR.cord;
    const relief = mesh(g(new CylinderGeometry(6 * S, 7.5 * S, 18 * S, 20)), rubber, ru(cu), rv(cv), Z_REAR - 9, rearDetail);
    relief.rotation.x = Math.PI / 2;
    const curve = new CatmullRomCurve3([
      new Vector3(ru(cu) * S, rv(cv) * S, (Z_REAR - 17) * S),
      new Vector3(ru(cu) * S, (rv(cv) - 10) * S, (Z_REAR - 60) * S),
      new Vector3((ru(cu) + 10) * S, 40 * S, (Z_REAR - 110) * S),
      new Vector3((ru(cu) + 30) * S, 4 * S, (Z_REAR - 190) * S),
      new Vector3((ru(cu) + 50) * S, 4 * S, (Z_REAR - 300) * S),
    ]);
    rearDetail.add(new Mesh(g(new TubeGeometry(curve, 48, 3.4 * S, 10)), rubber));
  }

  // ---------- floor shadow ----------
  const shadowTex = tex(drawShadow(), false);
  const shadowMat = track(new MeshBasicMaterial({ color: 0x000000, alphaMap: shadowTex, transparent: true, opacity: 0.5, depthWrite: false }));
  const shadow = new Mesh(g(new PlaneGeometry(MM.W * 1.5 * S, MM.D * 1.5 * S)), shadowMat);
  shadow.rotation.x = -Math.PI / 2;
  shadow.position.y = 0.3 * S;
  scene.add(shadow);

  await yieldToMain();
  // first build: draw the two panel canvases in separate tasks
  swap(panelTex, drawPanel(currentFinish), panelMat);
  await yieldToMain();
  applyFinish({ skipPanel: true });
  await yieldToMain();

  // ---------- display content ----------
  let programs = o.programs.length ? o.programs : [['DSP-A1', '']] as [string, string][];
  let progIndex = 0;
  const fl: FLState = { line1: programs[0]![0], line2: programs[0]![1], input: 7, decoder: 'DIGITAL' };
  const paintFL = () => {
    drawFL(flCanvas, fl);
    flTex.needsUpdate = true;
  };
  paintFL();

  // ---------- state, camera and tweens ----------
  let view: View = o.view;
  const target = new Vector3(0, (MM.H / 2) * S, 0);
  const cam = { yaw: PRESETS[view].yaw, pitch: PRESETS[view].pitch, zoom: PRESETS[view].zoom, ty: PRESETS[view].ty };
  const user = { yaw: 0, pitch: 0 };
  const vel = { yaw: 0, pitch: 0 };
  const anim = { door: 0, lid: 0, width: o.finish === 'black' ? MM.W : MM.W + 2 * MM.CHEEK };
  let fitDist = 10;
  let width = 1;
  let height = 1;
  let active: string | null = null;
  let hover: string | null = null;

  const goal = () => ({
    door: view === 'door' ? 1 : 0,
    lid: view === 'inside' ? 1 : 0,
    width: currentFinish === 'black' ? MM.W : MM.W + 2 * MM.CHEEK,
  });

  /** Distance that fits the unit's box for the preset orientation and current aspect. */
  const fit = () => {
    const p = PRESETS[view];
    const w2 = (anim.width / 2) * S;
    const pts: Vector3[] = [];
    for (const x of [-w2, w2]) for (const y of [0, MM.H * S]) for (const z of [-(MM.D / 2) * S, (MM.D / 2) * S]) pts.push(new Vector3(x, y, z));
    const dir = new Vector3(Math.sin(p.yaw) * Math.cos(p.pitch), Math.sin(p.pitch), Math.cos(p.yaw) * Math.cos(p.pitch));
    const right = new Vector3(0, 1, 0).cross(dir).normalize();
    const up = dir.clone().cross(right).normalize();
    const tv = Math.tan(((camera.fov / 2) * Math.PI) / 180) * 0.96;
    const th = tv * camera.aspect;
    let dist = 0;
    for (const q of pts) {
      const v = q.clone().sub(target);
      const xc = v.dot(right);
      const yc = v.dot(up);
      const zc = v.dot(dir);
      dist = Math.max(dist, zc + Math.abs(xc) / th, zc + Math.abs(yc) / tv);
    }
    fitDist = dist;
  };

  const setSize = () => {
    const r = o.canvas.getBoundingClientRect();
    width = Math.max(1, r.width);
    height = Math.max(1, r.height);
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    fit();
  };

  const spots = HOTSPOTS.map((h) => {
    let pos: Vector3;
    let normal: Vector3;
    if (h.front) {
      pos = new Vector3(px(h.front[0]), py(h.front[1]), Z_FRONT + h.front[2]);
      normal = new Vector3(0, 0, 1);
    } else if (h.inside) {
      pos = new Vector3(ix(h.inside[0]), floorY + h.inside[2], iz(h.inside[1]));
      normal = new Vector3(0, 1, 0);
    } else {
      pos = new Vector3(ru(h.rear![0]), rv(h.rear![1]), Z_REAR - 4);
      normal = new Vector3(0, 0, -1);
    }
    return { h, pos: pos.multiplyScalar(S), normal };
  });
  const tmp = new Vector3();
  const projected: Projected[] = spots.map((s) => ({ id: s.h.id, x: 0, y: 0, shown: false }));
  const project = () => {
    spots.forEach((s, i) => {
      const p = projected[i]!;
      let shown = s.h.views.includes(view);
      if (shown && s.h.inside) shown = anim.lid > 0.85;
      if (shown && s.h.views.length === 1 && s.h.views[0] === 'door') shown = anim.door > 0.8;
      if (shown && s.h.id === 'door') shown = anim.door < 0.1;
      if (shown) shown = tmp.copy(camera.position).sub(s.pos).dot(s.normal) > 0;
      tmp.copy(s.pos).project(camera);
      p.x = (tmp.x * 0.5 + 0.5) * width;
      p.y = (-tmp.y * 0.5 + 0.5) * height;
      p.shown = shown && tmp.z < 1;
    });
    o.onProject(projected);
  };

  // ---------- loop ----------
  let raf = 0;
  let last = 0;
  let lastRender = 0;
  let visible = true;
  let disposed = false;
  let dragging = false;
  let lastInput = performance.now();
  /** The sway fades out after this long without input, so an idle tab stops drawing. */
  const SWAY_FOR = 45000;
  const reduced = o.reducedMotion;

  const running = () => visible && !document.hidden && !disposed;
  const kick = () => {
    if (!raf && running()) raf = requestAnimationFrame(frame);
  };

  const approach = (cur: number, to: number, dt: number, k = 7) => (reduced ? to : cur + (to - cur) * (1 - Math.exp(-dt * k)));

  function frame(t: number) {
    raf = 0;
    const dt = Math.min(0.05, last ? (t - last) / 1000 : 0.016);
    last = t;
    let moving = false;

    const p = PRESETS[view];
    const gl = goal();
    for (const k of ['door', 'lid', 'width'] as const) {
      const before = anim[k];
      anim[k] = approach(anim[k], gl[k], dt, k === 'width' ? 5 : 6);
      if (Math.abs(anim[k] - gl[k]) < (k === 'width' ? 0.05 : 0.002)) anim[k] = gl[k];
      if (anim[k] !== before) moving = true;
      if (k === 'width' && anim[k] !== before) fit();
    }
    for (const k of ['yaw', 'pitch', 'zoom', 'ty'] as const) {
      const before = cam[k];
      cam[k] = approach(cam[k], p[k], dt, 5);
      if (Math.abs(cam[k] - p[k]) < 0.0005) cam[k] = p[k];
      if (cam[k] !== before) moving = true;
    }
    if (!dragging && (Math.abs(vel.yaw) > 0.0001 || Math.abs(vel.pitch) > 0.0001)) {
      user.yaw += vel.yaw;
      user.pitch += vel.pitch;
      vel.yaw *= Math.pow(0.0015, dt);
      vel.pitch *= Math.pow(0.0015, dt);
      clampUser();
      moving = true;
    }

    // gentle idle sway: never a spin, pauses while the user is interacting, stops after a while
    let swayYaw = 0;
    let swayPitch = 0;
    let swaying = false;
    if (!reduced && view !== 'inside') {
      const idle = t - lastInput;
      const amp = Math.min(1, Math.max(0, (idle - 2500) / 2000)) * Math.min(1, Math.max(0, (SWAY_FOR - idle) / 4000));
      if (amp > 0) {
        const s = t / 1000;
        swayYaw = Math.sin(s * 0.42) * 0.07 * amp;
        swayPitch = Math.sin(s * 0.31 + 1) * 0.018 * amp;
        swaying = true;
      }
    }

    // animate the door, lid and finish width
    doorPivot.rotation.x = anim.door * 1.72;
    lower.visible = anim.door > 0.02;
    lid.position.y = anim.lid * 2.6;
    lid.position.z = -anim.lid * 0.6;
    const lidOpacity = 1 - Math.min(1, Math.max(0, (anim.lid - 0.35) / 0.5));
    lid.visible = lidOpacity > 0.01;
    for (const m of lidMats) {
      m.opacity = lidOpacity;
      m.transparent = lidOpacity < 1;
      m.depthWrite = lidOpacity > 0.99;
    }
    inside.visible = anim.lid > 0.01;
    const yawNow = cam.yaw + user.yaw + swayYaw;
    rearDetail.visible = Math.cos(yawNow) < 0.35;
    cheeks.scale.set(1, 1, 1);
    cheeks.visible = anim.width > MM.W + 0.5;
    cheeks.children.forEach((c, i) => {
      c.position.x = (i === 0 ? -1 : 1) * ((anim.width / 2 - MM.CHEEK / 2) * S);
    });

    // camera
    const pitch = Math.min(PITCH_MAX, Math.max(PITCH_MIN, cam.pitch + user.pitch + swayPitch));
    const dist = fitDist * cam.zoom;
    const tgt = target.clone();
    tgt.y += cam.ty;
    camera.position.set(
      tgt.x + Math.sin(yawNow) * Math.cos(pitch) * dist,
      tgt.y + Math.sin(pitch) * dist,
      tgt.z + Math.cos(yawNow) * Math.cos(pitch) * dist,
    );
    camera.lookAt(tgt);

    // sway runs at 30 fps to save power; real motion renders every frame
    const due = moving || dragging || t - lastRender > 32 || !swaying;
    if (due) {
      renderer.render(scene, camera);
      lastRender = t;
      project();
    }
    if (moving || dragging || swaying) kick();
  }

  const clampUser = () => {
    user.yaw = Math.max(-YAW_RANGE, Math.min(YAW_RANGE, user.yaw));
    const base = PRESETS[view].pitch;
    user.pitch = Math.max(PITCH_MIN - base, Math.min(PITCH_MAX - base, user.pitch));
  };

  // ---------- input ----------
  const canvas = o.canvas;
  const ray = new Raycaster();
  const ndc = new Vector2();
  let downX = 0;
  let downY = 0;
  let moved = 0;
  let pointerId = -1;
  let lastX = 0;
  let lastY = 0;
  let hoverQueued = false;
  let hoverEvent: PointerEvent | null = null;

  const pick = (e: PointerEvent): string | null => {
    if (view !== 'inside' || anim.lid < 0.85) return null;
    const r = canvas.getBoundingClientRect();
    ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObjects(pickables, true)[0];
    let ob: Object3D | null = hit?.object ?? null;
    while (ob && !ob.userData.spot) ob = ob.parent;
    return (ob?.userData.spot as string | undefined) ?? null;
  };

  const onDown = (e: PointerEvent) => {
    if (e.button !== 0) return;
    pointerId = e.pointerId;
    dragging = true;
    downX = lastX = e.clientX;
    downY = lastY = e.clientY;
    moved = 0;
    vel.yaw = vel.pitch = 0;
    lastInput = performance.now();
    canvas.setPointerCapture(e.pointerId);
    kick();
  };
  const onMove = (e: PointerEvent) => {
    if (dragging && e.pointerId === pointerId) {
      const dx = e.clientX - lastX;
      const dy = e.clientY - lastY;
      lastX = e.clientX;
      lastY = e.clientY;
      moved = Math.max(moved, Math.hypot(e.clientX - downX, e.clientY - downY));
      vel.yaw = -dx * 0.0065;
      vel.pitch = e.pointerType === 'touch' ? 0 : dy * 0.0045;
      user.yaw += vel.yaw;
      user.pitch += vel.pitch;
      clampUser();
      lastInput = performance.now();
      kick();
      return;
    }
    if (e.pointerType !== 'mouse' || view !== 'inside') return;
    hoverEvent = e;
    if (hoverQueued) return;
    hoverQueued = true;
    requestAnimationFrame(() => {
      hoverQueued = false;
      if (!hoverEvent) return;
      const id = pick(hoverEvent);
      if (id !== hover) {
        hover = id;
        canvas.style.cursor = id ? 'pointer' : '';
        highlight();
        o.onHover(id);
        kick();
      }
    });
  };
  const onUp = (e: PointerEvent) => {
    if (e.pointerId !== pointerId) return;
    dragging = false;
    pointerId = -1;
    if (moved < 6) {
      vel.yaw = vel.pitch = 0;
      const id = pick(e);
      if (id) o.onPick(id);
    }
    lastInput = performance.now();
    kick();
  };
  const onCancel = () => {
    dragging = false;
    pointerId = -1;
    kick();
  };
  const onLeave = () => {
    if (hover) {
      hover = null;
      canvas.style.cursor = '';
      highlight();
      o.onHover(null);
      kick();
    }
  };
  canvas.addEventListener('pointerdown', onDown);
  canvas.addEventListener('pointermove', onMove);
  canvas.addEventListener('pointerup', onUp);
  canvas.addEventListener('pointercancel', onCancel);
  canvas.addEventListener('pointerleave', onLeave);

  const highlight = () => {
    for (const [spot, m] of pcbMats) {
      const on = spot === hover || spot === active;
      m.emissive.set(on ? 0x1c6f80 : 0x000000);
      m.emissiveIntensity = on ? 0.9 : 0;
    }
  };

  // ---------- visibility, theme, resize ----------
  const io = new IntersectionObserver((entries) => {
    visible = entries.some((en) => en.isIntersecting);
    if (visible) kick();
  });
  io.observe(canvas);
  const onVis = () => kick();
  document.addEventListener('visibilitychange', onVis);
  const ro = new ResizeObserver(() => {
    setSize();
    kick();
  });
  ro.observe(canvas);
  const applyTheme = () => {
    const light = document.documentElement.dataset.theme === 'light';
    shadowMat.opacity = light ? 0.34 : 0.62;
    renderer.toneMappingExposure = light ? 1.0 : 1.08;
    kick();
  };
  const mo = new MutationObserver(applyTheme);
  mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'data-hc'] });
  applyTheme();
  const onLost = (e: Event) => {
    e.preventDefault();
    o.onLost();
  };
  canvas.addEventListener('webglcontextlost', onLost);

  // slowly cycle the sound program on the display
  const flTimer = reduced ? 0 : window.setInterval(() => {
    if (!running() || programs.length < 2) return;
    progIndex = (progIndex + 1) % programs.length;
    const [a, b] = programs[progIndex]!;
    fl.line1 = a;
    fl.line2 = b;
    fl.decoder = /DGTL|DOLBY|DTS/.test(a + b) ? 'DIGITAL' : progIndex % 3 === 0 ? 'PRO LOGIC' : 'DSP';
    paintFL();
    if (!raf) {
      renderer.render(scene, camera);
      project();
    }
  }, 3600);

  setSize();
  // compile shaders off the main thread where the browser supports it, upload big textures, then draw
  // hidden groups are made visible for the compile so opening them later does not stall
  const hidden = [inside, lower, rearDetail, cheeks].filter((x) => !x.visible);
  hidden.forEach((x) => (x.visible = true));
  for (const part of [front, inside, rear, lid, cheeks]) {
    await renderer.compileAsync(part, camera, scene);
    await yieldToMain();
  }
  await renderer.compileAsync(scene, camera);
  hidden.forEach((x) => (x.visible = false));
  for (const t of [panelTex.color, panelTex.orm, doorTex.color, doorTex.orm, rearTex, lidTex, flTex]) {
    renderer.initTexture(t);
    await yieldToMain();
  }
  kick();

  return {
    setView(v) {
      if (v === view) return;
      view = v;
      user.yaw = 0;
      user.pitch = 0;
      vel.yaw = vel.pitch = 0;
      lastInput = performance.now();
      fit();
      kick();
    },
    setFinish(f) {
      if (f === currentFinish) return;
      currentFinish = f;
      look = LOOKS[f];
      applyFinish();
      kick();
    },
    setActive(id) {
      active = id;
      highlight();
      kick();
    },
    nudge(yaw, pitch) {
      user.yaw += yaw;
      user.pitch += pitch;
      clampUser();
      lastInput = performance.now();
      kick();
    },
    setPrograms(list) {
      if (!list.length) return;
      programs = list;
    },
    dispose() {
      disposed = true;
      cancelAnimationFrame(raf);
      if (flTimer) clearInterval(flTimer);
      io.disconnect();
      ro.disconnect();
      mo.disconnect();
      document.removeEventListener('visibilitychange', onVis);
      canvas.removeEventListener('pointerdown', onDown);
      canvas.removeEventListener('pointermove', onMove);
      canvas.removeEventListener('pointerup', onUp);
      canvas.removeEventListener('pointercancel', onCancel);
      canvas.removeEventListener('pointerleave', onLeave);
      canvas.removeEventListener('webglcontextlost', onLost);
      scene.traverse((ob) => {
        if (ob instanceof InstancedMesh) ob.dispose();
      });
      for (const geo of geos) geo.dispose();
      for (const t of [panelTex.color, panelTex.orm, doorTex.color, doorTex.orm]) t.dispose();
      for (const x of disposables) x.dispose();
      for (const m of pcbMats.values()) m.dispose();
      renderer.dispose();
      renderer.forceContextLoss();
    },
  };
}
