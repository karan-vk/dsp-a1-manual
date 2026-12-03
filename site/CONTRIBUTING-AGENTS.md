# Contributing: notes for feature agents

You are building one section of the DSP-A1 interactive service manual. The foundation (shell, design
system, data pipeline, search, viewers, shared state) is done and stable. This file is the contract. Read it,
`../work/BUILD_SPEC.md` and `../design/DESIGN.md` before you start, and open `/_kitchen` in the dev server
to see every widget in both themes.

```
bun run dev          # http://localhost:5173  (/_kitchen = widget gallery)
bun run data         # rebuild public/data from ../data (run after new extraction JSON lands)
bun run check        # typecheck + contrast + validate + build + Playwright smoke  ← must pass before you finish
```

## 1. The ownership rule

- **You own `src/features/<your-id>/` and nothing else.** Replace the placeholder that is already there
  (`feature.ts` + `Placeholder.tsx`); keep the same `id`, nav label and route paths unless your brief says
  otherwise.
- You may also add **one** build-time transformer, `scripts/data/<your-id>.ts` (§6).
- Never edit `src/ui/`, `src/lib/`, `src/app/`, `src/styles/`, other features, `scripts/*.ts`, or anything
  outside `site/`. **Never write into `../data`, `../work` or `../design`.**
- If you need a foundation change (a widget prop, a type, a bug fix), don't make it. Work around it inside
  your folder and write it down in `NOTES.md` under your heading (§11). The orchestrator batches them.
- Other features are being built at the same time. Link to them only through `links.*` (§5). Never import
  their files.

## 2. The feature registry

Every folder in `src/features/*/` with a `feature.ts(x)` exporting `feature` is picked up automatically
(`src/app/registry.ts`, via `import.meta.glob`). There is no central list to edit.

```ts
// src/features/parts/feature.ts — keep this file tiny: it is loaded eagerly at startup
import { PackageSearch } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'parts',
  nav: [{ group: 'Reference', label: 'Parts', to: '/parts', icon: PackageSearch, order: 40 }],
  routes: [
    { path: 'parts', lazy: () => import('./PartsPage.tsx') },          // module exports `Component`
    { path: 'parts/bom', lazy: () => import('./BomPage.tsx') },
  ],
  commands: [
    {
      id: 'parts.find',
      title: 'Find part number',
      match: (q) => (/^[A-Z]{2}\d{5,}/i.test(q) ? { title: `Find part ${q.toUpperCase()}` } : null),
      run: ({ navigate, query, close }) => { navigate(`/parts?q=${encodeURIComponent(query)}`); close(); },
    },
  ],
  inspector: [{ id: 'parts.subs', title: 'Substitutes', order: 20, lazy: () => import('./InspectorSubs.tsx') }],
};
```

| Field | Meaning |
|---|---|
| `id` | Folder name. Unique. |
| `nav[]` | Sidebar entries. `group` ∈ `Diagnose · Understand · Reference · Procedures`; `order` sorts inside the group. The order DESIGN.md §5.1 gives is already encoded in the placeholders, so keep their `order`. |
| `routes[]` | `path` relative to root, no leading slash (`'ics/:id'`). Route modules export `Component` (or default) and may export `loader` / `ErrorBoundary`. Use `lazy` always. The home route is `{ index: true, lazy }`. |
| `commands[]` | Command-palette actions (⌘K). Plain ones match on `title`/`keywords`; parameterised ones implement `match(query)`. |
| `search()` | Optional runtime search docs. Prefer adding docs at build time (§6). |
| `inspector[]` | Sections added to the shared component inspector (the drawer that opens from any `<Ref>`). `lazy` resolves to a default component receiving `{ refKey, designator, board, entry }`. Foundation sections use order 0–9, so use 10+. |
| `placeholder` | Foundation only. Remove it; the "soon" badge disappears. |

Duplicate route paths are reported in the dev console.

**Labels, groups and order are set centrally.** `src/app/nav.ts` (`NAV_OVERRIDES`, keyed by `to`) applies the
artboard labels and groups on top of what features declare: for example, `/troubleshoot` → "Diagnosis wizard",
`/case` → "My workbench", `/signal-flow` → "Signal and power tracer", `/schematics` → "Schematics and boards", with
`/boards` nested under it, and `/refurbish` moved to Reference. Your own `label` stays searchable as a keyword. Don't fight the
override; ask in NOTES if a label is wrong.

