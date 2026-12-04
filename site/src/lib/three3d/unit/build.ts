/*
 * The reusable DSP-A1 model. `buildUnit(stage, options)` builds the whole amplifier procedurally (no model
 * files) and returns handles: named assemblies to animate or explode, setters for finish, door, lid, market and
 * display, coordinate helpers that turn manual measurements into world positions, and highlight boxes.
 *
 * Everything inside `root` is in millimetres; `root` is scaled by 0.01, so 1 scene unit = 100 mm.
 * Axes: x to the right seen from the front, y up from the floor, z towards the viewer (front face at Z_FRONT).
 * Measurements and their scan sources are in measurements.ts.
 */
import {
  BoxGeometry,
  CanvasTexture,
  CatmullRomCurve3,
  CircleGeometry,
  Color,
  CylinderGeometry,
  EdgesGeometry,
  ExtrudeGeometry,
  Group,
  LineBasicMaterial,
  LineSegments,
  LinearFilter,
  Mesh,
  MeshBasicMaterial,
  MeshPhysicalMaterial,
  MeshStandardMaterial,
  Path,
  PlaneGeometry,
  RepeatWrapping,
  RingGeometry,
  Shape,
  SRGBColorSpace,
  TubeGeometry,
  Vector2,
  Vector3,
  type BufferGeometry,
  type Material,
  type Object3D,
  type Texture,
} from 'three';
import { Batcher, bevelKey, cylZ, latheZ, phillips, rbox, roundedRect, xf } from '../geometry.ts';
import { slicer, yieldToMain, type Stage } from '../stage.ts';
import { drawKnurl, drawRadialAniso, drawWood, rng } from '../textures.ts';
import {
  DIM, FAN, FINS, FRONT, INSIDE, MAIN1_DETAIL, PANEL_TOP, REAR_PX, REAR_RCA_PX, XFMR, Z_FRONT, Z_REAR, finishWidth, rearPx,
  type Finish, type InsidePart, type RearMarket,
} from './measurements.ts';
import {
  LOOKS, drawDoor, drawFL, drawFrontColor, drawKeyStrip, drawLaminations, drawLid, drawPcb, drawRear, drawRearSliced, drawSilk, drawSubPanel,
  frontOrm, warmFonts, type FLState,
} from './textures.ts';

/** 1 mm in scene units. */
export const MM_SCALE = 0.01;

export interface UnitOptions {
  finish?: Finish;
  /** Rear panel version (mains area, outlets, labels). Default 'RT', the only complete drawing. */
  market?: RearMarket;
  /** 0 closed .. 1 fully open. */
  door?: number;
  /** 0 on .. 1 lifted off and faded. */
  lid?: number;
  /**
   * Build the boards inside: true (default), false (never: views that never open the lid) or 'lazy' (on the
   * first `ensureInside()`, e.g. when the lid first comes off; `parts` and `pickables` fill in then).
   */
  inside?: boolean | 'lazy';
  display?: Partial<FLState>;
}

export type AssemblyId = 'chassis' | 'lid' | 'cheeks' | 'front' | 'door' | 'lower' | 'rear' | 'mains' | 'inside' | 'feet' | 'frames';

export interface UnitHandles {
  /** Add this to the scene. Scaled to scene units; children are in mm. */
  root: Group;
  /** Named sub-assemblies (Groups in mm). Move or hide them freely: e.g. explode the lid along +y. */
  assemblies: Record<AssemblyId, Group>;
  /** Inside parts by id (measurements.ts INSIDE: main1, hs-l, hs-r, xfmr, fan, video6, ...). */
  parts: Record<string, Group>;
  /** Shared materials, for add-ons that want to match (e.g. `materials.screw` for extra screws). */
  materials: UnitMaterials;
  readonly state: { finish: Finish; market: RearMarket; door: number; lid: number };
  setFinish(f: Finish): void;
  setDoor(t: number): void;
  setLid(t: number): void;
  setMarket(m: RearMarket): void;
  setDisplay(s: Partial<FLState>): void;
  /** Cyan boxes round the given inside parts (ids from INSIDE), or none. */
  highlight(ids: string[] | null): void;
  /** Outline rectangles on the rear panel (rear mm, centre u/v, size w/h), or none. */
  markRear(marks: RearMark[] | null): void;
  /** Panel mm (x from the left edge, y down from the top) plus dz proud of the face, to world. */
  front(x: number, y: number, dz?: number): Vector3;
  /** Rear mm (u from the left seen from behind, v down from the top) plus dz proud of the panel, to world. */
  rear(u: number, v: number, dz?: number): Vector3;
  /** Inside mm (x from the left seen from the front, z back from the front face, h above the chassis floor), to world. */
  inside(x: number, z: number, h?: number): Vector3;
  /** Corners of the outer box for framing (current width). */
  corners(): Vector3[];
  /** Groups to raycast for inside parts (userData.part = id). */
  pickables: Object3D[];
  /** Textures worth uploading before the first frame. */
  textures(): Texture[];
  /** Add a Phillips screw (extension point): mm position in `parent`'s space, facing `normal`. */
  addScrew(parent: Group, pos: Vector3, normal: Vector3, r?: number): Group;
  /**
   * Builds the inside (boards, heat sinks, transformer, fan, frames) if it is not built yet, in small tasks.
   * Resolves at once when it is (the default) or when the unit was built with `inside: false`.
   */
  ensureInside(): Promise<void>;
}

export interface RearMark {
  u: number;
  v: number;
  w: number;
  h: number;
  tone: 'danger' | 'accent' | 'signal';
}

export interface UnitMaterials {
  face: MeshPhysicalMaterial;
  door: MeshPhysicalMaterial;
  edge: MeshPhysicalMaterial;
  knobSide: MeshPhysicalMaterial;
  knobCap: MeshPhysicalMaterial;
  wood: MeshPhysicalMaterial;
  paint: MeshStandardMaterial;
  lidPrint: MeshStandardMaterial;
  rearPrint: MeshStandardMaterial;
  steel: MeshStandardMaterial;
  screw: MeshStandardMaterial;
  screwCross: MeshStandardMaterial;
  plastic: MeshStandardMaterial;
  gloss: MeshStandardMaterial;
  satin: MeshStandardMaterial;
  rubber: MeshStandardMaterial;
  hole: MeshStandardMaterial;
  gold: MeshStandardMaterial;
  nickel: MeshStandardMaterial;
  chrome: MeshStandardMaterial;
  pcb: MeshStandardMaterial;
  heatsink: MeshStandardMaterial;
}

const PI = Math.PI;
const W = DIM.W;
const FLOOR = DIM.FOOT + 1.6;
/** Panel coordinates to local mm. */
const fx = (x: number) => x - W / 2;
const fy = (y: number) => PANEL_TOP - y;
/** Rear coordinates to local mm (u runs right to left seen from the front). */
const rx = (u: number) => W / 2 - u;
const ry = (v: number) => PANEL_TOP - v;
/** Inside coordinates to local mm. */
const ix = (x: number) => x - W / 2;
const iz = (z: number) => Z_FRONT - z;

