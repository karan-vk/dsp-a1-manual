/*
 * Pure Three.js geometry builders for sculpted RAV160 components:
 * rounded rubber keys, annular ring wedges, crescent volume/power keys,
 * the full-face lid with real cutouts, helical battery springs, and Phillips screws.
 *
 * Tuned for crisp silhouette fidelity under 40k total triangles and <65 draw calls.
 */
import {
  BufferAttribute,
  BufferGeometry,
  CatmullRomCurve3,
  CylinderGeometry,
  ExtrudeGeometry,
  Path,
  PlaneGeometry,
  Shape,
  TubeGeometry,
  Vector3,
} from 'three';
import {
  BODY_MM,
  HINGE_MM,
  KEY_SPECS,
  LID_CHANNEL_MM,
  MM_TO_SCENE,
  RINGS_MM,
  TRANSMIT_LED_MM,
  type KeySpec,
} from './measurements.ts';
import type { DisposableTracker } from './materials.ts';
import type { KeyCapUvRect } from './textures.ts';

const S = MM_TO_SCENE;

/** Build a 2D rounded rectangle Shape or Path centered at (cx, cy) in mm. */
export function roundedRectPath(cx: number, cy: number, w: number, h: number, r: number, asPath: true): Path;
export function roundedRectPath(cx: number, cy: number, w: number, h: number, r: number, asPath?: false): Shape;
export function roundedRectPath(cx: number, cy: number, w: number, h: number, r: number, asPath = false): Shape | Path {
  const rr = Math.min(r, w * 0.48, h * 0.48);
  const x0 = cx - w / 2;
  const x1 = cx + w / 2;
  const y0 = cy - h / 2;
  const y1 = cy + h / 2;
  const p = asPath ? new Path() : new Shape();
  p.moveTo(x0 + rr, y0);
  p.lineTo(x1 - rr, y0);
  p.quadraticCurveTo(x1, y0, x1, y0 + rr);
  p.lineTo(x1, y1 - rr);
  p.quadraticCurveTo(x1, y1, x1 - rr, y1);
  p.lineTo(x0 + rr, y1);
  p.quadraticCurveTo(x0, y1, x0, y1 - rr);
  p.lineTo(x0, y0 + rr);
  p.quadraticCurveTo(x0, y0, x0 + rr, y0);
  return p;
}

/** Explicit circular Path with controlled segment count (keeps large circular cutouts silky while small holes stay lean). */
function circlePath(cx: number, cy: number, r: number, segments: number, ccw = false): Path {
  const p = new Path();
  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const a = ccw ? t * Math.PI * 2 : -t * Math.PI * 2;
    const x = cx + Math.cos(a) * r;
    const y = cy + Math.sin(a) * r;
    if (i === 0) p.moveTo(x, y);
    else p.lineTo(x, y);
  }
  p.closePath();
  return p;
}

/**
 * Extrude a 2D mm-space shape along +Z with a smooth rounded bevel on the front (+Z) cap
 * so rubber keys look soft-touch and domed rather than sharp-edged blocks.
 * Resulting geometry sits with its base at z = 0 and top crown at z = proud * S.
 */
