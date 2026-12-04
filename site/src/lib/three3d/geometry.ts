/*
 * Geometry helpers for procedural models: rounded and bevelled shapes, lathes, Phillips screw heads,
 * a Batcher that merges static parts per material (few draw calls), and an instancing helper.
 * All sizes are in scene units; the caller converts (the DSP-A1 unit uses 1 mm = 0.01).
 */
import {
  BoxGeometry,
  BufferAttribute,
  BufferGeometry,
  CylinderGeometry,
  Euler,
  ExtrudeGeometry,
  InstancedMesh,
  LatheGeometry,
  Matrix4,
  Mesh,
  Quaternion,
  Shape,
  Vector2,
  Vector3,
  type Color,
  type Material,
  type Object3D,
} from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

/** A transform from position, Euler rotation (radians, XYZ) and scale. */
export function xf(x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx): Matrix4 {
  return new Matrix4().compose(new Vector3(x, y, z), new Quaternion().setFromEuler(new Euler(rx, ry, rz)), new Vector3(sx, sy, sz));
}

/** Box with rounded edges (r > 0) or a plain box. */
export function rbox(w: number, h: number, d: number, r = 0, seg = 2): BufferGeometry {
  return r > 0 ? new RoundedBoxGeometry(w, h, d, seg, Math.min(r, w / 2, h / 2, d / 2)) : new BoxGeometry(w, h, d);
}

/** Rounded rectangle outline centred on the origin. */
export function roundedRect(w: number, h: number, r: number): Shape {
  const s = new Shape();
  const x = -w / 2;
  const y = -h / 2;
  r = Math.min(r, w / 2, h / 2);
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y);
  s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h);
  s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r);
  s.quadraticCurveTo(x, y, x + r, y);
  return s;
}

/**
 * A key or plate: rounded rectangle extruded along +z with a chamfer (bevel) on the front edge.
 * The back face sits at z = 0 and the front at z = depth.
 */
export function bevelKey(w: number, h: number, depth: number, r: number, bevel: number): BufferGeometry {
  const b = Math.min(bevel, depth * 0.45, w / 4, h / 4);
  const g = new ExtrudeGeometry(roundedRect(w - 2 * b, h - 2 * b, Math.max(0, r - b)), {
    depth: Math.max(0.0001, depth - b),
    bevelEnabled: true,
    bevelThickness: b,
    bevelSize: b,
    bevelOffset: 0,
    bevelSegments: 2,
    curveSegments: 4,
  });
  // the extrude bevel adds b on both faces: shift so the back face is at z = 0
  g.translate(0, 0, b);
  g.scale(1, 1, depth / (depth + b));
  return g;
}

/** Lathe round the y axis from [radius, y] pairs. Rotate it to face +z with `.rotateX(Math.PI / 2)`. */
export function lathe(profile: [number, number][], segments = 32): BufferGeometry {
  return new LatheGeometry(profile.map(([r, y]) => new Vector2(Math.max(0, r), y)), segments);
}

/** Lathe facing +z: profile [radius, z]. */
export function latheZ(profile: [number, number][], segments = 32): BufferGeometry {
  const g = lathe(profile, segments);
  g.rotateX(Math.PI / 2);
  return g;
}

export function cylZ(r: number, depth: number, segments = 24, rBack = r): BufferGeometry {
  const g = new CylinderGeometry(r, rBack, depth, segments);
  g.rotateX(Math.PI / 2);
  g.translate(0, 0, depth / 2);
  return g;
}

/**
 * A pan-head Phillips screw facing +z, head radius r: the head (dome) and the cross recess as two
 * geometries so the cross can take a dark material. The head's back face is at z = 0.
 */
export function phillips(r: number, h = r * 0.55, segments = 20): { head: BufferGeometry; cross: BufferGeometry } {
  const head = latheZ([[0, h], [r * 0.55, h * 0.96], [r * 0.85, h * 0.78], [r, h * 0.4], [r, 0], [0, 0]].reverse() as [number, number][], segments);
  const a = new BoxGeometry(r * 1.15, r * 0.24, h * 0.5);
  const b = new BoxGeometry(r * 0.24, r * 1.15, h * 0.5);
  const cross = mergeGeometries([a, b])!;
  a.dispose();
  b.dispose();
  cross.translate(0, 0, h * 0.82);
  return { head, cross };
}

