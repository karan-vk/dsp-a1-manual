# Phase 2: a 3D remote control (RAV160)

First read `_3D_COMMON.md` (in this folder) and `site/src/lib/three3d/README.md`, then use the kit.

## Goal
On `/remote`, add a faithful, interactive 3D model of the RAV160 remote control. It must stay in sync with the
existing 2D remote UI. Find the state in `site/src/features/remote/useRemote.tsx` and the 2D face in
`RemoteFace.tsx`.

## Source material
`data/manual/remote.json`:
- `keyArrangement`: views with the cover closed and open, a side view, the numbered keys, SW1–SW4, and the key
  lamps. It is on pdf p.86.
- `explodedView`: front lid, hinge parts, main body and battery cover with balloons. It is on pdf p.89.
- `partsTable`: the remote's parts.

Look at the scans with `work/tools/view.py`. Get proportions from the drawing. If the manual has no dimensions,
say so and scale from the drawing.

## Interactions
- **Lid:** open and close it. This is SW4 sensing the cover; keys under the lid do nothing while it is closed,
  and the 2D UI already models this.
- **Slide switches:** SW1 (SET MENU / PARAMETER), SW2 bank A/B/C and SW3 macro OFF/QUICK/SLOW are draggable or
  clickable and update the same state as the 2D UI.
- **Keys:**
  - Keys are hotspots. Pressing one in 3D depresses it, lights its key lamp where the manual's lighting table says
    it lights, and selects the same key the 2D key panel shows.
  - The reverse also works: selecting in 2D highlights the 3D key.
  - Show the IR LED flash on the front when a key sends.
- **"Take it apart":** an exploded animation following the manual's exploded view, with balloons as hotspots
  linked to the parts tab rows.
- **"Battery cover" view:** shows the battery compartment.
- **Trouble tab:** a few steps there (camera IR test, dead keys under the lid, bank slider) could point at the 3D
  view, e.g. "show me". Add that where it helps.

## Files you own
`site/src/features/remote/**`. You may add `site/src/features/remote/remote3d/`.

## Fidelity
Follow "Fidelity" in `_3D_COMMON.md`. For the remote: measure the body, lid, key grid, key shapes and slider
positions from the remote drawings and the exploded view (pdf p.89). Model rubber keys with rounded tops and
printed legends, the hinged lid, the IR window, battery bay and screws. Compare side by side with the scans.
