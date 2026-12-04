/*
 * PBR materials and tracked GPU resources for the RAV160 3D remote model.
 * Keeps all textures and materials owned by a single disposable registry.
 */
import {
  AdditiveBlending,
  CanvasTexture,
  Color,
  DoubleSide,
  LineBasicMaterial,
  LinearFilter,
  MeshBasicMaterial,
  MeshPhysicalMaterial,
  MeshStandardMaterial,
  RepeatWrapping,
  SRGBColorSpace,
  Texture,
} from 'three';
import {
  drawBatteryBayTexture,
  drawKeyLegendAtlas,
  drawLidFrontTexture,
  drawOpenDeckTexture,
  drawPlasticGrainTexture,
  drawRearCaseTexture,
  drawRightSideTexture,
  type KeyCapUvRect,
} from './textures.ts';

export interface DisposableTracker {
  track<T extends { dispose(): void }>(item: T): T;
  disposeAll(): void;
}

export function createTracker(): DisposableTracker {
  const items: { dispose(): void }[] = [];
  return {
    track<T extends { dispose(): void }>(item: T): T {
      items.push(item);
      return item;
    },
    disposeAll() {
      for (const item of items) item.dispose();
      items.length = 0;
    },
  };
}

export interface RemoteMaterials {
  /** Satin charcoal ABS shell (body sides, back, brackets, battery cover). */
  absCase: MeshStandardMaterial;
  /** Slightly darker matte recessed bezel and ring separators. */
  absDark: MeshStandardMaterial;
  /** Molded hinge bracket plastic (Bracket A / Guide Pins). */
  hingePlastic: MeshStandardMaterial;
  /** Inner metallic/stamped Bracket B. */
  bracketMetal: MeshStandardMaterial;
  /** Open front deck with full p.86 silk-screen print. */
  openDeck: MeshStandardMaterial;
  /** Closed lid outer sculpted plastic shell. */
  lidShell: MeshPhysicalMaterial;
  /** Closed lid front silk-screen printed surface. */
  lidFace: MeshPhysicalMaterial;
  /** Right sidewall with SW2 ticks and MACRO SW3 silk-screen print. */
  rightSide: MeshStandardMaterial;
  /** Rear case silk-screen / molded label face. */
  rearCase: MeshStandardMaterial;
  /** Rear battery bay interior with polarity silk-screen. */
  batteryBay: MeshStandardMaterial;
  /** Recessed switch slider thumb knobs. */
  sliderKnob: MeshStandardMaterial;
  /** Top smoky translucent IR window polycarbonate. */
  irWindow: MeshPhysicalMaterial;
  /** Internal IR emitter LED D1 (flashes on send). */
  irEmitter: MeshStandardMaterial;
  /** Additive glow halo around D1 when IR flashes. */
  irHalo: MeshBasicMaterial;
  /** Internal IR learning photodiode D2. */
  irReceiver: MeshStandardMaterial;
  /** TRANSMIT / LEARN front indicator lens (D3). */
  transmitLed: MeshStandardMaterial;
  /** Steel hinge pivot pin (Ref 6). */
  steelPin: MeshStandardMaterial;
  /** Nickel/zinc Phillips screw (Ref 7, M1.7x13.5). */
  screwMetal: MeshStandardMaterial;
  /** Bright nickel spring steel for battery contacts. */
  batterySpring: MeshStandardMaterial;
  /** Generic LR6 AA alkaline cell jacket and cap. */
  aaBody: MeshStandardMaterial;
  aaAccent: MeshStandardMaterial;
  aaCap: MeshStandardMaterial;
  /** Shared alpha-masked key-cap legend material. */
  keyLegend: MeshBasicMaterial;
  /** Key legend UV rects indexed by key number. */
  keyLegendUvs: Map<number, KeyCapUvRect>;
  /** Shared silicone rubber material for instanced keys (supports instanceColor + aEmissive). */
  instancedKeyRubber: MeshStandardMaterial;
  /** Shared instanced material for open-deck Z1..Z19 lamp dots. */
  lampDotMat: MeshBasicMaterial;
  /** Shared instanced material for closed-lid light-pipe slits. */
  lampSlitMat: MeshBasicMaterial;
  /** Shared instanced material for SW2 front A/B/C indicator pips. */
  bankPipMat: MeshBasicMaterial;
  /** Outline highlight material for selected exploded part. */
  partHighlightLine: LineBasicMaterial;
  /** Factory for unique single-mesh rubber keys (power, mute, side pill). */
  createKeyRubber(variant: 'standard' | 'source' | 'power' | 'volume' | 'mute' | 'side'): MeshStandardMaterial;
  /** Shared micro-grain bump texture. */
  grainTex: Texture;
  /** All canvas textures created for the remote (for stage.warm upload slicing). */
  textures: Texture[];
}

