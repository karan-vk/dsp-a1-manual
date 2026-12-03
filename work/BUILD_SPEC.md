# DSP-A1 Service Manual — web app build spec

## 1. What we are building

The definitive, interactive, web-based service manual for the **Yamaha DSP-A1 DSP/AV amplifier** (1997–98
flagship, 7 amplifier channels, Dolby Digital + DTS). Source: the factory service manual (91-page scan),
fully re-extracted into structured data under `data/`, plus sourced external research. It must let someone
**identify and fix any fault** with the unit and **refurbish it cost-effectively**.

Audience: from "never opened an amplifier" to hobbyist/working technician. The owner has told us to rewrite
the manual's language for these readers. So: plain language first, exact data always available, the
original scan one click away (provenance), and a Beginner/Technician reading-level switch everywhere.

It is an unofficial community resource: no Yamaha logos or branding, a clear "unofficial, not affiliated
with Yamaha" line in the footer/about page.

## 2. Stack

- Vite + React 19 + TypeScript (strict). React Router (data router, lazy routes, `basename` from
  `import.meta.env.BASE_URL`). State: zustand (persist to localStorage, guarded with try/catch).
- Styling: CSS custom-property tokens in `src/styles/tokens.css` + CSS Modules per component. No Tailwind,
  no CSS-in-JS, no UI kit. Icons: `lucide-react`. Fonts self-hosted via `@fontsource/ibm-plex-sans` and
  `@fontsource/ibm-plex-mono` (no runtime requests to any third party — the site must work offline).
- Deep-zoom: OpenSeadragon (npm) reading DZI pyramids generated at build time with `sharp`.
- Search: MiniSearch, index built at data-build time, loaded lazily.
- Package manager: npm. Node 26 is installed. Scripts: `npm run dev`, `npm run build`, `npm run preview`,
  `npm run typecheck`, `npm run data` (build data + search index), `npm run pages` (image pyramids),
  `npm run check` (typecheck + data validation + a Playwright smoke test; Chromium is already in
  `~/Library/Caches/ms-playwright`).
- Output: fully static `site/dist/`, deployable to any static host. Include `public/_redirects`
  (`/*  /index.html  200`) and a `404.html` copy of index for SPA fallback.

## 3. Repository layout and ownership

    dsp-a1/
      yamaha_dsp-a1_service.pdf      source scan (read-only)
      work/pages/full/p-NN.png       300-dpi page renders (NN = 01..91) — input to the image pipeline
      work/ocr/p-NN.json             OCR lines/words with page-pixel boxes — powers "search the original"
      work/tasks/*.md                the schemas the extraction agents were given (read these to know data shapes)
      work/EXTRACTION_GUIDE.md       conventions: page numbering, coordinates, provenance kinds
      data/manual/*.json             extracted manual data (source of truth; never edit by hand from the site)
      data/research/*.json           external research (sourced)
      data/locator/*.json            component positions on schematic/PCB pages
      data/synth/*.json              synthesized guides (troubleshooting, theory, refurbishment, glossary)
      data/notes/*.md                extraction agents' prose notes
      design/project/*.dc.html       the Claude Design canvas artboards (visual source of truth) + design/DESIGN.md
      site/                          THE APP (everything you create lives here)
        scripts/                     build-data, build-pages, validate, smoke test
        public/pages/…               generated pyramids + thumbs (gitignored-size; generated, never hand-edited)
        public/data/…                generated JSON chunks + search index
        src/app/                     shell, router, providers, feature registry        (FOUNDATION owns)
        src/styles/                  tokens.css, base.css                              (FOUNDATION owns)
        src/ui/                      shared primitives and core widgets                (FOUNDATION owns)
        src/lib/                     data access, provenance, settings store, utils    (FOUNDATION owns)
        src/features/<name>/         one folder per section                            (one FEATURE agent each)

**Multi-agent rule:** several agents work in this checkout at once. A feature agent writes only inside its
own `src/features/<name>/` (and its own `scripts/data/<name>.ts` transformer if it needs one). Shared code is
changed only by the foundation agent; if a feature needs a new shared primitive, it builds it locally in its
feature folder and notes it in `site/NOTES.md` under its own heading. Never reformat or "tidy" files you do
not own. Never delete another agent's files.

## 4. Feature registry (how sections plug in without touching shared files)

`src/app/registry.ts` discovers features with `import.meta.glob('../features/*/feature.ts(x)', {eager: true})`.
Each feature exports:

