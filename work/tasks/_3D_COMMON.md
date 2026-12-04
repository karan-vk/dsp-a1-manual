# 3D across the DSP-A1 site: shared rules

Root: /Users/karan-vijayakumar/Downloads/dsp-a1. The app is in `site/`: Vite 8, React 19, TypeScript strict, Bun,
and plain `three` 0.187. Read `site/CONTRIBUTING-AGENTS.md`, `design/DESIGN.md`, `site/NOTES.md` (section
`## home`), and the existing 3D home hero in `site/src/features/home/hero3d/` (`scene.ts`, `model.ts`,
`textures.ts`, `HeroUnit.tsx`, `Poster.tsx`). That hero is the quality bar: procedural geometry, faithful to the
manual, real DOM hotspots, a static poster first, and render on demand.

The owner wants 3D wherever it genuinely helps someone repair or understand the amplifier, not as decoration.
Every 3D view must make a task easier than the 2D drawing alone. If it doesn't, don't add it.

## Hard rules
- **Faithful to the manual:**
  - Take dimensions, layouts and part positions from `data/manual/*.json` and the page scans.
  - View a scan region with `python3 work/tools/view.py <pdfPage> x y w h --out f.png`, then open the PNG.
  - Approximations are fine, but say "Illustration, not to scale" and never invent part labels.
- **No Yamaha logo, wordmark or emblem.** Model numbers such as "DSP-A1" are fine.
- **Shared kit:** use `site/src/lib/three3d/` once it exists (phase 1 creates it). It covers the renderer and
  stage setup, the studio environment and lights, on-demand rendering, off-screen and hidden-tab pause, DPR cap
  2, dispose, the capability gate, limited orbit, and the DOM hotspot layer. Don't copy-paste a renderer.
- **Fallback:**
  - Lazy-load every 3D view in its own chunk after first paint.
  - Show a static poster (SVG or the existing 2D drawing) first and keep it when any of these apply:
    reduced motion, `saveData`, no WebGL, software rendering, or low-end hardware.
  - Add a "Show the 3D model" opt-in button for reduced motion and saveData.
  - The 2D content the page already has must keep working without 3D.
- **Hotspots** are real DOM buttons or links: keyboard focusable, with a screen-reader label and description and
  a visible focus ring. Hover or tap explains; click navigates or selects.
- **Speed:** no long task over 50 ms on first paint. WebGL context creation after idle is acceptable.
  - Measure with a production build in a private folder (`bunx vite build --outDir .build-<you>`, then
    `bunx vite preview --outDir .build-<you> --port <yours>`).
  - Use the 4× throttle probe at
    `/private/tmp/claude-1000895165/-Users-karan-vijayakumar-Downloads-dsp-a1/0a00617f-59c3-4e2d-986a-a992e83f0d66/scratchpad/perf3.ts`
    (copy and adapt it).
  - Report LCP and the longest task before and after, and the chunk size. Delete your build folder after.
- **Look:**
  - Light, dark and amber bench themes.
  - Phone width with no horizontal scroll.
  - Contrast passes (`bun scripts/contrast.ts`).
- **No em dashes (—) anywhere** in text, comments shown to users, or docs. The build fails on them. Use a comma,
  colon, parentheses or a new sentence.
- **Safety:** wherever the view shows the inside or the mains side, show the mains/stored-charge warning and link
  `/safety`, as the hero does.

## Fidelity: much more accurate and detailed (owner request)
The owner asked for 3D models that are "much more accurate and detailed". A box with a texture is not enough.
- **Measure, don't guess.** Take proportions from the scans: find the drawing scale (px per mm) from a known
  dimension (the unit is 435 mm wide black, 473 mm with the wood side panels, 191 mm tall, 473 mm deep), then
  place every control, jack, screw, vent and label from measured scan coordinates. Keep a small table of the
  measured numbers in code comments or a `measurements.ts` with the pdf page each came from.
- **Model the real shapes:** individual buttons (with their real outline, bevel and travel), knobs with knurling
  or skirts, the display window with its segment layout, the door with hinges, RCA jacks as nickel or gold
  barrels with coloured inserts, binding posts with caps and holes, screw heads (Phillips crosses), vent slots,
  feet, the IEC/mains cord exit, outlets with their blade slots, PCB slabs with real component heights (big
  filter caps, heat sinks with fins, transformer with windings, relays, IC rows) where the manual shows them.
- **Bevels and materials:** rounded or chamfered edges on panels and keys (`RoundedBoxGeometry`, lathe or
  extrude with bevel), brushed and anodised metal, gloss and satin plastics, rubber keys, printed labels as
  sharp canvas textures (power-of-two, anisotropy on). Use instancing for repeated parts so detail stays cheap.
- **Text and labels:** print the panel legends as they appear in the manual (silk-screen style), except any Yamaha
  logo or wordmark.
- **Compare side by side and iterate.** For every view, render a screenshot at the same angle as a manual drawing,
  place it next to the scan crop (one PNG, e.g. with Python PIL), and fix what differs. Do at least three rounds.
  Put the comparison PNGs in `site/.shots/<you>/compare-*.png` and name them in your final message.
- **Budget:** detail must not cost first paint. Keep the 3D chunk lean (geometry built in code, no big model
  files), merge static meshes, instance repeats, and keep frame time smooth on a mid laptop. Report the triangle
  count and draw calls (`renderer.info`) per view.

## Working rules
- Own only the files your brief lists. Other agents work in parallel: re-read any shared file right before
  editing it, and don't edit another agent's folder.
- Don't change `site/package.json` unless your brief says so.
- **Checks:**
  - `cd site && bun run typecheck` (report other features' errors, don't fix them), plus
    `bun scripts/validate.ts` and `bun scripts/contrast.ts`.
  - Run your own dev server: `bunx vite --port <yours> --strictPort --host 127.0.0.1 --bypass-lock`.
  - Playwright (`playwright-core`, `channel: 'chrome'`, launch args `['--use-angle=metal','--enable-gpu']`; use
    `?hero3d=force` or your own force flag if the gate blocks headless): take screenshots into
    `site/.shots/<you>/` of every state, desktop and phone, light and dark. Look at them and iterate until they
    look genuinely good.
- Don't build into `dist/`, don't commit, and don't deploy.
- Add a short section for your work to `site/NOTES.md`.
- **Final message:** what you built (routes, interactions), perf numbers, screenshot paths, what isn't faithful,
  and doubts.