Extra `NavItemDef` fields (all optional):
- `parent: '/schematics'`: show the item indented right under that item (same group).
- `keywords: 'pcb foil layout'`: extra words for the sidebar filter and the palette.
- `to` may carry `?query` or `#hash` for sub-entries of a tabbed feature, e.g.
  `{ group: 'Reference', label: 'Fix the remote', to: '/remote?tab=fix', parent: '/remote', order: 71 }`.
  The sidebar highlights the most specific match (path + every query param + hash).

In dev, a feature whose module fails to import (a broken in-progress file) is **skipped** with a console error
instead of taking the whole app down. The production build still fails on it.

## 3. Page skeleton and styling rules

```tsx
import { Page, PageHeader, Section, SourceChip } from '../../ui/index.ts';
import s from './Parts.module.css';

export function Component() {
  return (
    <Page width="wide">                     {/* 'default' 1180 · 'wide' 1480 · 'full' edge-to-edge (viewers) */}
      <PageHeader crumbs={[{ label: 'Reference' }, { label: 'Parts' }]} title="Parts"
        lede="Every reference, Yamaha number and market variant." actions={<SourceChip src={{ pdfPage: 62 }} />} />
      <Section title="Electrical parts" aside="1 678 rows">…</Section>
    </Page>
  );
}
```

PageHeader sets `document.title`. For a custom header call `useDocumentTitle('…')` (lib/utils).

**Styling**

- CSS Modules next to your components (`Foo.module.css`). No global CSS, no inline colour values, no CSS-in-JS.
- **Only tokens** from `src/styles/tokens.css`: `var(--surface)`, `var(--text-3)`, `var(--sp-4)`,
  `var(--radius-md)`, `var(--fs-small)`, `var(--font-mono)` … The names and values follow DESIGN.md §2.
  Key colour tokens: `--bg --surface --surface-2 --line --line-strong --control-line --row-line --muted-line
  --text … --text-4 --nav-text --accent` (amber as text/outline) `--accent-fill --accent-ink --accent-surface
  --signal --signal-surface --warn-surface --warn-line --warn-text --danger --ok --fl-*`.
  Aliases kept for older code: `--accent-text` = `--accent`, `--on-accent` = `--accent-ink`, `--focus` = `--accent`.
- Amber = "you / selected / act here / caution". Cyan = "signal / circuit / derived". Never hue alone: selected
  also changes border or weight, bypassed is also dashed and labelled.
- Inputs and checkboxes use `--control-line` for their border (≥ 3:1), not `--line-strong`.
- **Never**: gradients, glass / backdrop blur, emoji, decorative icons, drop-shadow stacks, coloured
  left-border "stripe" cards, Yamaha logos or trade dress, more than the two accents.
- Hairline borders (`var(--hairline) solid var(--line)`), radius 8 for controls, 10–12 for cards.
- Mono (`var(--font-mono)` or class `mono`) for refs, part numbers, pins, values, key names, display strings,
  coordinates. Mono labels: class `label` (uppercase, tracked, `--text-4`).
- Hit targets ≥ 44 px (`var(--hit)`). Focus ring is global; never remove outlines.
- Motion 120–180 ms (`var(--dur-fast)`), always behind `prefers-reduced-motion` (base.css already zeroes
  transitions when reduced; `useReducedMotion()` for JS animation).
- Works at 360 px: one column under 600 px, wide tables inside `overflow-x: auto` boxes. The page itself
  must never scroll sideways (the smoke test fails on horizontal overflow).
- Print: the shell is hidden automatically (`[data-shell]`). Add `data-print="hide"` to controls that should
  not print. Procedures and checklists must print black on white.
- Scans: use `DeepZoom` / `Figure`. They render line art theme-aware via `--lineart-filter`. Never show a
  white page rectangle on the dark theme.

## 4. Shared widgets (`src/ui`, import from `../../ui/index.ts`)

Every widget is in `/_kitchen`. The props below are the stable API.

### Layout
- **`Page`** `{ width?: 'default'|'wide'|'full', className? }`
- **`PageHeader`** `{ title, docTitle?, eyebrow?, crumbs?: {label,to?}[], lede?, actions?, hero? }`
- **`Section`** `{ title?, id?, aside?, description?, actions?, level?: 2|3, className? }` (renders `<section>` with an `h2`/`h3`)
- **`Card`** `{ to?, href?, pad?: 'none'|'sm'|'md'|'lg', tone?: 'default'|'selected'|'signal'|'quiet'|'dashed', as? }`. A card with `to` is wholly a link.

