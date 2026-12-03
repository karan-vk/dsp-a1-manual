# Task: a 3D home page that looks like the real DSP-A1

Root: /Users/karan-vijayakumar/Downloads/dsp-a1. The app is in `site/`: Vite 8, React 19, TypeScript strict, Bun.
Read `site/CONTRIBUTING-AGENTS.md`, `design/DESIGN.md` and the current `site/src/features/home/` first.

## Goal
Redesign the home page around an interactive 3D model of the Yamaha DSP-A1 (1997 AV amplifier). It should look
really good and be recognisably the real unit. People use the site to repair the amplifier, so the 3D unit is a
way into the manual, not decoration.

## Make it faithful
- **Proportions:** 435 × 191 × 473 mm (W × H × D), from `data/manual/overview.json` `finishes`.
  The finishes are Black, Titanium and Gold. Default to Black and offer a small finish switch.
- **Front-panel layout:** use the manual's front-panel drawing. `overview.json` `coverFigures[id=front-panel]`
  has the bbox on pdf page 1; view it with `python3 work/tools/view.py 1 <x> <y> <w> <h> --out f.png`.
  Also use the front-panel and rear-panel data the site already shows on `/specs/front` and `/specs/rear`
  (find their data files via `site/src/features/specs/`).
  - Upper half: STANDBY/ON, the wide FL display window, TAPE 2 MON, the INPUT SELECTOR knob and the VOLUME knob.
  - Lower half: a hinged door hiding the SET MENU / NEXT / PROGRAM / EFFECT / INPUT MODE buttons and the rest.
- **Surface look:** check real-world photos of the unit, via web search, for finish, knob shape and display
  colour. Use them only as reference: don't download or ship any photo.
- **The FL display:** glowing cyan-blue vacuum fluorescent look, showing something alive, e.g. a DSP program name
  from `data/manual/dsp-programs.json` cycling slowly.
- **Branding:** no Yamaha logo, wordmark or tuning-fork emblem anywhere on the model or page. The model number
  "DSP-A1" on the panel is fine. Add a tiny caption: "Illustration, not to scale".

## Make it useful (interactions)
- Drag to orbit (limited angles), with a gentle idle sway. No continuous spinning.
- **Hotspots** on the front controls. Hover or tap shows the plain-language name and what it does; click goes to
  the matching explanation (e.g. `/specs/front`).
  - Hotspots must be real DOM buttons positioned over the canvas, not canvas-only: keyboard focusable,
    screen-reader labelled, visible focus ring.
- **Open the door:** reveals the lower buttons.
- **Look inside:** the lid lifts off and the boards appear as labelled slabs in roughly the right places.
  - Use `data/manual/internal-view.json` (callouts, board naming) for MAIN, DSP, FUNCTION, VIDEO, power
    transformer, heat sink and so on.
  - Clicking a board opens its board page, `/boards/<page>`. Find the mapping in `site/src/features/boards/`.
- **Rear view toggle:** speaker terminals and jacks as simple shapes, plus the unswitched AC outlet with a safety
  hint. It is live in standby.
- Around the model, keep the home page's job: a short headline, the three main starts (Diagnose a fault, Follow a
  guide, Safety first), search, and the existing home sections below. Restructure the top; keep what is below
  working.

## Make it fast (hard requirements)
- Use plain `three` (`bun add three @types/three`). Don't add react-three-fiber or drei.
  You are the only agent allowed to change `site/package.json` right now.
- Lazy-load the 3D code in its own chunk, after first paint and idle. Target ≤ 200 KB gzip for that chunk.
- Show a static poster first (CSS/SVG drawing of the front panel) so LCP does not regress. Swap in the canvas
  once ready.
- Keep the poster instead of loading 3D when any of these hold: `prefers-reduced-motion`, WebGL is unavailable,
  `navigator.connection.saveData`, or very low-end hardware.
- Render on demand: re-render only on interaction or animation, stop when off-screen (IntersectionObserver)
  or the tab is hidden, cap DPR at 2, and dispose everything on unmount.
- Geometry is procedural (rounded boxes, cylinders with knurl normal maps generated in code, canvas textures for
  labels). No model files and no external downloads at runtime.
- Measure before and after. Build into a private folder (`bunx vite build --outDir .build-home3d`), serve it on
  port 5321 with `bunx vite preview --outDir .build-home3d --port 5321`, then run the throttled perf probe.
  - Copy and adapt `/private/tmp/claude-1000895165/-Users-karan-vijayakumar-Downloads-dsp-a1/0a00617f-59c3-4e2d-986a-a992e83f0d66/scratchpad/perf3.ts`.
  - Baseline on the old home: cold LCP about 270 ms at 4× CPU throttle. Report LCP, the longest task and the
    3D chunk size.
  - Delete `.build-home3d` when done.

## Look and accessibility
- Follow `design/DESIGN.md` tokens.
- Both themes: light, dark, and the amber "bench" theme.
- Phone width with no horizontal scroll: on phones the model sits above the CTAs at a sensible height.
- Lighting: soft studio key and rim light, a subtle floor shadow, brushed-metal anisotropic feel on the faceplate,
  and a glass display window.
- Text contrast passes (`bun scripts/contrast.ts` if you add tokens).
- **No em dashes (—) in any text you write**: UI strings, labels, comments shown to users, and docs. Use a comma,
  colon, parentheses or a new sentence instead.

## Rules
- **Files you own:** `site/src/features/home/**`, a new `site/src/features/home/hero3d/**`, `site/package.json`
  and `site/bun.lock`.
- Don't edit other features or the shared `site/src/ui/**`. If you need a shared change, describe it in your final
  message.
- Another agent may be editing other parts of `site/` at the same time (guides, wizard, data). Re-read a file
  right before you edit it.
- **Checks:**
  - Run `bun run typecheck` (other features' errors are not yours, but say so).
  - Run your own dev server: `bunx vite --port 5320 --strictPort --host 127.0.0.1 --bypass-lock`.
  - Take Playwright (`playwright-core`, `channel: 'chrome'`) screenshots into `site/.shots/home3d/`: desktop and
    phone, light and dark, and the closed, door-open, look-inside and rear states. Look at them and iterate
    until it looks genuinely good.
- Don't run `bun run build` into `dist/` and don't deploy.

## Final message
- What you built.
- The perf numbers: LCP before/after, longest task, chunk size.
- Screenshot paths.
- Anything you could not make faithful.