export const KEY_COLORS = {
  standard: new Color(0x3a3e46),
  source: new Color(0x41454e),
  power: new Color(0x343840),
  volume: new Color(0x444953),
  mute: new Color(0x353942),
  side: new Color(0x3f434c),
  selectedEmissive: new Color(0x3a82f6),
  lampLit: new Color(0xbef542),
  lampCond: new Color(0xf5a623),
  lampOff: new Color(0x222624),
  transmitOn: new Color(0xff381e),
  transmitOff: new Color(0x3d1210),
  irFlash: new Color(0xff2850),
} as const;

interface DrawnCanvases {
  grain: HTMLCanvasElement;
  openDeck: HTMLCanvasElement;
  lidFace: HTMLCanvasElement;
  rightSide: HTMLCanvasElement;
  rearCase: HTMLCanvasElement;
  batteryBay: HTMLCanvasElement;
  legendCanvas: HTMLCanvasElement;
  legendUvs: Map<number, KeyCapUvRect>;
}

function buildMaterialsFromCanvases(
  tracker: DisposableTracker,
  c: DrawnCanvases,
  maxAnisotropy: number,
): RemoteMaterials {
  const textures: Texture[] = [];
  const makeTex = (canvas: HTMLCanvasElement, srgb = true, repeat = false) => {
    const t = tracker.track(new CanvasTexture(canvas));
    if (srgb) t.colorSpace = SRGBColorSpace;
    t.anisotropy = maxAnisotropy;
    if (repeat) {
      t.wrapS = RepeatWrapping;
      t.wrapT = RepeatWrapping;
    } else {
      t.minFilter = LinearFilter;
    }
    textures.push(t);
    return t;
  };

  const grainTex = makeTex(c.grain, false, true);
  grainTex.repeat.set(6, 22);

  const openDeckTex = makeTex(c.openDeck, true);
  const lidFaceTex = makeTex(c.lidFace, true);
  const rightSideTex = makeTex(c.rightSide, true);
  const rearCaseTex = makeTex(c.rearCase, true);
  const batteryBayTex = makeTex(c.batteryBay, true);
  const keyLegendTex = makeTex(c.legendCanvas, true);

  const absCase = tracker.track(
    new MeshStandardMaterial({
      color: 0x24272c,
      roughness: 0.44,
      metalness: 0.06,
      bumpMap: grainTex,
      bumpScale: 0.0012,
    }),
  );

  const absDark = tracker.track(
    new MeshStandardMaterial({
      color: 0x16181c,
      roughness: 0.54,
      metalness: 0.05,
      bumpMap: grainTex,
      bumpScale: 0.0008,
    }),
  );

  const hingePlastic = tracker.track(
    new MeshStandardMaterial({
      color: 0x2b2f36,
      roughness: 0.42,
      metalness: 0.08,
    }),
  );

  const bracketMetal = tracker.track(
    new MeshStandardMaterial({
      color: 0x9aa0aa,
      roughness: 0.34,
      metalness: 0.86,
    }),
  );

  const openDeck = tracker.track(
    new MeshStandardMaterial({
      map: openDeckTex,
      roughness: 0.52,
      metalness: 0.04,
      bumpMap: grainTex,
      bumpScale: 0.0007,
    }),
  );

  const lidShell = tracker.track(
    new MeshPhysicalMaterial({
      color: 0x282b31,
      roughness: 0.36,
      metalness: 0.05,
      clearcoat: 0.2,
      clearcoatRoughness: 0.35,
      bumpMap: grainTex,
      bumpScale: 0.0009,
    }),
  );

  const lidFace = tracker.track(
    new MeshPhysicalMaterial({
      map: lidFaceTex,
      roughness: 0.38,
      metalness: 0.05,
      clearcoat: 0.18,
      clearcoatRoughness: 0.36,
      bumpMap: grainTex,
      bumpScale: 0.0006,
    }),
  );

  const rightSide = tracker.track(
    new MeshStandardMaterial({
      map: rightSideTex,
      roughness: 0.45,
      metalness: 0.05,
    }),
  );

  const rearCase = tracker.track(
    new MeshStandardMaterial({
      map: rearCaseTex,
      roughness: 0.46,
      metalness: 0.05,
    }),
  );

  const batteryBay = tracker.track(
    new MeshStandardMaterial({
      map: batteryBayTex,
      roughness: 0.62,
      metalness: 0.02,
    }),
  );

  const sliderKnob = tracker.track(
    new MeshStandardMaterial({
      color: 0x3b3f48,
      roughness: 0.38,
      metalness: 0.1,
    }),
  );

  const irWindow = tracker.track(
    new MeshPhysicalMaterial({
      color: 0x160408,
      roughness: 0.08,
      metalness: 0.04,
      clearcoat: 1.0,
      clearcoatRoughness: 0.05,
      transparent: true,
      opacity: 0.86,
      depthWrite: false,
    }),
  );

  const irEmitter = tracker.track(
    new MeshStandardMaterial({
      color: 0x452028,
      emissive: KEY_COLORS.irFlash,
      emissiveIntensity: 0,
      roughness: 0.25,
      metalness: 0.15,
    }),
  );

  const irHalo = tracker.track(
    new MeshBasicMaterial({
      color: 0xff4080,
      transparent: true,
      opacity: 0,
      blending: AdditiveBlending,
      depthWrite: false,
    }),
  );

  const irReceiver = tracker.track(
    new MeshStandardMaterial({
      color: 0x181018,
      roughness: 0.22,
      metalness: 0.35,
    }),
  );

  const transmitLed = tracker.track(
    new MeshStandardMaterial({
      color: KEY_COLORS.transmitOff,
      emissive: KEY_COLORS.transmitOn,
      emissiveIntensity: 0,
      roughness: 0.18,
      metalness: 0.05,
    }),
  );

  const steelPin = tracker.track(
    new MeshStandardMaterial({
      color: 0xcad0d8,
      roughness: 0.24,
      metalness: 0.94,
    }),
  );

  const screwMetal = tracker.track(
    new MeshStandardMaterial({
      color: 0x8e959f,
      roughness: 0.3,
      metalness: 0.88,
    }),
  );

  const batterySpring = tracker.track(
    new MeshStandardMaterial({
      color: 0xd4d8de,
      roughness: 0.2,
      metalness: 0.95,
    }),
  );

  const aaBody = tracker.track(
    new MeshStandardMaterial({
      color: 0x2a3548,
      roughness: 0.34,
      metalness: 0.45,
    }),
  );

  const aaAccent = tracker.track(
    new MeshStandardMaterial({
      color: 0xb98b3e,
      roughness: 0.28,
      metalness: 0.72,
    }),
  );

  const aaCap = tracker.track(
    new MeshStandardMaterial({
      color: 0xd8dce2,
      roughness: 0.22,
      metalness: 0.92,
    }),
  );

  const keyLegend = tracker.track(
    new MeshBasicMaterial({
      map: keyLegendTex,
      transparent: true,
      alphaTest: 0.04,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -1,
      side: DoubleSide,
    }),
  );

  // Shared material for instanced rubber keys: white base color multiplies instanceColor,
  // while per-instance attribute `aEmissive` drives selection highlight and lamp backlight.
  const instancedKeyRubber = tracker.track(
    new MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.76,
      metalness: 0.02,
      bumpMap: grainTex,
      bumpScale: 0.0005,
    }),
  );
  instancedKeyRubber.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec3 aEmissive;\nvarying vec3 vInstEmissive;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvInstEmissive = aEmissive;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vInstEmissive;')
      .replace(
        '#include <emissivemap_fragment>',
        '#include <emissivemap_fragment>\ntotalEmissiveRadiance += vInstEmissive;',
      );
  };
  instancedKeyRubber.customProgramCacheKey = () => 'rav160-inst-key-emissive-v1';

  const lampDotMat = tracker.track(
    new MeshBasicMaterial({
      color: 0xffffff,
      transparent: true,
      opacity: 0.82,
      depthWrite: false,
    }),
  );

  const lampSlitMat = tracker.track(
    new MeshBasicMaterial({
      color: 0xffffff,
      transparent: true,
      opacity: 0.9,
    }),
  );

  const bankPipMat = tracker.track(
    new MeshBasicMaterial({
      color: 0xffffff,
    }),
  );

  const partHighlightLine = tracker.track(
    new LineBasicMaterial({
      color: 0xf5a623,
      transparent: true,
      opacity: 0.92,
    }),
  );

  const createKeyRubber = (variant: 'standard' | 'source' | 'power' | 'volume' | 'mute' | 'side') =>
    tracker.track(
      new MeshStandardMaterial({
        color: KEY_COLORS[variant].clone(),
        emissive: new Color(0x000000),
        emissiveIntensity: 0,
        roughness: 0.76,
        metalness: 0.02,
        bumpMap: grainTex,
        bumpScale: 0.0005,
      }),
    );

  return {
    absCase,
    absDark,
    hingePlastic,
    bracketMetal,
    openDeck,
    lidShell,
    lidFace,
    rightSide,
    rearCase,
    batteryBay,
    sliderKnob,
    irWindow,
    irEmitter,
    irHalo,
    irReceiver,
    transmitLed,
    steelPin,
    screwMetal,
    batterySpring,
    aaBody,
    aaAccent,
    aaCap,
    keyLegend,
    keyLegendUvs: c.legendUvs,
    instancedKeyRubber,
    lampDotMat,
    lampSlitMat,
    bankPipMat,
    partHighlightLine,
    createKeyRubber,
    grainTex,
    textures,
  };
}

