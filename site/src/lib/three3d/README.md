# lib/three3d: the shared 3D kit

Everything the site's 3D views share: the poster-first loader, the capability gate, the render-on-demand stage,
the limited orbit, DOM hotspots, texture and geometry helpers, and the reusable DSP-A1 unit model.

Two entry points keep three.js out of the first paint:

| Import | Contains | Chunk |
| --- | --- | --- |
| `lib/three3d/index.ts` | gate, `useLazy3D`, `<Viewer3D>`, `<HotspotLayer>`, `<OptIn3D>`, types | main (no three) |
| `lib/three3d/three.ts` | `createStage`, `createOrbit`, `createProjector`, `pickAt`, geometry helpers, `tex.*` | lazy |
| `lib/three3d/unit/index.ts` | `buildUnit`, `createUnitView`, `POSES` | lazy |
| `lib/three3d/unit/measurements.ts` | every unit measurement with its pdf page (no three) | either |
| `lib/three3d/unit/Posters.tsx`, `rear-map.ts` | SVG posters, rear-panel data mapping (no three) | main |

Only ever reach three.js through a dynamic `import()` inside a `mount` callback.

## Rules

1. **Poster first.** Every view paints a static poster (SVG or image) before any 3D code loads, and keeps it
   for reduced motion, saveData, low-end devices, no WebGL, software WebGL, a lost context or any error.
   Reduced motion, saveData and low-end get a "Show the 3D model" button (`<OptIn3D>`).
2. **Hotspots are DOM.** Never draw labels into the canvas. Use `<HotspotLayer>`: real `<a>`/`<button>`
   elements, keyboard focusable, with a screen-reader label and description, visible focus ring, hover/focus
   card, touch "first tap explains". The same items work on the poster (`mode="poster"`, `item.poster` = % of the
   poster frame) and on the live model (`mode="live"`, fed by the projector).
3. **Dispose.** A view's `dispose()` must free everything: `stage.dispose()` frees all geometry, materials and
   textures reachable from the scene plus anything passed to `stage.track()`, and the WebGL context.
   Textures made with `stage.texture()` are tracked for you.
4. **Render on demand.** Frame callbacks return `true` while something moves, `'slow'` for idle motion (sway,
   capped at ~30 fps), or nothing. The loop stops when nothing moves, when the canvas is off screen
   (IntersectionObserver) and when the tab is hidden. Call `stage.kick()` after changing the scene.
5. **No long tasks.** Build in slices: `const tick = slicer(); ... await tick();` inside loops, explicit
   `await yieldToMain()` before anything that takes a while on its own (a big canvas drawing), and
   `Batcher.buildSliced()` for big batches. `stage.hold()` keeps frames back until the scene is ready (an early
   frame compiles everything at once); `stage.warm()` holds for you and compiles one material per task, then draws
   a few meshes per task and computes bounding spheres in slices. Draw canvas text only after the fonts are
   warm (`warmFonts` in `unit/textures.ts`), and draw arrows and other non-Latin symbols as paths: a glyph missing
   from the web font sends the browser on a slow fallback search. Defer what is not on screen (`inside: 'lazy'`).
   Never block first paint: `useLazy3D` waits for idle time. Target: no task over 50 ms at 4x CPU throttle.
6. Faithful to the manual, "Illustration, not to scale." on every view, no Yamaha logo, wordmark or emblem
   (model numbers are fine), no invented part labels. Wherever the inside or mains is shown, a safety warning
   with a link to `/safety`.

## Minimal example

```tsx
import { useCallback, useRef, useState } from 'react';
import { CANVAS_CLASS, HotspotLayer, OptIn3D, Viewer3D, useLazy3D, type HotspotItem, type HotspotLayerHandle, type Projected } from '../../lib/three3d/index.ts';
import { PosterFrame, RearPoster, rearPosterPct } from '../../lib/three3d/unit/Posters.tsx';

type UnitView = import('../../lib/three3d/unit/index.ts').UnitView;
const ITEMS: HotspotItem[] = [{ id: 'cord', label: 'Power cord', what: 'Unplug here first.', danger: true, poster: rearPosterPct(339.5, 23.8) }];

export function MyView() {
  const [active, setActive] = useState<string | null>(null);
  const layer = useRef<HotspotLayerHandle>(null);
  const onProject = useCallback((list: Projected[]) => layer.current?.update(list), []);
  const mount = useCallback(async (canvas: HTMLCanvasElement, ctx: { reducedMotion: boolean; onLost: () => void }) => {
    const { createUnitView, POSES } = await import('../../lib/three3d/unit/index.ts');
    const v = await createUnitView({ canvas, ...ctx, onProject, pose: POSES.rear, finish: 'black', inside: false });
    v.setAnchors([{ id: 'cord', rear: [339.5, 23.8, 6] }]);
    return v;
  }, [onProject]);
  const lazy = useLazy3D<UnitView>({ flag: 'my3d', mount, canvasClassName: CANVAS_CLASS });
  return <>
    <Viewer3D state={lazy} label="DSP-A1 rear. Arrow keys turn it." onNudge={(y, p) => lazy.api?.nudge(y, p)}
      poster={<PosterFrame aspect={435 / 170}><RearPoster market="RT" />
        {lazy.mode !== '3d' && <HotspotLayer items={ITEMS} mode="poster" active={active} onActive={setActive} />}</PosterFrame>}>
      {lazy.mode === '3d' && <HotspotLayer items={ITEMS} mode="live" handle={layer} active={active} onActive={setActive} />}
    </Viewer3D>
    <OptIn3D state={lazy} />
  </>;
}
```

