/*
 * The 3D stage: renderer, scene, camera, studio environment and lights, contact shadow, and a render-on-demand
 * loop. Load it lazily (it imports three).
 *
 * - A frame is drawn only when something asks for one (`kick()`, or an `onFrame` callback that returns true).
 * - The loop stops while the canvas is off screen (IntersectionObserver) or the tab is hidden.
 * - DPR is capped at 2. Light and dark themes change exposure and the shadow strength.
 * - `dispose()` frees every geometry, material and texture reachable from the scene, everything passed to
 *   `track()`, the environment map and the WebGL context.
 */
import {
  ACESFilmicToneMapping,
  CanvasTexture,
  DirectionalLight,
  EquirectangularReflectionMapping,
  HemisphereLight,
  InstancedMesh,
  Material,
  Mesh,
  MeshBasicMaterial,
  Object3D,
  PerspectiveCamera,
  PlaneGeometry,
  PMREMGenerator,
  RepeatWrapping,
  Scene,
  SRGBColorSpace,
  Texture,
  WebGLRenderer,
  type BufferGeometry,
  type WebGLRenderTarget,
} from 'three';
import { drawShadow, drawStudio } from './textures.ts';

export const yieldToMain = () => new Promise<void>((r) => setTimeout(r, 0));

/**
 * A time-sliced yield for long builds: `const tick = slicer(); ... await tick();` yields to the main thread only
 * when more than `budget` ms passed since the last yield, so it is cheap to call often (inside loops).
 */
export function slicer(budget = 12) {
  let t = performance.now();
  return async () => {
    if (performance.now() - t < budget) return;
    await yieldToMain();
    t = performance.now();
  };
}

/** Return true while still animating (render every frame), 'slow' for idle motion (about 30 fps), else nothing. */
export type FrameCallback = (t: number, dt: number) => boolean | 'slow' | void;

export interface StageOptions {
  canvas: HTMLCanvasElement;
  /** Vertical field of view in degrees. Default 24 (a long lens flatters product shots). */
  fov?: number;
  near?: number;
  far?: number;
  /** Studio environment map and key/rim/fill lights. Default true. */
  studio?: boolean;
  envIntensity?: number;
  /** Contact shadow under the object: footprint size in scene units, or false. */
  shadow?: { width: number; depth: number; y?: number } | false;
  reducedMotion?: boolean;
  /** Called after the WebGL context is lost (the view should fall back to its poster). */
  onLost?: () => void;
  maxDpr?: number;
}

export interface Stage {
  readonly renderer: WebGLRenderer;
  readonly scene: Scene;
  readonly camera: PerspectiveCamera;
  readonly canvas: HTMLCanvasElement;
  readonly reducedMotion: boolean;
  /** CSS px size of the canvas. */
  readonly size: { width: number; height: number };
  /** Register anything with a dispose() that is not reachable from the scene. */
  track<T extends { dispose(): void }>(x: T): T;
  /** Wrap a canvas as a texture (sRGB by default, anisotropy 8) and track it. */
  texture(c: HTMLCanvasElement, o?: { srgb?: boolean; repeat?: boolean; aniso?: number }): CanvasTexture;
  onFrame(cb: FrameCallback): () => void;
  /** Runs after every rendered frame (project hotspots here). */
  onRender(cb: () => void): () => void;
  onResize(cb: (width: number, height: number) => void): () => void;
  /** Ask for a frame. */
  kick(): void;
  /** Render immediately, outside the loop (e.g. a texture changed while idle). */
  renderNow(): void;
  /** Not disposed, on screen and the tab visible. */
  running(): boolean;
  /**
   * Hold back frames (e.g. while the scene is still being built or warmed): `kick()` only remembers the request
   * until every hold is released. Returns the release function. `warm()` holds for you.
   */
  hold(): () => void;
  /**
   * Compile shaders, draw each part once on its own and upload textures, in small tasks, so neither the first
   * frame nor the first interaction stalls. Pass sibling groups (not nested ones) for the per-part draw.
   */
  warm(parts: Object3D[], textures?: Texture[]): Promise<void>;
  setShadowOpacity(light: number, dark: number): void;
  dispose(): void;
}

