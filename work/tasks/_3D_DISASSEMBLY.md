# Phase 2: 3D disassembly and the mechanical exploded view

First read `_3D_COMMON.md` (in this folder) and `site/src/lib/three3d/README.md`, then use the kit and its
reusable DSP-A1 unit model.

## Goal 1: a guided 3D disassembly on `/disassembly`
Source: `data/manual/disassembly.json` (pdf p.8–9).
- It has `procedures` with steps, screw marks ①②③… with counts, what each step removes, figures, and a
  `screwIndex`.
- Some screws differ between the Black and the Titanium/Gold models: side panels exist only on Titanium/Gold, and
  the ① screws pass through them.

What to build:
- A step-by-step 3D walkthrough synced with the existing procedure list. For each step, highlight that step's
  screws on the model (correct count and position from the figure), animate them out, then animate the removed
  part off (top cover, side panels, front panel, boards…).
- Step forward and back, with a "show all screws for this step" toggle.
- A finish switch so Titanium/Gold users see their side panels. The owner's unit has wooden side panels.
- Unplug, discharge and the mains warning come before step 1, as the guides do.

## Goal 2: an interactive 3D exploded view of the chassis
Source: `data/manual/mechanical.json` (pdf p.79–84).
- `figures` (exploded-main and others) give the layout description.
- `balloons` are the numbered callouts with positions.
- `rows` is the mechanical parts list with part numbers.

What to build:
- An exploded 3D view of the main assemblies laid out like the manual's drawing: front panel and hinged lid,
  transformer and fan, the two heat sinks, cover and side trim, rear panel, base and feet.
- The balloons are hotspots. Clicking one shows the part row (name, part number) and links to the parts page and
  its Buy panel. `site/src/features/parts/` has the buy panel; link to it, don't modify it.
- A slider from assembled to exploded.
- Put it on the disassembly page as a second section, or on the mechanical-parts page if one exists in
  `site/src/features/parts/`. Don't edit parts files. If it belongs there, build the component in your folder and
  say in your final message where it should be mounted.

## Files you own
- `site/src/features/disassembly/**`.
- You may add exports to `site/src/lib/three3d/unit/` only if the kit owner left an extension point. Otherwise
  build add-ons in your folder.

## Fidelity
Follow "Fidelity" in `_3D_COMMON.md`. Screws, brackets, panels and boards sit where the disassembly and
exploded-view drawings put them, with Phillips heads, real screw lengths where printed, and parts that move along
the directions the drawings show. Compare side by side with the scans.
