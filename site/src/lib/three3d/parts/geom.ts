/*
 * Self-contained geometry builders, lead-forming helpers, per-material Batcher, and instancing helpers
 * for DSP-A1 3D part previews. Imports only from 'three' and 'three/addons'.
 */
import {
  BoxGeometry,
  BufferAttribute,
  BufferGeometry,
  CatmullRomCurve3,
  CylinderGeometry,
  Euler,
  ExtrudeGeometry,
  Group,
  InstancedMesh,
  LatheGeometry,
  Matrix4,
  Mesh,
  Path,
  Quaternion,
  Shape,
  TubeGeometry,
  Vector2,
  Vector3,
  type Material,
  type Object3D,
} from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export function xf(
  x = 0,
  y = 0,
  z = 0,
  rx = 0,
  ry = 0,
  rz = 0,
  sx = 1,
  sy = sx,
  sz = sx,
): Matrix4 {
  return new Matrix4().compose(
    new Vector3(x, y, z),
    new Quaternion().setFromEuler(new Euler(rx, ry, rz)),
    new Vector3(sx, sy, sz),
  );
}

/** Rounded box (or plain box when r <= 0). */
export function rbox(w: number, h: number, d: number, r = 0, seg = 3): BufferGeometry {
  if (r <= 0) return new BoxGeometry(w, h, d);
  const clamped = Math.min(r, w * 0.45, h * 0.45, d * 0.45);
  return new RoundedBoxGeometry(w, h, d, seg, clamped);
}

/** Lathe around Y from [radius, y] pairs, with height-linear V UVs so bands and sleeve text never stretch. */
export function latheY(profile: readonly [number, number][], segments = 28): BufferGeometry {
  const pts = profile.map(([r, y]) => new Vector2(Math.max(0, r), y));
  const geom = new LatheGeometry(pts, segments);
  // Remap V strictly linearly with Y height so clustered bevel/crimp vertices do not distort textures
  let minY = Infinity;
  let maxY = -Infinity;
  for (const [, y] of profile) {
    if (y < minY) minY = y;
    if (y > maxY) maxY = y;
  }
  const span = maxY - minY;
  const pos = geom.getAttribute('position');
  const uv = geom.getAttribute('uv');
  if (span > 1e-6 && pos && uv) {
    for (let i = 0; i < pos.count; i++) {
      uv.setY(i, (pos.getY(i) - minY) / span);
    }
    uv.needsUpdate = true;
  }
  return geom;
}

/** Rounded rectangle 2D shape centred at (0,0). */
export function roundedRectShape(w: number, h: number, r: number): Shape {
  const s = new Shape();
  const x = -w / 2;
  const y = -h / 2;
  const cr = Math.min(r, w / 2, h / 2);
  s.moveTo(x + cr, y);
  s.lineTo(x + w - cr, y);
  s.quadraticCurveTo(x + w, y, x + w, y + cr);
  s.lineTo(x + w, y + h - cr);
  s.quadraticCurveTo(x + w, y + h, x + w - cr, y + h);
  s.lineTo(x + cr, y + h);
  s.quadraticCurveTo(x, y + h, x, y + h - cr);
  s.lineTo(x, y + cr);
  s.quadraticCurveTo(x, y, x + cr, y);
  return s;
}

/** Stadium (oval-ended pill) 2D shape centred at (0,0), width w >= height h. */
export function stadiumShape(w: number, h: number): Shape {
  const r = Math.min(w, h) / 2;
  const straight = Math.max(0, w - 2 * r) / 2;
  const s = new Shape();
  s.absarc(straight, 0, r, -Math.PI / 2, Math.PI / 2, false);
  s.absarc(-straight, 0, r, Math.PI / 2, (3 * Math.PI) / 2, false);
  s.closePath();
  return s;
}

/** Add a circular hole to a 2D Shape. */
export function addCircleHole(shape: Shape, cx: number, cy: number, radius: number, segments = 20): void {
  const hole = new Path();
  hole.absarc(cx, cy, radius, 0, Math.PI * 2, true);
  // Ensure clean tessellation
  void segments;
  shape.holes.push(hole);
}

/** Extrude a 2D shape centred on Z in [-depth/2, +depth/2] with optional bevel. */
export function extrudeCenteredZ(
  shape: Shape,
  depth: number,
  bevel = 0,
  curveSegments = 16,
): BufferGeometry {
  const b = Math.min(bevel, depth * 0.35);
  const innerDepth = Math.max(0.001, depth - 2 * b);
  const g = new ExtrudeGeometry(shape, {
    depth: innerDepth,
    bevelEnabled: b > 0,
    bevelThickness: b,
    bevelSize: b,
    bevelSegments: b > 0 ? 2 : 0,
    curveSegments,
  });
  g.translate(0, 0, -innerDepth / 2);
  return g;
}

/**
 * Smooth bent wire lead along a list of 3D waypoints, capped at both ends.
 * Great for axial resistor/diode bent leads, radial capacitor bends, and crystal wires.
 */