export async function createStage(o: StageOptions): Promise<Stage> {
  const disposables: { dispose(): void }[] = [];
  const track = <T extends { dispose(): void }>(x: T) => (disposables.push(x), x);
  const reduced = Boolean(o.reducedMotion);

  const renderer = new WebGLRenderer({ canvas: o.canvas, antialias: true, alpha: true, powerPreference: 'default' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, o.maxDpr ?? 2));
  renderer.toneMapping = ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.setClearColor(0x000000, 0);
  const scene = new Scene();
  const camera = new PerspectiveCamera(o.fov ?? 24, 1, o.near ?? 0.05, o.far ?? 60);
  await yieldToMain();

  if (o.studio !== false) {
    const studio = new CanvasTexture(drawStudio());
    studio.mapping = EquirectangularReflectionMapping;
    studio.colorSpace = SRGBColorSpace;
    const envRT = await pmremSliced(renderer, studio);
    studio.dispose();
    scene.environment = envRT.texture;
    scene.environmentIntensity = o.envIntensity ?? 1.15;
    track(envRT);
    const key = new DirectionalLight(0xfff6ea, 2.2);
    key.position.set(-3, 5, 5);
    const rim = new DirectionalLight(0xdce8ff, 2.4);
    rim.position.set(4, 3.5, -5);
    const fill = new HemisphereLight(0xe8ecf2, 0x101010, 0.35);
    scene.add(key, rim, fill);
    await yieldToMain();
  }

  let shadowMat: MeshBasicMaterial | null = null;
  let shadowOpacity = { light: 0.34, dark: 0.62 };
  if (o.shadow) {
    const t = track(new CanvasTexture(drawShadow()));
    shadowMat = new MeshBasicMaterial({ color: 0x000000, alphaMap: t, transparent: true, opacity: 0.5, depthWrite: false });
    const sh = new Mesh(new PlaneGeometry(o.shadow.width, o.shadow.depth), shadowMat);
    sh.rotation.x = -Math.PI / 2;
    sh.position.y = o.shadow.y ?? 0.003;
    sh.renderOrder = -1;
    scene.add(sh);
  }

  const size = { width: 1, height: 1 };
  const frames = new Set<FrameCallback>();
  const renders = new Set<() => void>();
  const resizes = new Set<(w: number, h: number) => void>();
  let raf = 0;
  let last = 0;
  let lastRender = 0;
  let visible = true;
  let disposed = false;
  let holds = 0;
  let wanted = false;

  const running = () => visible && !document.hidden && !disposed;
  const kick = () => {
    if (holds > 0) {
      wanted = true;
      return;
    }
    if (!raf && running()) raf = requestAnimationFrame(frame);
  };
  const hold = () => {
    holds++;
    let done = false;
    return () => {
      if (done) return;
      done = true;
      holds--;
      if (holds === 0 && wanted) {
        wanted = false;
        kick();
      }
    };
  };
  const render = () => {
    renderer.render(scene, camera);
    for (const cb of renders) cb();
  };

  function frame(t: number) {
    raf = 0;
    if (disposed) return;
    if (holds > 0) {
      wanted = true;
      return;
    }
    const dt = Math.min(0.05, last ? (t - last) / 1000 : 0.016);
    last = t;
    let moving = false;
    let slow = false;
    for (const cb of frames) {
      const r = cb(t, dt);
      if (r === true) moving = true;
      else if (r === 'slow') slow = true;
    }
    // idle motion renders at about 30 fps to save power; real motion renders every frame
    if (moving || !slow || t - lastRender > 32) {
      render();
      lastRender = t;
    }
    if (moving || slow) kick();
    else last = 0;
  }

  const setSize = () => {
    const r = o.canvas.getBoundingClientRect();
    size.width = Math.max(1, r.width);
    size.height = Math.max(1, r.height);
    renderer.setSize(size.width, size.height, false);
    camera.aspect = size.width / size.height;
    camera.updateProjectionMatrix();
    for (const cb of resizes) cb(size.width, size.height);
  };

  const io = new IntersectionObserver((entries) => {
    visible = entries.some((en) => en.isIntersecting);
    if (visible) kick();
  });
  io.observe(o.canvas);
  const onVis = () => kick();
  document.addEventListener('visibilitychange', onVis);
  const ro = new ResizeObserver(() => {
    setSize();
    kick();
  });
  ro.observe(o.canvas);
  const applyTheme = () => {
    const light = document.documentElement.dataset.theme === 'light';
    if (shadowMat) shadowMat.opacity = light ? shadowOpacity.light : shadowOpacity.dark;
    renderer.toneMappingExposure = light ? 1.0 : 1.08;
    kick();
  };
  const mo = new MutationObserver(applyTheme);
  mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'data-hc'] });
  applyTheme();
  const onLost = (e: Event) => {
    e.preventDefault();
    o.onLost?.();
  };
  o.canvas.addEventListener('webglcontextlost', onLost);
  setSize();
  const maxAniso = renderer.capabilities.getMaxAnisotropy() || 1;

  /** warm() without the hold: compile per material, then draw a few meshes at a time, each step its own task. */
  async function warmParts(parts: Object3D[], textures: Texture[]) {
    const tick = slicer(8);
    // hidden objects are made visible for the warm-up so opening them later does not stall
    const hidden: Object3D[] = [];
    const meshes: Object3D[] = [];
    for (const p of parts) p.traverse((ob) => {
      if (!ob.visible) {
        hidden.push(ob);
        ob.visible = true;
      }
      const m = ob as Mesh;
      if (m.isMesh || (ob as Object3D & { isLine?: boolean }).isLine) meshes.push(ob);
    });
    const restore = () => {
      for (const ob of hidden) ob.visible = false;
    };
    // 1. programs, one material at a time (a whole assembly at once made one long task)
    const seen = new Set<Material>();
    for (const ob of meshes) {
      if (disposed) return restore();
      const mats = ([] as Material[]).concat((ob as Mesh).material ?? []);
      if (mats.every((m) => seen.has(m))) continue;
      mats.forEach((m) => seen.add(m));
      renderer.compile(ob, camera, scene);
      await tick();
    }
    if (disposed) return restore();
    await renderer.compileAsync(scene, camera);
    await yieldToMain();
    // 2. draw a few meshes at a time (culling off): buffers upload and programs finish their first-use setup
    //    in small tasks instead of all in the first visible frame
    const culled: Object3D[] = [];
    scene.traverse((ob) => {
      if (ob.frustumCulled) {
        ob.frustumCulled = false;
        culled.push(ob);
      }
    });
    const shown = meshes.map((ob) => ob.visible);
    for (const ob of meshes) ob.visible = false;
    const CHUNK = 6;
    for (let i = 0; i < meshes.length; i += CHUNK) {
      if (disposed) break;
      const chunk = meshes.slice(i, i + CHUNK);
      for (const ob of chunk) ob.visible = true;
      renderer.render(scene, camera);
      for (const ob of chunk) ob.visible = false;
      await yieldToMain();
    }
    meshes.forEach((ob, k) => (ob.visible = shown[k]!));
    for (const ob of culled) ob.frustumCulled = true;
    restore();
    if (disposed) return;
    // 3. bounding spheres for frustum culling, here in slices rather than in the first visible frame
    const geos: BufferGeometry[] = [];
    scene.traverse((ob) => {
      const g = (ob as Mesh).geometry;
      if (g && !g.boundingSphere && !(ob instanceof InstancedMesh)) geos.push(g);
    });
    for (const g of geos) {
      g.computeBoundingSphere();
      await tick();
    }
    for (const t of textures) {
      if (disposed) return;
      renderer.initTexture(t);
      await yieldToMain();
    }
  }

  const stage: Stage = {
    renderer,
    scene,
    camera,
    canvas: o.canvas,
    reducedMotion: reduced,
    size,
    track,
    texture(c, opt = {}) {
      const t = track(new CanvasTexture(c));
      if (opt.srgb !== false) t.colorSpace = SRGBColorSpace;
      t.anisotropy = Math.min(opt.aniso ?? 8, maxAniso);
      if (opt.repeat) t.wrapS = t.wrapT = RepeatWrapping;
      return t;
    },
    onFrame(cb) {
      frames.add(cb);
      kick();
      return () => frames.delete(cb);
    },
    onRender(cb) {
      renders.add(cb);
      return () => renders.delete(cb);
    },
    onResize(cb) {
      resizes.add(cb);
      cb(size.width, size.height);
      return () => resizes.delete(cb);
    },
    kick,
    renderNow() {
      if (!disposed && !raf) render();
    },
    running,
    hold,
    async warm(parts, textures = []) {
      const release = hold();
      try {
        await warmParts(parts, textures);
      } finally {
        release();
      }
    },
    setShadowOpacity(light, dark) {
      shadowOpacity = { light, dark };
      applyTheme();
    },
    dispose() {
      if (disposed) return;
      disposed = true;
      cancelAnimationFrame(raf);
      io.disconnect();
      ro.disconnect();
      mo.disconnect();
      document.removeEventListener('visibilitychange', onVis);
      o.canvas.removeEventListener('webglcontextlost', onLost);
      frames.clear();
      renders.clear();
      resizes.clear();
      disposeTree(scene);
      for (const x of disposables) x.dispose();
      renderer.dispose();
      renderer.forceContextLoss();
    },
  };
  return stage;
}