```ts
export const feature: FeatureDef = {
  id: 'schematics',
  nav: [{ group: 'Reference', label: 'Schematics', to: '/schematics', icon: CircuitBoard, order: 10 }],
  routes: [{ path: 'schematics', lazy: () => import('./SchematicsIndex') },
           { path: 'schematics/:sheet', lazy: () => import('./SchematicSheet') }],
  search?: () => Promise<SearchDoc[]>   // optional runtime docs; most search docs come from build-data
};
```

Nav groups, in order: **Diagnose** (Bench/home, Troubleshooter, Protection messages, DIAG mode) ·
**Understand** (How it works, Signal flow, Glossary) · **Reference** (Schematics, Circuit boards, IC pinouts,
Parts, Specifications, Display, Remote control, Original manual) · **Procedures** (Safety first, Disassembly,
Adjustments, Refurbish). The foundation ships a registered placeholder feature for every one of these so
the whole navigation works from day one; feature agents replace the placeholders.

## 5. Design system

Visual source of truth: `design/project/Main.dc.html` (and the other artboards as they appear; read
`design/DESIGN.md` if present). Look: **"bench instrument"** — graphite ground, fluorescent-display amber
as the one warm accent, signal-cyan for signal paths/links, hairline rules, IBM Plex Sans + IBM Plex Mono,
calm and dense like good test equipment. No gradients, no glassmorphism, no emoji, no left-border "callout"
cards, no drop-shadow soup. Radius 6–12 px. Hit targets ≥ 44 px. Visible focus rings.

Dark theme tokens (default follows `prefers-color-scheme`; user can override; store in settings):

    --bg #0D0F11  --surface #14171A  --surface-2 #1A1E22  --line #262B31  --line-strong #343A42
    --text #ECEAE4  --text-2 #C9CDD2  --text-3 #A9AFB6  --text-4 #8A929B
    --accent #FFB224 (amber; text on it: #14171A)   --signal #5CCFE6   --signal-surface #10262B
    --warn-surface #1D1508  --warn-line #5A3A12  --danger #FF7A59  --ok #6FD39B  --fl-bg #060707