export function bentWire(points: readonly Vector3[], radius: number, tubularSegments = 20, radialSegments = 10): BufferGeometry {
  const curve = new CatmullRomCurve3([...points], false, 'catmullrom', 0.15);
  const tube = new TubeGeometry(curve, tubularSegments, radius, radialSegments, false);
  const parts: BufferGeometry[] = [tube];
  // Add small end caps so wire tips are solid
  const up = new Vector3(0, 1, 0);
  const startCap = new CylinderGeometry(radius, radius * 0.85, radius * 0.8, radialSegments);
  const startQ = new Quaternion().setFromUnitVectors(up, curve.getTangent(0).normalize());
  startCap.applyMatrix4(new Matrix4().compose(points[0]!, startQ, new Vector3(1, 1, 1)));
  parts.push(startCap);

  const endIdx = points.length - 1;
  const endCap = new CylinderGeometry(radius * 0.85, radius, radius * 0.8, radialSegments);
  const endQ = new Quaternion().setFromUnitVectors(up, curve.getTangent(1).normalize());
  endCap.applyMatrix4(new Matrix4().compose(points[endIdx]!, endQ, new Vector3(1, 1, 1)));
  parts.push(endCap);

  const merged = safeMerge(parts);
  for (const p of parts) p.dispose();
  return merged;
}

/**
 * Axial bent lead (exits horizontally along ±X from body end, curves smoothly 90 degrees downward).
 */
export function axialLead(
  signX: 1 | -1,
  bodyHalfLen: number,
  pitchHalf: number,
  bodyCenterY: number,
  tipY: number,
  radius: number,
): BufferGeometry {
  const bendR = Math.min(Math.max(radius * 2.2, (pitchHalf - bodyHalfLen) * 0.65), 0.14);
  const startX = signX * (bodyHalfLen - radius * 0.5);
  const bendStartX = signX * Math.max(bodyHalfLen + radius * 0.2, pitchHalf - bendR);
  const targetX = signX * pitchHalf;
  const pts = [
    new Vector3(startX, bodyCenterY, 0),
    new Vector3(bendStartX, bodyCenterY, 0),
    new Vector3(targetX - signX * bendR * 0.25, bodyCenterY - bendR * 0.25, 0),
    new Vector3(targetX, bodyCenterY - bendR, 0),
    new Vector3(targetX, (bodyCenterY - bendR + tipY) * 0.5, 0),
    new Vector3(targetX, tipY, 0),
  ];
  return bentWire(pts, radius, 18, 10);
}

/**
 * Stepped flat through-hole transistor or IC leg (wider upper shoulder tapering to narrow solder tip).
 * Origin at top of shoulder, extends down along -Y.
 */
export function steppedPin(
  shoulderW: number,
  shoulderH: number,
  pinW: number,
  totalLen: number,
  thickness: number,
): BufferGeometry {
  const s = new Shape();
  const sw = shoulderW / 2;
  const pw = pinW / 2;
  const taperH = Math.min(shoulderH * 0.35, 0.08);
  const tipH = Math.min(pinW * 0.6, 0.06);
  s.moveTo(-sw, 0);
  s.lineTo(sw, 0);
  s.lineTo(sw, -shoulderH);
  s.lineTo(pw, -(shoulderH + taperH));
  s.lineTo(pw, -(totalLen - tipH));
  s.lineTo(pw * 0.55, -totalLen);
  s.lineTo(-pw * 0.55, -totalLen);
  s.lineTo(-pw, -(totalLen - tipH));
  s.lineTo(-pw, -(shoulderH + taperH));
  s.lineTo(-sw, -shoulderH);
  s.closePath();
  return extrudeCenteredZ(s, thickness, 0, 4);
}

/**
 * Authentic DIP/SDIP IC leg that exits horizontally from the epoxy body wall along +Z by `reachZ`,
 * bends 90 degrees downward into a wide upper shoulder, then tapers to a narrow solder pin.
 * Origin sits at the body-wall exit (x=0, y=0, z=0); leg drops along -Y by `totalLen`.
 */
export function dipSideLeg(
  reachZ: number,
  shoulderW: number,
  shoulderH: number,
  pinW: number,
  totalLen: number,
  thickness: number,
): BufferGeometry {
  const horiz = new BoxGeometry(shoulderW, thickness, reachZ + thickness * 0.6);
  horiz.translate(0, -thickness * 0.5, reachZ * 0.5);
  const vert = steppedPin(shoulderW, shoulderH, pinW, totalLen, thickness);
  vert.translate(0, 0, reachZ);
  const merged = safeMerge([horiz, vert]);
  horiz.dispose();
  vert.dispose();
  return merged;
}

/**
 * Gull-wing SMD IC lead extending outward along +Z (x = width, y = drops from yStart to 0).
 * Base at (0, yStart, 0), outer foot rests at y = thickness/2.
 */