/** Dispose every geometry, material and material texture under `root` (each once). */
export function disposeTree(root: Object3D) {
  const geos = new Set<BufferGeometry>();
  const mats = new Set<Material>();
  root.traverse((ob) => {
    if (ob instanceof InstancedMesh) ob.dispose();
    const m = ob as Mesh;
    if (m.geometry) geos.add(m.geometry);
    if (m.material) for (const x of Array.isArray(m.material) ? m.material : [m.material]) mats.add(x);
  });
  for (const g of geos) g.dispose();
  for (const m of mats) {
    for (const v of Object.values(m)) if (v instanceof Texture) v.dispose();
    m.dispose();
  }
}

/**
 * The studio PMREM in three tasks instead of one: compile the equirect shader, render the source cube, then
 * prefilter. Uses PMREMGenerator internals (three 0.187) when they are there, else the one-call API.
 */
async function pmremSliced(renderer: WebGLRenderer, tex: CanvasTexture): Promise<WebGLRenderTarget> {
  const pm = new PMREMGenerator(renderer);
  const p = pm as unknown as Record<string, unknown>;
  const steps = ['_setSize', '_allocateTarget', '_textureToCubemap', '_applyPMREM'].every((k) => typeof p[k] === 'function');
  try {
    if (!steps) return pm.fromEquirectangular(tex);
    const call = (k: string, ...a: unknown[]) => (p[k] as (...x: unknown[]) => unknown).apply(pm, a);
    pm.compileEquirectangularShader();
    await yieldToMain();
    call('_setSize', (tex.image as HTMLCanvasElement).width / 4);
    const target = call('_allocateTarget') as WebGLRenderTarget;
    call('_textureToCubemap', tex);
    await yieldToMain();
    call('_applyPMREM', target);
    return target;
  } finally {
    pm.dispose();
  }
}