Light ("paper") theme: warm paper ground (#F6F5F1), white surfaces, ink text (#15171A), amber darkened for
text use, cyan darkened (#0B6E7C). Derive the full set and verify 4.5:1 for all text pairs in both themes.
Implement with `:root[data-theme="dark"|"light"]` + `prefers-color-scheme` default.

Type scale (rem): 12 mono labels (uppercase, +0.08em tracking) · 13 small · 14 body-dense/UI · 16 reading
body · 20 section · 28 page title · 44 hero. Reading measure ≤ 72ch. Numbers/refs/part numbers/pin names in
Plex Mono. Spacing scale 4/8/12/16/24/32/40/56.

Scanned line art (schematics, PCB artwork, figures) is 1-bit black-on-white: in dark theme render it as
light lines on the dark ground (CSS `filter: invert(1)` with slight tint, or blend modes) — it must look
native in both themes, never a white rectangle on a dark page. Give the viewer a "paper/original" toggle.

## 6. Core concepts every section uses

**Provenance.** Data objects carry `src: {pdfPage, manualPage?, bbox?}` (parts rows use the compact
`src: [pdfPage, x, y, w, h]`) and optional `kind`: `manual` (default) | `derived` | `general` | `external`
(+ `url`, `confidence`). UI: a `<Source>` chip next to facts — solid outline "manual p.8", dashed cyan
"derived", dotted "external ↗". Clicking a manual chip opens the **Source drawer**: the original page in a
zoomable viewer, panned/zoomed to the bbox with the region highlighted, prev/next page, "open in Original
manual". External chips open the URL in a new tab and show the quote/confidence in a popover.
Bboxes are in 300-dpi page pixels; the page pyramid manifest gives each page's pixel size.

**Reading level.** Global setting `level: 'beginner' | 'technician'`. `<Explain beginner=… technician=…/>`
renders the right text and offers a one-tap peek at the other. Where data has `text` (verbatim manual) and
`plain`, show `plain` and offer "original wording".

**Market variant.** Global setting `market: 'U'|'C'|'R'|'T'|'A'|'B'|'G'|null` ("My unit"). Lists and values
that are market-specific highlight/filter to the chosen market; never hide data irreversibly — always a
"show all markets" affordance.

**Cross-linking.** Any reference designator (e.g. `R333`, `IC301`, `Q382C`), IC type, board name, DIAG menu
or glossary term rendered through `<Ref>` / `<Term>` becomes a link with a hover card (what it is, value,
part number, board) and "show on schematic / show on board / open in parts". Designators are **board-scoped**
(C101 exists on several boards): a ref is always resolved with its board, displayed as e.g. `MAIN · R333`.

**Search (⌘K / "/").** Command palette over: parts (ref, part number, description), IC pins, DIAG menus and
display strings, symptoms/troubleshooting nodes, glossary, sections, spec lines, and OCR full text of the
original pages (results from OCR deep-link into the Original manual viewer with the hit highlighted).

## 7. Shared widgets the foundation provides (`src/ui`)

- `AppShell` (sidebar nav that collapses to a drawer < 900 px, top bar with search trigger, market picker,
  theme toggle, reading-level switch), `Page`/`PageHeader`/`Section`, `Card`, `Button`, `Tabs`, `Segmented`,
  `Badge`, `Callout` (info/warn/danger — full outline, no left border stripe), `Kbd`, `Tooltip`, `Popover`,
  `Drawer`, `Dialog`, `EmptyState`, `Skeleton`, `Steps` (numbered procedure list with per-step check-off
  persisted locally).
- `DataTable`: virtualized (handles 5,000 rows), sortable, column filters, sticky header, row click, keyboard
  navigation, CSV export, compact mono styling.
- `DeepZoom`: OpenSeadragon wrapper. Props: `page` (pdf page number) or `source`; `overlays`:
  `{id, bbox|at, label?, tone?, kind: 'region'|'point'|'pin'|'highlight'}`; controlled `focus` (animate to a
  bbox/point); `onOverlayClick/hover`; `theme` (follow app / paper); toolbar (zoom, fit, rotate, fullscreen,
  layer toggles slot); minimap; keyboard pan/zoom; touch pinch. Overlays drawn in an SVG layer kept in sync
  with the viewport, in **page-pixel coordinates**.
- `SourceChip` + `SourceDrawer` (see provenance). `Explain`. `Ref`, `Term`, `BoardTag`, `MarketTag`.
- `FLDisplay`: renders the amplifier's 2-line fluorescent dot-matrix display from strings as 5×7 dot
  characters in amber on near-black (SVG or canvas, glyph table for ASCII + the symbols the manual uses),
  with dim "unlit" dots; used by the DIAG simulator, protection decoder and home page.
- `Figure`: a cropped region of an original page (`pdfPage` + `bbox`) rendered from the pyramid/full image
  with theme-aware line-art treatment, caption, and "open source" action; optional hotspot overlays.
- `lib/data.ts`: `loadData('manual/diag')` → cached fetch of `/data/manual/diag.json` (typed generics);
  `lib/pages.ts`: page manifest (pdfPage → size, manualPage, title, section, tile source);
  `lib/refs.ts`: board-scoped designator index (ref → part row, schematic positions, PCB positions);
  `lib/settings.ts`: zustand store (theme, level, market, checklist progress).

## 8. Image pipeline (`npm run pages`)

Input `work/pages/full/p-NN.png` (grayscale, up to 8609×6063). Output under `site/public/pages/`:
`p-NN.dzi` + `p-NN_files/` pyramids (512-px tiles; choose PNG vs lossless/near-lossless WebP by measuring —
line art must stay crisp, total output ideally < 150 MB), `thumb/p-NN.webp` (~400 px), `mid/p-NN.webp`
(~1600 px long side, for quick figures), and `manifest.json` (per page: width, height, manualPage, title,
section — take the page map from `work/EXTRACTION_GUIDE.md`). Skip pdfPage 1 (third-party cover sheet).
Incremental: skip pages already built unless `--force`.

## 9. Data pipeline (`npm run data`)

`scripts/build-data.ts` copies/normalizes `data/**/*.json` into `site/public/data/` (same relative paths),
tolerating files that do not exist yet (extraction is still running — the app must build and run with
partial data and show honest empty states), then builds: `refs.json` (board-scoped designator index from
parts + locator files), `search-index.json` (MiniSearch), `ocr/p-NN.json` (compact OCR lines for full-text
search of the original; trim word boxes to what search-highlighting needs). `scripts/validate.ts` reports
shape problems per file without failing the build on data that is merely missing.

## 10. Quality bar

- Responsive from 360 px to ultrawide; usable one-handed on a phone at the bench (big targets, no hover-only
  affordances). Keyboard accessible end to end; semantic HTML; ARIA only where needed; reduced-motion respected.
- Fast: route-level code splitting, data fetched per section, tables virtualized, images lazy. First load
  of the home page must not download schematics or the parts list.
- Honest: every empty/missing data state says what is missing. Derived/external content is always labelled.
  Safety-critical content (mains, stored charge) is conservative and prominent, never buried.
- Printable: procedures and checklists print cleanly (`@media print`).
- No dead links in nav; no console errors; `npm run check` green.

## 11. Advanced workbench capabilities (owner's requirement: accommodate ANY repair or analysis task)

The site is a repair **workbench**, not a document. Beyond reading, a user must be able to carry out and
record a whole repair or analysis job in it. These capabilities cut across sections; each names its owner.

**Case file (feature `workbench`).** A persistent local "case" (several can exist; export/import JSON, print
/ export as Markdown report): unit details (market, finish, serial, firmware M:/S: versions from DIAG 11),
symptoms, a timestamped log, photos-free notes, and — most important — a **measurement log**. Any place the
app shows an expected value (printed schematic voltage, rail voltage, idling-current rating, DIAG expected
level, AD DATA standard value, IC pin state) offers "log a measurement": the user types what they measured,
the app stores it against that node, compares it with the expected value and tolerance, and marks it
in-range / out-of-range. The case page then shows a rail-by-rail and channel-by-channel health table and
feeds the troubleshooter ("you measured −B = 0 V → skip to …"). Anything (a part, a region, a page box, a
step) can be pinned to the case. Shared API in `src/lib/case.ts` (foundation/workbench agent) so every
feature can call `logMeasurement`, `pin`, `useCase`.

**Tracers (feature `signal`).** (1) *Signal tracer*: pick a source and an output channel → the path is
highlighted across the redrawn block diagram, and listed stage by stage with board, ICs, connector pins,
mute/relay points, expected level where the manual gives one, and "probe here next" half-split guidance
(the tracer proposes the midpoint test that halves the remaining suspects, then narrows with each answer).
(2) *Power tree*: mains → fuses → transformer windings → rectifiers → regulators → rails → what each rail
feeds, with printed voltages, the detect lines to the CPU, and a measure-all checklist tied to the case.
(3) *Board interconnect map*: every board and every connector between boards, pin by pin (signal names from
the schematics), click-through to both ends on schematic and PCB.

**Decoders and calculators (feature `tools`, also embedded where relevant).** DIAG STATUS (1)–(8) hex →
bit meanings (toggle bits or type hex); AD DATA CHK (REC/KEY/THM/PRD/PRV %) → interpretation against the
standard tables; protection message decoder; idling-current helper (mV across the stated resistor ↔ mA,
in/out of 2.5–6 mV); dBV ↔ Vrms ↔ W into 4/6/8 Ω; resistor colour code and the manual's carbon-resistor
part-number lookup; capacitor code reader; Ohm's law / divider; heat-sink temperature rule of thumb is NOT
to be invented — only tools grounded in the manual or standard formulae.

**Explorers.** Schematic and PCB explorers support split view (schematic ↔ board synced on the selected
part), layer toggles, cross-sheet connector jumps, user pins/notes at coordinates, measured-vs-printed
voltage badges from the case, and deep links to any view state (sheet, zoom, selection, layers) so a
position can be shared or bookmarked.

**Component inspector (shared, opened from anywhere).** One panel for any designator: what it is in plain
words, value/rating/part number/markets/flags, role in its circuit block, where it is (schematic + board
thumbnails, one click to open), what connects to it when known, expected voltages, datasheet facts and
modern substitutes (external, labelled), age-risk note from the refurbishment data, add-to-BOM, pin-to-case.

**BOM builder (feature `parts`).** A cart across the whole site (add from tables, inspector, refurbishment
tiers): quantities, original Yamaha numbers, modern equivalents, notes, CSV/Markdown export, printable.

**Refurbishment planner (feature `refurbish`).** Tiers, per-task detail, progress check-off, automatic
capacitor lists per board from the parts data, cost estimates from sourced prices with ranges, feeds the BOM.

**Offline / bench use.** PWA: installable, service-worker precache of the app shell and data, runtime cache
of page tiles (cache-first), an "available offline" indicator and a "download everything for offline use"
action with size shown. Wake-lock toggle and a large-type "bench mode" for reading at arm's length.

**Power-user affordances.** Command palette actions (not just search): "locate R333", "decode status 24",
"open sheet MAIN", "log measurement", "toggle paper". Keyboard shortcuts with a `?` cheat sheet. Bookmarks
and recently-viewed. Every table exportable. Print styles for procedures, checklists, BOM and case report.

## 12. Guided repair journeys and the simple-question wizard (owner's requirement)

The owner pointed to a first-hand DSP-A1 repair video (summarised in `data/research/video-bughunter.json`)
as the model: simple, easy to follow, three real faults fixed for about US$12. The site must offer the same
experience for every common job, and a wizard that gets a non-expert from "what I see" to "the fix".

**Wizard (feature `troubleshoot`, the primary entry point from the home page).** One simple question per
screen in everyday words ("Does the display light up?", "Is it one speaker or all of them?", "Do you hear a
click a few seconds after switching on?"), big answer buttons including "I'm not sure" (which explains how
to find out), a visible trail of answers that can be stepped back, and a running "most likely causes" list
that re-ranks after each answer. Never asks for a measurement before it has exhausted questions that need
no tools; then graduates to "no-tools checks", "multimeter checks", "advanced checks". Every question node
says why it is being asked (one line). It ends in one or more **journeys**, with a confidence statement and
what to do if the fix does not work. Data: `data/synth/troubleshooting.json` (decision graph).

**Journeys (feature `guides`).** A library of step-by-step repair and maintenance guides, each one page,
modelled on good repair guides: title in the owner's words; a summary strip (difficulty, time, cost, tools,
parts with part numbers, risk level); "before you start" safety; numbered steps — one action per step, a
figure per step where the manual has one (board location from the PCB pages, the exact part highlighted on
the board and on the schematic, disassembly figures), the practical tips the factory manual omits (labelled
with their source, e.g. video timestamp links); "check your work" using DIAG mode after each fix; "if that
did not fix it" branches; "why this happens" at both reading levels; sources. Steps have check-off state
saved to the case file, and a journey can be printed. Data: `data/synth/journeys.json`.
Journeys cover at least: flickering display; second display line blank; settings forgotten after power-off;
main L/R silent or weak; one channel silent; shuts down after switch-on (each of the four protection
messages); no digital / Dolby Digital / DTS sound; scratchy controls and intermittent inputs; relay
dropouts; hum; fan; dead remote; setting idling current; safe first power-up; opening the unit; each
refurbishment task. Each links back into the explorers (schematic, board, parts) at the exact place.