Test with `?my3d=force` (one view) or `?3d=force` (all views): skips the low-end check and software-renderer
check, not reduced motion (use the opt-in button for that).

## API

### Main chunk (`index.ts`)

- `useLazy3D<Api>({ flag?, enabled?, mount(canvas, { reducedMotion, onLost }), canvasClassName? })`
  returns `{ mode: 'poster' | 'loading' | '3d', reason, canOptIn, optIn, hostRef, api }`. Gate order: soft
  gate (reduced motion, saveData, low-end) then idle time then WebGL probe in a worker then `mount` with a fresh
  canvas. Errors and lost contexts fall back to the poster.
- `softGate(flag?)`, `webglGate(flag?)`, `isForced(flag?)`, `prefersReducedMotion()`, `whenIdle(cb)`,
  `OPT_IN_REASONS`, `GateReason`.
- `<Viewer3D state poster label height? onNudge? dragHint? className? stageRef?>{overlays}</Viewer3D>`:
  the stage box (`--stage-h`, default 440px; set it from your own class), poster layer, canvas host,
  arrow-key turning (0.12 rad), "Loading 3D view" / "Drag to turn" badges, print shows the poster.
- `<HotspotLayer items mode active onActive selected? onSelect? tapExplainsFirst? card? cardHint? small? chips? handle?>`:
  items with `to` render as links, others as buttons (`aria-pressed` when `selected` is passed). `chip: true`
  shows a visible label that avoids other labels. `chips`: `'auto'` (default) shows every chip on a wide stage
  and, under 440 px (phones), only the hovered, focused or selected item's chip with dots for the rest (still
  labelled for screen readers, first tap explains); `'always'` or `'active'` force one behaviour. Feed live positions through `handle.update(list)`.
- `<OptIn3D state label?>`, `CANVAS_CLASS`, `HotspotItem`, `Projected`.

### Lazy chunk (`three.ts`)

- `createStage({ canvas, fov=24, near, far, studio=true, envIntensity, shadow: {width, depth} | false, reducedMotion, onLost, maxDpr=2 })`:
  renderer (ACES, sRGB, DPR capped at 2), studio environment from a canvas (PMREM) and key/rim/fill lights,
  contact shadow, theme-aware exposure (watches `data-theme`). The studio PMREM is built in three tasks. Returns
  `{ renderer, scene, camera, canvas, size, track, texture, onFrame, onRender, onResize, kick, renderNow, running, hold, warm, setShadowOpacity, dispose }`.
  `hold()` returns a release function; while any hold is out, `kick()` only remembers the request.
- `createOrbit(stage, { target, pose: {yaw, pitch, zoom?, tx?, ty?, tz?}, fitPoints, yawRange=.85, pitchMin=-.06, pitchMax=1.15, margin=.96, sway?, swayFor=45000, onTap?, onHover? })`:
  limited turn round a pose, fits `fitPoints()` to the frame for any aspect, drag inertia, idle sway that
  stops after 45 s, touch drags only turn (vertical swipes scroll). Returns `{ setPose, nudge, fit, yaw, setSway, dispose }`.
- `createProjector(stage, onProject, anchors)`: projects `{ id, pos, normal?, visible?() }` after every frame;
  an anchor hides when the camera is behind its surface. `pickAt(stage, event, objects, key)` raycasts and
  returns the nearest ancestor's `userData[key]`.
