# DSP-A1 Service Manual (interactive)

An unofficial, static web app built from the Yamaha DSP-A1 factory service manual (91-page scan) and from
labelled external research: troubleshooting, protection messages, DIAG simulator, schematics, boards,
parts and the original scan, deep-zoomable and full-text searchable. It is an unofficial community rebuild,
not affiliated with Yamaha; the service manual itself is Yamaha's copyrighted service documentation (see the
in-app **About and credits** page, `/about`).

Stack: Vite 8, React 19, TypeScript 7 (strict), React Router 7 (data router, lazy routes), zustand,
CSS Modules + design tokens, lucide-react, IBM Plex via @fontsource, OpenSeadragon, MiniSearch.
The build scripts run on [Bun](https://bun.sh) (`bun scripts/x.ts`); they also still run on Node 26 with native type-stripping (`node scripts/x.ts`).

## Run

Needs Node 26 (native TypeScript type-stripping for the scripts) and, for `smoke`, an installed Playwright Chromium.

```bash
bun install
bun run pages      # once: tile pyramids + thumbnails from ../work/pages/full (incremental, ~2 min cold)
bun run data       # data + refs + search index + OCR from ../data and ../work/ocr (re-run when data changes)
bun run dev        # http://localhost:5173   ·   /_kitchen = widget gallery in both themes
```

## Build and check

```bash
bun run build      # dist/ (typecheck + vite build + postbuild: 404.html, sw.js, offline-manifest.json)
bun run preview    # serve dist/ locally; the service worker and offline download only run here, not in dev
bun run check      # typecheck → contrast → validate → build → smoke (the release gate)
```

| Script | What it does |
|---|---|
| `dev` / `build` / `preview` | Vite. `build` = `tsc -p .` + `vite build` + `scripts/postbuild.ts` (writes `404.html`, `sw.js`, `offline-manifest.json`; `bun scripts/postbuild.ts --outDir <dir>` for a private build folder) |
| `typecheck` | `tsc -p .` (app + scripts) |
| `pages` | `scripts/build-pages.ts`: DZI pyramids, thumbs, mid images, `public/pages/manifest.json`. `-- --force`, `-- --only 61,48` |
| `data` | `scripts/build-data.ts`: copies and validates JSON, builds `refs.json`, `search-index.json`, OCR files, then runs feature transformers in `scripts/data/` |
| `validate` | lists every data file with its validation notes (`-- --strict` exits 1 on problems) |
| `contrast` | WCAG check of the text/background token pairs in dark, light and amber high-contrast |
| `bun scripts/build-icons.ts` | Regenerates the PWA icons in `public/icons/` (sharp); re-run only if the mark changes |
| `smoke` | Playwright (installed Chromium) against `dist/`: every nav route + `/_kitchen` + original deep links, dark/light × 1440×900/390×844. Fails on console errors, failed requests or horizontal overflow; screenshots go to `.smoke/` |
| `check` | typecheck → contrast → validate → build → smoke |

`public/pages/` and `public/data/` are generated (git-ignored). Run `pages` and `data` before `build`.

## Rebuilding data after extraction changes

The app never reads `../data` directly; `bun run data` copies it into `public/data/`. While copying it removes
internal build paths (`data/manual/*.json`, `work/…`, helper-script names) from user-facing strings
(`scripts/lib/public-text.ts`); keys starting with `_` are documentation and are left alone.

1. **Manual extractions changed** (`../data/manual/*.json`, `../data/research/*.json`): run `bun run data`, then
   `bun run validate` (or `bun run check`) and read the notes it prints.
2. **Wizard, repair guides or symptoms changed**: these are generated. Edit the builder in `../work/tmp/`
   (`syn_tree.py` for wizard nodes and causes, `syn_journeys.py` for guides, `syn_common.py` for references
   and figure crops), then run `python3 ../work/tmp/syn_build.py` (it validates and must end with
   `WARNINGS (none)`), then `bun run data`. Never edit `../data/synth/*.json` by hand.
3. **Scans changed** (`../work/pages/full/p-NN.png`): `bun run pages -- --force` (or `-- --only 61,48`),
   then `bun run data` (OCR boxes and the page manifest are rebuilt with it).
4. **New wizard symptom ids**: add them to `src/lib/symptoms.ts` (label, icon and, for the home grid, `home`).
5. **New `@media (max-width: …)` rules in a feature stylesheet**: run `python3 scripts/dev/pane-css.py` so the
   section also reflows inside the split-view pane (it appends matching `@container pane` rules; idempotent).

A journey whose step list changes gets a new content signature (`stepsVersion` in `lib/journey.ts`), so saved
progress against the old steps is discarded rather than attached to the wrong steps.

## Deploy

`dist/` is fully static: upload it to any static host (Netlify, Cloudflare Pages, GitHub Pages, S3, nginx).
It is about 126 MB on disk: 108 MB of page images (tiles, thumbnails and mid-size images), 15 MB of data,
3 MB of app.

- **Root of a domain:** `bun run build`, upload `dist/`.
- **Sub-path** (e.g. GitHub Pages project site at `/dsp-a1/`): `BASE=/dsp-a1/ bun run build`. The value needs
  leading and trailing slashes. Every asset, data and tile URL goes through `import.meta.env.BASE_URL`, and the
  router, service worker and manifest use the same base.
- **Deep links** (`/original/61?box=…`, `/parts?ref=…`) need an SPA fallback:
  - Netlify / Cloudflare Pages: `public/_redirects` (`/* /index.html 200`) is included. Under a sub-path,
    change it to `/dsp-a1/* /dsp-a1/index.html 200` (your BASE).
  - GitHub Pages and most static hosts: `dist/404.html` (a copy of `index.html`) is written by postbuild.
  - nginx: `try_files $uri /index.html;`
- Cache `assets/` and `pages/` forever. Tile and asset names are content-stable; re-run `pages --force`
  only if the scans change. Keep `data/` on a short cache, since it changes as extraction improves.

## Offline, install and bench mode

The production build is a PWA (`public/manifest.webmanifest`, `dist/sw.js`); the service worker is never registered in dev.

- **Service worker** (template `scripts/sw.template.js`, filled in by postbuild). It uses three versioned caches: `shell`, `data` and `tiles`.
  - **App shell:** index.html, every built asset, fonts and icons are precached on install.
  - **Data:** `data/**` is warmed in the background. The page manifest and thumbnails are warmed too.
  - **Tiles and the rest:** cache-first on demand.
  - **Navigations:** network first (3 s), falling back to the cached shell.
  - **New version:** an update shows "Reload for the new version". Old caches are deleted on activate.
- **`offline-manifest.json`** lists the app, data and per-page tile files with byte counts. Pages are stored as DZI level grids, so the list stays small.
  - The top-bar chip ("Online only" / "Offline ready") opens a panel with **Download everything**: about 104 MB
    (app 3 MB, data 13 MB, page tiles 88 MB), 6 files at a time, with progress and Stop. Already-saved files are
    skipped, so a stopped download resumes. Pages you open are saved as you view them even without it.
  - Features can call `savePagesOffline([pdfPages])` from code.
- **Install:** the same panel shows the browser's install prompt, the iOS "Share → Add to Home Screen" hint or a browser-menu hint.
- **Bench mode** (top-bar popover or palette "bench mode"):
  - bigger type and 56 px touch targets
  - keeps the screen awake through the Wake Lock API, with a note where it isn't supported
  - the amber-on-black high-contrast theme
- **Split view:** on windows ≥ 1100 px wide, any two pages can sit side by side. Use the top-bar button or the palette ("split parts"). The URL keeps both pages (`?beside=`).

## Pipeline outputs (measured)

**Page tiles** (`bun run pages`): 90 pages (pdf 2–91), 512 px tiles with 1 px overlap, Deep Zoom layout,
grayscale.

| Format, 1-bit scan | p61 schematic (8609×6063) | p48 PCB (4963×3509) |
|---|---|---|
| PNG tiles | 6.3 MB | 1.8 MB |
| **WebP lossless** (chosen) | **4.6 MB** | **1.3 MB** |
| WebP lossy q85 | larger than lossless (ringing on hard edges) and blurrier | same |

Total: ~88 MB for all 90 pyramids. Thumbnails (400 px, WebP q82) add 2.6 MB; mid images (1600 px, q90)
add 20 MB. The manifest records each page's printed page number, title, section and size.

**Data** (`bun run data`, latest run): 39 data files copied; `refs.json` 2 603 board-scoped designators
on 7 boards (3 533 positions); search index 3 655 documents; OCR 73 342 lines on 90 pages (loaded on demand).
136 files, 12.9 MB in total.

## Layout

```
site/
  scripts/            build-pages, build-data, validate, contrast, smoke, postbuild, page-map, lib/rules
  scripts/data/       per-feature build-time transformers (optional)
  src/main.tsx        fonts, tokens, router
  src/app/            router, Root (shell, keys), registry + nav.ts (central labels), command palette, inspector,
                      split view, top-bar controls (offline, bench), toaster, kitchen, errors
  src/ui/             shared widgets (see CONTRIBUTING-AGENTS.md §4)
  src/lib/            data, pages, refs, provenance, links, settings, case/bom/history/journey stores, offline,
                      split, wake lock, toast, types
  src/styles/         tokens.css (DESIGN.md §2), base.css
  src/features/<id>/  one folder per section, auto-registered
```

Feature agents start with **CONTRIBUTING-AGENTS.md**. Per-feature notes go in **NOTES.md**.