export function extrudeBeveledMm(
  shape: Shape,
  proudMm: number,
  bevelMm = 0.52,
  bevelSegments = 2,
  curveSegments = 5,
): ExtrudeGeometry {
  const b = Math.min(bevelMm, proudMm * 0.44);
  const depthMm = Math.max(0.15, proudMm - b);
  const geo = new ExtrudeGeometry(shape, {
    depth: depthMm,
    bevelEnabled: true,
    bevelThickness: b,
    bevelSize: b * 0.78,
    bevelSegments,
    curveSegments,
  });
  // Shift so back sits at z=0 (ExtrudeGeometry adds bevelThickness on both front and back)
  geo.translate(0, 0, b);
  // Scale from mm to scene units
  geo.scale(S, S, S);
  // Trim overall Z to match proudMm cleanly while keeping smooth top crown
  const pos = geo.getAttribute('position') as BufferAttribute;
  const totalZ = (depthMm + 2 * b) * S;
  const targetZ = proudMm * S;
  const zScale = targetZ / totalZ;
  for (let i = 0; i < pos.count; i++) {
    pos.setZ(i, pos.getZ(i) * zScale);
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
  return geo;
}

/** Standard rounded-rectangle rubber key geometry, centered at local (0, 0), base z=0, top z=proud*S. */
export function makeRectKeyGeo(tracker: DisposableTracker, w: number, h: number, r: number, proud: number): BufferGeometry {
  const bevel = Math.min(0.55, Math.min(w, h) * 0.16, proud * 0.35);
  const innerW = Math.max(0.6, w - bevel * 1.4);
  const innerH = Math.max(0.6, h - bevel * 1.4);
  const shape = roundedRectPath(0, 0, innerW, innerH, Math.max(0.25, r));
  const bevelSegs = proud > 2.2 ? 2 : 1;
  return tracker.track(extrudeBeveledMm(shape, proud, bevel, bevelSegs, 4));
}

/**
 * Annular pie-wedge rubber key for the 4-way rings (Tape 28-31, Disc 36-39, Operation Control 17-20).
 * Centered at the ring origin in XY (caller positions/rotates mesh at ring center).
 */
export function makeRingWedgeGeo(
  tracker: DisposableTracker,
  innerR: number,
  outerR: number,
  dir: 'top' | 'right' | 'bottom' | 'left',
  proud: number,
): BufferGeometry {
  const centerAngles: Record<typeof dir, number> = {
    right: 0,
    top: Math.PI / 2,
    left: Math.PI,
    bottom: -Math.PI / 2,
  };
  const mid = centerAngles[dir];
  const gapRad = 0.16; // crisp gap for the X-cross bezel ribs
  const a0 = mid - Math.PI / 4 + gapRad;
  const a1 = mid + Math.PI / 4 - gapRad;
  const rIn = innerR + 0.55;
  const rOut = outerR - 0.45;
  const steps = 8;

  const shape = new Shape();
  for (let i = 0; i <= steps; i++) {
    const a = a0 + ((a1 - a0) * i) / steps;
    const x = Math.cos(a) * rOut;
    const y = Math.sin(a) * rOut;
    if (i === 0) shape.moveTo(x, y);
    else shape.lineTo(x, y);
  }
  for (let i = steps; i >= 0; i--) {
    const a = a0 + ((a1 - a0) * i) / steps;
    const x = Math.cos(a) * rIn;
    const y = Math.sin(a) * rIn;
    shape.lineTo(x, y);
  }
  shape.closePath();

  return tracker.track(extrudeBeveledMm(shape, proud, 0.5, 1, 3));
}

/**
 * Crescent half-ring rocker key for MASTER VOLUME (21 right +, 22 left -).
 * Centered at the Volume ring origin in XY.
 */
export function makeVolumeArcGeo(
  tracker: DisposableTracker,
  innerR: number,
  outerR: number,
  side: 'left' | 'right',
  proud: number,
): BufferGeometry {
  const gap = 0.12; // vertical separator gap at 12 o'clock and 6 o'clock
  const a0 = side === 'right' ? -Math.PI / 2 + gap : Math.PI / 2 + gap;
  const a1 = side === 'right' ? Math.PI / 2 - gap : (3 * Math.PI) / 2 - gap;
  const rIn = innerR + 0.45;
  const rOut = outerR - 0.5;
  const steps = 12;

  const shape = new Shape();
  for (let i = 0; i <= steps; i++) {
    const a = a0 + ((a1 - a0) * i) / steps;
    const x = Math.cos(a) * rOut;
    const y = Math.sin(a) * rOut;
    if (i === 0) shape.moveTo(x, y);
    else shape.lineTo(x, y);
  }
  for (let i = steps; i >= 0; i--) {
    const a = a0 + ((a1 - a0) * i) / steps;
    const x = Math.cos(a) * rIn;
    const y = Math.sin(a) * rIn;
    shape.lineTo(x, y);
  }
  shape.closePath();

  const geo = extrudeBeveledMm(shape, proud, 0.85, 2, 3);
  // Slight sculptural dome crown across the crescent middle (matches side-view dome at y=1628)
  const pos = geo.getAttribute('position') as BufferAttribute;
  const rMid = ((rIn + rOut) / 2) * S;
  const halfSpan = ((rOut - rIn) / 2) * S;
  for (let i = 0; i < pos.count; i++) {
    const z = pos.getZ(i);
    if (z > proud * S * 0.55) {
      const r = Math.hypot(pos.getX(i), pos.getY(i));
      const nr = Math.min(1, Math.abs(r - rMid) / Math.max(0.001, halfSpan));
      const dome = (1 - nr * nr) * 0.55 * S;
      pos.setZ(i, z + dome);
    }
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
  return tracker.track(geo);
}

/**
 * Curved crescent power key shape in remote-local mm coordinates, concentric with Master Volume ring.
 * Used for both the rubber key (13 SYSTEM POWER ON, 14 STANDBY) and its matching cutout in the lid.
 */
export function makePowerCrescentPath(
  variant: 'top' | 'bottom',
  insetMm: number,
  asPath: true,
): Path;
export function makePowerCrescentPath(
  variant: 'top' | 'bottom',
  insetMm?: number,
  asPath?: false,
): Shape;
export function makePowerCrescentPath(
  variant: 'top' | 'bottom',
  insetMm = 0,
  asPath = false,
): Shape | Path {
  const vx = RINGS_MM.volume.cx;
  const vy = RINGS_MM.volume.cy;
  // Concentric arcs around the Volume ring left side (pi rad = straight left)
  const rInner = RINGS_MM.volume.bezelOuterR + 2.4 + insetMm;
  const rOuter = RINGS_MM.volume.bezelOuterR + 9.6 - insetMm;
  const gapAngle = 0.08 + insetMm * 0.012;
  const spanAngle = 0.50 - insetMm * 0.015;
  const a0 = variant === 'top' ? Math.PI - spanAngle : Math.PI + gapAngle;
  const a1 = variant === 'top' ? Math.PI - gapAngle : Math.PI + spanAngle;
  const steps = 7;

  const p = asPath ? new Path() : new Shape();
  for (let i = 0; i <= steps; i++) {
    const a = a0 + ((a1 - a0) * i) / steps;
    const x = vx + Math.cos(a) * rOuter;
    const y = vy + Math.sin(a) * rOuter;
    if (i === 0) p.moveTo(x, y);
    else p.lineTo(x, y);
  }
  for (let i = steps; i >= 0; i--) {
    const a = a0 + ((a1 - a0) * i) / steps;
    const x = vx + Math.cos(a) * rInner;
    const y = vy + Math.sin(a) * rInner;
    p.lineTo(x, y);
  }
  p.closePath();
  return p;
}

/**
 * Curved/slanted trapezoid power key shape for TV (15, top) and VCR (16, bottom) in remote-local mm.
 * Hugs the outer curve of keys 13 & 14 (matches PDF p.86 Open and Closed views).
 */
export function makePowerTrapPath(variant: 'top' | 'bottom', insetMm: number, asPath: true): Path;
export function makePowerTrapPath(variant: 'top' | 'bottom', insetMm?: number, asPath?: false): Shape;
export function makePowerTrapPath(variant: 'top' | 'bottom', insetMm = 0, asPath = false): Shape | Path {
  const vx = RINGS_MM.volume.cx;
  const vy = RINGS_MM.volume.cy;
  const rInner = RINGS_MM.volume.bezelOuterR + 12.2 + insetMm;
  const rOuter = RINGS_MM.volume.bezelOuterR + 18.8 - insetMm;
  const gapAngle = 0.095 + insetMm * 0.01;
  const spanAngle = 0.34 - insetMm * 0.01;
  const a0 = variant === 'top' ? Math.PI - spanAngle : Math.PI + gapAngle;
  const a1 = variant === 'top' ? Math.PI - gapAngle : Math.PI + spanAngle;
  const steps = 6;

  const p = asPath ? new Path() : new Shape();
  for (let i = 0; i <= steps; i++) {
    const a = a0 + ((a1 - a0) * i) / steps;
    const x = vx + Math.cos(a) * rOuter;
    const y = vy + Math.sin(a) * rOuter;
    if (i === 0) p.moveTo(x, y);
    else p.lineTo(x, y);
  }
  for (let i = steps; i >= 0; i--) {
    const a = a0 + ((a1 - a0) * i) / steps;
    const x = vx + Math.cos(a) * rInner;
    const y = vy + Math.sin(a) * rInner;
    p.lineTo(x, y);
  }
  p.closePath();
  return p;
}

/** Extrude a power key (13, 14, 15, 16) centered at its spec (x, y) in local space. */
export function makePowerKeyGeo(tracker: DisposableTracker, spec: KeySpec): BufferGeometry {
  const raw =
    spec.shape === 'power-crescent'
      ? makePowerCrescentPath(spec.variant === 'bottom' ? 'bottom' : 'top', 0.45, false)
      : makePowerTrapPath(spec.variant === 'bottom' ? 'bottom' : 'top', 0.45, false);
  const geo = extrudeBeveledMm(raw, spec.proud, 0.55, 1, 3);
  geo.translate(-spec.x * S, -spec.y * S, 0);
  return tracker.track(geo);
}

/** Create a flat UV-mapped decal quad for a key's printed legend from the shared KeyLegendAtlas. */
export function makeKeyLegendPlane(
  wMm: number,
  hMm: number,
  uv: KeyCapUvRect,
): BufferGeometry {
  const geo = new PlaneGeometry(wMm * S, hMm * S);
  const uvAttr = geo.getAttribute('uv') as BufferAttribute;
  // PlaneGeometry vertex order: 0=top-left, 1=top-right, 2=bottom-left, 3=bottom-right
  uvAttr.setXY(0, uv.u0, uv.v1);
  uvAttr.setXY(1, uv.u1, uv.v1);
  uvAttr.setXY(2, uv.u0, uv.v0);
  uvAttr.setXY(3, uv.u1, uv.v0);
  uvAttr.needsUpdate = true;
  return geo;
}

/**
 * Full-face sculpted hinged lid (Ref 2, CX680610, pdf p.86 Closed + p.89 Exploded) with real cutouts:
 * - 12 rectangular slots for keys 1..12
 * - 11 narrow vertical light-pipe slits to the left of keys 1..11
 * - 1 rectangular cutout for TRANSMIT indicator
 * - 2 large circular cutouts for Operation Control (17..20) and Master Volume (21..23)
 * - 4 contoured cutouts for Power keys (13, 14, 15, 16)
 *
 * Geometry is built in lid-body mm space (origin at remote XY center, back face at z=0, front at z=lidThickness),
 * with front-face UVs remapped to [0..1] x [0..1] so `drawLidFrontTexture()` lines up pixel-accurately.
 */
export function makeLidGeometry(tracker: DisposableTracker): BufferGeometry {
  const W = BODY_MM.width;
  const H = BODY_MM.height;
  const T = BODY_MM.lidThickness;
  const shape = roundedRectPath(0, 0, W - 0.6, H - 0.6, BODY_MM.cornerRadius);

  // 1. TRANSMIT indicator cutout
  shape.holes.push(
    roundedRectPath(TRANSMIT_LED_MM.cx, TRANSMIT_LED_MM.cy, TRANSMIT_LED_MM.w + 0.9, TRANSMIT_LED_MM.h + 0.9, 0.5, true),
  );

  // 2. Source & Effect keys 1..12 cutouts + 11 light-pipe slits
  for (const k of KEY_SPECS) {
    if (k.group === 'source') {
      shape.holes.push(roundedRectPath(k.x, k.y, k.w + 0.9, k.h + 0.9, 0.7, true));
      if (k.no <= 11) {
        shape.holes.push(roundedRectPath(LID_CHANNEL_MM.slitX, k.y, LID_CHANNEL_MM.slitW, LID_CHANNEL_MM.slitH, 0.2, true));
      }
    }
  }

  // 3. Operation Control circular cutout (24 explicit segments for crisp circular rim)
  shape.holes.push(circlePath(RINGS_MM.opCtrl.cx, RINGS_MM.opCtrl.cy, RINGS_MM.opCtrl.bezelOuterR + 0.45, 24, true));

  // 4. Master Volume circular cutout (26 explicit segments)
  shape.holes.push(circlePath(RINGS_MM.volume.cx, RINGS_MM.volume.cy, RINGS_MM.volume.bezelOuterR + 0.55, 26, true));

  // 5. Four contoured Power key cutouts (13, 14, 15, 16)
  shape.holes.push(makePowerCrescentPath('top', -0.45, true));
  shape.holes.push(makePowerCrescentPath('bottom', -0.45, true));
  shape.holes.push(makePowerTrapPath('top', -0.45, true));
  shape.holes.push(makePowerTrapPath('bottom', -0.45, true));

  const bevel = 0.42;
  const depthMm = Math.max(0.5, T - bevel * 2);
  const geo = new ExtrudeGeometry(shape, {
    depth: depthMm,
    bevelEnabled: true,
    bevelThickness: bevel,
    bevelSize: 0.28,
    bevelSegments: 1,
    curveSegments: 4,
  });
  geo.translate(0, 0, bevel);

  const pos = geo.getAttribute('position') as BufferAttribute;
  const uv = geo.getAttribute('uv') as BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    uv.setXY(i, (x + W / 2) / W, (y + H / 2) / H);
  }
  uv.needsUpdate = true;
  geo.scale(S, S, S);
  geo.computeVertexNormals();

  // Split material groups so ONLY the front (+Z) cap gets printed `lidFace` (mat 0),
  // while the inside back (-Z) cap and side walls get plain molded `lidShell` (mat 1).
  const norm = geo.getAttribute('normal') as BufferAttribute;
  const capGroup = geo.groups[0];
  if (capGroup) {
    let frontStart = capGroup.start;
    let frontEnd = capGroup.start;
    for (let i = capGroup.start; i < capGroup.start + capGroup.count; i += 3) {
      if (norm.getZ(i) > 0.5) {
        if (frontEnd === frontStart) frontStart = i;
        frontEnd = i + 3;
      }
    }
    const wallGroup = geo.groups[1];
    geo.clearGroups();
    if (frontStart > capGroup.start) {
      geo.addGroup(capGroup.start, frontStart - capGroup.start, 1);
    }
    if (frontEnd > frontStart) {
      geo.addGroup(frontStart, frontEnd - frontStart, 0);
    }
    if (frontEnd < capGroup.start + capGroup.count) {
      geo.addGroup(frontEnd, capGroup.start + capGroup.count - frontEnd, 1);
    }
    if (wallGroup) {
      geo.addGroup(wallGroup.start, wallGroup.count, 1);
    }
  }
  return tracker.track(geo);
}

/** Build a conical helical battery contact spring along local +Y (base at y=0, tip at y=lengthMm). */
export function makeCoilSpringGeo(
  rBaseMm: number,
  rTipMm: number,
  lengthMm: number,
  turns = 4.5,
): BufferGeometry {
  const pts: Vector3[] = [];
  const segs = 28;
  for (let i = 0; i <= segs; i++) {
    const t = i / segs;
    const angle = t * turns * Math.PI * 2;
    const r = (rBaseMm + (rTipMm - rBaseMm) * t) * S;
    pts.push(new Vector3(Math.cos(angle) * r, t * lengthMm * S, Math.sin(angle) * r));
  }
  const curve = new CatmullRomCurve3(pts);
  return new TubeGeometry(curve, 32, 0.34 * S, 5, false);
}

/**
 * Reusable geometry pieces for a Phillips-head screw (Ref 7, M1.7 x 13.5 mm, pdf p.89).
 * Oriented along local +X: pan head at x=0 facing +X, threaded shaft extending along -X.
 */
export function makePhillipsScrewParts(
  lengthMm: number = HINGE_MM.screwLength,
  shaftDiaMm: number = HINGE_MM.screwDia,
  headDiaMm: number = HINGE_MM.screwHeadDia,
  includeShaft = true,
): { metal: BufferGeometry[]; dark: BufferGeometry[] } {
  const shaftR = (shaftDiaMm / 2) * S;
  const headR = (headDiaMm / 2) * S;
  const headH = 1.15 * S;
  const shaftL = lengthMm * S;

  const headGeo = new CylinderGeometry(headR * 0.92, headR, headH, 12);
  headGeo.rotateZ(-Math.PI / 2);
  headGeo.translate(headH / 2, 0, 0);

  const slotA = new PlaneGeometry(headR * 1.15, headR * 0.28);
  slotA.rotateY(Math.PI / 2);
  slotA.translate(headH + 0.03 * S, 0, 0);

  const slotB = new PlaneGeometry(headR * 0.28, headR * 1.15);
  slotB.rotateY(Math.PI / 2);
  slotB.translate(headH + 0.035 * S, 0, 0);

  const metal: BufferGeometry[] = [headGeo];
  if (includeShaft) {
    const shaftGeo = new CylinderGeometry(shaftR, shaftR * 0.85, shaftL, 8);
    shaftGeo.rotateZ(Math.PI / 2);
    shaftGeo.translate(-shaftL / 2, 0, 0);
    metal.push(shaftGeo);
  }
  return { metal, dark: [slotA, slotB] };
}

/**
 * Build geometries for a circular 4-way ring bezel (outer rim + X-cross separator + center pill boss)
 * in ring-local coordinates, ready to be merged into a single static Batcher mesh.
 */
export function makeFourWayRingBezelGeos(
  outerR: number,
  innerR: number,
  pillW: number,
  pillH: number,
  heightMm: number,
): BufferGeometry[] {
  const rimShape = new Shape();
  const outerPts = 24;
  for (let i = 0; i <= outerPts; i++) {
    const a = (i / outerPts) * Math.PI * 2;
    const x = Math.cos(a) * outerR;
    const y = Math.sin(a) * outerR;
    if (i === 0) rimShape.moveTo(x, y);
    else rimShape.lineTo(x, y);
  }
  rimShape.holes.push(circlePath(0, 0, innerR, 22, true));
  const rimGeo = extrudeBeveledMm(rimShape, heightMm, 0.28, 1, 3);

  const pillShape = roundedRectPath(0, 0, pillW, pillH, pillH * 0.48);
  const pillGeo = extrudeBeveledMm(pillShape, heightMm * 0.86, 0.35, 1, 4);

  const ribLen = innerR * 1.92;
  const ribShape = roundedRectPath(0, 0, ribLen, 1.35, 0.35);
  const ribA = extrudeBeveledMm(ribShape, heightMm * 0.72, 0.18, 1, 2);
  ribA.rotateZ(Math.PI / 4);
  const ribB = ribA.clone();
  ribB.rotateZ(-Math.PI / 2);

  return [rimGeo, pillGeo, ribA, ribB];
}

/** Build geometries for the sculpted outer bezel and MUTE collar of the Master Volume ring. */
export function makeVolumeRingBezelGeos(): BufferGeometry[] {
  const v = RINGS_MM.volume;

  const rimShape = new Shape();
  const pts = 26;
  for (let i = 0; i <= pts; i++) {
    const a = (i / pts) * Math.PI * 2;
    const x = Math.cos(a) * v.bezelOuterR;
    const y = Math.sin(a) * v.bezelOuterR;
    if (i === 0) rimShape.moveTo(x, y);
    else rimShape.lineTo(x, y);
  }
  rimShape.holes.push(circlePath(0, 0, v.bezelInnerR, 24, true));
  const rimGeo = extrudeBeveledMm(rimShape, 3.25, 0.45, 2, 3);

  const collarShape = new Shape();
  for (let i = 0; i <= 20; i++) {
    const a = (i / 20) * Math.PI * 2;
    const x = Math.cos(a) * (v.muteCollarR + 1.0);
    const y = Math.sin(a) * (v.muteCollarR + 1.0);
    if (i === 0) collarShape.moveTo(x, y);
    else collarShape.lineTo(x, y);
  }
  collarShape.holes.push(circlePath(0, 0, v.muteR + 0.55, 18, true));
  const collarGeo = extrudeBeveledMm(collarShape, 3.35, 0.35, 1, 3);

  const barShape = roundedRectPath(0, 0, 1.4, v.arcOuterR - v.arcInnerR + 0.8, 0.3);
  const barTop = extrudeBeveledMm(barShape, 3.3, 0.2, 1, 2);
  const rMid = (v.arcOuterR + v.arcInnerR) / 2;
  barTop.translate(0, rMid * S, 0);
  const barBot = barTop.clone();
  barBot.translate(0, -2 * rMid * S, 0);

  return [rimGeo, collarGeo, barTop, barBot];
}
