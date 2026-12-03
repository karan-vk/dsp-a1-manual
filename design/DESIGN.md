# DSP-A1 Service Manual: design spec

Visual source of truth: the Claude Design canvas
<https://claude.ai/artifact/StXNmRqkCKnvGashnnsEhz> (private to the owner). Its source files are in
`design/project/*.dc.html`; read them for exact markup, spacing and copy tone:

| Artboard | File | What it defines |
|---|---|---|
| Bench: home | `Main.dc.html` | shell (sidebar + top bar), symptom entry, protection decoder, signal chain, reference grid, provenance legend |
| Troubleshooter | `Troubleshoot.dc.html` | step list, expanded step, answer buttons, context rail, reading-level switch (works in Play) |
| Schematic explorer | `Schematic.dc.html` | viewer toolbar, layer toggles, overlays on a real scan, inspector, paper/dark (works in Play) |
| DIAG simulator | `Diag.dc.html` | FL display, key pads, signal-path strip with bypassed blocks, menu rail (works in Play) |
| Parts catalog | `Parts.dc.html` | filter bar, dense table, selected row, detail panel, source viewer |
| Phone: at the bench | `Mobile.dc.html` | 390 px layout, bottom tab bar, sticky safety strip |
| Refurbish | `Refurbish.dc.html` | tier cards, ordered task list with check-off, shopping list |

Bracketed text in the artboards (`[PART NO.]`, `[EST. COST]`, `[LEVEL]`, `[N]`, `[HOURS]` …) marks values
that must come from `data/`. Never ship a bracket and never substitute an invented value: if the data is
missing, show the empty state described in §9.

## 1. Principles

