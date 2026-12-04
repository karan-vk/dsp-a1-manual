# Feature notes

One section per feature, headed `## <feature-id>` (the folder name under `src/features/`), appended by the
agent that owns it. Keep each section short:

- **Built**: what the section does now.
- **Data**: files used; files or fields that were missing or unusable, and why.
- **REQUEST:** foundation changes you need (one line each, prefixed `REQUEST:`). Don't change the foundation yourself.
- **Gaps**: known limitations left for later.

Don't edit other features' sections.

<!-- Sections below, in any order. -->

## parts

- **Built**: `/parts` with three tabs.
  - **Electrical**: a virtualised catalogue of all 1 678 rows across FUNCTION, MAIN, DSP, VIDEO and TONE CONTROL. Search covers ref, part number, value and type meaning. It is case-insensitive (so `Vi845900` = `VI845900`), treats O as 0, µ as u and "ohm" as Ω. Filters: board, kind or exact type code, market, △ safety, ★ new, "check" flags. All filter state is in the URL. Selected rows open a side panel at ≥1280 px and a bottom sheet below that. The panel shows:
    - a plain sentence, the type code explained (with its abbreviation-table chip) and "what the numbers mean";
    - safety, mains and stored-charge callouts, and the new / # marks with their legends;
    - every `uncertain`/`sic`/`discrepancy`/erratum/truncation note, with a "!" marker in the table;
    - market variants, the same part number elsewhere, and the pin-chart cell (pdf 53);
    - datasheet notes and substitutes (`research/semiconductors`);
    - schematic and board thumbnails via `refs`, and an inline crop of the printed row;
    - Add to BOM, Inspector and Pin to case.
  - **Mechanical** (`manual/mechanical`, with an empty state if it is absent): rows with exploded-view balloon crops.
  - **Resistor tables**: the carbon and chip value → part-number lookups, with the 39 Ω misprint flagged. Searching `R…` or arriving at an unlisted resistor explains why it isn't in the board lists.
  - Deep links: `?board=&ref=` (an unknown ref gets an explanatory callout), `?q=`, `?tab=`, `?sel=`.
- `/parts/bom`: the list from `lib/bom.ts` with quantity stepper, substitute and note fields, remove, clear (with confirmation), CSV, Markdown and print, and a △ warning for safety lines. `?add=MAIN:C380,FUNCTION:C21*2,VS548300,MAIN:C553@UA654220` adds items, reports any it can't find, then removes the parameter. `#caps` has electrolytic replacement lists per board, grouped by value and voltage with counts and refs, filtered by market (defaults to My unit). You can add one group or a whole board to the BOM, or export it as CSV.
- Palette commands: find part number, show ref (`MAIN C380`), open BOM, capacitor lists, resistor tables. Inspector section "In plain words" (order 12).
- **Data**: transformer `scripts/data/parts.ts` writes `derived/parts-catalogue.json`: all row fields plus the type dictionary, legends, the pdf-62 notes, the resistor tables, and the mechanical rows and balloons. If it is missing, the client falls back to the four raw `manual/parts-*.json` files. No electrical row carries `uncertain`/`sic` today; the "check" marker comes from `manualErratum`, `xref` and printing-oddity notes (heuristic in `model.ts`). No prices exist in the data, so none are shown.
- **Gaps**: substitutes exist only for the 15 transistor types in `research/semiconductors`. The mains and stored-charge callouts are rules (VIDEO refs 101–109; electrolytics ≥1000 µF and ≥25 V), not per-part data.
- REQUEST: `Segmented` doesn't wrap, so it overflows at 390 px with 5+ options. I used wrapping toggle buttons instead.
- REQUEST: `DataTable` `scrollToKey` sometimes leaves the target row at the bottom edge on first load, because `viewH` isn't measured yet.
- Dev note: other features' missing files broke the shared dev server. I ran mine with `site/.shots/parts/vite.parts-dev.config.mjs`, which stubs only missing imports in other feature folders. It is dev-only and safe to delete.

## safety

(Also covers `disassembly` and `adjustments`: one agent built the three Procedures pages as one area.)