export function gullWingLead(
  leadW: number,
  thickness: number,
  yStart: number,
  reachOut: number,
): BufferGeometry {
  const shoulderZ = reachOut * 0.28;
  const kneeZ = reachOut * 0.52;
  const footZ = reachOut;
  const pts = [
    new Vector3(0, yStart, -thickness * 0.5),
    new Vector3(0, yStart, shoulderZ),
    new Vector3(0, yStart * 0.5, (shoulderZ + kneeZ) * 0.5),
    new Vector3(0, thickness * 0.65, kneeZ),
    new Vector3(0, thickness * 0.5, footZ),
  ];
  // Build clean flat ribbon from extruded side profile in YZ plane, rotated so width is along X
  const s = new Shape();
  const ht = thickness / 2;
  // Upper profile
  s.moveTo(pts[0]!.z, pts[0]!.y + ht);
  for (let i = 1; i < pts.length; i++) {
    s.lineTo(pts[i]!.z, pts[i]!.y + ht);
  }
  // End cap
  s.lineTo(pts[pts.length - 1]!.z, pts[pts.length - 1]!.y - ht);
  // Lower profile backwards
  for (let i = pts.length - 2; i >= 0; i--) {
    s.lineTo(pts[i]!.z, pts[i]!.y - ht);
  }
  s.closePath();
  const g = new ExtrudeGeometry(s, { depth: leadW, bevelEnabled: false, curveSegments: 4 });
  // Extrude is along +Z in local shape space (X=z_out, Y=y_up, Z=leadW).
  // Rotate -90 deg around Y so local X -> +Z, local Z -> -X, then center X.
  g.translate(0, 0, -leadW / 2);
  g.rotateY(-Math.PI / 2);
  return g;
}

/** Normalise attributes so mergeGeometries never fails on index/UV mismatches. */
function normalizeForMerge(g: BufferGeometry): BufferGeometry {
  const out = g.index ? g.toNonIndexed() : g.clone();
  if (!out.getAttribute('normal')) out.computeVertexNormals();
  if (!out.getAttribute('uv')) {
    const count = out.getAttribute('position').count;
    out.setAttribute('uv', new BufferAttribute(new Float32Array(count * 2), 2));
  }
  // Keep only position, normal, uv so every geometry in a batch has identical attribute keys
  for (const key of Object.keys(out.attributes)) {
    if (key !== 'position' && key !== 'normal' && key !== 'uv') {
      out.deleteAttribute(key);
    }
  }
  return out;
}

export function safeMerge(geoms: readonly BufferGeometry[]): BufferGeometry {
  const norm = geoms.map(normalizeForMerge);
  const merged = mergeGeometries(norm, false);
  for (const n of norm) n.dispose();
  if (!merged) throw new Error('Failed to merge geometries in parts builder');
  return merged;
}

/**
 * Merges static geometry chunks by Material so each part renders in just a few draw calls.
 */
export class PartBatcher {
  private buckets = new Map<Material, BufferGeometry[]>();

  add(material: Material, geom: BufferGeometry, matrix?: Matrix4): this {
    const g = normalizeForMerge(geom);
    if (matrix) g.applyMatrix4(matrix);
    geom.dispose();
    const list = this.buckets.get(material);
    if (list) list.push(g);
    else this.buckets.set(material, [g]);
    return this;
  }

  build(parent: Group, namePrefix = 'mesh'): Mesh[] {
    const meshes: Mesh[] = [];
    let idx = 0;
    for (const [mat, list] of this.buckets) {
      if (list.length === 0) continue;
      const merged = list.length === 1 ? list[0]! : mergeGeometries(list, false);
      if (list.length > 1) {
        for (const g of list) g.dispose();
      }
      if (!merged) continue;
      const mesh = new Mesh(merged, mat);
      mesh.name = `${namePrefix}-${idx++}`;
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      parent.add(mesh);
      meshes.push(mesh);
    }
    this.buckets.clear();
    return meshes;
  }
}

/** Build an InstancedMesh for repeated identical parts (e.g. 64..128 QFP/DIP/SOP leads in 1 draw call). */
export function buildInstanced(
  geom: BufferGeometry,
  material: Material,
  matrices: readonly Matrix4[],
  name = 'instanced-leads',
): InstancedMesh {
  const mesh = new InstancedMesh(geom, material, matrices.length);
  mesh.name = name;
  for (let i = 0; i < matrices.length; i++) {
    mesh.setMatrixAt(i, matrices[i]!);
  }
  mesh.instanceMatrix.needsUpdate = true;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

/** Count rendered triangles and draw calls inside a Group (matches renderer.info for static + instanced meshes). */
export function measureGroupStats(root: Object3D): { triangles: number; drawCalls: number } {
  let triangles = 0;
  let drawCalls = 0;
  root.traverse((obj) => {
    if (obj instanceof InstancedMesh) {
      drawCalls += 1;
      const g = obj.geometry;
      const per = g.index ? g.index.count / 3 : (g.getAttribute('position')?.count ?? 0) / 3;
      triangles += Math.round(per * obj.count);
    } else if (obj instanceof Mesh) {
      drawCalls += 1;
      const g = obj.geometry;
      const per = g.index ? g.index.count / 3 : (g.getAttribute('position')?.count ?? 0) / 3;
      triangles += Math.round(per);
    }
  });
  return { triangles, drawCalls };
}