- Geometry: `xf()` placement matrix, `rbox` (rounded box), `roundedRect`, `bevelKey` (bevelled key/cap, back at
  z=0), `lathe`/`latheZ` (profiles `[r, y]`), `cylZ`, `phillips(r)` (screw head + cross), `Batcher` (merge
  static meshes per material: `add(geo, mat, placement)`, `own(geo)`, `build(parent, name)`, or
  `await buildSliced(parent, name, tick)`; merged meshes get their bounding sphere), `mergeAll(list, inPlace?)`,
  `instanced(geo, mat, placements)`.
- Textures (`tex.*`): `rng(seed)`, `canvas`, `brush` (brushed metal), `speckle`, `drawLabel`, `drawKnurl`,
  `drawRadialAniso`, `drawWood`, `drawShadow`, `drawStudio`, `orm`, fonts `SANS`, `CONDENSED`.

### The DSP-A1 unit (`unit/`)

`buildUnit(stage, { finish?, market?, door?, lid?, inside?, display? })` builds the amplifier procedurally and
returns `UnitHandles`. `inside`: `true` (default), `false` (never), or `'lazy'`: built by `ensureInside()`
(`createUnitView` calls it on the first `setLid(t > 0)`, warms it, then lifts the lid):

- `root` (add to the scene; scaled 0.01, children in mm: x right seen from the front, y up from the floor,
  z towards the viewer).
- `assemblies`: `chassis, lid, cheeks, front, door, lower, rear, mains, inside, feet, frames` (Groups).
- `parts`: inside parts by id (`main1, hs-l, hs-r, video5, xfmr, fan, video6, main3, video3, function, main2, video1, dsp5, dsp1, dsp2`),
  each tagged `userData.part`.
- `state`, `setFinish('black'|'titanium'|'gold')` (wood side panels on Ti and Gold), `setDoor(0..1)`,
  `setLid(0..1)`, `setMarket('RT'|'U'|'C'|'A'|'B'|'G')`, `setDisplay({ line1, line2, input, decoder })`.
- `highlight(partIds | null)`: cyan boxes round inside parts. `markRear(marks | null)`: outline rectangles on
  the rear panel (`{ u, v, w, h, tone: 'danger'|'accent'|'signal' }`).
- Coordinates to world: `front(x, y, dz)` (panel mm from the left/top), `rear(u, v, dz)` (mm from the
  left/top seen from behind), `inside(x, z, h)` (mm from the left, back from the front face, above the floor).
- `corners()`, `pickables`, `textures()`, `materials`, `addScrew(parent, pos, normal, r?)`, `ensureInside()`.

`createUnitView({ canvas, reducedMotion, onLost, pose, anchors?, onProject?, onPickPart?, onHoverPart?, yawRange?, pitchMin?, pitchMax?, sway?, margin?, fov?, ...UnitOptions })`
wraps stage + unit + orbit + projector + door/lid tweens + part picking. No frame is drawn until the warm-up is
done. Returns
`{ stage, unit, setPose, setDoor, setLid, setAnchors, nudge, info, dispose }`. `POSES`: `front, door, inside,
insideTop, rear, rearFlat`. `UnitAnchor` is `{ id, front | rear | inside: [...], when?() }`.

Sources for every number are in `unit/measurements.ts` (pdf p.2 front at 3.375 px/mm, p.3 rear at
4.575 px/mm, p.4 other markets aligned on the IMPEDANCE SELECTOR box, p.7 dimensions, p.8 inside at
1.943 x 1.918 px/mm; page px at 300 dpi).

## Extension points (for the other 3D agents)

- **Disassembly / exploded views** may add new files under `lib/three3d/unit/` (for example `unit/explode.ts`)
  that work only through `UnitHandles`: move, hide or fade `assemblies` and `parts`, add fasteners with
  `addScrew`, reuse `materials`, mark things with `highlight` / `markRear`, and export them from
  `unit/index.ts`. Do not edit `build.ts` internals; if a part needs its own handle, ask for a new named
  assembly instead (the list above is the contract). Positions in mm, so offsets read like the manual.
- **Part packages** own `lib/three3d/parts/**`. Use `three.ts` helpers (`Batcher`, `latheZ`, `bevelKey`,
  `tex.*`) and the stage; a package viewer can reuse `<Viewer3D>`, `<HotspotLayer>` and `useLazy3D` as in the
  example above with its own stage instead of the unit.
- **Other views** (remote, boards) build their own scene on `createStage` + `createOrbit` + `createProjector`.
- New shared helpers go into the kit files only when two views need them; keep the main-chunk entry free of
  three.js imports.

## Measuring

`renderer.info` per view: `view.info()` returns triangles and draw calls of the last frame. Measure with a
production build in a private folder (`bunx vite build --outDir .build-<you>`), never in `dist/`.