- **Built**: `/safety`, the page every guide links to. It covers the five rules; a hazard map on the INTERNAL VIEW figure; mains; the big reservoir capacitors (C111–C114, values from `refs`, energy derived); a 5-step discharge procedure; the ±48 V / ±27 V rails; ESD (the manual's warning); first power-up with a dim-bulb or variac, labelled general practice; the manual's leakage test (steps, limits and figure); safety-critical (⚠) parts with live counts by type from `derived/parts`; lead solder; and all six cover notices. Anchors: `#rules #where #mains #capacitors #discharge #rails #esd #first-power-up #leakage #critical-parts #lead #notices`. Palette commands: discharge, first power-up, leakage.
- **Shared kit**: `src/features/safety/kit/` holds `ProcNav`, `SummaryStrip`, `SafetyFirst`, `GuideSteps`, `TipList`/`VideoChip`, `NeedList`, `RailCard`, `Split`, `CheckMark`, `OnThisPage` and the full data types. `GuideSteps` is the Journey artboard pattern: one step expanded, "Done — next step", "I am stuck" branches, persisted check-off, and every step prints. `disassembly` and `adjustments` import this kit. All three folders are mine, but if they are ever split up, the kit must move with them.
- **Data**: `manual/overview`, `manual/internal-view`, `manual/adjustments`, `refs`, `derived/parts`. Rail voltages are cited to schematic pdf 61/60 without a bbox.
- **Gaps**: the highest rail voltage is not confirmed. The schematic prints about ±47.7 V at the outputs, the reservoir capacitors are rated 71 V, and `overview.json` mentions ±60–70 V from the brief. The page shows a "check" marker for this.

## disassembly

- **Built**: `/disassembly`. A destination picker covers the 6 manual procedures plus DSP (3) and FUNCTION, which are not in the manual; their routes come from the video and are labelled as such. It computes the prerequisites ("To reach MAIN (3) you must first remove …"), either in manual order (the default: every earlier procedure) or the shortest route (`minimumPrerequisites`, shown with its confidence), plus screw totals for the route. The 6 procedures appear as guided steps (`#procedure-1…6`; the hash opens that step). Each step has screw-count chips per mark with what each holds, the verbatim text behind "Original wording", model differences, figure crops with this step's screws ringed in amber plus a text list, beginner detail, repair-video tips as external chips that deep-link the timestamp, grounded "I am stuck" branches, and safety callouts on 1/4/5/6. The page also has a full screw table (57 screws, ① – ⑩) and a 6-step reassembly checklist, which includes the manual's rear-panel ground note and links to safe first power-up and the leakage test.
- **Data**: `manual/disassembly`, `research/video-bughunter` (`disassemblyTips`).
- **Gaps**: no screw sizes. The manual has none on these pages, and the marks ①–⑩ could not be mapped to rows in `mechanical.json`, so the page links to the exploded views instead (original p.79). The FUNCTION and DSP (3) routes assume procedures 1–3 first (low confidence, stated on the page).

## adjustments

- **Built**: `/adjustments`, the idling current for all 7 channels.
  - A summary strip and a live-work danger callout.
  - "Why idling current matters" in plain words, with the technician text and the long explanation one tap away.
  - The 8-step guided procedure, with the "A or B" inset, a 10-minute warm-up timer, and stuck branches.
  - **Live readings**: per channel, the user types mV (the sign is ignored). The page shows in range / low / high / zero against 2.5–6 mV and the mA value (derived), and says which trimmer to turn. Direction: clockwise to raise, anticlockwise to lower, chipped *derived, low confidence* because the manual gives no direction. "Save to case file" calls `logMeasurement` with node `MAIN:R333`, `MAIN:R445`, … `VIDEO:R350`. The rail lists the saved readings per channel.
  - Channel cards carry `Ref`s for the test resistor and trimmer, plus "On the board" (`links.board(pcb page, {ref, board})` from `refs`) and "On the schematic" (with the bbox where the data has one).
  - The test-point drawing highlights the selected channel; click a ring to select a channel.
  - **Misprint section**: the table prints R455 / R551; the page uses R445 / R511, citing the table, the drawing, schematic p.73 and parts p.81. The table as printed is shown with "check" markers.
- **Data**: `manual/adjustments`, `refs`.
- **Gaps**: the VIDEO (5) refs (R339/R350/VR301/VR302) have no board position in `refs` yet, so "On the board" falls back to board page 51 without a ref focus.
- REQUEST: `lib/types.ts` `AdjustmentsFile`, `OverviewFile` and the disassembly/video shapes are much thinner than the data. I typed them locally in `safety/kit/types.ts`; the foundation may want to adopt them.
- Note for the orchestrator: other agents' unfinished `feature.ts` files currently point at missing modules (e.g. `specs/NoticesPage.tsx`, `boards/BoardsIndex.tsx`), and that breaks the whole dev app. I took screenshots through a temporary Vite config that stubbed missing feature modules; it has been removed.

## ics

- Built `/ics`, `/ics/:id` (seven pinouts with `#pin-N` deep links), and `/ics/semiconductors` (40 outlines for 100 types). The IC explorer includes package selection, pin filtering, two reading levels, circuit links, block diagrams where printed, a shared component-inspector section, and printable probe sheets with persisted checkmarks, CSV, and case-file measurements.
- Data: `manual/ics-a`, `manual/ics-b`, `manual/semiconductors`, `research/semiconductors`, and `manual/schematic-p57` for Main CPU pin-specific schematic references. Other schematic readings use the IC files' cross-references. Uncertain readings and lead orders retain their source notes.
- Gaps: Printed DC values come without tolerances. Case measurements record the nominal reference and leave judgment open. Datasheet and substitute coverage depends on the current research snapshot. The generated public research file needs the integration data refresh.
- Verified: IC-scoped typecheck and Playwright at 1440×900 and 390×844 in dark and light. Screenshots and the sample printout are in `.shots/ics/`. Playwright isolated the unfinished Signal registration in its browser context.

## tools

- **Built** `/tools` and `/tools/:tool` with resistor bands and value search, capacitor codes, Yamaha part numbers and abbreviations, idling current, Ohm’s law and a divider, dB and power, speaker impedance, protection messages, DIAG keys, STATUS and AD DATA CHK. Tool inputs use shareable URLs. Results can be pinned, entered readings can be logged, and adjustments can open beside the idling calculator.
- **Data** `derived/parts` from `manual/parts-a` through `parts-d`, plus the original abbreviation and resistor tables in `parts-a` and `parts-d`, `manual/adjustments`, `manual/rear-panels` and `manual/diag`. The calculator uses the board-scoped 0.22 Ω element, flags the two misprinted adjustment references, and cites Yamaha’s owner’s manual for the faint 6 Ω left/front-effect limit.
- **Gaps** The service manual gives whole-byte descriptions for STATUS (2)–(7) and STATUS (8) byte 1. Those views show the binary conversion and documented byte description. Manufacturer-specific capacitor marks require the corresponding datasheet.

## diag

- **Built**: `/diag` and `/diag/:menu?sub=<sub-menu name>` (deep link opens the simulator already inside DIAG at that screen). One page: (1) how to enter DIAG, with the cover drawing of the front panel and numbered key markers; (2) simulator: 2×16 `FLDisplay` showing exactly the manual's strings, on-screen amplifier keys (PROGRAM ±, SET MENU ±, POWER, EFFECT/INPUT MODE) or the remote's cursor / PROGRAM-number keys, hold-to-enter sequence, 2 s opening with optional stored protection message, menu 6 display-check sequence (auto or "Next step" under reduced motion, own lattice drawing), menu 11 EXIT and the menu-8 memory-wipe warnings on leaving, per-screen signal-path blocks (working / bypassed / not working written out), cautions and expected PRE OUT levels; (3) per-menu guide (what it tests in two reading levels, sub-menus, good vs suspect rows, suspect chips/boards from the trouble tables, menu-specific tables for menus 3, 5, 9, 10, 11); (4) decoders: AD DATA (REC/KEY/THM/PRD/PRV, shown on the FL display, ±4 tolerance, trip rules) and STATUS bits (hex or tap bits; STATUS (1) bytes 1–2, (8) bytes 2–3, menu 3 binary; raw-only STATUS (2)–(7) explained); (5) fault-narrowing steps (`Steps`, persisted) and the manual's trouble table; (6) every open doubt / misprint from `diag.json`.
- **Data**: `manual/diag` (everything), `manual/overview` (front-panel figure + key positions for the hotspots), `lib/symptoms` for the "Troubleshoot …" links. Final `diag.json` was re-checked at the end (public copy identical to `data/manual`).
- **Key mappings**: only those in `operation` (PROGRAM ±, SET MENU ±, remote cursor △/▽, cursor +/−, PROGRAM number keys, press same number again). The manual does not say whether menus wrap, nor which remote keys are 10 and 11, so the simulator stops at the ends and says so. The jump list beside the simulator is a page shortcut, labelled as such.
- **Guessed screens** (sub-menus whose display the manual does not draw: menu 5 rows 2–12, menu 7 channels, STATUS (4)–(7)) are shown with a "check" marker; menu 6's return-to-initial after the lattice step is the extractor's reading (uncertain flag shown).
- **REQUEST:** none blocking. Nice-to-have: a shared `FLDisplay` `lattice` prop (the display-check checkerboard is drawn by `features/diag/Lattice.tsx`), and a `Figure` hotspot label that is always visible.
- **Gaps**: no search docs / transformer added (the index already covers menus and display strings). Board links go through `<Ref>` (inspector) rather than a board page; schematic page numbers used by protection (57 FUNCTION, 61 MAIN) come from the T03 note.

## protection

- **Built**: `/protection` with a large "My amp shuts off" entry (wizard link `links.symptom('shuts-off')`, DIAG link, safety callout, "how fast did it switch off?" picker → card anchors `#i-protection #ps-prt #dc-prt #tmp-prt`); one card per message (FL display, shut-off speed, what the display shows, plain/technician meaning, "what the number means" decoder for PS/DC/TMP, ranked causes, safe first checks then technician steps behind a danger callout, links to wizard, guides, DIAG menu 9, CPU pin, FUNCTION schematic); how history is stored/cleared; technician section on the four detection inputs (CPU pin, port, normal % and volts, schematic voltage, behaviour) with range bars and a watched-circuit → pin → message lane per signal.
- **Data**: `manual/diag` (protection, menu 9), `manual/ics-a` (IC1 pins 30, 31, 34, 65). Ranked causes and check lists are authored in `features/protection/content.ts`; each carries a chip saying whether it is the manual's own sentence, a derived reading, or general practice (the manual ranks nothing).
- **Journeys**: `data/synth/journeys.json` did not exist yet. Cards read it defensively (any array of objects with string `id`, at top level or under journeys/guides/items; a guide is offered when its text mentions the message) and otherwise only the `/troubleshoot?symptom=shuts-off` link is shown. **When journeys.json lands, check that the shape matches** and, ideally, give guides a `protection` / `symptoms` field.
- **Gaps**: THM schematic voltage (1.3 vs 1.5 V) and the J/U/C vs R/T/A/B/G heat-sink sentence are shown with "check" markers, not resolved.

## specs

- **Built** /specs with 75 ratings and market filtering, /specs/front and /specs/rear with scan overlays, /specs/inside with 12 callouts and a board or schematic split view, /specs/set-menu with presets and dimensions, /specs/dsp-programs with sortable presets and side-by-side comparison, and /specs/notices with the printable leakage checklist and case readings.
- **Data** Uses all six supplied front-matter datasets (overview, specs, rear-panels, internal-view, set-menu and dsp-programs). The owner's manual confirms the name of DTS SET and the left-position front-effect minimum impedance. Original service-manual readings and flags remain visible.
- **Gaps** The 4?0 W drawing vs. 500 W specification remains unresolved. Only R/T has a full rear drawing, so the other five variants link back to that diagram for connections outside the scan. Composite specification values can be logged as written readings. Numeric pass/fail is available for the published signal-to-noise thresholds and leakage limit.
- **Verification** The specs folder reported no TypeScript errors. Playwright covered all seven routes at 1440×900 and 390×844 in dark and light, plus market switching, comparisons, source and case actions. Screenshots in `.shots/specs/`. In-progress signal, glossary and how-it-works imports returned Vite errors during shared-branch testing. The feature check used a temporary dev config that excluded those entries and used a separate Vite cache.

## workbench

- **Built**: `/case` has a first-run onboarding screen, multiple local case files, unit details and history, symptoms, an expected-versus-measured test log, pinned links and IC probe sheets, a timestamped timeline, and a derived next step. The shared shopping list is included in print and Markdown reports. JSON export/import carries the selected case and preserves an existing case if its ID collides. `/case?action=measure` opens the measurement form from the command palette.
- **Data**: `manual/adjustments` (all seven channels, using R445/R511 with the printed discrepancies and their sources), `manual/diag` (menu 11 and monitored rail names), `manual/schematic-p60` and `manual/schematic-p61` (printed rail voltages), `manual/ics-a` and `manual/ics-b` (pinned and logged IC voltages). Printed nominal voltages without published limits show “No tolerance given” once measured. Missing rail values link to their original schematic.
- **REQUEST:** Promote `purchaseHistory?` and `repairHistory?` to shared `CaseFile` fields if other features need them. They already persist with the case and round-trip through JSON.
- **REQUEST:** Add canonical `links.powerTree()` and `links.bom()` builders. These two controls currently use their registered route paths.
- **Checks**: No workbench type errors. Playwright covered both themes at 1440×900 and 390×844, JSON round-trip and invalid input, local reload, alternate resistor measurements, IC probe-sheet integration, shared BOM, Markdown, print, and missing schematic data. Incomplete sibling feature registries were stubbed for isolated browser runs. Screenshots are under `site/.shots/workbench/`.

## boards

- **Built**: `/boards` index — chassis map drawn from the INTERNAL VIEW callouts (hover/click ↔ cards), one card per board
  (plain-words job via `Explain`, where it sits, how to reach it from the disassembly procedures, connectors linking to the other
  board, parts count, safety note), a recapping section (electrolytics per family), and the list of PCB pages not mapped yet.
  Handles `?board=` (from `BoardTag`), `#<board-id>` and `?find=<ref>` (palette fallback).
  `/boards/:page` — DeepZoom with board outlines and every located part as overlays; tap → inline inspector (parts rows, connector
  pin list, adjustment procedure, test-point waveform figures, measurement logging, add to case file, show on schematic, full
  inspector, copy link); find-a-part with "1 of n" plus "elsewhere / not mapped" hints; highlight by type (electrolytics,
  transistors, ICs, connectors, trimmers, test points); layers "Electrolytic map" (located caps labelled with value + grouped
  recap table, add-all to BOM, CSV) and "Idling test points" (all seven channels from adjustments.json, trimmers + test
  resistors + probe pins on MAIN (1) and VIDEO (5), misprint markers R455→R445 / R551→R511, log mV to the case file, the
  manual's test-point figure); per-drawing side notes (foil/component, market variants); Mirror; split view with the matching
  schematic sheet (two-way selection when refs.json has schematic positions). Text equivalent list of everything on the page.
  All view state is in the URL: `ref board focus layers=el,idle types=… mirror=1 split=1 sheet=N`. `[` / `]` change page.
  Palette: "MAIN R333" / "locate R333" → board position; electrolytic map; idling test points. Inspector section "On the
  circuit board" (order 15).
- **Data**: manual/pcb-*.json (any file matching `^manual/pcb-`), refs.json (positions, parts info), derived/parts (family counts,
  C.EL rows), internal-view, disassembly, adjustments. Board → schematic sheet map is hard-coded from the printed sheet titles
  (pdf 54–61) and shown with a derived chip. No transformer.
- **Mirror** uses `TiledImage.setFlip()` on the viewer from `onReady` and mirrors overlay/focus coordinates in the feature,
  so labels stay readable. REQUEST: a `flip` prop on `DeepZoom` that does this internally (and mirrors the minimap).
- REQUEST: `DeepZoom` overlays could take a per-overlay `labels` override (wanted: always-on labels for a layer, hover-only for the rest).
- **Gaps**: the parts list is per board family, so counts and the capacitor list cover e.g. all MAIN boards together;
  most small parts (≈90 % of electrolytics) have no board position yet — they are listed but not marked. The view `components`
  array newly added to pcb-a (printed reference labels) is not read yet beyond what refs.json already merges.
  Dev-time note: other features' unfinished imports break `vite` dev; I screenshotted with a scratch config in `.shots/boards/`.

## display

- **Built** /display with an interactive amber replica, all 32 grids and 22 fixed indicator segments, enlarged dot selection, V901 and driver pin traces, drawing comparison, and the menu 6 simulator. The route accepts `?grid=&anode=&pin=&mode=test` and section anchors. The 138-position pin explorer highlights NP and filament groups, filters and exports the table, and records pins and printed-voltage measurements in the case file. The shared inspector includes V901, IC901 and IC902.
- **Data** Uses `manual/display`, `manual/schematic-p58`, `manual/diag` and `research/video-bughunter`. The fault cards include the cracked solder joints and the FUNCTION IC5 shared-bus repair. Display-specific doubts from T04, driver inset discrepancies and the DIAG sequence ambiguities are shown with sources.
- **Gaps** Menu 6 uses 2 seconds at full brightness and 2 at half, and returns to the initial display after the lattice. The timing and return are readings of the diagram. The fixed indicators in the simulated sequence are approximate. Symptom cards use the repair-guide index until `synth/journeys` provides matching guides.
- **Verification** All 32 grid and 70 dot-to-driver connections were cross-checked against the schematic. Feature typecheck and Playwright at 1440×900 and 390×844 in both themes. Playwright isolated in-progress imports from other features. Screenshots in `site/.shots/display/`.

## schematics

- **Built** `/schematics` is the sheet index. It has cards for the 8 fold-out sheets (pdf 54–61) with thumbnail, transcribed/being-transcribed badge, level-aware summary and counts, a "find a part" form (`?find=`, board-scoped hits from refs.json) and a "How the boards connect" interconnect table.
  `/schematics/:sheet` (pdf page number) puts the original scan in `DeepZoom` with a live overlay:
  - blocks outline (plain summary per block), parts, printed DC voltages, signals (net highlight that dims the rest), and "check" flags for uncertain / sic / discrepancy items. The layers toggle and persist.
  - tap/hover → panel inspector. It shows part facts, voltage tiles with "Log" (your reading against the printed value), connector "Follow to the other sheet", pin table, matching failure modes, "Show on board", "Open in parts", "Add to case file", full inspector.
  - ref/signal search combobox with zoom, and the tabs Blocks / Parts / Signals / Voltages / Notes (keyboard-accessible lists of everything on the overlay). `[` `]` change sheet, Esc clears.
  - split view (`Board`) opens the matching circuit-board page in a second `DeepZoom` with the part pinned.
  - safety callout on MAIN/VIDEO sheets, power-amp blocks and ±B supplies (short strip on phones).
  - "being transcribed — view the original" state: a missing sheet JSON still shows the scan, plus any refs.json positions as tappable parts.
  - The shared-inspector section `schematics.context` (order 12) gives the block, its printed voltages and "Open on the X sheet". Palette: "locate IC2" / "open schematic sheet …".
- **Deep links** `?ref=&board=`, `?region=`, `?net=`, `?path=`, `?focus=` / `?box=` (a box equal to a block's outline selects that block), `?layers=blocks,parts,volts,nets,flags`, `?split=1`. "Copy link" writes the current view.
- **Data** `manual/schematic-p54…p61.json`, normalized by `model.ts` (pure TS, shared with the transformer). Also refs.json (board-scoped `BOARD:REF`, sch/pcb positions) and manifest. Transformer `scripts/data/schematics.ts` writes `derived/schematics` (sheet summaries, connectors, net counts, ~40 KB) and adds search docs `net:<pdf>:<NAME>` for signals that leave the sheet. The index falls back to the raw sheets if the derived file is missing.
- **Gaps**
  - The measurement allowance (±10 % of the printed value, at least ±0.1 V) is general practice, chipped as such, not from the manual.
  - Most IC pin positions aren't transcribed, so pin voltages show in the table more than on the scan.
  - Cross-sheet "follow" resolves the mate connector heuristically (pdfPage hint → refs.json → printed page via manifest → board name), and says so when unsure.
  - Overlays use DeepZoom `panOverOverlays` + `onOverlayClick`/`onOverlayHover` (a drag still pans). Keyboard users reach overlay items through the panel lists. Since the switch, tapping empty scan no longer clears the selection (use Esc or "Clear selection"), and undrawn passives (zoomed out) can't be tapped.
  - Passive parts only draw when zoomed in (performance on phones).
- ~~REQUEST: DeepZoom clickable overlays that still pan~~ — done (`panOverOverlays`), adopted here.
- REQUEST: per-overlay `labels` override (`always` / `hover` / `never`) instead of one global mode. boards asked for this too.
- REQUEST: a shared `kindFromRef(designator)` (R/C/Q/IC/D/L/VR/CN… → kind label) in `lib/refs.ts`. schematics has its own in `model.ts`.

## how-it-works
Built `/how-it-works` (and `/how-it-works/:topic`, `#chapter-id`; topic redirects to the hash). Folder `src/features/how-it-works/`.
- **Data:** `synth/how-it-works` (16 chapters, 27-board map, protection messages), `manual/internal-view` (chassis drawing and callout positions for the board map). No transformer.
- **Page:** header with a reading-level switch (same setting as the sidebar), animated signal overview, sticky chapter rail (horizontal chip strip under 1000 px), then the 16 chapters.
- **Chapter:** claims at the reader's level, each with its own SourceChip plus the supporting scan chips; "show technician/beginner version" peek per chapter; figures as `Figure` crops with a link ("See on schematic" for pdf 54–61, "See on the board drawing" for 42–53, otherwise "Open the original page"; the expand button opens the SourceDrawer); key parts as `Ref` (click → inspector) with Schematic / Parts links through `links.*`; "What goes wrong here" cards linking to `/troubleshoot?symptom=` and `/diag/N`. Mains/rail chapters (power, power-amplifiers, protection) open with the warn callout.
- **Protection chapter** shows the four messages on `FLDisplay` with the printed wording behind "Original wording".
- **Board map** (`#board-map-explorer`, state in `?board=`/`?family=`): chassis drawing with a dot per located board (12 callouts of the internal view), 27 tiles, detail panel with board artwork crop, "Board artwork" and "See on schematic" links, key parts on that board.
- **Signal overview:** pure CSS wave of light through 8 stages; pause button; disabled entirely under `prefers-reduced-motion`; selecting a stage shows plain/technician text and links to the chapter and `/signal-flow?stage=`.
- **Glossary integration:** first occurrence per chapter of acronym-style glossary terms and a short list of plain words is wrapped in the shared `Term` popover.
- **Open doubts** from `data/notes/SYNTH-howitworks.md` (THM 1.3/1.5 V, VP base voltage, R MODEL, C21 retention, reset wiring) are shown as "check" notes in the relevant chapters (text is hard-coded in `ChapterView.tsx` because the JSON carries no flag for them).
- **Gaps:** the 15 boards without a callout have no chassis position (the manual does not give one); the animation is illustrative, not a measured timing. The signal-overview stage texts are written in the component (derived from the chapter text, chip points at the block-diagram claim).
- **REQUEST:** none required. Optional: `links.howItWorks(chapterId)` in `lib/links.ts` returning `/how-it-works#<id>` so other features can deep-link a chapter (chapter ids: big-picture, power, microcomputers, analog-inputs, digital-inputs, decoders, sound-field, converters, volume-tone, power-amplifiers, protection, front-display, video, memory, cooling, board-map).

## glossary
Built `/glossary`. Folder `src/features/glossary/`. Data: `synth/glossary` (334 terms: 142 concepts, 82 manual usages, 110 parts-list abbreviations). No transformer (the search index already contains glossary docs).
- Instant search (ranked: exact/alias/prefix/contains in term, aka, printed expansion, definition), category filter with counts, A–Z jump strip (letters without terms are dimmed), `?q=` and `?cat=` (`all|concept|usage|abbr`) URLs, `/glossary#term-id` deep links (clears filters that would hide the term, scrolls to it and outlines it), per-term permalink button.
- Each term: plain definition with technician version behind a peek, printed expansion for abbreviations, aliases, related-term chips that link within the glossary, SourceChip (manual chip opens the page; "Show the printed entry" shows the page-62 crop inline).
- **Term widget:** works as is. `ui/Term.tsx` already loads `synth/glossary` (`terms[]`, `short`/`technician`, `aka`, ids and `slug(term)` keys), so `<Term id="rail">` tooltips work site-wide, and its "Open in glossary" link lands on `/glossary#id`.
- **REQUEST (optional, ui/Term.tsx):** for entries with a `text` field (parts-list abbreviations) show the printed expansion under the term name in the popover (`GlossaryEntry` needs `text?: string`), and for technician level show `short + ' ' + technician` rather than `technician` alone — in the data `technician` is an addition to `short`, not a standalone definition. Also, for entries that have no `beginner`, `Term` already falls back to `short`, which is correct.

## remote
Built `/remote` (nav "Remote control", Reference group). Folder `src/features/remote/`; transformer `scripts/data/remote.ts` (search docs for 62 keys, 6 symptoms, 3 sections; `bun run data` ran OK). One route with five tabs, all state in the URL: `?tab=keys|how|fix|circuit|parts`, `key=N`, `cover=open|closed`, `sw1=set|param`, `sw2=A|B|C`, `sw3=off|quick|slow`, `symptom=dead|some-keys|learning|amp|weak|lamps`, `part=Q1`, `dead=1,9,17` (marked keys in the matrix helper). Palette commands: `remote.key`, `remote.fix`.
- **Keys:** redrawn remote (62 real buttons positioned from the page-86 drawing), lid / bank / macro / set switch bar, tap a key for: what it does now, all six modes, built-in code grid, learn/macro eligibility, lit lamps, circuit role, add to case file, "this key is dead". Closed lid dims and hatches the 38 covered keys. Key finder, per-area list, and a 58-row table at the current switch positions.
- **How it works:** identity, sliders, source modes and control transmission (ring keys follow the selected source), learning, 13 factory macros, key lamps, and the six printed discrepancies (`undrawn-k27`, `z10-z11-drawing`, `fixed-key-28`, `learn-switch`, `action-41-42`, `lighting-cd`) as flags with key links; printed values are kept.
- **Troubleshoot:** six symptoms with persisted check-off steps. "Some keys dead" embeds the 8x8 matrix helper (SCN0-7 / SEN0-7, test points, contacts). "Amp ignores a good remote" links to the front-panel IR receiver (U901, CB901, CB4, IC1 pin 19), the troubleshooter, Safety and DIAG, with a mains/rails callout. Failure modes and test points from the schematic.
- **Circuit:** redrawn 10-region block diagram with transmit / learn / light paths, region panel, DeepZoom of page 85 with overlays, rails, 145-item component table, IC1-IC4 pin tables.
- **Parts:** exploded view (p.103) with balloon hotspots, VZ338400 assembly, mechanical parts table with Add to BOM, bracket-A OCR note, replacement-handset card from `research/unit` (`parts-remote`, external chip).
- **Data:** `manual/remote` (pp.85-89, 99-103), `data/notes/T21.md` content, `research/unit` fact `parts-remote`. Every fact carries a SourceChip, or the dashed derived chip with its basis.
- **Gaps (stated in the UI as "not in the manual"):** no learning procedure, memory type or backup time, lamp timeout or macro timing. Z11 has no drawn position. The lid outline is illustrative. LIGHT (key 62) is a separate button outside the drawing. Remote components (R1, Q1...) are not board-scoped so are not in `refs.json`: shown as links to the Circuit tab, not `<Ref>`. U901 is not in `refs.json`. No guides/journey link for "remote dead" because `synth/journeys.json` is absent.
- **REQUEST:** global `.sr-only` class (each module defines its own). `DeepZoom` initial-rotation prop (page 85 prints sideways, so the user must rotate it). Sub-routes or hash anchors in the nav for tabbed features.
- Screenshots: `site/.shots/remote/` (1440 and 390 wide, dark and light, all tabs, closed-lid and amp symptom). No horizontal overflow at 390 px, no console errors.

## signal

- **Built** /signal-flow with the six Bench stage deep links, 16 audio/video presets and their branches, channel-aware walks, a full interactive block redraw, half-split checks and resumable case history. The power-on preset opens /power-tree, which shows both transformer branches, annotated rail readings, loads, measurement logging and PRV monitoring. /interconnect has a filterable connection list and network, connector pin lists, and schematic and PCB links for both ends where mapped.
- **Data** The block diagram and its lane, layout, supply and control metadata, IC pin tables and signal-chain notes, indexed schematic sheets p54–p61, PCB sheets, and the ref index. Printed DC readings are shown separately from signal presence. Inferred connections show a dashed line and an explanation.
- **Gaps** Computed traces use the full-range playback route where available. Alternate switch positions rely on curated paths or the full diagram. Schematic/PCB links are as specific as the extracted references, and a missing mate or a point without a printed reading is shown as such.
- **REQUEST:** Add canonical link builders for /power-tree?rail= and /interconnect?connector= when integrating shared link APIs.
- **Verification** Signal-folder typecheck, all curated branches, channel matching, half-split boundaries, logged/resumed checks, rail measurement logging, paired connector pins, and partial-sheet states. Playwright screenshots for all three views in both themes at 1440×900 and 390×844 are in site/.shots/signal/.

## refurbish

- **Built**: `/refurbish`, one page with anchors: best-value card (C21 + cleaning around IC5), "why this matters" (owner fault reports), three tier cards (what each fixes and prevents, parts range, tools if not owned, time, skill, risk), an interactive planner (13 tickable tasks, shopping list with totals, tools with "I own this", time total), order of work (safe first power-up as check-off steps → ticked work → idling-current re-set with the 7-channel table), electrolytic capacitor tables per board (value + voltage groups, counts, refs linked to `/boards/<pdf>?ref=&board=` or `/parts?board=&ref=`), parts that wear, cleaning (carbon-pot / D5 warning), what not to bother with, and what could not be checked. Plan state persists in localStorage `dsp-a1-refurbish` (ticked tasks, owned tools).
- **Totals reconcile with the research**: Essential $38–45, Recommended $83–167, Full $251–523 (counted from the census × price classes; the planner reproduces the tier figures exactly). Time is the sum of per-task estimates (low-confidence, general), so it differs a little from the researcher's whole-job tier hours; the page says so.
- **Add to my parts list** (`lib/bom.ts`): one line per value/voltage group per board (key `refurbish:BOARD:value:rating`), plus C21, cleaner, IPA, relays, fan. Pressing it twice refreshes quantities instead of doubling them. **Save plan to my case file** (`lib/case.ts`): `addLog` with the plan summary and a pinned link back to the page.
- **Prices** always carry the retailer, the access date (2026-12-03) and the external chip; snippet-only prices are labelled "snippet" and listed under "What we could not check". Class-estimated prices carry a derived chip and show their anchor retailers.
- **Data**: `research/refurbishment` (everything), `research/unit` (owner fault reports), `research/video-bughunter` (C21 timestamp, cost), `manual/mechanical` (fan source box), `refs` (board page per designator). Transformer `scripts/data/refurbish.ts` adds search documents only.
- **Flags surfaced** as an amber "check" with the reason always visible: snap-in pin layout / reservoir height (MAIN C111/C112, C113/C114), C21 lead style, unpriced 100 V small values, R/T-only capacitors, fuse type and the "4A 125A" print, RY303 /M2 variant, fan size and voltage (derived, low confidence), idling-current erratum (R455→R445, R551→R511), the dim-bulb wattage disagreement between sources.
- **REQUEST**: a `links.bom()` builder (`/parts/bom`); the page links to `/parts/bom` directly.
- **REQUEST**: the `Steps` and `Explain` widgets could accept a `compact` mode; the long first-power-up list would read better as a collapsible group.
- **Gaps**: relay and fan substitutes are price-class examples only (no data sheet found); snap-in fit unverified on the board drawings; hours are general estimates; RY101, solder, scope/dummy loads, thermal compound are unpriced; only US-retailer USD prices exist (no EU/UK/JP prices).

## foundation

Second foundation pass. APIs are in CONTRIBUTING-AGENTS.md §2, §4, §5, §7 and §9.

- **Built**
  - **PWA and offline.** Manifest, icons and a generated service worker (`scripts/sw.template.js` → `dist/sw.js`, with cache-first data and tiles). `offline-manifest.json` drives the top-bar "Offline ready" chip, "Download everything" (about 99 MB), update reload and the install hint.
  - **Bench mode.** Bigger type, 56 px targets, Wake Lock with a fallback note, and an amber-on-black high-contrast theme.
  - **Navigation.** Artboard labels and groups are set centrally in `app/nav.ts`. The sidebar has collapsible groups and a sticky filter, fixing the overflow at 900 px window height.
  - **Global split view** (`?beside=`).
  - **Palette actions:** add to case, go to ref, split, wizard, bench, amber, offline, install.
  - **Journey widgets:** `JourneyStep`, `QuestionCard`, `AnswerTrail` and `VideoChip`, with a progress store in `lib/journey.ts` saved to the case file. Home shows "Pick up where you left off".
  - **Toasts** (`lib/toast`).
  - **Dev resilience.** The dev registry skips a feature whose import fails, so other features keep working.
- **Answers to REQUESTs** (all additive):
  - parts:
    - `Segmented` `wrap`.
    - `DataTable` `scrollToKey` now re-centres after measuring.
  - safety: the full adjustments, disassembly, video and internal-view shapes are now in `lib/types.ts`: `IdleRow`, `TestPointLabel`, `Fact`, the superset `AdjustmentsFile`, `DisassemblyFile` (+ `DisProcedure`, `DisStep`, `DisFigure`…), `VideoFile` and `InternalViewFile`. The local copies can be swapped for these. `OverviewFile` keeps its index signature.
  - diag: `FLDisplay` `lattice` / `litCells`, `Figure` `labels="always"` / hotspot `showLabel`.
  - workbench:
    - `CaseFile.purchaseHistory?` / `repairHistory?` are now shared.
    - `links.powerTree()`, `links.bom()` and `links.interconnect()` exist.
  - boards: `DeepZoom` `flip` mirrors internally, including the minimap and focus. Keep passing unmirrored coordinates and remove the hand-made `setFlip` and `mx`/`mp` mirroring when you adopt it. Per-overlay `labels` also exists.
  - schematics:
    - `DeepZoom` `panOverOverlays`: a click is hit-tested, so a drag still pans.
    - Per-overlay `labels` accepts `always` / `hover` / `never` (and `active` / `none`).
    - `kindFromRef()` + `refKindName()` in `lib/refs.ts` (same category ids as `model.ts`).
  - how-it-works: `links.howItWorks(chapterId)`.
  - glossary: `Term` shows `text` (the printed expansion), and the technician level shows `short` + `technician`.
  - remote:
    - Global `.sr-only` (alias of `.visually-hidden`).
    - `DeepZoom` `rotation`.
    - Nav sub-entries: a nav `to` may carry `?tab=…` / `#…` with `parent: '/remote'`; the sidebar highlights the most specific match.
  - signal: `links.powerTree({ rail })` and `links.interconnect({ connector })`.
  - refurbish:
    - `links.bom()`.
    - `Steps` `compact` + `collapsible`.
    - `Explain` `compact`.
- **Feature agents must know**
  - `?beside=` is reserved for split view. When you rewrite your query string, keep parameters you don't own.
  - Pages can render in the side pane (a memory router): `usePane()` says which pane.
  - Use `var(--hit)` for touch targets so bench mode can enlarge them.
- **Gaps / state**
  - **Build and offline checks.** At the end of this pass the full tree typechecks and builds (verified with a private `--outDir`). The production service worker reaches "Offline ready", and pages from every feature open offline. Tiles are cached once viewed, or all at once with "Download everything".
  - **Split view and media queries.** Pages are laid out by viewport media queries, so in the narrow side pane some use their desktop layout (parts' side panel, for example). The side pane is a named size container: add `@container pane (max-width: …)` rules.
  - **Boards in the side pane.** The boards page once threw its own runtime error inside the side pane; the pane's error boundary caught it.

## troubleshoot

- **Built**: `/troubleshoot` (+ `/troubleshoot/:node`). Start screen "What is your DSP-A1 doing?" with grouped symptom tiles for all 21 entry points, an urgent "smells or smokes" tile, search (also matches guide titles), "Something else / not sure" → triage, a resume card, and the check-level ladder. Question screens use the shared `QuestionCard`: one question, big answers, "why we ask", "Do this" steps, DIAG link, provenance chips, a not-sure panel with the data's `how`, and an answer breadcrumb (tap to change). The reading-list node shows the 5 display readings in mono. Rail: FL display (opening message / protection message from `manual/diag`), causes re-ranked by `raises`/`lowers` (in words, no percentages), the manual's own cause list for the 5 manual symptoms, tier ladder. A safety callout appears before any `basic-tools`/`meter`/`technician` question. Outcomes: journey (guide card plus its safety level before "Start the repair guide"), DIAG step, measurement (what/where/expected/tool, live-mains danger callout, "Log it" → `logMeasurement` node `wizard:<outcome>`), stop/technician (danger screen, case summary open). Every outcome has a printable case summary (unit, symptom, every answer, result, likely causes, readings from this run).
- **State**: the run is journey `wizard` in the active case (`lib/journey.ts`). It stores `answers`, `current`, `notes.{start,label,symptom,report,outcome}`, and `url` = `/troubleshoot?node=<current>` for workbench resume. Starting a run adds the symptom to `case.symptoms` and logs a line; reaching an outcome logs once. URL: `?symptom=` resolves, then becomes `?node=`. Browser back, or a `?node=` already in the trail, = change that answer. Any other `?node=` starts a deep-linked run.
- **`?symptom=` accepts**: every id in `synth/symptoms.json` (existing + new, 23), entry-point ids, the slugs the search index emits for the manual's trouble-cause headings and for every `research/unit` fault report (40/40 checked with Playwright), and protection ids. Unknown ids show the start screen with a notice.
- **Transformer**: `scripts/data/troubleshoot.ts` adds one search doc per entry point.
- **Shared code**: imports `features/guides/shared/*` and `GuideCard` from the guides feature. Both are owned by the same agent.
- ~~REQUEST: add the 17 new symptom ids to `lib/symptoms.ts`~~ — done; 9 of them are home tiles (`home` order), `smoke` is the urgent full-width tile.
- **Gaps**: the `notSure` answers only explain the other route. Causes rank qualitatively. The rail's FL examples are the manual's sample readings.

## guides

- **Built**: `/guides`: all 25 guides grouped **by area** (classic faults / protection / power / sound / front panel / procedures) or **by symptom** (`?by=symptom`). Search, "continue where you left off", and cards with skill/time/cost, safety level, board, evidence and progress badges. `/guides/:id` follows the Journey artboard:
  - summary strip with provenance for time/cost;
  - safety callout (danger for live, warn for unplugged) with chips;
  - progress bar and "start over";
  - shared `JourneyStep`s: done steps collapse, the current one expands; plain/technician via `Explain`; `Figure` crops from `pdfPage`+`bbox`; video-timestamp `VideoChip`s; step chips; the test box with a DIAG link; "Done — next step" and "I am stuck" (logged to the case, with ways forward);
  - "If that did not fix it" (guide or wizard node);
  - "Other owners report…" from `research/unit` faultReports with external chips (the mapping `FAULT_LINKS` in `shared/model.ts` is editorial);
  - "Why this happens", sources;
  - rail: "You will need" checklist (persisted via `useCheck`), parts as `Ref`s with market variants, per-part "Add" and "Add the parts to my shopping list" (`lib/bom.ts`, picks the variant for "My unit"), "Seen it done", evidence, drawing links (part / board / schematic), "Check with the wizard".
- **Refs in text**: `RefText` turns "FUNCTION · C21", "FUNCTION CB9", "DSP (3) · IC901" into `<Ref>`. It also links a bare designator when the board is clear from context and the designator exists in `refs.json`. Everything else stays plain.
- **Progress**: journey `<guide id>` in the active case. Step ids are `s<n>`.
- **Transformer**: `scripts/data/guides.ts` adds one search doc per guide.
- **Gaps**: some figure bboxes in `journeys.json` are thin strips, e.g. SET MENU 9 on p.7, and render as slivers. A few fault-report `notes` mention internal data paths (`data/manual/…`), shown verbatim. `src` arrays are not handled by `normSrc`, so `shared/Prov.tsx › Chips` renders one chip per entry. ~~REQUEST: `SourceChip` could accept `SrcObject[]`~~ — done (`SrcLike`); thin crops and internal paths are fixed too (see integration).

## verification fixes

From the astra-A review (work/verify/astra-A-applied.md). The data and the allowed features are already updated. These items are for the owners of `lib/`, `troubleshoot/` and `guides/`.

- **`lib/types.ts` · `IdleRow` (about line 268).** Add `testRefsPrinted?: string[]`. `testRefs` now holds the corrected designator (CENTER `R445`, REAR L `R511`). The manual's misprint (`R455`, `R551`) is now in `testRefsPrinted`, and `testRefsCorrected` is unchanged. Code that showed "the table prints X" from `testRefs` must read `testRefsPrinted`. `features/adjustments` and `features/boards` already do. The local copy in `features/safety/kit/types.ts` already has the field.
- **`lib/types.ts` · idling `procedure` (about line 323).** The steps now carry `id` (`access`, `discharge`, `meter`, `clip`, `power`, `stop`, `warm`, `adjust`, `next`), `title` and `addedBenchGuidance?: boolean`, and there are now 9 steps, not 8. Key behaviour by `id`, not `n`.
- **`lib/types.ts` · `DisProcedure.minimumPrerequisites` (about line 469).** `procedures` is now `number[] | null`. Procedures 2, 4, 5 and 6 have `procedures: null` and `status: "unknown"`, plus `observation` and `observationGuess`. Consumers must fall back to `prerequisites` when it is null. `features/disassembly` and `features/boards` already do.
- **Other new optional fields, no consumer in `lib`:**
  - semiconductors cells ic-02 / ic-03: `pinsAsPrinted`, `pinoutAsPrinted`, `discrepancy`. `caution` is an object `{text, kind, url}`, not a string. `pins` is now the maker's physical order (left to right, front view), so nothing should reverse it any more.
  - parts rows MAIN F101/F102: `current`, `voltage`, `ratingPrinted`, `schematicMarking`, `fuseCharacteristics`, `partNoConflict`, `replacement`. `manualErratum.corrected` and `src` are new beside the older `probable`.
  - specs: `items[].ownerManual` and group-level `discrepancy` objects.
  - set-menu: `operationalLabel`.
- **troubleshoot / guides.** A read-only grep found none of the corrected facts hard-coded. The idling and menu 2 wording comes from `data/synth/journeys.json`, which has been rebuilt: discharge first, watch the meter from switch-on, stop on 0 mV or a fast rise before any warm-up, and menu 2 points to a section, not a chip. One thing to check: guide progress is keyed by step `s<n>`, and the steps of `j-idling-current` changed, so stored progress for that guide may point at the wrong steps.

  All four items above are now applied in `lib/types.ts` (`testRefsPrinted`, `IdleProcedureStep` with `id`/`title`/`addedBenchGuidance`, nullable `procedures` with `status`/`observation`). Stale guide progress is handled by journey content signatures (below).

## integration

Integrator pass after astra-A and astra-B. astra-C findings are applied separately.

- **Safety facts (astra-B "needed elsewhere")** live once in `lib/safety-facts.ts` and are used by safety, parts (part drawer callouts via `factsForRef` / `resistorClass`), specs and tools: the fan measure-only rule (CB108), the DC-sense warning, SW701 (impedance selector, W701/W702 never joined), the 17 VIDEO safety transistors, fire-proof vs fusible vs metal-film, the always-live unswitched AC outlet, rail names. CB305↔CB1 pins, W311, phantom centre, YSS249 discrepancy and DTS sub-CPU control are in the synth builder (`work/tmp/syn_*.py`) and `features/protection/content.ts`.
- **Journeys**: progress carries a content signature (`stepsVersion(titles)`); `migrateStaleJourneys()` at start-up drops unversioned progress for guides whose steps changed before versioning (`j-idling-current`).
- **Provenance**: `src` may be a list (`SrcLike`); `SourceChip` renders one chip per manual page. `bun run validate` checks each entry, and `kind: "external"` facts may cite a URL on an enclosing object (`sources[]`, `source.url`).
- **Public text**: `bun run data` strips internal paths from strings (`scripts/lib/public-text.ts`) and drops `localCopy` / `inputsUsed` and non-URL `url` values.
- **Split view**: the main pane is a named container `pane`; `useMediaQuery` answers width queries against the pane inside a split. `scripts/dev/pane-css.py` mirrors `@media (max-width)` rules as `@container pane` rules.
- **DeepZoom**: OSD focuses its canvas on every click; that focus now uses `preventScroll`, and `panOverOverlays` hit-tests `event.position` (page jumps on phones made taps select the block under the finger instead of the part).
- **Boards** use DeepZoom `flip` (the hand-rolled mirroring is gone). **Schematics** "Show on board" scrolls the board pane into view on narrow screens.
- **About and credits** (`/about`): sources and provenance kinds, copyright, Bughunter video and forum credits, verification method, known limitations. The footer says "Unofficial community rebuild — not affiliated with Yamaha" on every page, and print adds the same line to every printout.
- **Workbench**: the case report lists guide and wizard progress, and "Suggested next step" falls back to the guide or wizard run left part-way.
- **Known gaps**: astra-C (20 critical, 24 major, 3 minor) still open at the time of this pass; tall schematic figure crops in guides are legible only when zoomed; empty states still name the missing data set in plain words.


## home

3D hero on the home page (`features/home/hero3d/`).

- **Loading.** `HeroUnit` paints a static SVG poster (drawn from `model.ts`, one frame after the H1, so LCP stays the H1). Since 3D phase 1 it runs on the shared kit (`lib/three3d`, see below): `useLazy3D` probes WebGL in a Worker after idle, then lazy-imports the shared unit chunk (`lib/three3d/unit`, three plus the model, about 168 KB gzip). The poster stays for reduced motion, saveData, 2 cores or 2 GB or less, no WebGL, or a software renderer (SwiftShader, llvmpipe and similar). `?hero3d=force` overrides the software-renderer check for testing. For the first three reasons the poster offers "Show the 3D model".
- **Model.** The shared DSP-A1 unit (`lib/three3d/unit/build.ts`), procedural only. Every measurement and its pdf page is in `lib/three3d/unit/measurements.ts`. There is no maker logo or wordmark anywhere; the model is labelled "DSP-A1" only.
- **Rendering.** Renders on demand with a 30 fps idle sway that stops after 45 s without input. Stops when off screen or when the tab is hidden. DPR is capped at 2. `dispose()` frees geometry, materials, textures and the context, and every renderer gets a fresh `<canvas>`.
- **Hotspots** are DOM elements (links, or a button for the door), positioned from the scene's projection callback and hidden with `visibility` when behind the model. Deep links: `/specs/front?control=`, `/specs/rear?market=RT&jack=`, `/boards/<page>`.
- **Reused shared code (read only):** `ui/flfont.ts` (`glyph`) for the display dot matrix, `lib/safety-facts.ts` (`AC_OUTLETS`) for the rear outlet warning.
- REQUEST: a shared token for the fluorescent display cyan. The poster gets it today by setting `data-theme="dark"` on the display group and using `--signal`.

## three3d (phase 1)

Shared 3D kit and the reusable DSP-A1 model (`lib/three3d/`, API and extension points in its `README.md`), used by the home hero, `/specs/rear` and `/specs/inside`.

- **Kit.** Main chunk: gate, `useLazy3D` (poster first, idle, worker WebGL probe, fresh canvas, poster on any failure), `<Viewer3D>`, `<HotspotLayer>` (DOM links and buttons, chip labels that avoid each other in live and poster mode, hover card, first tap explains), `<OptIn3D>`. Lazy chunk: `createStage` (studio env, contact shadow, render on demand, IntersectionObserver and hidden-tab pause, DPR 2, theme exposure, sliced `warm()`), `createOrbit`, `createProjector`, `pickAt`, geometry and canvas texture helpers, `slicer()` for time-sliced builds. Force flags: `?3d=force`, or `?hero3d=`, `?rear3d=`, `?inside3d=force`.
- **Unit.** `buildUnit` builds front (three face bands with real display and door openings, bevels, knurled knobs, keys), door with hinges, sub-panel controls, rear per market (RCA, S-video, optical, binding posts, switches, mains area), lid, wood side panels on Titanium and Gold, feet, boards as populated slabs, heat sinks with 29 fins, transformer, fan. Handles: assemblies, parts, setters, `highlight`, `markRear`, mm to world helpers, `addScrew`.
- **Fidelity.** Measured from 300 dpi renders of pdf p.2 (3.375 px/mm), p.3 (4.575), p.4 (other markets, aligned on the IMPEDANCE SELECTOR box), p.7, p.8 (1.943 x 1.918). Checked with near-orthographic renders overlaid on the scans (`.shots/phase1/compare-*`). Not in the manual and therefore estimated: all heights inside the case, foot depth, fan orientation, jack insert colours, parts on the boards (seeded, illustrative except the MAIN (1) headers and square parts).
- **/specs/rear.** 3D panel above the 2D drawing, same `jack` URL field both ways, market from the page's switcher. Non-R/T markets reuse the R/T left part (stated on the page). Unswitched outlet outlined red (R/T, U, C), the C model's IMPEDANCE SELECTOR (SW701, W701/W702 never joined) outlined amber with its caution, the impedance warning when that selector is chosen.
- **/specs/inside.** Lid off, boards at the callout leader ends, same `board` field both ways (hotspots, part clicks and hover highlight), mains and stored-charge warning with a `/safety` link.
- **/specs/front.** No 3D: the 2D cover drawing already maps every control precisely and the home hero shows the 3D front with deep links into it.
- **Perf** (4x CPU throttle, prod build): no long task before LCP in most runs; longest task during the 3D load 67 to 107 ms (before: 63 to 98 for the old hero). Unit chunk 639 KB / 168 KB gzip (old hero scene 589 / 150).

## part 3D previews

Component package previews (`lib/three3d/parts/PartPreview.tsx`) mounted across glossary and parts views, built on the shared 3D kit (`useLazy3D`, `Viewer3D`, `HotspotLayer`, `createStage`, `createOrbit`, `createProjector`).

- **Single WebGL context.** `partSlot.ts` coordinates a single page-wide active preview slot: opening a preview releases and disposes any previous one back to its static SVG silhouette (`PartPoster.tsx`). List and secondary surfaces (`GlossaryPage` `TermCard`, `SemiPanel`, `BuyPanel` `ItemBlock`) stay on poster/toggle until clicked.
- **Mount points.** `GlossaryPage.tsx` `TermCard` ("Show 3D part" toggle next to "Show the printed entry", unmounts previous open card), `PartDetail.tsx` after `TypeExplain`, `SemiPanel.tsx` next to the manual pin-chart crop, `BuyPanel.tsx` `ItemBlock` (compact), and `InspectorParts.tsx` (one preview per distinct package).
- **Lead-order safety verification.** Every semiconductor in `semisDb.ts` was verified against pdf p.53 (`data/manual/semiconductors.json` + scan crops) and `data/research/semiconductors.json` (table in `work/verify/part3d-lead-orders.md`). Every preview states which face you are looking at (`viewNote`), staggered inline lead anchors fix the PQ05RF1 4-lead label overlap, `DTA143ES` was moved from SOT-23 to leaded SPT with a caution, and disagreements (`ic-02` NJM79M*, `ic-03` NJM78M*, `tr-01` ROHM SPT / 2SD1915F, `tr-02` DTA143ES / 2SC2412K / DTA144EK) display both manual and datasheet readings with a "Check before fitting" caution.
- **Speed and chunks** (4x CPU throttle, prod build): zero three.js in `/glossary` and `/parts` initial loads (`resolve` 48.0 KB / 14.9 KB gzip, `PartPreview` 28.5 KB / 6.9 KB gzip, lazy `viewer` 62.1 KB / 21.4 KB gzip). Cold `/glossary` LCP 240 ms (longest task 0 ms); cold `/parts` LCP 212 ms (longest task 0 ms).

## remote 3D

Interactive 3D RAV160 remote control (`features/remote/RemoteViewer3D.tsx`, `RemotePoster.tsx`, `remote3d/`) mounted on `/remote` (Keys tab and Parts tab), built on `lib/three3d/`.

- **Loading and fallback.** Static SVG poster (`RemotePoster.tsx`, zero three.js) paints first and stays for reduced motion, saveData, low-end devices, no WebGL, software WebGL, or lost context, with `<OptIn3D>` ("Show the 3D model") and a 2D face toggle so the existing 2D `RemoteFace` keeps working unchanged. Lazy chunk (`remote3d/scene.ts`) loads after idle via `useLazy3D({ flag: 'remote3d' })`, building textures and assemblies in time-sliced steps with `slicer()`.
- **Two-way sync.** Lid (SW 4), SW 1 (SET MENU / PARAMETER), SW 2 (Bank A / B / C), SW 3 (Macro OFF / QUICK / SLOW), selected key, and key lamps (`lampsFor`, Z1 to Z19 lit and conditional) stay synced both ways between 3D and the page URL/UI. Pressing a key in 3D or 2D animates key travel, pulses TRANSMIT LED D3, and flashes top IR emitter D1 when the action table says the key transmits. SW 1 to SW 3 are clickable and vertically draggable in 3D.
- **Views and links.** Front, Side (SW 2, LIGHT 62, SW 3), Battery cover (slides Ref 1 off, toggles 2 x LR6 AA cells), IR close-up, and "Take it apart" (PDF p.89 exploded view with balloon hotspots 1 to 7 linked to Parts tab rows via `?ref=`). Trouble tab steps ("Show me") jump directly to the matching 3D view and cue (battery bay, LIGHT key, IR emitter flash, covered keys under closed lid, SW 2 bank slider).
- **Cost reduction.** Merged static meshes per material with `Batcher`, instanced 56 repeated keys across 7 `InstancedMesh` groups (with per-instance `aEmissive` highlight/backlight), merged key cap legends into 1 dynamic `BufferGeometry`, and instanced all 19 lamps, 11 lid slits, and 3 SW 2 bank pips: dropped from 79,186 triangles / 297 meshes to 28,022 triangles / 59 draw calls (28,526 triangles / 61 draw calls exploded) with no visible loss.
- **Perf and chunks** (4x CPU throttle, prod build): lazy `scene` chunk 60.1 KB (20.6 KB gzip), `three` stays strictly out of first paint. Cold `/remote` LCP 360 ms, first-paint longest task 0 ms (idle WebGL init peak 75 ms); cold `/remote?tab=parts` LCP 216 ms.
- **REQUEST:** Export `slicer` from `lib/three3d/three.ts` (currently only exported from `lib/three3d/stage.ts`), and consider supporting `InstancedMesh` `instanceId` lookup in `pickAt`.




## three3d polish

Follow-up to phase 1 on the home hero, `/specs/rear`, `/specs/inside` and the kit.

- **Hero.** Front keeps the door closed (only "Open the door" or the door hotspot opens it) at the old 3/4 pose (yaw -0.36, pitch 0.17: slightly above, wood side panel showing). The door pose is now 3/4 too (yaw -0.3, pitch 0.15). The phase 1 "after" front frame was taken in the door view; fresh loads were already closed. The poster draws the 19 mm wood side panels for Titanium and Gold (the default), so it matches the caption and the model, with the hotspot positions offset to suit.
- **Legends.** Darker silk-screen ink (gold `#1a150b`), printed pixels rough and non-metal in the ORM map with a sharper threshold, 0.12 mm ink spread on the legends, max anisotropy (up to 16) on the face maps, and a -0.6 mip bias on the face colour map (`onBeforeCompile`), so INPUT SELECTOR, VOLUME, TAPE 2 MON and the CINEMA DSP / DOLBY DIGITAL boxes read at hero size. No emissive: dark ink cannot glow on gold. Compare: `.shots/polish/compare-legends-before-after.png`.
- **Speed.**
  - Frames are held until warm-up ends: an early frame from the orbit compiled every shader in one 64 ms task.
  - The studio PMREM is built in three tasks.
  - Canvas fonts are warmed first (`warmFonts`), and the display's input arrows and the PROGRAM key triangles are drawn as paths: the first `◂` cost 60 ms of font fallback search at 4x.
  - The ORM loop uses lookup tables. The front colour, ORM and door textures are drawn in separate tasks, also when the finish changes.
  - The rear print is drawn in steps (`drawRearSliced`).
  - Batches merge in place, in slices (`Batcher.buildSliced`), and compute bounding spheres as they build.
  - `warm()` compiles one material per task and draws 6 meshes per task.
  - The hero builds the boards lazily (`inside: 'lazy'`, `ensureInside()`) on the first "Look inside".
- **Phone labels.** `HotspotLayer` `chips: 'auto'`: under 440 px, only the hovered, focused or selected chip shows and the rest are dots (still labelled for screen readers; first tap explains). A phone-only hint says so on `/specs/inside` and in the hero's inside view.
- **Fan.** The exploded view (pdf p.79) shows the fan (18, MMS-06D24DU, 60 mm) upright with its axis front to back, screwed (148) to the upright SUPPORT FAN plate (65) with cushion 94 on its flange, and the U/C cover plate (95) in front. The internal view (p.8) shows the support's flange as a 60 mm strip just in front of the transformer, where the callout 8 leader ends. The model now follows that (`FAN` in measurements.ts); the old flat fan sat over the area the p.8 drawing shows as a separate plate. Compare: `.shots/polish/compare-fan.png`.
- **Perf** (4x CPU throttle, prod build, median of 3, cold loads; longest task during the 3D load before / after):
  - `/`: 70 / 0 ms
  - `/specs/rear`: 70 / 0 ms
  - `/specs/inside`: 79 / 0 ms
  - Hero interactions (door, first Look inside, rear, finish changes, the display program cycle): no long task in 3 runs.
  - The one remaining long task before LCP (50 to 64 ms in about 1 run in 3) is the app shell's first style, layout and paint, with no script in it. It also shows on `/specs/front`, which has no 3D.
- `slicer` is now also exported from `lib/three3d/three.ts` (request from the remote 3D notes).

## disassembly 3D

Guided 3D walkthrough and exploded view on `/disassembly` (`features/disassembly/Walkthrough3D.tsx`, `Exploded3D.tsx`, `Posters3D.tsx`, `scene3d.ts`), built on the shared unit through two new kit files that work only through `UnitHandles`: `lib/three3d/unit/rig-data.ts` (no three: parts, screws, steps, balloons, every source in its header) and `lib/three3d/unit/rig.ts` (the rig).

- **Walkthrough** (`#walkthrough`, before the procedures). Step 0 is the unplug and discharge warning, seen from the rear with the cord marked. Then 1a, 2a, 3a, 3b, 4a, 5a, 6a follow the manual. Each step rings its screws in amber, backs them out, then moves the part off (Titanium and Gold: the side panels come off with the long ① screws, then the cover lifts). Back, Next, Replay, a stepper, "Show all N screws" (every screw for the step, x-ray), Finish (Black, Titanium, Gold), and "Show in 3D" on each procedure. Screw chips use the parts list sizes. The step card links back to its procedure.
- **Exploded view** (`#exploded`, before reassembly). Laid out like pdf p.79, with a slider from assembled to exploded and numbered balloons as DOM hotspots. A balloon (or a click on a part) shows the mechanical parts list rows: part number, finish and market, "your unit", a link to `/parts?tab=mechanical&q=<part no>`, Add to BOM and the source chip. While assembled, balloons on parts hidden inside the case are left out. The section renders only near the viewport.
- **Rig.** It splits the kit's front into Front Panel (a shell, not the kit's solid block), knobs and sub chassis. It replaces the cheeks, the lid side screws and the feet with its own: the feet are round because the parts list says "LEG D60/H21". It adds the vented bottom cover, the frames 55 and 54 and the sub chassis plate. Screws are instanced per kind. Render on demand.
- **Fidelity.** Compare images: `.shots/disassembly/compare-r1-*`, `compare-r2-*`, `compare-r3-*` (p.8 Fig. 1 and the Black inset, p.9 Figs. 2 and 3, p.79). Estimated: screw positions the figures do not draw, the frame and sub chassis shapes, the bottom vent layout, and the sub chassis swing (our reading of the Fig. 4 arrow). ⑧ is matched to 138 by guess. ⑨ and ⑩ have no parts list match.
- **Cost.** Walkthrough: 135k triangles / 69 draw calls on step 0, and 190k to 254k / 134 to 165 on the other steps. Exploded: 211k / 164.
- **Perf** (4x CPU throttle, prod build): lazy `scene3d` chunk 17.6 KB (7.7 KB gzip) on top of the shared unit chunk. Cold LCP 228 to 248 ms. No long task while either view builds. The one long task before LCP (53 to 59 ms in about half the runs) also shows with both sections removed (53 to 103 ms), so it is the app shell.
- REQUEST (parts): `/parts?tab=mechanical&q=` is linked from the exploded view, but MechanicalTab does not read `q` yet.
- REQUEST (kit): the unit's feet are square, but 91 is "LEG D60/H21" (round, 60 mm). The rig draws round ones; the hero and specs could do the same.