### Controls
- **`Button`** `{ variant?: 'primary'|'secondary'|'ghost'|'danger', size?: 'sm'|'md'|'lg', icon?, iconRight?, iconOnly?, to?, href?, full?, pressed? }` plus the usual button attributes. With `iconOnly`, `children` becomes the aria-label and tooltip.
  `<Button to="/safety" variant="primary">Safety first</Button>` · `<Button iconOnly icon={<ZoomIn />}>Zoom in</Button>`
- **`Tabs`** `{ tabs: {id,label,content?,disabled?,count?}[], value?, defaultValue?, onChange?, label, stretch? }`: ARIA tabs with arrow keys.
- **`Segmented`** `<T>{ options: {value,label,icon?,title?}[], value, onChange, label, size?, full?, wrap? }`. Use `wrap` to let 5+ options wrap on phones.
- **`Tooltip`** `{ content, children: ReactElement, placement?, delay? }`
- **`Popover`** `{ trigger: (props) => ReactNode, children: ReactNode | (close) => ReactNode, placement?, openOn?: 'click'|'hover', open?, onOpenChange?, label?, width? }`
  ```tsx
  <Popover label="Filter" trigger={(p) => <Button {...p} variant="secondary">Board</Button>}>
    {(close) => <BoardList onPick={() => close()} />}
  </Popover>
  ```
- **`Dialog`** `{ open, onClose, title, footer?, wide?, flush? }` · **`Drawer`** `{ open, onClose, title, footer?, side?: 'right'|'left'|'bottom', width?, headerExtra?, flush? }`. Native `<dialog>`, focus trapped and returned, Esc closes. Drawer becomes a bottom sheet on phones.
- **`Kbd`**: `<Kbd>SET MENU +</Kbd>`

### Status and content
- **`Badge`** `{ tone?: 'neutral'|'accent'|'signal'|'warn'|'danger'|'ok', mono?, solid?, icon? }`
- **`Callout`** `{ tone?: 'info'|'warn'|'danger'|'ok', title?, icon?, actions? }`: safety text goes in a `warn`/`danger` callout *before* the action it guards.
- **`EmptyState`** `{ title, icon?, missing?: string[], actions?, compact? }`: the missing-data state of DESIGN §9. Say exactly what is missing; never guess.
  `<EmptyState title="No substitute recorded for this part yet" missing={['data/research/parts.json']} compact />`
- **`Skeleton`** `{ width?, height?, lines?, radius?, label? }`
- **`Steps`** `{ id, steps: {id,title,body?,aside?,hazard?}[], checkable?, toolbar?, start?, compact?, collapsible?: boolean | { title, defaultOpen? } }`: numbered procedure. `compact` gives dense rows with each body behind "Details". `collapsible` folds the whole list behind one header showing "n of m done". Both expand fully in print. Check-off state persists in `settings.checks[id]`, so use stable step ids. The toolbar shows progress, reset and print.
- **`Explain`** `{ beginner?, technician?, text?, plain?, source?, reading?, compact? }` (`compact`: UI size with the toggles inline, for lists): shows the reader's level first with a one-tap peek at the other level and at the original wording (`text`).
  ```tsx
  <Explain beginner={d.beginner} technician={d.meaning} text={d.cause} source={d} />
  ```
- **`FLDisplay`** `{ lines: string[], cols?=16, rows?=2, dot?=4, brightness?, allOn?, blink?, label?, bare?, lattice?, litCells? }`. `lattice` draws the DIAG checkerboard test pattern; `litCells` lights only those cell indexes (row-major).: the 5×7 dot-matrix front display, drawn as SVG. Leading spaces matter. The charset is printable ASCII plus `° µ Ω → ← ↑ ↓ ▶ ◀ █ · ±` (`FL_CHARSET`). Always readable by screen readers through `label` (default: the text).

### Data and provenance
- **`SourceChip`** `{ of?, src?, kind?: 'manual'|'derived'|'general'|'external', url?, basis?, confidence?, quote?, sourceTitle?, what?, children? }`
  - `<SourceChip of={row} />` reads `src`/`kind`/`url`/`basis`/`confidence` from any fact object.
  - manual (solid) → opens the **SourceDrawer** at the page, zoomed to the bbox, with prev/next and "Open in Original manual".
  - derived (dashed cyan) and general (dashed grey) → popover with basis + confidence in words.
  - external (dotted, ↗) → popover with title, quote and confidence; the link opens a new tab.
  - The label is the **printed** page (`manual p.9`); the drawer also shows the pdf page.