export async function buildUnit(stage: Stage, o: UnitOptions = {}): Promise<UnitHandles> {
  const tick = slicer();
  const state = { finish: o.finish ?? 'gold', market: o.market ?? 'RT', door: o.door ?? 0, lid: o.lid ?? 0 };
  const root = new Group();
  root.name = 'dsp-a1';
  root.scale.setScalar(MM_SCALE);
  const A = {} as Record<AssemblyId, Group>;
  for (const id of ['chassis', 'lid', 'cheeks', 'front', 'door', 'lower', 'rear', 'mains', 'inside', 'feet', 'frames'] as AssemblyId[]) {
    A[id] = new Group();
    A[id].name = id;
  }
  root.add(A.chassis, A.lid, A.cheeks, A.front, A.rear, A.inside, A.feet, A.frames);
  A.rear.add(A.mains);

  // fonts first: the first canvas text in a face is slow, and must not land inside a bigger drawing task
  await warmFonts(tick);

  // ---------- materials ----------
  const tex = (c: HTMLCanvasElement, srgb = true) => stage.texture(c, { srgb });
  const knurl = tex(drawKnurl(), false);
  knurl.wrapS = RepeatWrapping;
  const knurlFine = tex(drawKnurl(48, 0.5), false);
  knurlFine.wrapS = RepeatWrapping;
  const radial = tex(drawRadialAniso(), false);
  await tick();
  const pcbTex = tex(drawPcb());
  pcbTex.wrapS = pcbTex.wrapT = RepeatWrapping;
  pcbTex.repeat.set(1 / 120, 1 / 120);
  const lamTex = tex(drawLaminations());
  const woodTex = tex(drawWood());
  await tick();
  const std = (color: number, roughness: number, metalness = 0, extra: Partial<MeshStandardMaterial> = {}) =>
    Object.assign(new MeshStandardMaterial({ color, roughness, metalness }), extra);
  const M: UnitMaterials = {
    face: new MeshPhysicalMaterial({ metalness: 1, roughness: 1, anisotropy: 0.7, envMapIntensity: 1.1 }),
    door: new MeshPhysicalMaterial({ metalness: 1, roughness: 1, anisotropy: 0.7, envMapIntensity: 1.1 }),
    edge: new MeshPhysicalMaterial({ metalness: 1, roughness: 0.4 }),
    knobSide: new MeshPhysicalMaterial({ metalness: 1, roughness: 0.34, normalMap: knurl, normalScale: new Vector2(0.9, 0.9) }),
    knobCap: new MeshPhysicalMaterial({ metalness: 1, roughness: 0.26, anisotropy: 1, anisotropyMap: radial }),
    wood: new MeshPhysicalMaterial({ map: woodTex, metalness: 0, roughness: 0.42, clearcoat: 0.7, clearcoatRoughness: 0.22, envMapIntensity: 0.8 }),
    paint: std(0x1a1b1e, 0.62, 0.2),
    lidPrint: std(0xffffff, 0.68, 0.15),
    rearPrint: std(0xffffff, 0.6, 0.35),
    steel: std(0x8b8f94, 0.42, 0.85),
    screw: std(0xb9bcbf, 0.32, 1),
    screwCross: std(0x1a1a1a, 0.6, 0.4),
    plastic: std(0x111112, 0.45),
    gloss: std(0x09090a, 0.22),
    satin: std(0x26272a, 0.5),
    rubber: std(0x0b0b0b, 0.85),
    hole: std(0x020202, 0.95),
    gold: std(0xd6b064, 0.24, 1),
    nickel: std(0xc3c6c8, 0.3, 1),
    chrome: std(0xdadde1, 0.16, 1),
    pcb: std(0xffffff, 0.62, 0.05, { map: pcbTex }),
    heatsink: std(0x2a2b2e, 0.52, 0.55),
  };
  const knobPlastic = new MeshStandardMaterial({ color: 0x2e2f32, roughness: 0.45, normalMap: knurlFine, normalScale: new Vector2(0.6, 0.6) });
  const red = std(0xa3221b, 0.32, 0.05);
  const black = std(0x151516, 0.32, 0.05);
  const white = std(0xe8e7e1, 0.42);
  const yellow = std(0xd8b11c, 0.4);
  const orange = std(0xd2641c, 0.4);
  const keyGrey = std(0x3a3b3e, 0.48);
  const tape = std(0xd5bf72, 0.72);
  const coreMat = std(0xffffff, 0.48, 0.7, { map: lamTex });
  const capBlack = std(0x18191b, 0.42, 0.1);
  const capBlue = std(0x24375f, 0.42, 0.1);
  const resistor = std(0xc8b089, 0.6);
  const icMat = std(0x121212, 0.5, 0.1);
  const relayMat = std(0x1d3f80, 0.45);
  const header = std(0xe6e3d6, 0.55);
  const wireMats = [std(0xa8231c, 0.5), std(0x111111, 0.5), std(0xdedede, 0.5), std(0x2a5ab0, 0.5)];
  M.lidPrint.transparent = true;
  M.paint.transparent = true;
  const glass = new MeshPhysicalMaterial({ color: 0x0b1416, roughness: 0.03, metalness: 0, transparent: true, opacity: 0.16, envMapIntensity: 2.2, depthWrite: false });

  const flCanvas = document.createElement('canvas');
  flCanvas.width = 1024;
  flCanvas.height = 192;
  const flTex = tex(flCanvas);
  flTex.minFilter = LinearFilter;
  flTex.generateMipmaps = false;
  const flMat = new MeshBasicMaterial({ map: flTex, toneMapped: false });
  await tick();
  const fl: FLState = { line1: 'MOVIE THEATER 1', line2: 'DGTL Spectacle', input: 7, decoder: 'DIGITAL', ...o.display };
  drawFL(flCanvas, fl);

  const owned: BufferGeometry[] = [];
  const printMats: MeshBasicMaterial[] = [];
  const extraMats: Material[] = [];
  const own = <T extends BufferGeometry>(g: T) => (owned.push(g), g);
  const mesh = (geo: BufferGeometry, mat: Material, parent: Object3D, x = 0, y = 0, z = 0) => {
    const m = new Mesh(geo, mat);
    m.position.set(x, y, z);
    parent.add(m);
    return m;
  };
  const screwGeo = phillips(2.6);
  const screwSmall = phillips(1.8);
  await tick();

  // ---------- shell: chassis floor, lid, cheeks, feet ----------
  const innerD = DIM.BODY_D - DIM.PANEL_T;
  const zMid = (Z_FRONT - DIM.PANEL_T + Z_REAR) / 2;
  {
    const b = new Batcher();
    b.add(b.own(rbox(W - 2, 1.4, innerD, 0.5)), M.steel, { y: DIM.FOOT + 0.7, z: zMid });
    await b.buildSliced(A.chassis, 'floor', tick);
    const f = new Batcher();
    for (const ft of FRONT.feet) {
      const cx = fx(ft.x + ft.w / 2);
      for (const z of [Z_FRONT - FRONT.footInset.front - FRONT.footDepth / 2, Z_REAR + FRONT.footInset.rear + FRONT.footDepth / 2]) {
        f.add(f.own(rbox(ft.w, 3.2, FRONT.footDepth, 1.2)), M.plastic, { x: cx, y: DIM.FOOT - 1.6, z });
        f.add(f.own(rbox(ft.w - 3.5, 14.5, FRONT.footDepth - 3.5, 2.2)), M.plastic, { x: cx, y: 3 + 7.25, z });
        f.add(f.own(rbox(ft.w - 9, 3.2, FRONT.footDepth - 9, 1.4)), M.rubber, { x: cx, y: 1.6, z });
      }
    }
    await f.buildSliced(A.feet, 'feet', tick);
  }
  {
    // lid: a U-shaped steel cover from the back of the front panel to the rear panel, vents over the sinks
    const lidD = innerD - 0.6;
    const lb = new Batcher();
    lb.add(lb.own(rbox(W + 0.4, 1.2, lidD, 0.5)), M.paint, { y: PANEL_TOP - 0.6, z: zMid - 0.3 });
    for (const s of [-1, 1]) lb.add(lb.own(rbox(1.2, DIM.PANEL_H - 2, lidD, 0.5)), M.paint, { x: s * (W / 2 - 0.4), y: DIM.FOOT + (DIM.PANEL_H - 2) / 2 + 1, z: zMid - 0.3 });
    // rear flange over the top of the rear panel
    lb.add(lb.own(rbox(W + 0.4, 8, 1.2, 0.4)), M.paint, { y: PANEL_TOP - 4, z: Z_REAR - 0.6 });
    await lb.buildSliced(A.lid, 'cover', tick);
    const print = mesh(own(new PlaneGeometry(W, lidD)), M.lidPrint, A.lid, 0, PANEL_TOP + 0.2, zMid - 0.3);
    print.rotation.x = -PI / 2;
    Object.assign(M.lidPrint, { polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4 });
    M.lidPrint.map = tex(drawLid(lidD));
    // side screws (Black shows them; the side panels cover them on Titanium and Gold)
    for (const s of [-1, 1]) for (const z of [Z_FRONT - 60, zMid, Z_REAR + 30]) {
      addScrewTo(A.lid, new Vector3(s * (W / 2 + 0.3), DIM.FOOT + 14, z), new Vector3(s, 0, 0), 2.4);
    }
  }
  {
    const cb = new Batcher();
    for (const s of [-1, 1]) {
      cb.add(cb.own(rbox(DIM.CHEEK, DIM.PANEL_H + 0.5, DIM.BODY_D, 3, 3)), M.wood, { x: s * (W / 2 + DIM.CHEEK / 2), y: DIM.FOOT + (DIM.PANEL_H + 0.5) / 2, z: Z_FRONT - DIM.BODY_D / 2 });
    }
    await cb.buildSliced(A.cheeks, 'side-panels', tick);
  }
  await tick();

  // ---------- front panel ----------
  const frontTex = { color: new CanvasTexture(document.createElement('canvas')), orm: new CanvasTexture(document.createElement('canvas')) };
  const doorTex = { color: new CanvasTexture(document.createElement('canvas')), orm: new CanvasTexture(document.createElement('canvas')) };
  const swap = (slot: { color: Texture; orm: Texture }, c: { color: HTMLCanvasElement; orm: HTMLCanvasElement }, mat: MeshPhysicalMaterial) => {
    slot.color.dispose();
    slot.orm.dispose();
    slot.color = new CanvasTexture(c.color);
    slot.color.colorSpace = SRGBColorSpace;
    slot.color.anisotropy = maxAniso;
    slot.orm = new CanvasTexture(c.orm);
    slot.orm.anisotropy = maxAniso;
    mat.map = slot.color;
    mat.roughnessMap = slot.orm;
    mat.metalnessMap = slot.orm;
    mat.needsUpdate = true;
  };
  stage.track({ dispose: () => [frontTex.color, frontTex.orm, doorTex.color, doorTex.orm].forEach((t) => t.dispose()) });
  const maxAniso = Math.min(16, stage.renderer.capabilities.getMaxAnisotropy() || 1);
  // The legends are thin print on a brushed face that is seen small (the home hero): sample the colour map
  // half a mip sharper than usual so the silk-screen stays crisp instead of melting into the brushing.
  M.face.onBeforeCompile = (sh) => {
    sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', MAP_SHARP);
  };
  M.face.customProgramCacheKey = () => 'face-sharp';

  const FT = 5.5; // face skin depth
  const BEV = 0.6;
  {
    // the panel body behind the face (dark, shows in the grooves)
    mesh(own(rbox(W - 0.6, DIM.PANEL_H - 0.6, DIM.PANEL_T - FT, 1)), M.plastic, A.front, 0, DIM.FOOT + DIM.PANEL_H / 2, Z_FRONT - FT - (DIM.PANEL_T - FT) / 2);
    // three bands of the face, separated by the two engraved steps; holes for the display and the door
    const [g1, g2] = FRONT.grooves;
    const d = FRONT.display;
    const dr = FRONT.door;
    const hole = (x: number, y: number, w: number, h: number, r: number) => {
      const p = new Path();
      const e = BEV;
      const s = roundedRect(w + 2 * e, h + 2 * e, r + e);
      s.getPoints(4).forEach((pt, i) => (i ? p.lineTo(pt.x + fx(x + w / 2), pt.y + fy(y + h / 2)) : p.moveTo(pt.x + fx(x + w / 2), pt.y + fy(y + h / 2))));
      return p;
    };
    const band = (y0: number, y1: number, holes: Path[]) => {
      const e = BEV;
      const top = fy(y0) - e;
      const bot = fy(y1) + e;
      const s = new Shape();
      s.moveTo(-W / 2 + e, bot);
      s.lineTo(W / 2 - e, bot);
      s.lineTo(W / 2 - e, top);
      s.lineTo(-W / 2 + e, top);
      s.closePath();
      s.holes = holes;
      const g = new ExtrudeGeometry(s, { depth: FT - 2 * e, bevelEnabled: true, bevelThickness: e, bevelSize: e, bevelSegments: 2, curveSegments: 6 });
      g.translate(0, 0, Z_FRONT - FT + e);
      panelUV(g);
      return g;
    };
    const fb = new Batcher();
    fb.add(fb.own(band(0, g1 - 0.45, [])), M.face);
    fb.add(fb.own(band(g1 + 0.45, g2 - 0.45, [hole(d.x, d.y, d.w, d.h, 1.6)])), M.face);
    fb.add(fb.own(band(g2 + 0.45, DIM.PANEL_H, [hole(dr.x, dr.y, dr.w, dr.h, 1.2)])), M.face);
    // display: bezel frame, smoked glass, VFD plane
    const dcx = fx(d.x + d.w / 2);
    const dcy = fy(d.y + d.h / 2);
    const bez = new Shape();
    const outer = roundedRect(d.w, d.h, 1.6);
    bez.setFromPoints(outer.getPoints(4));
    const inner = roundedRect(d.w - 4.4, d.h - 4.4, 0.8);
    bez.holes = [new Path(inner.getPoints(4).reverse())];
    const bezel = new ExtrudeGeometry(bez, { depth: 4, bevelEnabled: false });
    bezel.translate(dcx, dcy, Z_FRONT - 4.8);
    fb.add(fb.own(bezel), M.gloss);
    // STANDBY/ON and TAPE 2 MON: a recessed bezel round a bevelled key
    for (const k of [FRONT.standby, FRONT.tape2]) {
      const fr = new Shape();
      fr.setFromPoints(roundedRect(k.w, k.h, 1).getPoints(4));
      fr.holes = [new Path(roundedRect(k.w - 1.8, k.h - 1.8, 0.6).getPoints(4).reverse())];
      const fg = new ExtrudeGeometry(fr, { depth: 1.2, bevelEnabled: false });
      fg.translate(fx(k.x + k.w / 2), fy(k.y + k.h / 2), Z_FRONT - 0.6);
      fb.add(fb.own(fg), M.gloss);
      fb.add(fb.own(bevelKey(k.w - 2.2, k.h - 2.2, 4.2, 0.7, 0.7)), M.edge, { x: fx(k.x + k.w / 2), y: fy(k.y + k.h / 2), z: Z_FRONT - 2.4 });
    }
    // INPUT SELECTOR escutcheon (a stepped ring) and both knobs
    const sel = FRONT.selector;
    const vol = FRONT.volume;
    fb.add(fb.own(latheZ([[sel.r + 0.4, 0], [sel.ring, 0], [sel.ring, 0.6], [sel.ring - 0.8, 1.6], [sel.r + 0.6, 1.6]], 96)), M.edge, { x: fx(sel.cx), y: fy(sel.cy), z: Z_FRONT });
    const knobProfile = (r: number, face: number): [number, number][] => [
      [r - 0.6, 0], [r, 0.8], [r, DIM.KNOB - 3], [r - 0.4, DIM.KNOB - 1.6], [face + 0.3, DIM.KNOB - 0.2], [face, DIM.KNOB],
    ];
    fb.add(fb.own(latheZ(knobProfile(sel.r, sel.face), 96)), M.knobSide, { x: fx(sel.cx), y: fy(sel.cy), z: Z_FRONT });
    fb.add(fb.own(latheZ(knobProfile(vol.r, vol.face), 96)), M.knobSide, { x: fx(vol.cx), y: fy(vol.cy), z: Z_FRONT });
    const capGeo = (r: number) => {
      const g = new CircleGeometry(r, 72);
      return g;
    };
    fb.add(fb.own(capGeo(sel.face)), M.knobCap, { x: fx(sel.cx), y: fy(sel.cy), z: Z_FRONT + DIM.KNOB + 0.02 });
    fb.add(fb.own(capGeo(vol.face)), M.knobCap, { x: fx(vol.cx), y: fy(vol.cy), z: Z_FRONT + DIM.KNOB + 0.02 });
    // volume index: a dot on the face and a short slot on the skirt (p.2)
    fb.add(fb.own(new CircleGeometry(1.05, 20)), white, { x: fx(vol.cx), y: fy(vol.cy) + vol.dot, z: Z_FRONT + DIM.KNOB + 0.06 });
    fb.add(fb.own(rbox(8, 1.4, 3, 0.6)), M.hole, { x: fx(vol.cx), y: fy(vol.cy) + vol.r - 0.2, z: Z_FRONT + DIM.KNOB - 2.6 });
    await tick();
    await fb.buildSliced(A.front, 'front', tick);
    await tick();
    mesh(own(new PlaneGeometry(d.w - 4.6, d.h - 4.6)), flMat, A.front, dcx, dcy, Z_FRONT - 4.5);
    mesh(own(new PlaneGeometry(d.w - 4.4, d.h - 4.4)), glass, A.front, dcx, dcy, Z_FRONT - 1.2);
    // key legends on the keys
    const label = (s: string, w: number, h: number, x: number, y: number, z: number, cap: number) => {
      const c = document.createElement('canvas');
      c.width = 256;
      c.height = Math.round((256 * h) / w);
      const ctx = c.getContext('2d')!;
      ctx.scale(256 / w, 256 / w);
      ctx.fillStyle = '#fff';
      ctx.font = `600 ${cap / 0.7}px "IBM Plex Sans", Arial, sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      const nat = ctx.measureText(s).width;
      const sx = Math.min(1, (w * 0.9) / nat);
      ctx.translate(w / 2, h / 2);
      ctx.scale(sx, 1);
      ctx.fillText(s, 0, 0);
      const m = new MeshBasicMaterial({ map: tex(c), transparent: true, toneMapped: false });
      printMats.push(m);
      return mesh(own(new PlaneGeometry(w, h)), m, A.front, x, y, z);
    };
    const sb = FRONT.standby;
    label('STANDBY/ON', sb.w - 2.6, sb.h - 2.6, fx(sb.x + sb.w / 2), fy(sb.y + sb.h / 2), Z_FRONT + 1.83, 2.1);
  }

  // door: hinged on its bottom edge, closes the opening flush
  const dr = FRONT.door;
  const doorPivot = A.door;
  doorPivot.position.set(fx(dr.x + dr.w / 2), fy(dr.y + dr.h), Z_FRONT - 1.6);
  A.front.add(doorPivot);
  {
    const g = bevelKey(dr.w - 0.6, dr.h - 0.6, 3.6, 1, 0.8);
    planarUV(g, dr.w, dr.h);
    mesh(own(g), M.door, doorPivot, 0, dr.h / 2, -1.6);
    // hinge knuckles at the two lower corners
    const hb = new Batcher();
    const kn = hb.own(new CylinderGeometry(1.7, 1.7, 9, 16));
    kn.rotateZ(PI / 2);
    for (const s of [-1, 1]) hb.add(kn, M.plastic, { x: s * (dr.w / 2 - 9), y: 0.2, z: -1.2 });
    await hb.buildSliced(doorPivot, 'hinges', tick);
    await tick();
  }

  // behind the door: recess, key housing, keys, knobs, jacks
  const lower = A.lower;
  A.front.add(lower);
  {
    const RZ = Z_FRONT - 12; // sub-panel
    const lb = new Batcher();
    const cxd = fx(dr.x + dr.w / 2);
    const cyd = fy(dr.y + dr.h / 2);
    for (const [w, h, x, y] of [[dr.w, 1, cxd, fy(dr.y) - 0.5], [dr.w, 1, cxd, fy(dr.y + dr.h) + 0.5], [1, dr.h, fx(dr.x) + 0.5, cyd], [1, dr.h, fx(dr.x + dr.w) - 0.5, cyd]] as const) {
      lb.add(lb.own(new BoxGeometry(w, h, 12 - FT + 0.5)), M.satin, { x, y, z: RZ + (12 - FT + 0.5) / 2 });
    }
    const st = FRONT.strip;
    lb.add(lb.own(bevelKey(st.w, st.h, 5, 1, 0.6)), M.gloss, { x: fx(st.x + st.w / 2), y: fy(st.y + st.h / 2), z: RZ });
    for (const k of FRONT.keys) {
      lb.add(lb.own(bevelKey(k.x1 - k.x0, FRONT.keyH, 3.4, 0.8, 0.5)), keyGrey, { x: fx((k.x0 + k.x1) / 2), y: fy(FRONT.keyY + FRONT.keyH / 2), z: RZ + 4.2 });
    }
    // PHONES: chrome nut and hole
    lb.add(lb.own(latheZ([[3.2, 0], [FRONT.phones.r, 0], [FRONT.phones.r, 1.4], [FRONT.phones.r - 0.6, 2.2], [3.2, 2.2]], 32)), M.chrome, { x: fx(FRONT.phones.cx), y: fy(FRONT.rowY), z: RZ });
    lb.add(lb.own(new CircleGeometry(3.3, 24)), M.hole, { x: fx(FRONT.phones.cx), y: fy(FRONT.rowY), z: RZ + 0.05 });
    // BASS EXTENSION push switch
    const be = FRONT.bassExt;
    lb.add(lb.own(bevelKey(be.w, be.h, 1, 0.5, 0.3)), M.plastic, { x: fx(be.cx), y: fy(be.cy), z: RZ });
    lb.add(lb.own(bevelKey(be.w - 1.6, be.h - 1.6, 3.6, 0.4, 0.4)), keyGrey, { x: fx(be.cx), y: fy(be.cy), z: RZ + 0.5 });
    // tone knobs: knurled plastic with a white pointer, and the REC OUT selector with its bar
    const toneG = lb.own(latheZ([[0, 0], [FRONT.toneR + 0.8, 0], [FRONT.toneR + 0.8, 1.1], [FRONT.toneR, 1.5], [FRONT.toneR, 7.2], [FRONT.toneR - 0.5, 8], [0, 8]], 40));
    for (const t of FRONT.tone) {
      lb.add(toneG, knobPlastic, { x: fx(t.cx), y: fy(FRONT.rowY), z: RZ });
      lb.add(lb.own(new BoxGeometry(0.7, FRONT.toneR * 0.75, 0.3)), white, { x: fx(t.cx), y: fy(FRONT.rowY) + FRONT.toneR * 0.45, z: RZ + 8.1 });
    }
    const ro = FRONT.recOut;
    lb.add(lb.own(latheZ([[0, 0], [ro.r + 0.6, 0], [ro.r + 0.6, 1], [ro.r, 1.4], [ro.r, 5.4], [ro.r - 0.5, 6], [0, 6]], 40)), knobPlastic, { x: fx(ro.cx), y: fy(FRONT.rowY), z: RZ });
    lb.add(lb.own(bevelKey(3, ro.r * 2 - 0.6, 2.6, 0.8, 0.4)), keyGrey, { x: fx(ro.cx), y: fy(FRONT.rowY), z: RZ + 5.8 });
    lb.add(lb.own(new BoxGeometry(0.6, 3, 0.2)), white, { x: fx(ro.cx), y: fy(FRONT.rowY) + ro.r - 2.4, z: RZ + 8.45 });
    // VIDEO AUX: S-video shell and three gold RCA jacks with colour-coded inserts
    for (const a of FRONT.aux) {
      const x = fx(a.cx);
      const y = fy(FRONT.rowY);
      if (a.kind === 'svideo') {
        lb.add(lb.own(latheZ([[5.2, 0], [a.r, 0], [a.r, 1.2], [a.r - 0.6, 2.4], [5.2, 2.4]], 32)), M.nickel, { x, y, z: RZ });
        lb.add(lb.own(new CircleGeometry(5.2, 28)), M.plastic, { x, y, z: RZ + 1.4 });
        for (const [px, py] of [[-1.8, 1.4], [1.8, 1.4], [-2.3, -1.2], [2.3, -1.2]]) lb.add(lb.own(new CircleGeometry(0.55, 10)), M.hole, { x: x + px!, y: y + py!, z: RZ + 1.45 });
        lb.add(lb.own(new BoxGeometry(1.8, 1.6, 0.1)), M.hole, { x, y: y - 3.4, z: RZ + 1.45 });
      } else {
        lb.add(lb.own(rcaBarrel(a.r)), M.gold, { x, y, z: RZ });
        const ins = a.kind === 'video' ? yellow : a.kind === 'left' ? white : red;
        lb.add(lb.own(new RingGeometry(1.0, 3.3, 24)), ins, { x, y, z: RZ + 5.6 });
        lb.add(lb.own(new CircleGeometry(1.0, 12)), M.hole, { x, y, z: RZ + 5.55 });
      }
    }
    await tick();
    await lb.buildSliced(lower, 'lower', tick);
    await tick();
    const sub = new MeshStandardMaterial({ map: tex(drawSubPanel()), roughness: 0.62, metalness: 0.1 });
    extraMats.push(sub);
    mesh(own(new PlaneGeometry(dr.w, dr.h)), sub, lower, cxd, cyd, RZ);
    const strip = new MeshStandardMaterial({ map: tex(drawKeyStrip()), roughness: 0.25, metalness: 0 });
    extraMats.push(strip);
    mesh(own(new PlaneGeometry(st.w - 1.6, st.h - 1.6)), strip, lower, fx(st.x + st.w / 2), fy(st.y + st.h / 2), RZ + 5.02);
  }
  await tick();

  // ---------- rear panel ----------
  const rearMat = M.rearPrint;
  const rearFace = mesh(own(new PlaneGeometry(W, DIM.PANEL_H)), rearMat, A.rear, 0, DIM.FOOT + DIM.PANEL_H / 2, Z_REAR - 0.25);
  rearFace.rotation.y = PI;
  Object.assign(rearMat, { polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4 });
  mesh(own(rbox(W, DIM.PANEL_H, 1.6, 0.4)), M.plastic, A.rear, 0, DIM.FOOT + DIM.PANEL_H / 2, Z_REAR + 0.8);
  /** Rear placement: page px on p.3, facing -z. */
  const RP = (x: number, y: number, dz = 0) => {
    const [u, v] = rearPx(x, y);
    return xf(rx(u), ry(v), Z_REAR - dz, 0, PI, 0);
  };
  {
    const b = new Batcher();
    const flange = b.own(latheZ([[0, 0], [6.2, 0], [6.2, 1.4], [5.2, 1.8], [0, 1.8]], 24));
    const barrel = b.own(rcaBarrel(4.2, 9.8));
    const ring = b.own(new RingGeometry(1.05, 3.5, 20));
    const pin = b.own(new CircleGeometry(1.05, 10));
    const addRca = (x: number, y: number, insert: Material) => {
      b.add(flange, M.plastic, RP(x, y));
      b.add(barrel, M.gold, RP(x, y, 1.6));
      b.add(ring, insert, RP(x, y, 1.6 + 8.6));
      b.add(pin, M.hole, RP(x, y, 1.6 + 8.55));
    };
    // R is drawn left of L when seen from behind (orientation note in rear-panels.json)
    const lr = (x: number, left: number, right: number) => (Math.abs(x - left) < Math.abs(x - right) ? red : white);
    REAR_RCA_PX.digitalCoax.forEach(([x, y]) => addRca(x, y, orange));
    REAR_RCA_PX.audio.forEach(([x, y]) => addRca(x, y, lr(x, 541, 605)));
    REAR_RCA_PX.ext.forEach(([x, y]) => addRca(x, y, y === 2835 ? black : lr(x, 542, 607)));
    REAR_RCA_PX.avAudio.forEach(([x, y]) => addRca(x, y, lr(x, 680, 742)));
    REAR_RCA_PX.video.forEach(([x, y]) => addRca(x, y, yellow));
    REAR_RCA_PX.coupler.forEach(([x, y]) => addRca(x, y, y === 2829 ? red : white));
    // S-video: nickel shell, black insert, four pin holes and the key
    const shell = b.own(latheZ([[4.6, 0], [6.2, 0], [6.2, 1.2], [5.6, 1.6], [5.6, 7], [5.2, 7.4], [4.6, 7.4]], 28));
    const sIns = b.own(new CircleGeometry(4.7, 24));
    const sPin = b.own(new CircleGeometry(0.5, 8));
    for (const [x, y] of REAR_RCA_PX.svideo) {
      b.add(shell, M.nickel, RP(x, y));
      b.add(sIns, M.plastic, RP(x, y, 5.6));
      for (const [px, py] of [[-1.7, 1.3], [1.7, 1.3], [-2.2, -1.1], [2.2, -1.1]]) b.add(sPin, M.hole, xf(rx(rearPx(x, y)[0]) - px!, ry(rearPx(x, y)[1]) + py!, Z_REAR - 5.65, 0, PI, 0));
    }
    await tick();
    // optical inputs: square housings with a shutter
    const opt = b.own(bevelKey(9.6, 9.6, 8, 1, 0.6));
    const shut = b.own(bevelKey(5.6, 5.6, 0.6, 0.6, 0.2));
    for (const [x, y] of REAR_PX.optical) {
      b.add(opt, M.plastic, RP(x, y));
      b.add(shut, M.satin, RP(x, y, 7.8));
    }
    // speaker terminals: figure-8 insulators, hex collars and red/black screw caps with wire holes
    const fig8 = new Shape();
    const rr = 9.8;
    const half = 89 / 4.575 / 2;
    fig8.absarc(0, half, rr, 0, PI, false);
    fig8.lineTo(-4, 0);
    fig8.absarc(0, -half, rr, PI, 2 * PI, false);
    fig8.lineTo(4, 0);
    fig8.closePath();
    const fig8G = b.own(new ExtrudeGeometry(fig8, { depth: 3, bevelEnabled: true, bevelThickness: 0.5, bevelSize: 0.5, bevelSegments: 1, curveSegments: 20 }));
    const hex = b.own(new CylinderGeometry(7.4, 7.4, 3, 6));
    hex.rotateX(PI / 2);
    hex.translate(0, 0, 1.5);
    const cap = b.own(latheZ([[0, 0], [7.4, 0], [REAR_PX.postR, 0.6], [REAR_PX.postR, 12.6], [7.4, 14.2], [4.8, 15], [2.2, 15], [2.2, 11], [0, 11]], 32));
    for (const x of [1060, 1174, 1377, 1492]) for (const [y0, y1] of [[2366, 2455], [2541, 2629]] as const) {
      b.add(fig8G, M.plastic, RP(x, (y0 + y1) / 2, 0.5));
      for (const [y, plus] of [[y0, true], [y1, false]] as const) {
        b.add(hex, M.nickel, RP(x, y, 4));
        b.add(cap, plus ? red : black, RP(x, y, 6.5));
      }
    }
    await tick();
    // GND screw terminal, slide switches
    b.add(b.own(cylZ(3.6, 2, 24)), M.nickel, RP(...REAR_PX.gnd));
    b.add(b.own(cylZ(2.8, 6, 24)), M.nickel, RP(...REAR_PX.gnd, 2));
    const slide = (x: number, y: number, w: number, h: number, sw: number, sh: number, dx: number, dy: number) => {
      b.add(b.own(bevelKey(w, h, 1.4, 0.6, 0.3)), M.plastic, RP(x, y));
      const [u, v] = rearPx(x, y);
      b.add(b.own(bevelKey(sw, sh, 3.4, 0.4, 0.3)), M.satin, xf(rx(u) - dx, ry(v) - dy, Z_REAR, 0, PI, 0));
    };
    slide(...REAR_PX.palNtsc, 9, 5, 3.4, 3.6, -1.8, 0);
    slide(...REAR_PX.centerSwitch, 7, 13, 5, 4, 0, 2.6);
    slide(...REAR_PX.impedanceSwitch, 9, 7, 3.4, 5.2, 1.6, 0);
    // impedance selector bracket
    {
      const [u, v] = rearPx(2035, 2297);
      b.add(b.own(bevelKey(40, 9, 0.8, 1, 0.3)), M.steel, xf(rx(u), ry(v), Z_REAR, 0, PI, 0));
    }
    // cord strain relief (the cord itself is per market, below)
    {
      const [u, v] = rearPx(...REAR_PX.cord);
      const bush = b.own(bevelKey(REAR_PX.cordBush.w, REAR_PX.cordBush.h, 9, 5, 1.2));
      b.add(bush, M.rubber, xf(rx(u), ry(v), Z_REAR, 0, PI, 0));
    }
    // screws
    for (const [x, y] of REAR_PX.screws) {
      b.add(screwGeo.head, M.screw, RP(x, y));
      b.add(screwGeo.cross, M.screwCross, RP(x, y));
    }
    await tick();
    await b.buildSliced(A.rear, 'rear', tick);
    await tick();
    // the power cord: from the bushing to the floor
    const [u, v] = rearPx(...REAR_PX.cord);
    const x0 = rx(u);
    const y0 = ry(v);
    const curve = new CatmullRomCurve3([
      // back first, then off towards the panel's edge, so it does not hang over the voltage selector and outlets
      new Vector3(x0, y0, Z_REAR - 8), new Vector3(x0 - 6, y0 - 4, Z_REAR - 45), new Vector3(x0 - 40, y0 - 40, Z_REAR - 95),
      new Vector3(x0 - 66, 22, Z_REAR - 150), new Vector3(x0 - 80, 4, Z_REAR - 260),
    ]);
    mesh(own(new TubeGeometry(curve, 48, 3.6, 10)), M.rubber, A.rear);
  }

  // mains area per market: outlets and the voltage selector
  const buildMains = (market: RearMarket, print?: HTMLCanvasElement) => {
    for (const ch of [...A.mains.children]) {
      A.mains.remove(ch);
      (ch as Mesh).geometry?.dispose();
    }
    const b = new Batcher();
    const single = market === 'A' || market === 'B' || market === 'G';
    if (market === 'RT') {
      b.add(b.own(latheZ([[0, 0], [6.2, 0], [6.2, 2.6], [5.6, 3.2], [0, 3.2]], 32)), M.plastic, RP(...REAR_PX.voltage));
      const [u, v] = rearPx(...REAR_PX.voltage);
      b.add(b.own(bevelKey(6.4, 6, 3.2, 1.6, 0.4)), M.plastic, xf(rx(u), ry(v) + 5.6, Z_REAR, 0, PI, 0));
      b.add(b.own(new PlaneGeometry(4.4, 1.8)), white, xf(rx(u), ry(v) + 6, Z_REAR - 3.25, 0, PI, 0));
      b.add(b.own(new BoxGeometry(5, 1.2, 0.3)), M.hole, xf(rx(u), ry(v) - 1.6, Z_REAR - 3.25, 0, PI, 0));
    }
    if (!single) {
      const ob = REAR_PX.outletBody;
      for (const [x, y] of REAR_PX.outlets) {
        b.add(b.own(bevelKey(ob.w, ob.h, 3.6, 1.6, 0.6)), M.plastic, RP(x, y));
        for (const dy of [-ob.slotDy, ob.slotDy]) {
          const [u, v] = rearPx(x, y);
          b.add(b.own(new BoxGeometry(ob.slotW, ob.slotH, 0.4)), M.hole, xf(rx(u), ry(v) + dy, Z_REAR - 3.5, 0, PI, 0));
        }
      }
    } else {
      const [u, v] = rearPx(1995, 2745);
      const at = (dx: number, dy: number, dz: number) => xf(rx(u) - dx, ry(v) + dy, Z_REAR - dz, 0, PI, 0);
      if (market === 'B') {
        b.add(b.own(bevelKey(26, 34, 4, 2, 0.8)), M.plastic, at(0, 0, 0));
        b.add(b.own(new BoxGeometry(3, 6, 0.4)), M.hole, at(0, 7, 4));
        b.add(b.own(new BoxGeometry(5, 2.6, 0.4)), M.hole, at(-6, -6, 4));
        b.add(b.own(new BoxGeometry(5, 2.6, 0.4)), M.hole, at(6, -6, 4));
      } else {
        b.add(b.own(latheZ([[0, 0], [15, 0], [15, 3], [14, 4.2], [0, 4.2]], 40)), M.plastic, at(0, 0, 0));
        if (market === 'G') {
          for (const s of [-1, 1]) b.add(b.own(new CircleGeometry(2.1, 16)), M.hole, at(s * 9.5, 0, 4.25));
        } else {
          for (const s of [-1, 1]) b.add(b.own(new BoxGeometry(1.8, 6.4, 0.4)), M.hole, xf(rx(u) - s * 5.6, ry(v) + 3, Z_REAR - 4.25, 0, PI, s * 0.52));
          b.add(b.own(new BoxGeometry(1.8, 5, 0.4)), M.hole, at(0, -5.5, 4.25));
        }
      }
    }
    b.build(A.mains, 'mains');
    const old = rearMat.map;
    rearMat.map = tex(print ?? drawRear(market));
    rearMat.needsUpdate = true;
    old?.dispose();
  };
  await tick();
  await yieldToMain();
  const rearPrint = await drawRearSliced(state.market, yieldToMain);
  await yieldToMain();
  buildMains(state.market, rearPrint);
  await tick();

  // ---------- inside ----------
  const parts: Record<string, Group> = {};
  const pickables: Object3D[] = [];
  let insideJob: Promise<void> | null = o.inside === false ? Promise.resolve() : null;
  const ensureInside = () => (insideJob ??= buildInside().then(() => stage.kick()));
  if (o.inside !== 'lazy') await ensureInside();
  await tick();

  async function buildInside() {
    const tick = slicer();
    const r = rng(3);
    // inner frames: left side frame, and the right upper frame that hides DSP (1) and (2) from above (p.8 dashed)
    {
      const b = new Batcher();
      b.add(b.own(new BoxGeometry(1.2, 150, innerD - 20)), M.steel, { x: ix(3), y: FLOOR + 75, z: zMid });
      b.add(b.own(new BoxGeometry(1.2, 150, innerD - 20)), M.steel, { x: ix(432), y: FLOOR + 75, z: zMid });
      b.add(b.own(new BoxGeometry(34, 1.2, innerD - 40)), M.steel, { x: ix(415), y: PANEL_TOP - 9, z: zMid });
      b.add(b.own(new BoxGeometry(1.2, 14, innerD - 40)), M.steel, { x: ix(398.5), y: PANEL_TOP - 15.4, z: zMid });
      await b.buildSliced(A.frames, 'frames', tick);
    }
    const silk = (p: InsidePart, parent: Group, w: number) => {
      const m = new MeshBasicMaterial({ map: tex(drawSilk(p.name)), transparent: true, toneMapped: false, depthWrite: false });
      extraMats.push(m);
      const sz = Math.min(w * 0.8, 46);
      return mesh(own(new PlaneGeometry(sz, sz / 4)), m, parent);
    };
    for (const p of INSIDE) {
      const g = new Group();
      g.name = p.id;
      g.userData.part = p.id;
      parts[p.id] = g;
      pickables.push(g);
      A.inside.add(g);
      const w = p.x1 - p.x0;
      const h = p.y1 - p.y0;
      const d = p.z1 - p.z0;
      const cx = ix((p.x0 + p.x1) / 2);
      const cy = FLOOR + (p.y0 + p.y1) / 2;
      const cz = iz((p.z0 + p.z1) / 2);
      const b = new Batcher();
      if (p.kind === 'pcb') {
        b.add(b.own(rbox(w, h, d, 0.4)), M.pcb, { x: cx, y: cy, z: cz });
        await populate(b, p, r);
        if (p.lay === 'flat') {
          const s = silk(p, g, w);
          s.rotation.x = -PI / 2;
          s.position.set(ix(p.x0) + Math.min(w * 0.8, 46) / 2 + 3, FLOOR + p.y1 + 0.05, iz(p.z0) - 6);
          // stand-offs under a raised board
          if (p.y0 > 10) for (const [sx, sz] of [[p.x0 + 4, p.z0 + 4], [p.x1 - 4, p.z0 + 4], [p.x0 + 4, p.z1 - 4], [p.x1 - 4, p.z1 - 4]]) {
            b.add(b.own(new CylinderGeometry(2, 2, p.y0, 6)), M.nickel, { x: ix(sx!), y: FLOOR + p.y0 / 2, z: iz(sz!) });
          }
        } else if (p.lay === 'edge-x') {
          const s = silk(p, g, w);
          const toFront = p.z0 > 200;
          s.rotation.y = toFront ? 0 : PI;
          s.position.set(cx, FLOOR + p.y1 - 6, iz(toFront ? p.z0 : p.z1) + (toFront ? 0.05 : -0.05));
        } else {
          const s = silk(p, g, d);
          const toRight = p.x0 < 217 || p.id === 'dsp2';
          s.rotation.y = toRight ? PI / 2 : -PI / 2;
          s.position.set(ix(toRight ? p.x1 : p.x0) + (toRight ? 0.05 : -0.05), FLOOR + p.y1 - 6, cz);
        }
      } else if (p.kind === 'heatsink') {
        const left = p.id === 'hs-l';
        const spineW = 4.3;
        const sx = left ? ix(p.x1 - spineW / 2) : ix(p.x0 + spineW / 2);
        b.add(b.own(new BoxGeometry(spineW, h, d)), M.heatsink, { x: sx, y: cy, z: cz });
        const finW = w - spineW;
        const fin = b.own(new BoxGeometry(finW, h - 8, FINS.thick));
        const fcx = left ? ix(p.x0 + finW / 2) : ix(p.x1 - finW / 2);
        for (let i = 0; i < FINS.count; i++) b.add(fin, M.heatsink, { x: fcx, y: cy - 2, z: iz(p.z0 + 2 + i * FINS.pitch) });
        b.add(b.own(new BoxGeometry(w, 4, d)), M.heatsink, { x: cx, y: FLOOR + p.y0 + 2, z: cz });
        // eight power transistors on the inner face of the spine (TO-3P)
        const face = left ? ix(p.x1) : ix(p.x0);
        const s = left ? 1 : -1;
        for (let i = 0; i < 8; i++) {
          const z = iz(p.z0 + 20 + i * ((d - 40) / 7));
          b.add(b.own(new BoxGeometry(4.8, 20, 15.6)), icMat, { x: face + s * 2.4, y: FLOOR + 40, z });
          b.add(b.own(new BoxGeometry(1.4, 6, 15.6)), M.nickel, { x: face + s * 0.7, y: FLOOR + 53, z });
          b.add(screwSmall.head, M.screw, xf(face + s * 4.8, FLOOR + 40, z, 0, (s * PI) / 2, 0));
        }
      } else if (p.kind === 'transformer') {
        const [c0, c1] = XFMR.coreZ;
        const [k0, k1] = XFMR.coilX;
        b.add(b.own(rbox(w, h - 6, c1 - c0, 0.8)), coreMat, { x: cx, y: FLOOR + p.y0 + (h - 6) / 2, z: iz((c0 + c1) / 2) });
        const coilH = h * 0.78;
        const coil = b.own(rbox(k1 - k0, coilH, 34, 9, 3));
        b.add(coil, tape, { x: ix((k0 + k1) / 2), y: FLOOR + p.y0 + h * 0.46, z: iz(c1 + 15) });
        b.add(coil, tape, { x: ix((k0 + k1) / 2), y: FLOOR + p.y0 + h * 0.46, z: iz(c0 - 15) });
        // clamp frames across the core with mounting ears and screws (p.8)
        for (const z of [c0 + 3, c1 - 3]) {
          b.add(b.own(new BoxGeometry(w + 8, 2, 8)), M.steel, { x: cx, y: FLOOR + p.y0 + h - 5, z: iz(z) });
          b.add(b.own(new BoxGeometry(w + 8, 2, 8)), M.steel, { x: cx, y: FLOOR + p.y0 + 1, z: iz(z) });
          for (const sx of [-1, 1]) b.add(b.own(new BoxGeometry(2, h - 4, 8)), M.steel, { x: cx + sx * (w / 2 + 3), y: FLOOR + p.y0 + (h - 4) / 2, z: iz(z) });
        }
        for (const [sx, sz] of XFMR.screws) {
          b.add(screwGeo.head, M.screw, xf(ix(sx), FLOOR + p.y0 + h - 4, iz(sz), -PI / 2, 0, 0));
          b.add(screwGeo.cross, M.screwCross, xf(ix(sx), FLOOR + p.y0 + h - 4, iz(sz), -PI / 2, 0, 0));
        }
      } else if (p.kind === 'fan') {
        // MMS-06D24DU, a 60 x 60 x 25 mm DC fan standing upright, axis front to back, screwed (148) to the
        // upright SUPPORT FAN plate (65) with its opening, cushion (94) on the plate's top flange. Order and
        // orientation from the exploded view (pdf p.79); place from the internal view (p.8, measurements.ts FAN).
        const F = FAN;
        const fx0 = ix(F.cx);
        const fyc = FLOOR + F.bottom + F.size / 2;
        const zBack = iz(F.fanZ1); // rear face of the fan, against the support
        const fr = new Shape();
        fr.setFromPoints(roundedRect(F.size, F.size, 3).getPoints(4));
        fr.holes = [new Path(new Path().absarc(0, 0, F.size / 2 - 2.6, 0, 2 * PI, true).getPoints(48))];
        const frame = b.own(new ExtrudeGeometry(fr, { depth: F.depth, bevelEnabled: false, curveSegments: 24 }));
        b.add(frame, M.plastic, { x: fx0, y: fyc, z: zBack });
        // hub with its motor label and seven pitched blades
        b.add(b.own(cylZ(F.size * 0.19, F.depth - 2, 28)), M.plastic, { x: fx0, y: fyc, z: zBack + 1 });
        b.add(b.own(new CircleGeometry(F.size * 0.15, 24)), M.satin, { x: fx0, y: fyc, z: zBack + F.depth - 0.95 });
        const blade = b.own(rbox(F.size * 0.25, F.size * 0.13, 1.2, 0.5));
        for (let k = 0; k < 7; k++) {
          const a = (k / 7) * 2 * PI;
          const rr = F.size * 0.29;
          b.add(blade, M.satin, xf(fx0 + Math.cos(a) * rr, fyc + Math.sin(a) * rr, zBack + F.depth / 2, 0.5, 0, a + PI / 2));
        }
        // the four long screws through the corners into the support
        for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]] as const) {
          const at = xf(fx0 + sx * (F.size / 2 - 4), fyc + sy * (F.size / 2 - 4), zBack + F.depth);
          b.add(screwSmall.head, M.screw, at);
          b.add(screwSmall.cross, M.screwCross, at);
        }
        // SUPPORT FAN: an upright plate with a round opening, a top flange towards the front and the cushion on it
        const sw = p.x1 - p.x0;
        const sh = F.plateH;
        const pl = new Shape();
        pl.setFromPoints(roundedRect(sw, sh, 1.5).getPoints(4));
        pl.holes = [new Path(new Path().absarc(0, fyc - (FLOOR + p.y0 + sh / 2), F.size / 2 - 3, 0, 2 * PI, true).getPoints(40))];
        const plate = b.own(new ExtrudeGeometry(pl, { depth: 1.2, bevelEnabled: false, curveSegments: 20 }));
        b.add(plate, M.steel, { x: cx, y: FLOOR + p.y0 + sh / 2, z: zBack - 1.2 });
        const flangeD = F.flange;
        // the flange runs back from the plate (towards the transformer), as the p.8 strip shows
        b.add(b.own(new BoxGeometry(sw, 1.2, flangeD)), M.steel, { x: cx, y: FLOOR + p.y0 + sh - 0.6, z: zBack - flangeD / 2 });
        b.add(b.own(rbox(sw - 14, 6, flangeD - 2, 1)), M.rubber, { x: cx, y: FLOOR + p.y0 + sh + 3, z: zBack - flangeD / 2 });
        // foot of the bracket on the chassis floor
        b.add(b.own(new BoxGeometry(sw, 1.2, 10)), M.steel, { x: cx, y: FLOOR + p.y0 + 0.6, z: zBack - 6.2 });
      }
      await b.buildSliced(g, p.id, tick);
      await tick();
    }
    // MAIN (1): the connector strips and square parts drawn on p.8
    {
      const g = parts.main1!;
      const b = new Batcher();
      const top = FLOOR + 7.6;
      for (const [x0, z0, x1, z1] of MAIN1_DETAIL.headers) {
        b.add(b.own(new BoxGeometry(x1 - x0, 7, z1 - z0)), header, { x: ix((x0 + x1) / 2), y: top + 3.5, z: iz((z0 + z1) / 2) });
      }
      for (const [x, z] of MAIN1_DETAIL.squares) b.add(b.own(new BoxGeometry(7, 9, 7)), relayMat, { x: ix(x), y: top + 4.5, z: iz(z) });
      await b.buildSliced(g, 'main1-detail', tick);
    }
    // a few leads from the transformer to VIDEO (6)
    {
      const xf0 = parts.xfmr!;
      for (let i = 0; i < 4; i++) {
        const x = ix(40 + i * 12);
        const c = new CatmullRomCurve3([new Vector3(x, FLOOR + 80, iz(352)), new Vector3(x + 2, FLOOR + 60, iz(372)), new Vector3(x - 4, FLOOR + 14, iz(380))]);
        mesh(own(new TubeGeometry(c, 12, 1.1, 6)), wireMats[i]!, xf0);
      }
    }
    A.inside.visible = A.frames.visible = state.lid > 0.01;
  }

  // ---------- highlight boxes ----------
  const hlFill = new MeshBasicMaterial({ color: 0x29c6e0, transparent: true, opacity: 0.26, depthWrite: false, toneMapped: false });
  const hlLine = new LineBasicMaterial({ color: 0x39d8f0, toneMapped: false });
  // the outline also shows faintly through whatever covers the part (boards under heat sinks)
  const hlGhost = new LineBasicMaterial({ color: 0x39d8f0, transparent: true, opacity: 0.45, depthTest: false, depthWrite: false, toneMapped: false });
  const unitBox = own(new BoxGeometry(1, 1, 1));
  const unitEdges = own(new EdgesGeometry(unitBox));
  const hlGroup = new Group();
  root.add(hlGroup);
  const highlight = (ids: string[] | null) => {
    for (const ch of [...hlGroup.children]) hlGroup.remove(ch);
    for (const id of ids ?? []) {
      const p = INSIDE.find((q) => q.id === id);
      if (!p) continue;
      const pad = 2;
      const box = new Mesh(unitBox, hlFill);
      const lines = new LineSegments(unitEdges, hlLine);
      const ghost = new LineSegments(unitEdges, hlGhost);
      for (const ob of [box, lines, ghost]) {
        ob.position.set(ix((p.x0 + p.x1) / 2), FLOOR + (p.y0 + p.y1) / 2, iz((p.z0 + p.z1) / 2));
        ob.scale.set(p.x1 - p.x0 + pad * 2, p.y1 - p.y0 + pad * 2, p.z1 - p.z0 + pad * 2);
        ob.renderOrder = 2;
        hlGroup.add(ob);
      }
    }
    stage.kick();
  };

  // ---------- rear marks ----------
  const markGroup = new Group();
  A.rear.add(markGroup);
  const markMats = {
    danger: new MeshBasicMaterial({ color: 0xe5484d, toneMapped: false }),
    accent: new MeshBasicMaterial({ color: 0xf5a524, toneMapped: false }),
    signal: new MeshBasicMaterial({ color: 0x39d8f0, toneMapped: false }),
  };
  extraMats.push(...Object.values(markMats));
  const markRear = (marks: RearMark[] | null) => {
    for (const ch of [...markGroup.children]) {
      markGroup.remove(ch);
      (ch as Mesh).geometry.dispose();
    }
    for (const m of marks ?? []) {
      const t = 1.1;
      const sh = new Shape();
      sh.setFromPoints(roundedRect(m.w + 2 * t, m.h + 2 * t, 2 + t).getPoints(6));
      sh.holes = [new Path(roundedRect(m.w, m.h, 2).getPoints(6).reverse())];
      const g = new ExtrudeGeometry(sh, { depth: 0.6, bevelEnabled: false, curveSegments: 6 });
      const ob = new Mesh(g, markMats[m.tone]);
      ob.position.set(rx(m.u), ry(m.v), Z_REAR - 0.4);
      ob.rotation.y = PI;
      markGroup.add(ob);
    }
    stage.kick();
  };

  // hidden samples of the highlight and mark materials, so stage.warm() compiles them with the rest
  const warmSamples = new Group();
  warmSamples.visible = false;
  warmSamples.add(new Mesh(unitBox, hlFill), new LineSegments(unitEdges, hlLine), new LineSegments(unitEdges, hlGhost), new Mesh(unitBox, markMats.danger));
  warmSamples.scale.setScalar(0.001);
  root.add(warmSamples);

  // ---------- state setters ----------
  // the finish textures in three steps (colour, roughness/metalness, door), so a change never makes one long task
  let finishJob = 0;
  const applyFinish = async (f: Finish) => {
    const job = ++finishJob;
    const look = LOOKS[f];
    const color = drawFrontColor(f);
    await yieldToMain();
    const orm = frontOrm(f, color);
    if (job !== finishJob) return;
    swap(frontTex, { color, orm }, M.face);
    await yieldToMain();
    if (job !== finishJob) return;
    swap(doorTex, drawDoor(f), M.door);
    const c = new Color(look.panel);
    M.edge.color.copy(c);
    M.edge.roughness = look.roughness + 0.08;
    M.knobSide.color.copy(c).multiplyScalar(0.92);
    M.knobCap.color.copy(c).offsetHSL(0, 0, 0.04);
    for (const m of printMats) m.color.set(look.print).multiplyScalar(0.85);
    A.cheeks.visible = f !== 'black';
    // the lid side screws hide behind the side panels
    stage.kick();
  };
  await applyFinish(state.finish);

  const setDoor = (t: number) => {
    state.door = Math.min(1, Math.max(0, t));
    doorPivot.rotation.x = state.door * 1.72;
    lower.visible = state.door > 0.02;
  };
  const setLid = (t: number) => {
    state.lid = Math.min(1, Math.max(0, t));
    A.lid.position.y = state.lid * 260;
    A.lid.position.z = -state.lid * 60;
    const op = 1 - Math.min(1, Math.max(0, (state.lid - 0.35) / 0.5));
    A.lid.visible = op > 0.01;
    for (const m of [M.paint, M.lidPrint]) {
      m.opacity = op;
      m.transparent = op < 1;
      m.depthWrite = op > 0.99;
    }
    A.inside.visible = state.lid > 0.01;
    A.frames.visible = state.lid > 0.01;
  };
  setDoor(state.door);
  setLid(state.lid);

  const world = (x: number, y: number, z: number) => new Vector3(x, y, z).multiplyScalar(MM_SCALE);
  const handles: UnitHandles = {
    root,
    assemblies: A,
    parts,
    materials: M,
    state,
    setFinish(f) {
      if (f === state.finish) return;
      state.finish = f;
      void applyFinish(f);
    },
    setDoor(t) {
      setDoor(t);
      stage.kick();
    },
    setLid(t) {
      setLid(t);
      stage.kick();
    },
    setMarket(m) {
      if (m === state.market) return;
      state.market = m;
      buildMains(m);
      stage.kick();
    },
    setDisplay(s) {
      Object.assign(fl, s);
      drawFL(flCanvas, fl);
      flTex.needsUpdate = true;
      stage.kick();
    },
    highlight,
    markRear,
    front: (x, y, dz = 0) => world(fx(x), fy(y), Z_FRONT + dz),
    rear: (u, v, dz = 0) => world(rx(u), ry(v), Z_REAR - dz),
    inside: (x, z, h = 0) => world(ix(x), FLOOR + h, iz(z)),
    corners() {
      const w2 = finishWidth(state.finish) / 2;
      const out: Vector3[] = [];
      for (const x of [-w2, w2]) for (const y of [0, DIM.H]) for (const z of [-DIM.D / 2, DIM.D / 2]) out.push(world(x, y, z));
      return out;
    },
    pickables,
    textures: () => [frontTex.color, frontTex.orm, doorTex.color, doorTex.orm, flTex, rearMat.map, M.lidPrint.map].filter(Boolean) as Texture[],
    addScrew: (parent, pos, normal, rr = 2.6) => addScrewTo(parent, pos, normal, rr),
    ensureInside,
  };
  // templates used only through batches
  stage.track({ dispose: () => { for (const g of owned) g.dispose(); for (const g of [screwGeo.head, screwGeo.cross, screwSmall.head, screwSmall.cross]) g.dispose(); } });
  stage.track({ dispose: () => [knobPlastic, red, black, white, yellow, orange, keyGrey, tape, coreMat, capBlack, capBlue, resistor, icMat, relayMat, header, glass, hlFill, hlLine, hlGhost, ...wireMats, ...printMats, ...extraMats, flMat, ...Object.values(M)].forEach((m) => m.dispose()) });
  return handles;

  // ---------- helpers that need the materials ----------
  function addScrewTo(parent: Group, pos: Vector3, normal: Vector3, rr: number) {
    const g = new Group();
    const s = rr === 2.6 ? screwGeo : phillips(rr);
    g.add(new Mesh(s.head, M.screw), new Mesh(s.cross, M.screwCross));
    g.position.copy(pos);
    g.lookAt(pos.clone().add(normal));
    parent.add(g);
    return g;
  }

  /** Seeded components on a board: electrolytics, resistors, ICs and relays at plausible heights. */
  async function populate(b: Batcher, p: InsidePart, rand: () => number) {
    const capG = b.own(new CylinderGeometry(1, 1, 1, 14));
    const topG = b.own(new CylinderGeometry(0.92, 0.92, 0.04, 14));
    const resG = b.own(rbox(6.5, 2.2, 2.2, 1));
    const icG = b.own(rbox(18, 3.4, 6.6, 0.4));
    const relG = b.own(rbox(20, 15, 11, 1));
    const w = p.x1 - p.x0;
    const d = p.z1 - p.z0;
    const hgt = p.y1 - p.y0;
    const area = p.lay === 'flat' ? w * d : p.lay === 'edge-x' ? w * hgt : d * hgt;
    const n = Math.round(area / 420);
    const avoid = (x: number, z: number) =>
      p.id === 'main1' && ((x > 118 && x < 182) || (x > 298 && x < 362) || (x > 172 && x < 240 && z > 148 && z < 285));
    for (let i = 0; i < n; i++) {
      if (i % 16 === 0) await tick();
      const kind = rand();
      if (p.lay === 'flat') {
        const x = p.x0 + 6 + rand() * (w - 12);
        const z = p.z0 + 6 + rand() * (d - 12);
        if (avoid(x, z)) continue;
        const y = FLOOR + p.y1;
        if (kind < 0.42) {
          const rad = 2.5 + rand() * 4.5;
          const hh = rad * (2 + rand());
          b.add(capG, rand() < 0.7 ? capBlack : capBlue, xf(ix(x), y + hh / 2, iz(z), 0, 0, 0, rad, hh, rad));
          b.add(topG, M.nickel, xf(ix(x), y + hh + 0.02, iz(z), 0, 0, 0, rad, 1, rad));
        } else if (kind < 0.78) b.add(resG, resistor, xf(ix(x), y + 1.1, iz(z), 0, rand() < 0.5 ? 0 : PI / 2, 0));
        else if (kind < 0.95) b.add(icG, icMat, xf(ix(x), y + 1.7, iz(z), 0, rand() < 0.5 ? 0 : PI / 2, 0));
        else b.add(relG, relayMat, xf(ix(x), y + 7.5, iz(z)));
      } else {
        // on-edge boards: parts stick out of the face that looks into the chassis
        const along = p.lay === 'edge-x' ? p.x0 + 5 + rand() * (w - 10) : p.z0 + 5 + rand() * (d - 10);
        const up = FLOOR + p.y0 + 6 + rand() * (hgt - 12);
        let px: number;
        let pz: number;
        let nx = 0;
        let nz = 0;
        if (p.lay === 'edge-x') {
          const toFront = p.z0 > 200;
          nz = toFront ? 1 : -1;
          px = ix(along);
          pz = iz(toFront ? p.z0 : p.z1);
        } else {
          const toRight = p.x0 < 217 || p.id === 'dsp2';
          nx = toRight ? 1 : -1;
          px = ix(toRight ? p.x1 : p.x0);
          pz = iz(along);
        }
        const out = (dist: number) => [px + nx * dist, pz + nz * dist] as const;
        const rotToNormal = nx !== 0 ? [0, 0, PI / 2] as const : [PI / 2, 0, 0] as const;
        if (kind < 0.4) {
          const rad = 2 + rand() * 3.5;
          const hh = rad * (1.8 + rand());
          const [a, c] = out(hh / 2);
          b.add(capG, rand() < 0.7 ? capBlack : capBlue, xf(a, up, c, rotToNormal[0], rotToNormal[1], rotToNormal[2], rad, hh, rad));
        } else if (kind < 0.75) {
          const [a, c] = out(1.1);
          b.add(resG, resistor, xf(a, up, c, 0, nx !== 0 ? PI / 2 : 0, 0));
        } else {
          const [a, c] = out(1.7);
          b.add(icG, icMat, xf(a, up, c, nx !== 0 ? 0 : PI / 2, nx !== 0 ? PI / 2 : 0, nx !== 0 ? PI / 2 : 0));
        }
      }
    }
  }
}

/** map_fragment with a negative LOD bias (fragment shaders only). */
const MAP_SHARP = /* glsl */ `
#ifdef USE_MAP
  diffuseColor *= texture( map, vMapUv, -0.6 );
#endif
`;

/** RCA barrel facing +z: outer radius r, length len, with a lip and an open bore. */
function rcaBarrel(r: number, len = 6.6): BufferGeometry {
  return latheZ([
    [r + 1.4, 0], [r + 1.4, 0.9], [r + 0.2, 1.2], [r, 1.6], [r, len - 0.6], [r + 0.25, len - 0.4], [r + 0.25, len], [r - 0.6, len], [r - 0.6, len - 1.2],
  ], 24);
}

/** Map uv across the whole front panel from local positions (x across W, y over the panel height). */
function panelUV(g: BufferGeometry) {
  const pos = g.attributes.position!;
  const uv = g.attributes.uv!;
  for (let i = 0; i < pos.count; i++) uv.setXY(i, (pos.getX(i) + W / 2) / W, (pos.getY(i) - DIM.FOOT) / DIM.PANEL_H);
  uv.needsUpdate = true;
}

/** Map uv over a w x h rectangle centred on the origin. */
function planarUV(g: BufferGeometry, w: number, h: number) {
  const pos = g.attributes.position!;
  const uv = g.attributes.uv!;
  for (let i = 0; i < pos.count; i++) uv.setXY(i, pos.getX(i) / w + 0.5, pos.getY(i) / h + 0.5);
  uv.needsUpdate = true;
}