1. **Bench instrument.** Calm, dense, exact, like good test equipment. Graphite ground, one warm accent
   (the amplifier's own fluorescent-display amber), one cool accent (signal cyan), hairline rules, mono for
   anything you would read off a part or a meter.
2. **Plain language first, exact data always.** Every explanation leads with the beginner wording; the
   technician wording and the manual's original wording are one tap away. Values, refs, key names and
   display strings are never paraphrased.
3. **Nothing unsourced.** Every fact carries a provenance chip. Three kinds, three visibly different
   outlines (§5.4). A reader can always get from a claim to the scanned page it came from.
4. **The scan is a first-class citizen.** Schematics and board art are shown as native line art in both
   themes (light lines on graphite, or ink on paper), never as a white rectangle on a dark page.
5. **Safety is structural.** Mains/stored-charge warnings are part of the step, in amber, before the action,
   not a footer.
6. **One hand, at the bench.** Everything works at 360 px with 44 px targets and no hover-only affordance.

Avoid: gradients, glass, drop-shadow stacks, emoji, coloured left-border "callout" cards, decorative icons,
centred marketing layouts, more than the two accents.

## 2. Tokens

Implement as CSS custom properties on `:root[data-theme]`; default follows `prefers-color-scheme`.
All text pairs below were checked for WCAG contrast (ratios in brackets are against `--bg`).

| Token | Dark (default look) | Light "paper" | Use |
|---|---|---|---|
| `--bg` | `#0D0F11` | `#F6F5F1` | page ground |
| `--surface` | `#14171A` | `#FFFFFF` | cards, panels, inputs |
| `--surface-2` | `#1A1E22` | `#EEECE6` | nested rows, active nav item, chips |
| `--line` | `#262B31` | `#DAD7CE` | hairlines, card borders |
| `--line-strong` | `#343A42` | `#BDB9AE` | borders of panels and of buttons that carry a text label (decorative: 1.7:1 dark) |
| `--control-line` | `#6B7580` [4.1:1] | `#857F72` [3.7:1] | boundary of inputs, checkboxes and any control identified only by its outline (≥ 3:1 on `--bg`, `--surface` and `--surface-2`) |
| `--row-line` | `#1E2227` | `#E7E4DC` | table row separators |
| `--text` | `#ECEAE4` [16:1] | `#15171A` [16:1] | primary text |
| `--text-2` | `#C9CDD2` [12:1] | `#3A3F45` [9.8:1] | body secondary |
| `--text-3` | `#A9AFB6` [8.7:1] | `#565C64` [6.2:1] | captions, meta |
| `--text-4` | `#8A929B` [6.1:1] | `#636970` [5.1:1] | mono section labels; smallest allowed grey |
| `--nav-text` | `#D5D8DC` | `#2B2F34` | idle nav items |
| `--accent` | `#FFB224` [10.6:1] | `#8F5200` [5.7:1] | amber as text/outline |
| `--accent-fill` | `#FFB224` | `#FFB224` | amber as a fill (primary button, selected step dot) |
| `--accent-ink` | `#14171A` | `#14171A` | text on `--accent-fill` [10:1] |
| `--accent-surface` | `#2A1F08` | `#FCEFD2` | selected row / selected answer ground |
| `--signal` | `#5CCFE6` | `#0B6E7C` [5.4:1] | signal path, links to circuitry, "derived" chip |
| `--signal-surface` | `#10262B` | `#E1F1F3` | active block, voltage tiles |
| `--warn-surface` | `#1D1508` | `#FFF4DC` | safety callout ground |
| `--warn-line` | `#5A3A12` | `#D9A441` | safety callout border |
| `--warn-text` | `#F1E3C8` | `#4A3000` | safety callout body |
| `--danger` | `#FF7A59` | `#B93815` [5.3:1] | destructive / lethal-voltage emphasis only |
| `--ok` | `#6FD39B` | `#1B7448` [5.3:1] | done state |
| `--muted-line` | `#5A6570` [3.2:1] | `#857F72` [3.7:1] | dashed "bypassed / not yet" outlines |
| `--fl-bg` | `#060707` | `#060707` | fluorescent display glass (dark in both themes) |
| `--fl-lit` | `#FFB224` | `#FFB224` | lit dots |
| `--fl-unlit` | `#2A1C06` | `#2A1C06` | unlit dots |

Rule: amber is for "you / selected / act here / caution"; cyan is for "the signal / the circuit / derived".
Do not use amber and cyan to encode the same thing, and never rely on hue alone, selected also changes
weight or border, bypassed also becomes dashed and is labelled.

### Type

- UI and reading: **IBM Plex Sans** 400/500/600. Data: **IBM Plex Mono** 400/500 (refs, part numbers, pin
  names, values, key names, display strings, coordinates, provenance chips, section labels).
- The fluorescent display is **drawn** (5×7 dot matrix, §5.9), not typeset. The canvas uses the Doto font
  only as a stand-in.

| Role | Size / line | Weight | Notes |
|---|---|---|---|
| Hero | 44 / 1.1 | 600 | −0.02em; home only; 32 px below 600 px |
| Page title | 28 / 1.2 | 600 | −0.01em; 24 px below 600 px |
| Section | 20 / 1.3 | 600 | |
| Card title | 15–16 / 1.4 | 600 | |
| Reading body | 16 / 1.5 | 400 | explanations, steps; measure ≤ 72ch |
| UI body | 14 / 1.5 | 400 | default |
| Small | 13 / 1.45 | 400 | captions, helper text |
| Mono label | 11–12 / 1.3 | 400 | uppercase, +0.08em, `--text-4` |
| Mono data | 13–14 | 400 | tables, dl values |
| Mono display | 24–28 | 500 | the selected ref in an inspector (`--accent`) |

### Space, radius, elevation

- Spacing scale: 4 · 8 · 12 · 16 · 20 · 24 · 32 · 40 · 56. Page padding 32 (16 below 600 px). Card padding
  16–22. Gap between sibling cards 12–16; between page sections 28–40.
- Radius: 4 (tags on overlays) · 6 (nav items, display glass, small controls) · 8 (buttons, inputs, callouts)
  · 10–12 (cards, panels) · 999 (provenance chips).
- Elevation: **none by default**: depth is border + surface step (`--bg` → `--surface` → `--surface-2`).
  Only floating layers (drawer, dialog, popover, command palette) get one soft shadow
  (`0 12px 32px rgba(0,0,0,.45)` dark / `rgba(20,23,26,.16)` light) plus a `--line-strong` border.
- Focus: 2 px `--accent` outline, 2 px offset, on every interactive element (never removed).
- Motion: 120–180 ms ease-out for state changes; viewer pan/zoom animation ≤ 400 ms; all disabled under
  `prefers-reduced-motion`.

## 3. Layout

Shell = sidebar (232 px) + main. Main = top bar (search, "My unit" market picker, "Original pages") + page.
Page content max-width 1180 px (parts table 1240; schematic viewer is full-bleed).

| Breakpoint | Shell | Content |
|---|---|---|
| ≥ 1200 | fixed sidebar 232 px | two-column pages: main column `flex 3`, rail/inspector `flex 2` (min 320) |
| 900–1199 | sidebar 200 px | rails drop to 300 px; reference grid 3 → 2 columns; schematic inspector becomes a right drawer over the viewer |
| 600–899 | sidebar collapses to a drawer behind a menu button in the top bar | single column; rails stack under main content; viewer inspector becomes a bottom sheet (40% height, draggable) |
| < 600 | top bar (back, title, search) + **bottom tab bar** (Bench · Diagnose · Find part · Schematics) | one column, 16 px gutters, answer buttons full-width 2-up, tables scroll horizontally inside their box, sticky safety strip above the tab bar when a step has one |

Wide tables always sit in an `overflow-x: auto` box; the page itself never scrolls sideways.
Toolbars wrap; nothing is truncated without a title/tooltip.

## 4. Voice and content rules

- Lead with the plain version: short sentences, everyday words, one action per step, say why when the step
  prevents damage or injury. "The amplifier shuts itself down to protect itself", not "the protection
  function works".
- Exact things stay exact and are set in mono/bold: key names (**SET MENU +**, **NEXT**, **POWER**),
  display strings (`I PROTECTION`), refs (`Q382C`), values (`2.5–6 mV`), part numbers.
- Modern units: µF, pF, mV, kΩ, Ω; a space between number and unit.
- Reading level switch: **Beginner** (default) / **Technician**. Technician text is terse, mono-leaning and
  uses the manual's terms. Each explanation offers a one-tap peek at the other level, and "original wording"
  where the manual's text exists.
- Board-scoped refs are always shown with their board: `MAIN · R333`.
- Never state a number, price or statistic the data does not contain. Derived and external statements are
  always chipped as such; confidence is shown in words (high / medium / low), never as a made-up percentage.
- Unofficial resource: no Yamaha logo or trade dress; footer line "Unofficial. Not affiliated with Yamaha."

## 5. Components

### 5.1 Navigation
- **Sidebar item**: 8 px padding, radius 6, `--nav-text`. Hover: text `--accent`. Current: ground
  `--surface-2`, text `--accent`, weight 500, `aria-current="page"`. Group label: mono label style.
  Groups: Diagnose · Understand · Reference · Procedures (Safety first, Disassembly, Adjustments, Refurbish).
- **Product mark**: "DSP-A1" 22/600 + mono label "Service manual · rebuilt". Links home.
- **Bottom tab bar** (< 600): 4 equal tabs, 60 px tall, 20 px stroke icon over 11 px label; current tab
  `--accent` + weight 600.
- **Breadcrumb**: mono label line above the page title (`Bench / Troubleshooter`).

### 5.2 Buttons
| Variant | Idle | Hover | Pressed/selected | Disabled |
|---|---|---|---|---|
| Primary | fill `--accent-fill`, ink `--accent-ink`, 600 | 6% darker fill | inset 1 px `--accent-ink` at 20% | 40% opacity, no pointer |
| Secondary | transparent, border `--line-strong`, text `--text` | border `--text-3` | ground `--surface-2` | 40% opacity |
| Quiet (toolbar) | ground `--surface`, border `--line-strong` | border `--text-3` | border + text `--signal` (layer on) or `--accent` (filter applied) | n/a |
| Answer | ground `--surface-2`, border `--line-strong`, mono title + 13 px hint, left-aligned, ≥ 56 px | border `--text-3` | ground `--accent-surface`, border `--accent`, title `--accent`, `aria-pressed="true"` | n/a |
| "Something else" | dashed `--line-strong`, transparent | as secondary | n/a | n/a |
| Icon | 44 × 44, secondary style, `aria-label` | | | |

Min height 44 px everywhere (48–56 on phone answer buttons). Radius 8.

### 5.3 Segmented control (reading level, dark/paper)
Track `--bg` inside a `--line` bordered box, 3 px padding, radius 6; segments radius 4, min-height 44.
Selected segment: fill `--accent-fill`, ink `--accent-ink`, 600. Idle: transparent, `--nav-text`.
`role="group"` + `aria-pressed` per button.

### 5.4 Provenance chips (the three kinds must stay visually distinct)
Mono 12 px, pill radius, padding 1–2 × 8, never filled.
| Kind | Border | Text | Label examples | Action |
|---|---|---|---|---|
| Manual | 1 px **solid** `--text-3` | `--text` | `manual p.9`, `manual · sheet MAIN` | opens Source drawer at the page, zoomed to the bbox |
| Derived / general | 1 px **dashed** `--signal` | `--signal` | `derived`, `derived from schematic`, `general practice` | popover: basis + confidence in words |
| External | 1 px **dotted** `--text-2` | `--text-2` | `external ↗` | popover: source title, quote, date, confidence; link opens new tab |
Hover/focus: ground `--surface-2`. A chip sits at the end of the line or top-right of the card it sources.
Manual page numbers are the **printed** page; the drawer also shows the PDF page ("page 78 (PDF 66)").

### 5.5 Callouts
Full 1 px outline, radius 8, 12–16 px padding, icon + text in a row. No left stripe.
- **Safety (warn)**: ground `--warn-surface`, border `--warn-line`, text `--warn-text`, amber triangle icon,
  bold lead-in in `--accent`. Appears inside the step, before the action; on phone it is a sticky strip.
- **Danger** (mains / stored charge): same shape, border and lead-in `--danger`.
- **Info**: ground `--surface`, border `--line`.

### 5.6 Cards and panels
Ground `--surface`, border `--line`, radius 10–12, padding 18–22. Selected/current card: border `--accent`.
Reference tile (home): big mono figure in `--signal`, 600 title, 13 px description; whole tile is a link.
Placeholder/locator thumbnails: dashed `--line-strong` box with a mono caption until real imagery loads.

### 5.7 Tables (parts, pin tables, levels)
Mono 13 px; header row ground `--surface`, text `--text-3`, weight 500, sticky; row separators `--row-line`;
cell padding 9 × 12; numbers right-aligned; sort arrow in the header label. Row hover: ground `--surface`.
**Selected row**: ground `--accent-surface`, text `--accent`, 1 px `--accent` top/bottom rule,
`aria-selected="true"`. Secondary cells (`Board`, `Markets`) in `--text-3`. Marks: `△` safety-critical and
`★` new part shown as a leading mono glyph with a tooltip and a legend line under the table. Market cells
that do not apply to "My unit" dim to `--text-4`; a "show all markets" toggle is always present.
Filter bar above: search field (flex 1), then filter buttons; an applied filter uses the amber quiet-button
state and shows its value ("Board: MAIN").

### 5.8 Drawers, sheets, dialogs
Right drawer 420 px (≥ 900), bottom sheet below. Surface `--surface`, border `--line-strong`, shadow per §2.
Header: mono label + title + 44 px close. **Source drawer**: page viewer with the cited region outlined
2 px `--accent` on a 14% amber wash, prev/next page, zoom, "Open the full page", and the page caption
"original page 78 (PDF 66)". Esc closes; focus is trapped and returned.

### 5.9 Fluorescent display (`FLDisplay`)
The amplifier's 2-line dot-matrix display. Glass `--fl-bg`, 1 px `--line-strong` border, radius 6, padding
14–24. Characters are 5×7 dot cells: lit dots `--fl-lit` with a faint glow (`drop-shadow(0 0 2px #FFB22466)`),
unlit dots `--fl-unlit` at full grid so the matrix is visible. Fixed character columns (confirm 16 per line
from the data), leading spaces preserved. Sizes: large (simulator, dot ≈ 5 px), medium (cards), small
(phone, rail). Always paired with an `aria-label` reading the text. Same colours in both themes.

### 5.10 Step list (troubleshooter, procedures)
Ordered list of cards. Number badge 28 px circle, mono.
| State | Card | Badge | Extra |
|---|---|---|---|
| Done | border `--line`, text `--text-3` | outline + digit `--ok` | mono "done" at right |
| Current | ground `--surface`, border `--accent`, expanded | fill `--accent-fill`, ink | title 20/600, provenance chip top-right |
| Upcoming | border `--line`, text `--text-3` | outline `--line-strong` | collapsed, one line |
Expanded step anatomy, in this order: **Do this** (mono label + numbered 16 px actions) → **What you should
see** → safety callout (if any) → the question + answer buttons (2-up grid) → Back (secondary) / Continue
(primary, names the chosen branch: "Continue with I PROTECTION").
Check-off variant (refurbish, procedures): a 44 px hit area holding a 22 px box, idle 2 px `--control-line`,
current 2 px `--accent`, done filled `--ok` with a dark tick; `role="checkbox"`, state persisted locally.
Task rows carry tags (`impact: high`, `difficulty: beginner`, `cost: …`) as mono 12 px on `--surface-2`.

### 5.11 Context rail (troubleshooter)
Stack of cards: display read-out with the reader's answer; "Where the manual says to look", a numbered list
where every line ends in a provenance chip; "For the next step you will need"; board locator thumbnail
linking to the schematic/board at the suspect parts.

### 5.12 Viewer toolbar and overlays (schematics, boards, source pages)
Toolbar (wraps): sheet picker (600 weight button) · layer toggles (quiet buttons; on = border and text
`--signal`, `aria-pressed`) · find-a-part field (mono, shows "1 of n") · dark/paper toggle.
Status strip under the viewer (mono 12): sheet + PDF page, zoom %, zoom −/+ and "Fit sheet", legend.
Scan rendering: dark = `filter: invert(1) hue-rotate(180deg)` with `mix-blend-mode: screen` over `--bg`;
paper = no filter, `mix-blend-mode: multiply` over the light `--bg`. Overlays live in an SVG/HTML layer in
page-pixel coordinates:
| Overlay | Style |
|---|---|
| Block region | 2 px solid `--signal`, 6% cyan wash, radius 6; label tag: ground `--signal-surface`, border + text `--signal`, 12/600 |
| Block region, not selected | 1 px `--signal` at 50%, no wash; label on hover/focus |
| Selected part | 3 px `--accent` ring around the symbol + tag (fill `--accent-fill`, ink, mono 12/600 "Q382C · selected") |
| Hovered part | 1.5 px `--accent` ring, tooltip card |
| Adjustment / test point | 1.5 px dashed `--accent` box + outline tag ("VR305 · idling adj.") |
| Printed voltage | 1.5 px `--signal` box around the printed value; value mirrored in the inspector tiles |
| Signal path | numbered 24 px `--signal` dots at each stage + 2 px `--signal` connector; steps listed in the panel |
| Search hit (OCR) | amber 14% wash rectangle, current hit with 2 px `--accent` border |
Tags never cover the thing they label: place below/right, flip near edges.

### 5.13 Inspector (selected part)
Mono label (board · block) → ref in mono 28 `--accent` → one plain sentence of what it is → relationship
sentence with linked refs (`--signal`) → definition list (Marked, Kind, Part no., Partner, Driven by,
Emitter resistor …) → "Voltages printed beside it" as three tiles on `--signal-surface` with a manual chip
→ "When this part is the problem" lines each ending in a chip → actions pinned to the bottom: primary
"Show on board", secondary "Open in parts".

### 5.14 Signal-path blocks (home, DIAG simulator, signal flow)
Block = bordered box, radius 8, title 600 + mono type number. States: idle (border `--line-strong`),
active (border `--signal`, ground `--signal-surface`), selected (as active + 2 px), **bypassed** (1 px dashed
`--muted-line`, transparent, text `--text-4`, mono tag "bypassed"). Connectors are `--signal` arrows; on
narrow screens the row wraps and arrows stay inline.

### 5.15 Tier cards (refurbish)
Three equal cards that wrap to one column below ~860 px. Mono label "Plan n", title 20/600, one-sentence
promise, bullet list of what is included, a definition list pinned to the bottom (Effort · Skill · Parts
cost, mono), and a full-width choose button. Selected tier: border `--accent`, label "Plan 2 · selected" in
`--accent`, button becomes the primary "Selected" (`aria-pressed`). Changing tier re-filters the task list
and recomputes the shopping list.

### 5.16 Shopping list
Panel with a 3-column table (Item · Qty · Price, numbers mono, right-aligned), a total row above a
`--line-strong` rule with the total in `--accent`, a sourcing note, Export list / Print checklist, and the
tools for the chosen plan. Every price shows its source and date on hover/focus (external chip).

## 6. Screen notes

- **Bench (home).** Symptom buttons deep-link into the troubleshooter at that symptom. The protection
  decoder's four rows link to the matching branch. "Follow the signal" selects a stage → schematic block.
  Search (⌘K or `/`) opens the command palette. "My unit" picker sets the market globally.
- **Troubleshooter.** One step expanded at a time; answering advances and records the answer (the rail's
  display read-out mirrors it). Back never loses answers. The reading-level switch rewrites the step body
  in place (Beginner: "Do this / What you should see"; Technician: terse mono procedure). The URL encodes
  symptom + step so a session can be resumed or shared. Finishing a path offers "clear the stored history"
  instructions and a printable summary.
- **Schematic explorer.** Wheel/pinch zoom, drag pan, double-click to zoom, keyboard arrows/+/−/0.
  Clicking a block selects it (plain-words summary under the viewer); clicking a part selects it (inspector).
  Find-a-part animates to the hit. Layers persist per user. "Show on board" switches to the board view
  focused on the same ref; refs are board-scoped. Paper/dark is per viewer and independent of app theme.
- **DIAG simulator.** PROGRAM −/+ change menu, SET MENU −/+ change sub-menu, exactly as on the unit; the
  menu rail does the same by tap. The display, the path strip (active vs bypassed), the caution, "what this
  test proves" and the expected-level table all follow the selection. Keyboard: ←/→ menu, ↑/↓ sub-menu.
- **Parts.** Filters combine (board, type, market, △, ★, text). Selecting a row opens the detail panel and
  scrolls the source viewer to the row's bbox. "Add to refurbish shopping list" feeds §5.16. CSV export
  respects current filters.
- **Phone.** One step per screen; the continue button names the branch; safety strip is sticky above the
  tab bar; the display read-out stays visible at the top of the step.
- **Refurbish.** Tier choice drives tasks and costs. Tasks are ordered by "cheapest, most likely to help
  first"; checking a task updates the count and (for part tasks) the list. Capacitor counts per board and
  all prices come from data; until they exist show the empty state, not a bracket.

## 7. Accessibility

- Semantic elements only: `<a href>` for navigation, `<button>` for actions, `<label>` + `<input>`,
  `<table>` with `<th scope>`, `<ol>` for procedures, `<dl>` for part facts. No click handlers on divs.
- Every icon-only control has an `aria-label`; decorative SVG is `aria-hidden`. Toggles expose
  `aria-pressed`; current nav item `aria-current="page"`; selected rows `aria-selected`.
- Contrast: all text ≥ 4.5:1 in both themes (ratios in §2 were computed with the WCAG formula, including
  text on `--surface-2` and on the accent/signal/warn surfaces); inputs and checkboxes use `--control-line`
  (≥ 3:1); state is never colour-only. The artboards draw input borders with `--line-strong`, build them
  with `--control-line` instead.
- Keyboard: everything reachable and operable; visible focus ring; viewer has keyboard pan/zoom and a
  list alternative (blocks and parts are also available as a searchable list beside the canvas).
- The scan is an image: every figure and overlay has a text equivalent (block summary, part facts, table).
- Respect `prefers-reduced-motion` and `prefers-color-scheme`; text scales to 200% without loss.
- Print: procedures, checklists and the shopping list print in black on white without the shell.

## 8. Icons

`lucide-react`, 1.5–1.8 px stroke, 16–20 px, `currentColor`. Used only where they carry meaning: search,
warning triangle, chevrons, close, external-link, check, zoom, layers, menu. No decorative icons in cards.

## 9. Empty, loading and missing-data states

- Loading: skeleton rows/blocks in `--surface-2`; the viewer shows the low-res page first.
- Missing data (extraction not finished, value absent in the manual): a quiet line in `--text-3` saying
  exactly what is missing ("No substitute recorded for this part yet"), never a guess, never a bracket.
- Uncertain data (`uncertain: true`): the value is shown with a dashed underline and a tooltip carrying the
  extraction note; it still links to its source page so the reader can judge.

## 10. Guided work patterns (Journey, Workbench, Tracer artboards)

These three artboards (`project/Journey.dc.html`, `Workbench.dc.html`, `Trace.dc.html`) extend the system for
the owner's request that the site handle any repair or analysis task, with video-style guided fixes.

**Repair journey (guide).** Summary strip (`<dl>`: skill, time, parts cost, board, key count) → amber safety
callout when mains/rails are involved → numbered steps. Done steps collapse to one line with a check; the current
step is expanded with figure(s) (original-page crop + redrawn overlay), a "tip" row of external chips that
deep-link a video timestamp, a manual chip, and two actions: primary "Done, next step", secondary "I am stuck".
Below the steps, "If that did not fix it" lists branches to other journeys. Right rail: "You will need"
checklist, "Why this happens" (plain cause), "Seen it done" (source), "Save progress to my workbench". Follow the
order the repair video uses: owner's symptom in their words → which board/part and why → diagram beside the real
thing → practical tips → test with DIAG after each fix → reasoning as clues → common link → test → fix → cost and a
confidence check.

**Question card (wizard).** One question per screen in plain words, 2–4 large answer buttons (52 px min height),
always a "Not sure / can't check" answer that routes to a safer or simpler check, a one-line "why we ask", and a
breadcrumb of answers so far that can be tapped to change an answer. Ends in a journey, a DIAG step, or "take it to
a technician" with a printable case summary.

**Workbench (case file).** Header with case name and unit chips (market, serial, M:/S: firmware); symptom chips;
measurement tables with *expected vs measured* and a status word coloured ok/amber/danger (never colour alone);
supply-rail tiles; a timeline log; right rail with a cyan "What your readings say" card (derived reasoning, dashed
derived chip, one primary action), pinned refs/guides, shopping list. Inputs use `--control-line` borders.

**Tracer.** Tabs Signal / Power / Boards. Pickers (source, silent output, program) as tall buttons. The path is a
horizontal stage strip (scrolls sideways inside its own box on phones, never the page): stage cards show board,
plain name, chip ref, and test state, green outline "works, you tested", amber filled "Probe here next",
neutral "untested". Connectors between stages are 2 px lines coloured by state. Below: a half-split check card in
the warn surface (question, probe point, tool / expect / ground clip, three answers: "Sound is there" (ok),
"No sound" (danger), "I have no scope" (outline)), and "why here" text explaining the half-split. Side: schematic
crop link and "in this stage" parts.