- **`SourceDrawer`**: mounted once globally. Open it from code with `openSource(src, label?)` (lib/provenance).
- **`Ref`** `{ designator? | children, board?, showBoard? }`: a board-scoped designator. Hover or focus shows a card (part no., description, where it is). Click opens the **component inspector** (§7).
  `<Ref designator="R333" board="MAIN" showBoard />` renders `MAIN · R333`.
- **`Term`** `{ id?, children }`: glossary term with a definition popover from `synth/glossary`. It shows the printed expansion (`text`) of abbreviations. At technician level it shows `short` followed by `technician`.
- **`BoardTag`** `{ board, link? }` · **`MarketTag`** `{ codes, showAll? }`: market codes, highlighting the user's "My unit" market.
- **`DataTable`** `<T>{ rows, columns: Column<T>[], rowKey, label, onRowClick?, activeKey?, scrollToKey?, rowTone?, rowHeight?=36, height?, filterable?, query?, initialSort?, exportName?, toolbar?, empty? }`
  - `Column<T>`: `{ key, header, headerText?, width?, value?(row), render?(row), sortable?, filter?: 'text'|'select'|false, mono?, align?, hideBelow? }`
  - Virtualised (thousands of rows are fine), sticky header, per-column filters, sorted CSV export of the filtered rows.
- **`DeepZoom`** `{ page | source, overlays?, focus?, focusKey?, activeId?, onOverlayClick?, onOverlayHover?, theme?: 'auto'|'paper', onThemeChange?, labels?: 'always'|'active'|'hover'|'none'|'never', toolbar?, toolbarExtra?, minimap?, height?, wheelZoom?, label?, className?, onViewportChange?, onReady?, flip?, rotation?, panOverOverlays? }`
  - Overlays use **page-pixel** coordinates (the same space as every `bbox` in the data): `{ id, bbox?: [x,y,w,h], at?: [x,y], label?, title?, tone?: 'accent'|'signal'|'danger'|'ok'|'neutral', kind?: 'region'|'point'|'pin'|'highlight', labels? }`.
  - Per-overlay `labels` overrides the viewer's mode. For example, use `'always'` for one layer and leave the rest on hover. `'hover'` = `'active'` and `'never'` = `'none'`.
  - `flip` mirrors the scan left to right (foil-side board drawings). Keep passing **unmirrored** coordinates: overlays, `focus` and `onViewportChange` are mirrored internally, labels stay readable, the minimap mirrors and the view stays on the same spot when it toggles. If you mirrored by hand with `TiledImage.setFlip`, drop that code before you adopt `flip`.
  - `rotation` (degrees) is applied on open and when it changes (pages printed sideways, e.g. pdf 85). The user can still rotate with the toolbar.
  - `panOverOverlays` makes overlays clickable while a drag still pans. Overlays don't catch the pointer: a click (pointer up without moving) and hovers are hit-tested, preferring the smallest box under the pointer, with 16 px of slop around points. Keyboard focus of overlays is unchanged.
  - `focus`: a bbox, `{ bbox, pad? }` or `{ at, size? }`. Change it or bump `focusKey` to animate there.
  - Keyboard: arrows pan, `+`/`-` zoom, `0` fits. The toolbar has zoom, fit, rotate, paper/line-art and fullscreen; `toolbarExtra` adds your layer toggles.
  - Lazy-loaded (OpenSeadragon lives in its own chunk).
  ```tsx
  <DeepZoom page={61} height="70vh" overlays={regions.map((r) => ({ id: r.id, bbox: r.bbox, label: r.title, kind: 'region', tone: 'signal' }))}
    activeId={sel} onOverlayClick={(o) => setSel(o.id)} focus={selBox} toolbarExtra={<LayerToggles />} />
  ```
