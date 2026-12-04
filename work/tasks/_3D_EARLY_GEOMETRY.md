# Early start: build 3D geometry before the shared kit exists

The phase 1 agent is still building the shared kit in `site/src/lib/three3d/` (renderer, stage, gate, hotspot
layer, React wrapper). Don't wait for it, and don't create or edit anything in `site/src/lib/three3d/` except the
folder your brief names.

## What to build now
- **Pure geometry builders:** functions that take options and return a `three` `Group`, plus anchors (named
  `Vector3`s for hotspots) and handles for anything that moves. No renderer, no DOM, no React in these files.
  Name the entry module in your final message.
- **Materials and canvas textures** in your own folder. Phase 1 will expose shared texture helpers later; keep
  yours small and self-contained so they can be swapped.
- **A measurements file** (`measurements.ts`) with every dimension you used and the pdf page and scan region it
  came from.

## How to see your work
- Make a dev-only page at `site/dev-3d/<your-name>.html` with a tiny script that sets up its own renderer and
  orbit controls (`three/examples/jsm/controls/OrbitControls.js`) and shows your builders.
- `site/dev-3d/` is gitignored and is not part of the production build. Vite's dev server serves it at
  `http://127.0.0.1:<port>/dev-3d/<your-name>.html`.
- Take Playwright screenshots of it for the side-by-side comparisons that `_3D_COMMON.md` asks for.

## Not now
- Don't mount anything on site routes yet. Integration into pages with the shared kit is a follow-up once phase 1
  lands.
- Describe in your final message exactly how a page should mount your builders: which anchors, which handles,
  which events.