export function createRemoteMaterials(tracker: DisposableTracker, maxAnisotropy = 8): RemoteMaterials {
  const legendAtlas = drawKeyLegendAtlas();
  return buildMaterialsFromCanvases(
    tracker,
    {
      grain: drawPlasticGrainTexture(),
      openDeck: drawOpenDeckTexture(),
      lidFace: drawLidFrontTexture(),
      rightSide: drawRightSideTexture(),
      rearCase: drawRearCaseTexture(),
      batteryBay: drawBatteryBayTexture(),
      legendCanvas: legendAtlas.canvas,
      legendUvs: legendAtlas.uvs,
    },
    maxAnisotropy,
  );
}

/** Time-sliced material creation so heavy procedural canvas draws never cause a >50 ms long task. */
export async function createRemoteMaterialsAsync(
  tracker: DisposableTracker,
  tick: () => Promise<void>,
  maxAnisotropy = 8,
): Promise<RemoteMaterials> {
  const grain = drawPlasticGrainTexture();
  await tick();
  const openDeck = drawOpenDeckTexture();
  await tick();
  const lidFace = drawLidFrontTexture();
  await tick();
  const rightSide = drawRightSideTexture();
  await tick();
  const rearCase = drawRearCaseTexture();
  await tick();
  const batteryBay = drawBatteryBayTexture();
  await tick();
  const legendAtlas = drawKeyLegendAtlas();
  await tick();
  return buildMaterialsFromCanvases(
    tracker,
    {
      grain,
      openDeck,
      lidFace,
      rightSide,
      rearCase,
      batteryBay,
      legendCanvas: legendAtlas.canvas,
      legendUvs: legendAtlas.uvs,
    },
    maxAnisotropy,
  );
}