- **`Figure`** `{ page, bbox?, alt, caption?, hotspots?: {id,bbox?,at?,label?,tone?,onClick?,showLabel?}[], labels?: 'always'|'hover', maxHeight?=520, paper?, noSource? }`: a static crop of a page, composed from the tile pyramid, theme-aware, with a source chip and an expand button that opens the SourceDrawer. `labels="always"` (or a hotspot's `showLabel`) keeps hotspot labels visible.

### Guided journeys (spec §12)
Use these for every step-by-step journey and wizard so they look and behave the same. They are demonstrated in `/_kitchen`.

- **`JourneyStep`** `{ n, id?, title, summary?, doneNote?, status?: 'todo'|'current'|'done'|'stuck', expanded?, hazard?, children?, figures?, tips?: {id?, text, video?: {url, t?, label?}, source?}[], source?, actions?, onDone?, onStuck?, onToggle?, onOpen?, stuckHelp?, doneLabel?, stuckLabel?, last?, className? }`
  - One numbered step on the journey rail. The circle is a check-off when `onToggle` is given.
  - The body shows the figures, then the tips (each with an optional video-timestamp chip), then the big **Done** / **I'm stuck** buttons.
  - `stuckHelp` is shown when the step is stuck. Steps print fully expanded.
  - Wrap steps in **`JourneySteps`** (an `<ol>`).
- **`VideoChip`** `{ url, t?, label?, title? }`: links a video at a moment (`t` in seconds or "1:23"). Helpers: `videoAt(url, t)` (YouTube `t=`, Vimeo `#t=`, otherwise `#t=`), `parseTimestamp`, `formatTimestamp`.
- **`QuestionCard`** `{ id?, question, why?, stage?: 'no-tools'|'multimeter'|'advanced'|string, progress?, children?, answers: {value,label,hint?,mono?,disabled?}[], value?, onAnswer, notSure?: {label?,hint?,help?,value?,continueLabel?}|false, trail?, onEditTrail?, columns?, footer?, autoFocus?, className? }`
  - One question in everyday words, with 2–4 big answers and always a "Not sure" path.
  - With `notSure.help`, the "Not sure" answer first explains how to find out, then answers `'unsure'`.
  - Focus moves to the question when `id` changes.
  - `trail` shows the answers so far; each one is tappable to change it.
  - **`AnswerTrail`** `{ items, onEdit?, label? }` is the breadcrumb on its own.
- Progress lives in `lib/journey.ts` (§9). Wire them together like this:
  ```tsx
  const j = useJourney('guide:relay-dropouts', { kind: 'guide', title: 'Relay drops out', url: links.guide('relay-dropouts'), steps: steps.map((st) => st.id) });
  <JourneySteps>{steps.map((st, i) => (
    <JourneyStep key={st.id} n={i + 1} title={st.title} status={j.status(st.id)} expanded={j.current === st.id}
      onOpen={() => j.setCurrent(st.id)} onToggle={(d) => j.setDone(st.id, d)}
      onDone={() => j.complete(st.id)} onStuck={() => j.stuck(st.id)} tips={st.tips} />
  ))}</JourneySteps>
  ```

### Shell (foundation only)
`AppShell`, `MarketPicker`, `FeaturePlaceholder`. You don't render these.

## 5. URLs: `src/lib/links.ts`

Link across sections only with `links.*`, and implement the URLs of your own section exactly as listed. Query
parameters are used so links keep working while a section is still a placeholder.

| Builder | URL | Owner |
|---|---|---|
| `links.part(board, ref)` · `links.partsQuery(q)` | `/parts?board=MAIN&ref=R333` · `/parts?q=…` | parts |
| `links.schematic(pdf, {ref, board, focus})` | `/schematics/61?ref=Q382C&board=MAIN` or `?focus=x,y,w,h` | schematics |
| `links.board(pdf, {ref, board, focus})` | `/boards/48?ref=…` | boards |
| `links.ic(id, pin?)` | `/ics/function-ic1#pin-21` | ics |
| `links.diagMenu(no, sub?)` | `/diag/10?sub=MAIN%20BYPASS` | diag |
| `links.protection(id)` | `/protection#i-protection` (slug of the display id) | protection |
| `links.symptom(id)` | `/troubleshoot?symptom=shuts-off` (ids in `lib/symptoms.ts`) | troubleshoot |
| `links.guide(id)` · `links.caseFile()` | `/guides/relay-dropouts` · `/case` | guides · workbench |
| `links.glossary(term)` | `/glossary#idling-current` | glossary |
| `links.signalFlow({stage, path})` | `/signal-flow?stage=decoders` (stage ids in `features/home/stages.ts`: `inputs dir decoders sound-fields dac power-amp`) | signal |
| `links.howItWorks(chapterId?)` | `/how-it-works#power` | how-it-works |
| `links.powerTree({ rail? })` · `links.interconnect({ connector? })` · `links.bom()` | `/power-tree?rail=%2BB` · `/interconnect?connector=CB901` · `/parts/bom` | signal · parts |
| `links.original(pdf, box?, q?)` | `/original/61?box=x,y,w,h&q=…` | foundation |
| `links.safety() · adjustments() · disassembly(n) · specs() · refurbish()` | `/safety` · `/adjustments` · `/disassembly#procedure-3` · … | procedures |

`slug(text)` makes the `#anchor` ids. Give the targets of these anchors matching `id` attributes.

**Reserved query parameter: `?beside=`.** Global split view stores the side page there (for example
`/schematics/61?beside=%2Fparts%3Fref%3DR333`). Don't use `beside` in your own URLs. When you rewrite your
query string, keep any parameters you don't own (e.g. update with `setSearchParams(p => { p.set(...); return p; })`
rather than replacing the whole string), or the split closes.