type Placement = Matrix4 | { x?: number; y?: number; z?: number; rx?: number; ry?: number; rz?: number; s?: number };
const toMatrix = (p?: Placement) =>
  !p ? new Matrix4() : p instanceof Matrix4 ? p : xf(p.x, p.y, p.z, p.rx, p.ry, p.rz, p.s ?? 1);

/**
 * Collects static parts and merges them per material into one mesh each. Build one batch per assembly that
 * moves on its own (lid, door, a board), so assemblies stay animatable while draw calls stay few.
 */
export class Batcher {
  private buckets = new Map<Material, BufferGeometry[]>();
  private owned: BufferGeometry[] = [];

  /** Register a template geometry to dispose after build(). Returns it. */
  own<T extends BufferGeometry>(g: T): T {
    this.owned.push(g);
    return g;
  }

  /** Add a copy of `geo` with a transform. The template is not modified. */
  add(geo: BufferGeometry, mat: Material, at?: Placement): this {
    const g = geo.clone().applyMatrix4(toMatrix(at));
    let list = this.buckets.get(mat);
    if (!list) this.buckets.set(mat, (list = []));
    list.push(g);
    return this;
  }

  get size() {
    let n = 0;
    for (const l of this.buckets.values()) n += l.length;
    return n;
  }

  /** Merge and add one mesh per material to `parent`. Returns the meshes. */
  build(parent: Object3D, name = ''): Mesh[] {
    const out: Mesh[] = [];
    for (const [mat, list] of this.buckets) this.flush(parent, name, mat, list, out);
    this.finish();
    return out;
  }

  /**
   * The same as build(), with `await tick()` (a stage `slicer()`) between materials, so a big batch never makes
   * one long task.
   */
  async buildSliced(parent: Object3D, name: string, tick: () => Promise<void>): Promise<Mesh[]> {
    const out: Mesh[] = [];
    for (const [mat, list] of this.buckets) {
      await tick();
      this.flush(parent, name, mat, list, out);
    }
    this.finish();
    return out;
  }

  private flush(parent: Object3D, name: string, mat: Material, list: BufferGeometry[], out: Mesh[]) {
    // the copies are ours: merge them in place instead of cloning them again
    const merged = mergeAll(list, true);
    for (const g of list) g.dispose();
    if (!merged) return;
    // computed here, in the build slices, instead of all at once in the first frame (frustum culling)
    merged.computeBoundingSphere();
    const m = new Mesh(merged, mat);
    m.name = name;
    parent.add(m);
    out.push(m);
  }

  private finish() {
    this.buckets.clear();
    for (const g of this.owned) g.dispose();
    this.owned = [];
  }
}

/**
 * Merge geometries with only position, normal and uv kept; mixes indexed and non-indexed safely.
 * `inPlace`: the inputs are throwaway copies that may be modified (saves a clone of each).
 */
export function mergeAll(list: BufferGeometry[], inPlace = false): BufferGeometry | null {
  if (!list.length) return null;
  const anyNonIndexed = list.some((g) => !g.index);
  const made: BufferGeometry[] = [];
  const clean = list.map((g) => {
    const x = anyNonIndexed && g.index ? g.toNonIndexed() : inPlace ? g : g.clone();
    if (x !== g) made.push(x);
    for (const k of Object.keys(x.attributes)) if (k !== 'position' && k !== 'normal' && k !== 'uv') x.deleteAttribute(k);
    if (!x.attributes.normal) x.computeVertexNormals();
    if (!x.attributes.uv) x.setAttribute('uv', new BufferAttribute(new Float32Array(x.attributes.position!.count * 2), 2));
    x.clearGroups();
    return x;
  });
  const merged = mergeGeometries(clean, false);
  for (const g of made) g.dispose();
  return merged;
}

/** One InstancedMesh for many copies of a part. */
export function instanced(geo: BufferGeometry, mat: Material, placements: Placement[], colors?: Color[]): InstancedMesh {
  const m = new InstancedMesh(geo, mat, Math.max(1, placements.length));
  m.count = placements.length;
  placements.forEach((p, i) => m.setMatrixAt(i, toMatrix(p)));
  if (colors) colors.forEach((c, i) => m.setColorAt(i, c));
  m.instanceMatrix.needsUpdate = true;
  m.computeBoundingSphere();
  return m;
}