## 6. Data

### Runtime: `src/lib/data.ts`
`bun run data` copies every JSON file under `../data/{manual,research,locator,synth}` (minified) into
`public/data/`, keyed without extension: `manual/diag`, `research/unit`, `synth/troubleshooting` …

```ts
import { useData, useDataFiles, loadData, hasData } from '../../lib/data.ts';

const { data, loading, missing, error } = useData('manual/diag');   // typed for known files (KnownData)
const { data } = useData<MyShape>('synth/troubleshooting');          // or give the type
const { files } = useDataFiles(/^manual\/schematic-p\d+$/);          // index entries: { path, bytes, shape, counts, problems }
```

- Files appear while extraction is still running and **may be partial or missing**. Always handle `missing`
  with an `EmptyState` that names the file. Never invent a value to fill a gap, and never render bracket
  placeholders from the artboards (`[PART NO.]`).
- `loadData` consults `data/index.json` first, so a missing file is a `DataMissingError` and never a 404 in
  the console.
- Types for the extraction schemas are in `src/lib/types.ts`. Data is untrusted: guard optional fields.
- Generated files: `derived/parts` (every electrical parts row merged, with `file`), `refs` (§7),
  `search-index`, `ocr/p-NN` and `ocr/text`, `pages` (title overrides), `index`.

### Pages: `src/lib/pages.ts`
`useManifest()` gives `{ pages: [{ pdfPage, manualPage, title, section, width, height }], sections }`.
Helpers: `getPage(m, n)`, `manualLabel(manualPage, pdf)` → `"p.73"` / `"pp.65-66"`, `pdfPageForManual(m, 73)`,
`thumbUrl(n)`, `midUrl(n)`. PDF pages run 2–91 (page 1 is a third-party cover and is omitted). Every data
`src.pdfPage` and `bbox` uses this page numbering and these pixel coordinates (`work/pages/full/p-NN.png`).

### Build time: `scripts/data/<your-id>.ts` (optional)
Use it when your section needs derived JSON or extra search documents.

```ts
// scripts/data/glossary.ts — runs inside `bun run data` (Node 26, TypeScript type-stripping: no enums or namespaces)
export default async function (ctx) {
  const g = ctx.readJson('synth/glossary');            // already-parsed copy of an input file, or null
  if (!g) return;
  ctx.writeJson('derived/glossary-index', { terms: g.terms.map((t) => t.id) });  // → public/data/derived/…
  ctx.addSearchDocs(g.terms.map((t) => ({ id: `gl-${t.id}`, type: 'glossary', title: t.term, text: t.short, url: `/glossary#${t.id}` })));
}
```
`ctx = { dataDir, outDir, files: Map<path, json>, readJson, writeJson, addSearchDocs }`. A transformer that
throws is logged and skipped, so it cannot break the build. The search index already covers parts, ICs,
pins, schematic regions, boards, DIAG menus and display strings, protection messages, symptoms, specs,
procedures, adjustments, glossary and research reports. Add only what is missing.

## 7. Designators, refs and the component inspector

Designators are **board-scoped**: R333 exists on several boards. The key is `BOARD:REF` (`refKey('R333',
'MAIN (1)')` → `"MAIN:R333"`). `boardKey()` normalises printed names (`"MAIN (1)"`, `"MAIN P.C.B."` →
`MAIN`; `"TONE CON"` → `TONE CONTROL`).

```ts
import { useDesignator, resolveRef, findRefs, lookupRef, loadRefs } from '../../lib/refs.ts';
const { entry, candidates, loading } = useDesignator('R333', 'MAIN');
// entry: { ref, board, boardName, kind, parts: [{partNo, desc, value, …, file}], sch: [{pdfPage, at?, bbox?}], pcb: [...], ic?, role? }
```

`kindFromRef('Q382C')` → `'transistor'` (coarse category: `ic transistor diode connector jack relay fuse trimmer
switch crystal inductor passive display transformer other`), `refKindName('VR304')` → `'Trimmer / variable resistor'`.

`refs.json` is built from the parts lists, the IC files and every object in the schematic/PCB data that has
`ref` plus `at`/`bbox`. **Give your positioned objects `ref`, `board` and `at` or `bbox`** and they become
locatable across the whole app automatically.

`openInspector(ref, board)` (lib/inspector) opens the shared inspector drawer. It shows parts rows,
schematic and board locations as Figures, IC pinout, Add to BOM, Pin to case, plus the sections that features
contribute through `feature.inspector`. `<Ref>` opens it on click.

## 8. Provenance: every fact carries a source

The data uses `src` in these shapes. `normSrc()` accepts all of them (`SrcLike`):
- object `{ pdfPage, manualPage?, bbox?, at? }`
- tuple `[pdfPage, x, y, w, h]` (parts rows)
- a **list** of either, when one fact is printed on several pages. `normSrc()` returns the first,
  `normSrcList()` all of them; `SourceChip` shows one chip per manual page (`manual p.73` `p.74`).

Plus `kind: 'manual'|'derived'|'general'|'external'`, `url`, `basis`, `confidence: 'high'|'medium'|'low'`.
Put a `<SourceChip of={fact} />` at the end of the line or the top-right of the card the fact sits in.
Confidence is shown in words, never as a percentage. External facts always carry their url (on the fact or on
an enclosing object's `sources[]` / `source.url`; `bun run validate` checks it).

Safety facts that several pages state (fan test, DC-sense warning, SW701, VIDEO safety transistors, resistor
classes, AC outlets, rail names) live once in `lib/safety-facts.ts`. Import them instead of rewording them;
`factsForRef(board, ref)` and `resistorClass(code)` find the ones that apply to a part.

Never put internal paths (`data/manual/x.json`, `work/…`, script names) in user-facing text. `bun run data` rewrites
the ones in data strings, but strings in code are yours.

## 9. Settings and shared state (persisted, all in `src/lib`)

| Hook / function | What |
|---|---|
| `useLevel()` → `'beginner'|'technician'` | Reading level (sidebar switch). Beginner is the default: plain wording first. `Explain` handles it for you. |
| `useMarket()` → `'U'|'C'|'R'|'T'|'A'|'B'|'G'|null` | "My unit" market (top bar). `appliesToMarket(codes, mine)` and `MARKETS`/`marketName` are in `lib/markets`. Dim rows that don't apply, and always offer "show all markets". |
| `useSettings(s => s.theme)` | `'system'|'dark'|'light'`; `resolveTheme()`. You rarely need it: tokens switch automatically. |
| `usePaperDefault()` | The viewer default (line art vs paper). |
| `useCheck(listId, stepId)` → `[checked, set]` | Persisted check-off (used by `Steps`). |
| `useCaseStore` / `useCase()` / `logMeasurement()` / `pin()` / `addLog()` / `judge()` / `useMeasurement(node)` | The workbench case file (spec §11): measurements with expected value and tolerance, pinned items, log. Node ids: `"MAIN:R333"`, `"rail:+B"`, `"diag:9:THM"`. |
| `useBom` / `addToBom({ key, partNo, ref, board, desc, qty?, source })` / `useBomCount()` | Shopping list / BOM shared by parts, refurbish and the inspector. |
| `useHistory` / `useIsBookmarked(path)` | Recent pages (recorded automatically) and bookmarks (shown in the palette). |
| `openSource(src)` · `openInspector(ref, board)` | Global drawers. |
| `useJourney(id, { kind?, title?, url?, steps?: stepIds[], version? })` (lib/journey) | Progress for guided journeys, saved in the open case file (`CaseFile.journeys[id]`) so "resume where you left off" survives reloads and exports. It returns `{ progress, current, doneCount, total, percent, finished, answers, isDone, status(step), setDone, complete(step) (marks done, moves to the next step not done), setCurrent, stuck(step, note?), note, answer(node, value, { label, question, next }), backTo(i), finish(summary?), reset }`. `stuck` and `finish` also write to the case log. Use ids like `guide:<id>` and `wizard:<symptom>`. Pass `url` when the journey can render inside the split side pane. Pass `version: stepsVersion(stepTitles)` when step ids are positional (`s1`, `s2`…): progress saved against a different step list is then ignored instead of ticking the wrong steps. |
| `useJourneys({ unfinished?, kind? })` · `getJourney` · `updateJourney` · `resetJourney` | Lists and imperative access (Home uses `useJourneys({ unfinished: true })` for "Pick up where you left off"). |
| `ensureCase()` | Returns the open case file, creating one when none exists. |
| `CaseFile.purchaseHistory?` · `CaseFile.repairHistory?` · `CaseFile.journeys?` | Shared case-file fields. |
| `toast(text, { tone?, action?: { label, to? , run? }, ms? })` (lib/toast) | A short confirmation at the bottom ("Added to case file", with an Undo or Open action). |
| `usePane()` (lib/split) → `'main'|'side'` | Which pane your page renders in. The side pane is about 500–900 px wide while the viewport is ≥ 1100 px, so viewport media queries pick the desktop layout. Both panes are named size containers (`pane`) while split is on, and `useMediaQuery('(max-width: …)')` / `(min-width: …)` answers against the pane's width (plus the 232 px sidebar, so desktop breakpoints keep their meaning). For CSS, add `@container pane (max-width: N − 232px)` twins of your `@media (max-width: N)` rules: `python3 scripts/dev/pane-css.py` generates them. In the side pane, `useDocumentTitle` is ignored and links navigate only that pane. `openSplit(path)` / `closeSplit()` / `swapSplit(main)` / `promoteSplit()` control split view; `useSplit(s => s.path)` reads it. |
| `useBench()` · `useSettings(s => s.bench)` | Bench mode: bigger type and targets (`html[data-bench]`, `--hit: 56px`), screen kept awake. Use `var(--hit)` for big touch targets and they grow automatically. |
| `useSettings(s => s.theme)` may also be `'amber'` | Amber-on-black high-contrast theme (`html[data-hc="amber"]`, `data-theme="dark"`). Use tokens, never raw colours, and it just works. |
| `useOffline` (lib/offline) | PWA state: `sw`, `online`, `updateReady`, download progress. `savePagesOffline([pdfPages])` caches the tiles of the given pages (for a "Save this guide offline" button). |
| `usePrinting()` (lib/utils) | `true` between beforeprint/afterprint (expand collapsed content for print). |
| `window.dispatchEvent(new CustomEvent('dsp:search', { detail: 'R333' }))` | Opens the command palette, optionally with a query. |

Utilities (`lib/utils`): `cx`, `clamp`, `useMediaQuery`, `useReducedMotion`, `useDebounced`, `downloadText`,
`toCsv`, `isTypingTarget` (use it before handling single-key shortcuts), `useDocumentTitle`, `isMac`.
Persist your own small state with zustand + `jsonStorage()` from `lib/persist` (guarded localStorage), using
the name `dsp-a1-<your-id>`.

## 10. Keyboard, search and accessibility

- Global keys: `⌘K` / `Ctrl+K` / `/` open the palette, `?` opens the shortcuts dialog. Don't reuse these.
  For section keys, skip events where `isTypingTarget(e.target)` or a `dialog[open]` exists.
- Use semantic elements: `<a href>` (`Link`) to navigate, `<button>` for actions, `<table>` with `<th scope>`,
  `<ol>` for procedures, `<dl>` for part facts. Every icon-only control has a label. Toggles use
  `aria-pressed`, selected rows `aria-selected`.
- Every scan and overlay needs a text equivalent (list of blocks or parts beside the viewer).
- Hide text visually but keep it for screen readers with the global `.visually-hidden` (alias `.sr-only`) class.
- Palette actions provided by the foundation, so don't duplicate them:
  - "add MAIN:R333 to case", "add this page to case"
  - "go to R333 [on MAIN]"
  - "split parts" / "split /boards/48", plus close and swap split
  - "wizard shuts off"
  - "bench mode", "amber theme", "download for offline", "install app"

## 11. NOTES.md

Append to `site/NOTES.md` under a heading `## <feature-id>` (one section per feature, create yours once):
what you built, data you could not use and why, foundation requests (prefix `REQUEST:`), known gaps. Keep it
short, and don't edit other features' sections.

## 12. Checks before you finish

1. `bun run typecheck`: strict TS, `noUncheckedIndexedAccess`, no `any` leaks.
2. `bun run build`.
3. `bun run smoke`: visits every nav route, `/_kitchen` and the original-manual deep links in dark and light
   at 1440×900 and 390×844. It fails on console errors, page errors, failed requests or horizontal overflow,
   and saves screenshots to `.smoke/`. **Open the screenshots of your routes and fix what looks wrong.**
   `node scripts/smoke.ts --only /parts,/parts/bom` checks just yours (add `--quick` for dark desktop only).
4. Or all of it: `bun run check`.
